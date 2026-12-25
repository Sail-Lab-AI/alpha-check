"""IC and rank IC (20-day forward return, index members) of the CSI300 pools by sub-period, from analysis/postcutoff/*.pred.pt.
T0: the test period of the paper. T1: after it, before the training cutoff of the Claude models (June 2026). T2: after the cutoff.
Run from alpha-mining/:  env/bin/python analysis/postcutoff.py   -> analysis/postcutoff.json and a table"""
import glob, json, os, re, sys, collections, statistics as st
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices
PER = {'T0': ('2022-07-01', '2025-06-30'), 'T1': ('2025-07-01', '2026-06-30'), 'T2': ('2026-07-01', '2026-10-28')}
out, px = {}, None
for f in sorted(glob.glob('analysis/postcutoff/*.pred.pt')):
    z = torch.load(f, weights_only=False); dates = pd.to_datetime(z['dates'])
    if px is None: px = load_prices(z['stock_ids'], [z['dates'][0], z['dates'][-1]], 'data/qlib/cn_data', extra=25)
    v = px.reindex(columns=z['stock_ids']).values; pos = px.index.get_indexer(dates)
    fwd = v[pos + 20] / v[pos] - 1
    pred = z['pred'].numpy().astype(float); mem = z['member'].numpy().astype(bool)
    ic = np.full(len(dates), np.nan); ric = ic.copy()
    for d in range(len(dates)):
        ok = mem[d] & np.isfinite(pred[d]) & np.isfinite(fwd[d])
        if ok.sum() > 20:
            a, b = pd.Series(pred[d, ok]), pd.Series(fwd[d, ok]); ic[d] = a.corr(b); ric[d] = a.rank().corr(b.rank())
    s, r = pd.Series(ic, index=dates), pd.Series(ric, index=dates)
    out[os.path.basename(f)[:-8]] = {k: dict(ic=100 * float(s[a:b].mean()), ric=100 * float(r[a:b].mean()), days=int(s[a:b].notna().sum())) for k, (a, b) in PER.items()}
json.dump(out, open('analysis/postcutoff.json', 'w'), indent=1)
g = collections.defaultdict(list)
for t, o in out.items():
    m = re.match(r'csi300_(\w+?)_(paper_emb4b|naive|nv-parent)_r\d+$', t)
    g[(m[2], m[1]) if m else ('seed', '')].append(o)
se = lambda x: st.stdev(x) / len(x) ** .5 if len(x) > 1 else float('nan')
print('days', {k: out['seed_csi300'][k]['days'] for k in PER})
for c in ('ic', 'ric'):
    print(f'\n{c}: mean (se) over runs')
    for k in sorted(g):
        print(f'{k[0]:12s} {k[1]:11s} n={len(g[k]):2d}  ' + '  '.join(f"{p} {st.mean(o[p][c] for o in g[k]):6.2f} ({se([o[p][c] for o in g[k]]):.2f})" for p in PER))
    print('framework minus naive, Welch t')
    for mod in ('deepseek31', 'haiku55', 'fable52', 'opus55'):
        row = []
        for p in PER:
            x, y = [o[p][c] for o in g[('paper_emb4b', mod)]], [o[p][c] for o in g[('naive', mod)]]
            if len(x) > 1 and len(y) > 1: row.append(f"{p} {st.mean(x)-st.mean(y):+.2f} (t {(st.mean(x)-st.mean(y))/(st.variance(x)/len(x)+st.variance(y)/len(y))**.5:+.1f})")
        print(f'  {mod:11s} ' + '  '.join(row))
