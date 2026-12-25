"""Formal test of "a framework compresses the differences between models" (reviewer point, 2026-12-24).
Dispersion between models = spread of the configuration means of one method over the models. Three statistics:
range, standard deviation, and the between-model variance component (variance of the means minus the mean
sampling variance of a mean, s_i^2 / n_i; floored at 0), which removes the part of the spread that run noise alone produces.
Test statistic: dispersion(naive loop) - dispersion(method). Bootstrap: runs within a configuration (search randomness),
blocks of 40 days (period), and both at once. One-sided p = share of joint samples with a difference <= 0.
Daily IC (or rank IC for the S&P 500) of each run from saved predictions and prices, index members, 20-day return.
Run from alpha-mining/:  env/bin/python analysis/compression_test.py   -> analysis/compression_test.json"""
import glob, json, os, re, sys, collections
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices
def daily(files, qlib, rank):
    out, px = {}, None
    for f in files:
        z = torch.load(f, weights_only=False); dates = pd.to_datetime(z['dates'])
        if px is None or list(px.columns) != list(z['stock_ids']):
            px = load_prices(z['stock_ids'], ['2021-01-01', '2026-12-11'], qlib, extra=0).reindex(columns=z['stock_ids'])
        pos = px.index.get_indexer(dates); v = px.values; good = (pos >= 0) & (pos + 20 < len(v))
        fwd = np.full((len(dates), v.shape[1]), np.nan); fwd[good] = v[pos[good] + 20] / v[pos[good]] - 1
        pred = z['pred'].numpy().astype(float); ok = z['member'].numpy().astype(bool) & np.isfinite(pred) & np.isfinite(fwd)
        a = pd.DataFrame(np.where(ok, pred, np.nan)); b = pd.DataFrame(np.where(ok, fwd, np.nan))
        if rank: a, b = a.rank(axis=1), b.rank(axis=1)
        out[re.sub(r'\.pred\.pt$', '', os.path.basename(f))] = pd.Series(100 * a.corrwith(b, axis=1).values, index=dates)
    return pd.DataFrame(out)
def disp(means, svar):          # means, sampling variances of the means, per model
    m = np.array(means); between = max(0.0, m.var(ddof=1) - float(np.mean(svar)))
    return dict(range=float(m.max() - m.min()), sd=float(m.std(ddof=1)), between_sd=float(between ** .5))
def stats(X, groups):           # X: days x runs array; groups: {method: {model: [column indices]}}
    r = {}
    for meth, g in groups.items():
        pm = {mod: X[:, c].mean(0) for mod, c in g.items()}          # period mean of each run
        r[meth] = disp([v.mean() for v in pm.values()], [v.var(ddof=1) / len(v) if len(v) > 1 else 0. for v in pm.values()])
    return r
def test(df, groups, base='naive', B=2000, L=40, seed=0):
    df = df.dropna(how='any'); X = df.values; cols = {c: i for i, c in enumerate(df.columns)}
    G = {meth: {mod: [cols[t] for t in ts] for mod, ts in g.items()} for meth, g in groups.items()}
    rng = np.random.default_rng(seed); n = len(X); nb = int(np.ceil(n / L)); point = stats(X, G); res = {'days': n, 'point': point, 'runs': {m: {k: len(v) for k, v in g.items()} for m, g in G.items()}}
    def draw(days, runs):
        Xb = X[np.concatenate([np.arange(s, s + L) % n for s in rng.integers(0, n, nb)])[:n]] if days else X
        Gb = {meth: {mod: list(rng.choice(c, len(c))) for mod, c in g.items()} for meth, g in G.items()} if runs else G
        return stats(Xb, Gb)
    for name, (d, r) in {'runs': (False, True), 'days': (True, False), 'joint': (True, True)}.items():
        S = [draw(d, r) for _ in range(B)]
        for meth in G:
            if meth == base: continue
            for k in ('range', 'sd', 'between_sd'):
                x = np.array([s[base][k] - s[meth][k] for s in S])
                res.setdefault(meth, {}).setdefault(k, {})[name] = dict(diff=point[base][k] - point[meth][k], lo=float(np.percentile(x, 2.5)), hi=float(np.percentile(x, 97.5)), p=float((x <= 0).mean()))
    return res
def groups_of(cols, pat, models):
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for t in cols:
        m = re.match(pat, t)
        if m and m['model'] in models: g[m['meth']][m['model']].append(t)
    return {k: dict(v) for k, v in g.items() if len(v) == len(models)}
CL = ['haiku55', 'fable52', 'opus55']; ALL4 = ['deepseek31'] + CL; out = {}
PAT = r'(?:csi300|csi500|sp500)_(?P<model>\w+?)_(?P<meth>paper_emb4b|naive)_r\d+$'
PAT7 = r'csi300_(?P<model>[a-z0-9]+)_(?:nm_)?(?P<meth>paper_emb4b|naive)_r\d+$'; OLD = ['haiku45', 'opus45', 'opus46']
PATF = r'(?P<meth>qa|aa)_csi300_(?P<model>\w+?)_h20_r\d+$'
c3 = daily(sorted(glob.glob('analysis/postcutoff/csi300_*_naive_r?.pred.pt') + glob.glob('analysis/postcutoff/csi300_*_paper_emb4b_r?.pred.pt')), 'data/qlib/cn_data', False)
for per, (a, b) in {'test': ('2022-07-01', '2025-06-30'), 'after': ('2025-07-01', '2026-10-28')}.items():
    out[f'csi300|{per}|4 models'] = test(c3[a:b], groups_of(c3.columns, PAT, ALL4))
    out[f'csi300|{per}|3 Claude models'] = test(c3[a:b], groups_of(c3.columns, PAT, CL))
    out[f'csi300|{per}|7 models'] = test(c3[a:b], groups_of(c3.columns, PAT7, ALL4 + OLD))      # three older Claude models, 3 runs each (2026-12-24 night)
    out[f'csi300|{per}|3 older Claude models'] = test(c3[a:b], groups_of(c3.columns, PAT7, OLD))
fw = daily(sorted(glob.glob('runs/qa_csi300_*_r?.pred.pt') + glob.glob('runs/aa_csi300_*_r?.pred.pt')), 'data/qlib/cn_data', False)
j = pd.concat([c3['2022-07-01':'2025-06-30'], fw['2022-07-01':'2025-06-30']], axis=1)
g = groups_of(c3.columns, PAT, CL); g.update(groups_of(fw.columns, PATF, CL)); out['csi300|test|3 Claude models, all frameworks'] = test(j, g)
c5 = daily(sorted(glob.glob('runs/csi500_*_naive_r?.pred.pt') + glob.glob('runs/csi500_*_paper_emb4b_r?.pred.pt')), 'data/qlib/cn_data', False)
out['csi500|test|3 Claude models'] = test(c5['2022-07-01':'2025-06-30'], groups_of(c5.columns, PAT, CL))
us = daily(sorted(glob.glob('analysis/us/postcutoff/sp500_*.pred.pt')), 'data/qlib/us_data', True)
for per, (a, b) in {'test': ('2022-07-01', '2025-06-30'), 'after': ('2025-07-01', '2026-10-28')}.items():
    out[f'sp500|{per}|3 Claude models (rank IC)'] = test(us[a:b], groups_of(us.columns, PAT, CL))
json.dump(out, open('analysis/compression_test.json', 'w'), indent=1)
NAME = {'paper_emb4b': 'AlphaPROBE', 'qa': 'QuantaAlpha', 'aa': 'AlphaAgent'}
for k, r in out.items():
    print(f"\n{k}  days={r['days']}  runs={r['runs']}")
    print('   dispersion between models: ' + '  '.join(f"{NAME.get(m, m)} range {v['range']:.2f} sd {v['sd']:.2f} between-sd {v['between_sd']:.2f}" for m, v in r['point'].items()))
    for m in r:
        if m in ('days', 'point', 'runs'): continue
        for s in ('range', 'between_sd'):
            print(f"   naive - {NAME[m]:11s} {s:10s} " + '  '.join(f"{b}: {v['diff']:+.2f} [{v['lo']:+.2f}, {v['hi']:+.2f}] p={v['p']:.3f}" for b, v in r[m][s].items()))
