"""Additions to period_uncertainty.py: interaction between models, change between periods, single-parent variant after the test period,
and the run-level correlation with the following year only (the number first written in the paper).
Run from alpha-mining/ after period_uncertainty.py:  env/bin/python analysis/period_uncertainty2.py"""
import json, re, collections, numpy as np, pandas as pd, runpy, sys, io, contextlib
with contextlib.redirect_stdout(io.StringIO()): g = runpy.run_path('analysis/period_uncertainty.py')
df, C, boot, PER, cfg = g['df'], g['C'], g['boot'], g['PER'], g['cfg']
out = {}
fm = lambda v: f'{v[0]:+.2f} [{v[1]:+.2f}, {v[2]:+.2f}]'
d = lambda y, m: y[('paper_emb4b', m)] - y[('naive', m)]
for p in ('test', 'after'):
    x = C[PER[p][0]:PER[p][1]].dropna()
    for a, b in [('deepseek31', 'fable52'), ('haiku55', 'fable52'), ('deepseek31', 'opus55'), ('haiku55', 'opus55')]:
        f = lambda y, a=a, b=b: float((d(y, a) - d(y, b)).mean()); out[f'interaction|{p}|{a}-{b}'] = [f(x)] + boot(f, x)
    f = lambda y: float(((d(y, 'deepseek31') + d(y, 'haiku55')) / 2 - (d(y, 'fable52') + d(y, 'opus55')) / 2).mean()); out[f'interaction|{p}|weak-strong'] = [f(x)] + boot(f, x)
# single-parent variant
nv = collections.defaultdict(list)
for t in df.columns:
    m = re.match(r'csi300_(\w+?)_nv-parent_r\d+$', t)
    if m: nv[m[1]].append(t)
for mod, ts in nv.items():
    for p in ('test', 'after'):
        x = pd.DataFrame({'v': df[ts].mean(1), 'n': C[('naive', mod)], 'f': C[('paper_emb4b', mod)]})[PER[p][0]:PER[p][1]].dropna()
        out[f'parent|{p}|{mod}|level'] = [float(x['v'].mean())] + boot(lambda y: float(y['v'].mean()), x)
        out[f'parent|{p}|{mod}|minus_naive'] = [float((x['v'] - x['n']).mean())] + boot(lambda y: float((y['v'] - y['n']).mean()), x)
runs = [(k, df[t]['2022-07-01':'2025-06-30'].mean(), df[t]['2025-07-01':'2026-06-30'].mean()) for k, v in cfg.items() for t in v]
x = np.array([r[1] for r in runs]); y = np.array([r[2] for r in runs]); keys = [r[0] for r in runs]
mx = {k: np.mean([a for kk, a in zip(keys, x) if kk == k]) for k in cfg}; my = {k: np.mean([a for kk, a in zip(keys, y) if kk == k]) for k in cfg}
nf = np.array([k != ('naive', 'fable52') for k in keys])
out['corr_following_year'] = dict(all=float(np.corrcoef(x, y)[0, 1]), within=float(np.corrcoef([a - mx[k] for k, a in zip(keys, x)], [a - my[k] for k, a in zip(keys, y)])[0, 1]), without_fable_naive=float(np.corrcoef(x[nf], y[nf])[0, 1]))
json.dump(out, open('analysis/period_uncertainty2.json', 'w'), indent=1)
for k, v in out.items(): print(f'{k:42s}', fm(v) if isinstance(v, list) else v)
