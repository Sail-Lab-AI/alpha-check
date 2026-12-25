"""Uncertainty from the PERIOD, not from the runs (reviewer point, 2026-12-24). CSI300, pools of analysis/postcutoff/.
For each run the daily IC of the combined signal (index members, 20-day forward return); per configuration the mean over runs.
 1. framework minus naive loop per model, on the test period and after it: mean and a moving-block bootstrap over days
    (blocks of 40 trading days, because 20-day labels overlap), 95% interval.
 2. spread between the four models (max - min of the configuration means) with and without the framework, same bootstrap.
 3. correlation over runs between test IC and later IC: all runs, within configuration (configuration means removed),
    without the naive loop with Fable 5.2, and between the eight configuration means.
Run from alpha-mining/:  env/bin/python analysis/period_uncertainty.py  -> analysis/period_uncertainty.json"""
import glob, json, os, re, sys, collections
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices
PER = {'test': ('2022-07-01', '2025-06-30'), 'after': ('2025-07-01', '2026-10-28'), 'after_a': ('2025-07-01', '2026-06-30'), 'after_b': ('2026-07-01', '2026-10-28')}
MODELS = ['deepseek31', 'haiku55', 'fable52', 'opus55']
def rowcorr(a, b, ok):
    a = np.where(ok, a, np.nan); b = np.where(ok, b, np.nan)
    a = a - np.nanmean(a, 1, keepdims=True); b = b - np.nanmean(b, 1, keepdims=True)
    return np.nansum(a * b, 1) / np.sqrt(np.nansum(a * a, 1) * np.nansum(b * b, 1))
series, px = {}, None
for f in sorted(glob.glob('analysis/postcutoff/*.pred.pt')):
    z = torch.load(f, weights_only=False); dates = pd.to_datetime(z['dates'])
    if px is None: px = load_prices(z['stock_ids'], [z['dates'][0], z['dates'][-1]], 'data/qlib/cn_data', extra=25)
    v = px.reindex(columns=z['stock_ids']).values; pos = px.index.get_indexer(dates); fwd = v[pos + 20] / v[pos] - 1
    pred = z['pred'].numpy().astype(float); ok = z['member'].numpy().astype(bool) & np.isfinite(pred) & np.isfinite(fwd)
    series[os.path.basename(f)[:-8]] = pd.Series(100 * rowcorr(pred, fwd, ok), index=dates)
df = pd.DataFrame(series).dropna(how='all')
cfg = collections.defaultdict(list)
for t in df.columns:
    m = re.match(r'csi300_(\w+?)_(paper_emb4b|naive)_r\d+$', t)
    if m: cfg[(m[2], m[1])].append(t)
C = pd.DataFrame({k: df[v].mean(1) for k, v in cfg.items()})          # daily IC, mean over the runs of a configuration
rng = np.random.default_rng(0); B, L = 5000, 40
def boot(fn, x):                      # x: DataFrame of the period; moving blocks of L days
    n = len(x); nb = int(np.ceil(n / L)); out = []
    for _ in range(B):
        idx = np.concatenate([np.arange(s, s + L) % n for s in rng.integers(0, n, nb)])[:n]
        out.append(fn(x.iloc[idx]))
    return np.percentile(out, [2.5, 97.5]).tolist()
res = {'days': {}, 'diff': {}, 'spread': {}, 'level': {}}
for p, (a, b) in PER.items():
    x = C[a:b].dropna(); res['days'][p] = len(x)
    for mod in MODELS:
        if ('paper_emb4b', mod) not in x or ('naive', mod) not in x: continue
        f = lambda y, mod=mod: float((y[('paper_emb4b', mod)] - y[('naive', mod)]).mean())
        res['diff'][f'{p}|{mod}'] = [f(x)] + boot(f, x)
    sp = lambda y, k: float(max(y[(k, m)].mean() for m in MODELS) - min(y[(k, m)].mean() for m in MODELS))
    g = lambda y: sp(y, 'naive') - sp(y, 'paper_emb4b')
    res['spread'][p] = dict(framework=sp(x, 'paper_emb4b'), naive=sp(x, 'naive'), naive_minus_framework=[g(x)] + boot(g, x))
    for k in x.columns: res['level'][f'{p}|{k[0]}|{k[1]}'] = [float(x[k].mean())] + boot(lambda y, k=k: float(y[k].mean()), x)
    if 'seed_csi300' in df: s = df['seed_csi300'][a:b].dropna().to_frame('s'); res['level'][f'{p}|seed|'] = [float(s['s'].mean())] + boot(lambda y: float(y['s'].mean()), s)
runs = [(k, t, df[t]['2022-07-01':'2025-06-30'].mean(), df[t]['2025-07-01':'2026-10-28'].mean()) for k, v in cfg.items() for t in v]
x = np.array([r[2] for r in runs]); y = np.array([r[3] for r in runs]); keys = [r[0] for r in runs]
cm = {k: (np.mean([a for kk, a in zip(keys, x) if kk == k]), np.mean([b for kk, b in zip(keys, y) if kk == k])) for k in cfg}
xw = np.array([a - cm[k][0] for k, a in zip(keys, x)]); yw = np.array([b - cm[k][1] for k, b in zip(keys, y)])
nf = np.array([k != ('naive', 'fable52') for k in keys])
res['corr'] = dict(n=len(x), all=float(np.corrcoef(x, y)[0, 1]), within_configuration=float(np.corrcoef(xw, yw)[0, 1]),
                   without_fable_naive=float(np.corrcoef(x[nf], y[nf])[0, 1]), n_without=int(nf.sum()),
                   between_configuration_means=float(np.corrcoef([v[0] for v in cm.values()], [v[1] for v in cm.values()])[0, 1]),
                   per_configuration={f'{k[0]}|{k[1]}': [int(sum(kk == k for kk in keys)), float(np.corrcoef(x[[kk == k for kk in keys]], y[[kk == k for kk in keys]])[0, 1])] for k in cfg})
json.dump(res, open('analysis/period_uncertainty.json', 'w'), indent=1)
fm = lambda v: f'{v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]'
print('days', res['days'])
print('\nframework minus naive loop, IC x100, mean [95% block bootstrap over days]')
for mod in MODELS: print(f'  {mod:11s} ' + '  '.join(f"{p}: {fm(res['diff'][f'{p}|{mod}'])}" for p in PER))
print('\nspread between models (max-min of configuration means)')
for p in PER: s = res['spread'][p]; print(f"  {p:8s} framework {s['framework']:.2f}  naive {s['naive']:.2f}  naive-framework {fm(s['naive_minus_framework'])}")
print('\nlevel of each configuration')
for k, v in res['level'].items():
    if k.startswith('after|') or k.startswith('test|'): print(f'  {k:32s} {fm(v)}')
print('\ncorrelation test IC vs later IC over runs:', json.dumps(res['corr'], indent=1))
