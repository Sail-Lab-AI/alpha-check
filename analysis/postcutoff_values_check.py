"""Checks and summary for the later-period evaluation of QuantaAlpha / AlphaAgent (analysis/postcutoff/qa_*, aa_*).
1. predictions on the original test period must equal runs/<tag>.pred.pt (same factors, expanding regression);
2. IC of the original test period, computed by the evaluator's own metric on those predictions, against runs/<tag>.fast_eval.json
   is implied by 1; printed is the IC from prices as in analysis/postcutoff.py, by period.
Run from alpha-mining/:  env/bin/python analysis/postcutoff_values_check.py  -> analysis/postcutoff_values.json"""
import glob, json, os, re, sys, collections, statistics as st
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices
PER = {'test': ('2022-07-01', '2025-06-30'), 'after': ('2025-07-01', '2026-10-28'), 'after_a': ('2025-07-01', '2026-06-30'), 'after_b': ('2026-07-01', '2026-10-28')}
out, px, g = {}, None, collections.defaultdict(list)
for f in sorted(glob.glob('analysis/postcutoff/qa_csi300_*.pred.pt') + glob.glob('analysis/postcutoff/aa_csi300_*.pred.pt')):
    tag = os.path.basename(f)[:-8]; z = torch.load(f, weights_only=False); dates = pd.to_datetime(z['dates'])
    o = torch.load(f'runs/{tag}.pred.pt', weights_only=False); n = len(o['dates'])
    assert o['dates'] == z['dates'][:n] and set(o['stock_ids']) <= set(z['stock_ids'])      # the longer window has more index members
    col = [z['stock_ids'].index(x) for x in o['stock_ids']]
    a, b = o['pred'].numpy().astype(float), z['pred'][:n][:, col].numpy().astype(float); both = np.isfinite(a) & np.isfinite(b)
    chk = dict(max_abs_pred_diff=float(np.abs(a - b)[both].max()), nan_mismatch=int((np.isfinite(a) != np.isfinite(b)).sum()), pred_scale=float(np.nanstd(a)))
    if px is None: px = load_prices(z['stock_ids'], [z['dates'][0], z['dates'][-1]], 'data/qlib/cn_data', extra=25)
    v = px.reindex(columns=z['stock_ids']).values; pos = px.index.get_indexer(dates); fwd = v[pos + 20] / v[pos] - 1
    pred = z['pred'].numpy().astype(float); mem = z['member'].numpy().astype(bool); ic = np.full(len(dates), np.nan)
    for d in range(len(dates)):
        ok = mem[d] & np.isfinite(pred[d]) & np.isfinite(fwd[d])
        if ok.sum() > 20: ic[d] = np.corrcoef(pred[d, ok], fwd[d, ok])[0, 1]
    s = pd.Series(ic, index=dates); r = {k: 100 * float(s[x:y].mean()) for k, (x, y) in PER.items()}
    r['days'] = {k: int(s[x:y].notna().sum()) for k, (x, y) in PER.items()}
    r['evaluator_test_ic_saved'] = json.load(open(f'runs/{tag}.fast_eval.json'))['test']['ic'] * 100
    ck = json.load(open(f'analysis/postcutoff/values/{tag}.check.json')); r['factors'] = len(ck); r['not_reproduced'] = [c['name'] for c in ck if not c['reproduced']]
    r['check'] = chk; out[tag] = r
    m = re.match(r'(qa|aa)_csi300_(\w+?)_h20_r\d+', tag); g[(m[1], m[2])].append(r)
    print(f"{tag:28s} test {r['test']:6.2f} (saved evaluator IC {r['evaluator_test_ic_saved']:.2f})  after {r['after']:6.2f}  [{r['after_a']:6.2f}, {r['after_b']:6.2f}]  pred diff {chk['max_abs_pred_diff']:.2e} (sd {chk['pred_scale']:.2e}) nan mismatch {chk['nan_mismatch']}  not reproduced {len(r['not_reproduced'])}/{r['factors']}")
json.dump(out, open('analysis/postcutoff_values.json', 'w'), indent=1)
print('\nmean over runs (sd)')
sd = lambda x: st.stdev(x) if len(x) > 1 else float('nan')
for k in sorted(g): print(f'  {k[0]} {k[1]:8s} n={len(g[k])} ' + '  '.join(f"{p} {st.mean(o[p] for o in g[k]):6.2f} ({sd([o[p] for o in g[k]]):.2f})" for p in PER))
