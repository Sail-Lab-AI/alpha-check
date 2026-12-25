"""Rank IC of the S&P 500 predictions by sub-period (20-day forward return, index members only).
Periods: our validation, our test, and the test periods other papers use where they overlap ours.
Run from alpha-mining/:  env/bin/python analysis/us_subperiods.py > analysis/us_subperiods.json
"""
import glob, json, sys
import numpy as np, pandas as pd, torch
sys.path.insert(0, 'eval')
from paper_backtest import load_prices

PERIODS = {'valid_2021-01_2022-06': ('2021-01-01', '2022-06-30'),
           'test_2022-07_2025-06': ('2022-07-01', '2025-06-30'),
           'alphaagent_2021-01_2024-12': ('2021-01-01', '2024-12-31'),
           'alphapareto_2024-07_2025-06': ('2024-07-01', '2025-06-30')}
files = sorted(glob.glob('runs/sp500_*.pred.pt')) + ['analysis/seed_pool/seed_sp500.pred.pt']
out, px = {}, None
for f in files:
    z = torch.load(f, weights_only=False)
    dates = pd.to_datetime(z['dates'])
    if px is None:
        px = load_prices(z['stock_ids'], [z['dates'][0], z['dates'][-1]], 'data/qlib/us_data', extra=25)
    pos = px.index.get_indexer(dates)
    fwd = px.reindex(columns=z['stock_ids']).values[pos + 20] / px.reindex(columns=z['stock_ids']).values[pos] - 1
    pred = z['pred'].numpy().astype(float); mem = z['member'].numpy().astype(bool)
    ric = np.full(len(dates), np.nan)
    for d in range(len(dates)):
        ok = mem[d] & np.isfinite(pred[d]) & np.isfinite(fwd[d])
        if ok.sum() > 20:
            ric[d] = pd.Series(pred[d, ok]).rank().corr(pd.Series(fwd[d, ok]).rank())
    s = pd.Series(ric, index=dates)
    out[f.split('/')[-1].replace('.pred.pt', '')] = {k: round(100 * float(s[a:b].mean()), 2) for k, (a, b) in PERIODS.items()}
print(json.dumps(out, indent=1))
