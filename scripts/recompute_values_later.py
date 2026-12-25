"""Re-compute saved QuantaAlpha / AlphaAgent factor values on prices that run past the test period (no model calls).

The values files (qa_runs/results/<tag>.values.npz, aa_runs/results/<tag>.values.npz) end at 2025-06-30. This script
evaluates each saved expression again with the framework's OWN calculation code (the body of its factor.py template:
parse_symbol, parse_expression, function_lib, eval) on qa_runs/data_full_2026/daily_pv.h5 (scripts/make_h5_2026.py),
and writes <out_dir>/<tag>.values.npz = saved values up to 2025-06-30 + re-computed values after it.

To save time a factor is first computed on rows from --start (default 2023-01-01) only, and, when its expression has
no cross-sectional function (RANK, ZSCORE, ...), on the exported stocks only. It is accepted when, on the
check window (--check_from .. 2025-06-30), it reproduces the saved values; otherwise it is computed again on the whole
file (from 2009) and compared again when --full_redo is given (slow: 5 to 10 minutes per factor); without it the values of the
short computation are kept for the days after 2025-06-30 and the factor is marked reproduced=false. Nothing is dropped: every factor and its check result go to <out_dir>/<tag>.check.json.

Run in the QuantaAlpha environment, from alpha-mining/:
  PYTHONPATH=third_party/QuantaAlpha:third_party/AlphaAgent env_qa/bin/python scripts/recompute_values_later.py \
      --out_dir analysis/postcutoff/values --jobs 4 qa:qa_runs/results/TAG.values.npz aa:aa_runs/results/TAG.values.npz ...
"""
import argparse, hashlib, json, os, sys, tempfile
ROOT = '/path/to/alpha-check'
p = argparse.ArgumentParser()
p.add_argument('inputs', nargs='+', help='fw:path, fw = qa or aa')
p.add_argument('--data', default=ROOT + '/qa_runs/data_full_2026/daily_pv.h5')
p.add_argument('--out_dir', required=True)
p.add_argument('--start', default='2023-01-01')
p.add_argument('--check_from', default='2025-01-01')
p.add_argument('--old_end', default='2025-06-30')
p.add_argument('--jobs', type=int, default=4)
p.add_argument('--rtol', type=float, default=1e-4)
p.add_argument('--expr_timeout', type=int, default=1200, help='seconds per expression; a factor that exceeds it gets no later values')
p.add_argument('--full_redo', action='store_true', help='compute factors that fail the check again on the whole file (about 5 to 10 minutes each)')
args = p.parse_args()
for k in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'LOKY_MAX_CPU_COUNT'): os.environ[k] = '1'
os.environ['CUDA_VISIBLE_DEVICES'] = ''
_tmp = tempfile.mkdtemp(prefix='recompute_')
os.environ.setdefault('LOG_TRACE_PATH', _tmp + '/log'); os.environ.setdefault('WORKSPACE_PATH', _tmp + '/workspace')
import numpy as np, pandas as pd
from multiprocessing import Pool
CACHE = args.out_dir + '/cache'; os.makedirs(CACHE, exist_ok=True)
MOD = {'qa': 'quantaalpha.factors.coder', 'aa': 'alphaagent.components.coder.factor_coder'}
_state = {}
CROSS = {'RANK', 'ZSCORE', 'SCALE', 'MEAN', 'MEDIAN', 'STD', 'SKEW', 'KURT', 'PERCENTILE'}   # functions that group by date
def _df(full, stocks=None):
    # 'short': rows from --start, all stocks. 'ts': rows from --start, only the stocks that are exported; used for expressions
    # without a cross-sectional function, whose value for a stock depends on that stock's rows only (the saved-value check
    # still applies, and a factor that fails it is computed again on the whole file).
    key = 'full' if full else ('ts' if stocks is not None else 'short')
    if key not in _state:
        if 'all' not in _state: _state['all'] = pd.read_hdf(args.data, key='data')
        d = _state['all']
        if not full:
            d = d[d.index.get_level_values(0) >= args.start]
            if stocks is not None: d = d[d.index.get_level_values('instrument').isin(stocks)]
        _state[key] = d
    return _state[key]
def _ns(fw):
    if fw not in _state:
        ns = {}
        exec(f'import pandas as pd\nimport numpy as np\nimport os\nfrom {MOD[fw]}.expr_parser import parse_expression, parse_symbol\nfrom {MOD[fw]}.function_lib import *', ns)
        _state[fw] = ns
    return _state[fw]
class _Timeout(BaseException): pass
def _alarm(*a): raise _Timeout()
class Memo:
    """Reuse of identical sub-expressions (same function, same arguments) between the factors a worker computes.
    The functions are the framework's own; only repeated calls are saved. A result is reused only when every argument is a
    price column, a constant, or itself a memoized result, so anything that passed through a plain operator is computed anew."""
    def __init__(self, cols, limit):
        import collections
        self.cache = collections.OrderedDict(); self.idmap = {id(v): ('col', k) for k, v in cols.items()}; self.temp = {}; self.n = 0; self.limit = limit; self.hits = 0
    def key(self, x):
        if isinstance(x, (pd.Series, pd.DataFrame, np.ndarray)):
            i = id(x)
            if i in self.idmap: return self.idmap[i]
            if i not in self.temp: self.n += 1; self.temp[i] = (('anon', self.n), x)
            return self.temp[i][0]
        return ('c', type(x).__name__, repr(x))
    def wrap(self, name, f):
        def g(*a, **kw):
            ks = tuple(self.key(x) for x in a) + tuple((k, self.key(v)) for k, v in sorted(kw.items()))
            if any(k[0] == 'anon' or (isinstance(k[1], tuple) and len(k[1]) > 0 and k[1][0] == 'anon') for k in ks):
                r = f(*a, **kw); self.key(r); return r
            k = (name, ks)
            if k in self.cache: self.cache.move_to_end(k); self.hits += 1; return self.cache[k]
            r = f(*a, **kw)
            if isinstance(r, (pd.Series, pd.DataFrame)):
                self.cache[k] = r; self.idmap[id(r)] = k
                if len(self.cache) > self.limit:
                    _, old = self.cache.popitem(last=False); del self.idmap[id(old)]; self.n += 1; self.temp[id(old)] = (('anon', self.n), old)
            return r
        return g
def _memo(fw, key, df):
    mk = ('memo', fw, key)
    if mk not in _state:
        cols = {c: df[c] for c in df.columns}; m = Memo(cols, 400 if key == 'ts' else 90)
        ns = dict(_ns(fw)); lib = MOD[fw] + '.function_lib'
        for n, f in list(ns.items()):
            if callable(f) and n.isupper() and getattr(f, '__module__', '') == lib: ns[n] = m.wrap(n, f)
        ns['df'] = cols; _state[mk] = (m, ns)
    return _state[mk]
def compute(job):
    fw, expr, full, stocks = job
    out = f"{CACHE}/{fw}_{'full' if full else 'short'}_{hashlib.md5(expr.encode()).hexdigest()}.pkl"
    if os.path.exists(out): return out, None
    import signal
    signal.signal(signal.SIGALRM, _alarm); signal.alarm(args.expr_timeout)
    try:
        import re
        pure_ts = not full and not (set(re.findall(r'\b([A-Z][A-Z_0-9]+)\(', expr)) & CROSS)
        df = _df(full, set(stocks) if pure_ts else None)
        if full: memo, ns = None, dict(_ns(fw), df=df)          # second pass: exactly the template, no reuse
        else: memo, ns = _memo(fw, 'ts' if pure_ts else 'short', df)
        e = ns['parse_symbol'](expr, df.columns); e = ns['parse_expression'](e)      # same steps as the factor.py template
        for col in df.columns: e = e.replace(col[1:], f"df['{col}']")
        try: s = pd.Series(eval(e, ns), index=df.index).astype(np.float64)
        except Exception:
            if memo is None: raise
            df = _df(full); s = pd.Series(eval(e, dict(_ns(fw), df=df)), index=df.index).astype(np.float64)   # exactly the template: all stocks, no reuse
        finally:
            if memo: memo.temp.clear()
        w = s[s.index.get_level_values('instrument').isin(stocks)].unstack(level='instrument').reindex(columns=sorted(stocks)).astype(np.float32)
        w.to_pickle(out); return out, None
    except _Timeout:
        _state.pop(('memo', fw, 'short'), None); _state.pop(('memo', fw, 'ts'), None)     # the reuse table may be half-updated
        return None, f'timeout after {args.expr_timeout} s'
    except Exception as ex:
        return None, f'{type(ex).__name__}: {str(ex)[:200]}'
    finally:
        signal.alarm(0)
def compare(w, old, dates_old, stocks):
    a = pd.DataFrame(old, index=dates_old, columns=stocks).loc[args.check_from:args.old_end]
    b = w.reindex(index=a.index, columns=stocks)
    x, y = a.values.astype(np.float64), b.values.astype(np.float64); fa, fb = np.isfinite(x), np.isfinite(y); both = fa & fb
    d = np.abs(x - y)[both]; scale = np.maximum(np.abs(x[both]), 1e-12); sd = float(np.std(x[both])) if d.size else 0.0
    cc = [np.corrcoef(x[i][both[i]], y[i][both[i]])[0, 1] for i in range(len(x)) if both[i].sum() > 20 and x[i][both[i]].std() > 0 and y[i][both[i]].std() > 0]
    return dict(n_both=int(both.sum()), nan_mismatch=int((fa != fb).sum()), max_abs=float(d.max()) if d.size else None, sd_saved=sd,
                daily_corr_with_saved=float(np.mean(cc)) if cc else None,
                share_within_rtol=float(((d <= args.rtol * scale) | (d <= 1e-7)).mean()) if d.size else None,
                share_within_tol=float(((d <= args.rtol * scale) | (d <= args.rtol * sd) | (d <= 1e-7)).mean()) if d.size else None)
# accepted: 99.9% of the values within 1e-4 relative, or within 1e-4 of the factor's standard deviation (rounding of
# rolling sums that depends on where the history starts; the saved values are float32)
def ok(c): return c['n_both'] > 0 and c['nan_mismatch'] <= 0.001 * (c['n_both'] + c['nan_mismatch']) and c.get('share_within_tol', c['share_within_rtol']) >= 0.999
if __name__ == '__main__':
    runs = []
    for item in args.inputs:
        fw, path = item.split(':', 1); z = np.load(path, allow_pickle=False)
        runs.append(dict(fw=fw, path=path, tag=os.path.basename(path).replace('.values.npz', ''), names=[str(x) for x in z['names']],
                         exprs=[str(x) for x in z['exprs']], stocks=[str(x) for x in z['stocks']], dates=pd.DatetimeIndex(z['dates'])))
        assert len(runs[-1]['names']) == len(runs[-1]['exprs']), path
    stocks = runs[0]['stocks']; assert all(r['stocks'] == stocks for r in runs)
    uniq = sorted({(r['fw'], e) for r in runs for e in r['exprs']})
    print(f'runs {len(runs)}, factors {sum(len(r["names"]) for r in runs)}, unique (framework, expression) {len(uniq)}', flush=True)
    with Pool(args.jobs) as pool:
        res = dict(zip(uniq, pool.map(compute, [(fw, e, False, stocks) for fw, e in uniq], chunksize=1)))
    print('short pass done', flush=True)
    redo = set()
    for r in runs:
        old = np.load(r['path'], allow_pickle=False)['values']; r['check'] = []
        for k, (n, e) in enumerate(zip(r['names'], r['exprs'])):
            f, err = res[(r['fw'], e)]
            c = compare(pd.read_pickle(f), old[k], r['dates'], stocks) if f else dict(error=err)
            c.update(name=n, expr=e, source='short'); r['check'].append(c)
            if not f or not ok(c): redo.add((r['fw'], e))
        del old
    print(f'fail the check on the short window: {len(redo)}; full redo: {args.full_redo}', flush=True)
    if not args.full_redo: redo = set()
    if redo:
        redo = sorted(redo)
        with Pool(min(args.jobs, 3)) as pool:
            res2 = dict(zip(redo, pool.map(compute, [(fw, e, True, stocks) for fw, e in redo], chunksize=1)))
    for r in runs:
        z = np.load(r['path'], allow_pickle=False); old = z['values']
        new_dates = None; vals = []
        for k, (n, e) in enumerate(zip(r['names'], r['exprs'])):
            f, err = res[(r['fw'], e)]; c = r['check'][k]
            if (r['fw'], e) in redo:
                f2, err2 = res2[(r['fw'], e)]
                if f2:
                    c2 = compare(pd.read_pickle(f2), old[k], r['dates'], stocks); c2.update(name=n, expr=e, source='full', short_check={x: c.get(x) for x in ('max_abs', 'share_within_rtol', 'nan_mismatch', 'error')})
                    r['check'][k] = c = c2; f = f2
                else: c['full_error'] = err2
            c['reproduced'] = bool(f) and 'n_both' in c and ok(c)
            w = pd.read_pickle(f) if f else None
            if w is not None:
                later = w.loc[w.index > args.old_end]
                if new_dates is None: new_dates = later.index
                vals.append(np.concatenate([old[k], later.reindex(index=new_dates, columns=stocks).values.astype(np.float32)]))
            else: vals.append(None)
        nl = len(new_dates); vals = [v if v is not None else np.concatenate([old[k], np.full((nl, len(stocks)), np.nan, np.float32)]) for k, v in enumerate(vals)]
        extra = {k: z[k] for k in z.files if k not in ('values', 'dates')}
        np.savez_compressed(f"{args.out_dir}/{r['tag']}.values.npz", values=np.stack(vals),
                            dates=np.array([str(d.date()) for d in r['dates'].append(new_dates)]), **extra)
        json.dump(r['check'], open(f"{args.out_dir}/{r['tag']}.check.json", 'w'), indent=1)
        bad = [c['name'] for c in r['check'] if not c['reproduced']]
        print(f"{r['tag']}: factors {len(r['names'])}, reproduced {len(r['names']) - len(bad)}, not reproduced {bad}", flush=True)
