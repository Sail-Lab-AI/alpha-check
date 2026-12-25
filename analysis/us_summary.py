"""S&P 500: summary of the analyses on saved pools (analysis/us/). Rank IC x100 throughout (the Pearson IC is unusable there).
Run from alpha-mining/:  env/bin/python analysis/us_summary.py   -> analysis/us/summary.json and a printed table"""
import glob, json, os, re, sys, collections, statistics as st
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices
M = {'paper_emb4b': 'AlphaPROBE', 'naive': 'Naive loop'}
key = lambda t: re.match(r'sp500_(\w+?)_(paper_emb4b|naive)_r(\d+)', t).groups()
mean = lambda x: st.mean(x) if x else float('nan'); sd = lambda x: st.stdev(x) if len(x) > 1 else float('nan')
res = {}
# 1 course of the search
traj = collections.defaultdict(dict)
for f in glob.glob('analysis/us/trajectory/*.json'):
    t, k = re.match(r'(.*)_it(\d+)\.json', os.path.basename(f)).groups(); mod, meth, _ = key(t)
    traj[(meth, mod)].setdefault(int(k), []).append(json.load(open(f))['test']['ric'] * 100)
for f in glob.glob('runs/sp500_*_r*.fast_eval.json'):
    t = os.path.basename(f)[:-15]
    if re.match(r'sp500_(\w+?)_(paper_emb4b|naive)_r\d+$', t):
        mod, meth, _ = key(t); traj[(meth, mod)].setdefault(20, []).append(json.load(open(f))['test']['ric'] * 100)
print('course of the search: test rank IC, mean over runs (n)')
res['trajectory'] = {}
for k in sorted(traj):
    res['trajectory']['|'.join(k)] = {it: [mean(v), len(v)] for it, v in sorted(traj[k].items())}
    print(f'  {M[k[0]]:11s} {k[1]:8s} ' + '  '.join(f'it{it} {mean(v):+.2f} ({len(v)})' for it, v in sorted(traj[k].items())))
# 2 later period
PER = {'T0': ('2022-07-01', '2025-06-30'), 'T1': ('2025-07-01', '2026-06-30'), 'T2': ('2026-07-01', '2026-10-28'), 'T12': ('2025-07-01', '2026-10-28')}
later, px = collections.defaultdict(list), None; seed = None
for f in sorted(glob.glob('analysis/us/postcutoff/*.pred.pt')):
    z = torch.load(f, weights_only=False); dates = pd.to_datetime(z['dates'])
    if px is None: px = load_prices(z['stock_ids'], [z['dates'][0], z['dates'][-1]], 'data/qlib/us_data', extra=25)
    v = px.reindex(columns=z['stock_ids']).values; pos = px.index.get_indexer(dates); fwd = v[pos + 20] / v[pos] - 1
    pred = z['pred'].numpy().astype(float); mem = z['member'].numpy().astype(bool); ric = np.full(len(dates), np.nan)
    for d in range(len(dates)):
        ok = mem[d] & np.isfinite(pred[d]) & np.isfinite(fwd[d])
        if ok.sum() > 20: ric[d] = pd.Series(pred[d, ok]).rank().corr(pd.Series(fwd[d, ok]).rank())
    r = pd.Series(ric, index=dates); o = {k: 100 * float(r[a:b].mean()) for k, (a, b) in PER.items()}; o['days'] = {k: int(r[a:b].notna().sum()) for k, (a, b) in PER.items()}
    t = os.path.basename(f)[:-8]
    if t.startswith('seed'): seed = o
    else: mod, meth, _ = key(t); later[(meth, mod)].append(o)
print('\nlater period: rank IC, mean over runs; days', seed['days'])
print('  seed pool            ' + '  '.join(f'{p} {seed[p]:+.2f}' for p in PER))
res['later'] = {'seed': seed}
for k in sorted(later):
    res['later']['|'.join(k)] = {p: [mean([o[p] for o in later[k]]), sd([o[p] for o in later[k]])] for p in PER}
    print(f'  {M[k[0]]:11s} {k[1]:8s} ' + '  '.join(f'{p} {mean([o[p] for o in later[k]]):+.2f} ({sd([o[p] for o in later[k]]):.2f})' for p in PER))
x = [o['T0'] for v in later.values() for o in v]; y = [o['T12'] for v in later.values() for o in v]
res['later']['corr_T0_T12'] = float(np.corrcoef(x, y)[0, 1]); print(f"  corr(test, after) over {len(x)} runs: {res['later']['corr_T0_T12']:+.2f}")
# 3 order
if os.path.exists('analysis/us/order_sensitivity.json'):
    o = json.load(open('analysis/us/order_sensitivity.json')); res['order'] = o
    print(f"\norder: pools {len(o)}, largest sd over 20 orders {max(r['shuffled_sd'] for r in o):.3f}, pools where saved != all-factors: {sum(abs(r['saved_order']-r['all_factors'])>1e-6 for r in o)}")
# 4 factor pools
d = json.load(open('analysis/pool_diagnosis_sp500.json')); g = collections.defaultdict(list)
for r in d:
    m = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+', r['tag']); g[(m[2], m[1]) if m else ('seed', '')].append(r)
print('\nfactor pools: mean over pools')
res['pools'] = {}
for k in sorted(g):
    cols = ['tok', 'vol', 'corr', 'tr_absric', 'te_absric', 'usable']; res['pools']['|'.join(k)] = {c: mean([r[c] for r in g[k]]) for c in cols}
    print(f'  {M.get(k[0], k[0]):11s} {k[1]:8s} n={len(g[k])} ' + ' '.join(f'{c}={mean([r[c] for r in g[k]]):.2f}' for c in cols))
json.dump(res, open('analysis/us/summary.json', 'w'), indent=1)
