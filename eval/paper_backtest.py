"""Backtest with the rule stated in the AlphaPROBE paper (Appendix A.1.3):

  "we purchase the top 20% of stocks each trading day and sell them after 20 days
   (long positions only), with a round-trip transaction cost of 0.1%"

Input: the daily predictions saved by eval/evaluate_pool.py --save_pred.

What the paper does not state, and what this script assumes:
- trades happen at the close of the signal day (same convention as the 20-day label);
- each day's purchase is equal-weighted and held without rebalancing for 20 trading days;
- the portfolio is the equal-weighted average of the tranches open on a day (20 once
  the first 20 days have passed; fewer before that, scaled to be fully invested);
- half of the 0.1% is charged when a tranche is bought and half when it is sold,
  on the whole tranche, whether or not the same stock is bought again that day;
- suspended days and days after leaving the data count as zero return; price limits
  and other tradability rules are ignored;
- AR = 252 * mean daily return, SR = sqrt(252) * mean / std with a zero risk-free rate,
  MDD on compounded wealth (the paper's formulas in Appendix A.1.1).

Run from alpha-mining/:
  env/bin/python eval/paper_backtest.py PRED.pt --qlib_path data/qlib/cn_data --out X.json
"""
import argparse
import json

import numpy as np
import pandas as pd
import torch


def tranche_backtest(score, member, ret, hold=20, top_frac=0.2, round_trip_cost=0.001):
    """score, member [T,S] for signal days; ret [T,S] close-to-close return INTO each day.

    Tranche opened at the close of day t earns ret on days t+1 .. t+hold (as far as T-1).
    Returns the net and gross daily portfolio returns for days 1 .. T-1.
    """
    T, S = score.shape
    weights = np.zeros((T, S))          # current stock weights of the tranche opened on day t
    value = np.ones(T)                  # current value of each tranche (starts at 1)
    net, gross = [], []
    for d in range(T):
        if d > 0:
            lo = max(0, d - hold)
            active = range(lo, d)       # tranches opened on days d-hold .. d-1
            r_tr = np.array([np.nansum(weights[k] * ret[d]) for k in active])
            # weights drift with prices inside a tranche (buy and hold)
            for j, k in enumerate(active):
                w = weights[k] * (1 + np.nan_to_num(ret[d]))
                weights[k] = w / w.sum() if w.sum() > 0 else w
            g = r_tr.mean()
            # one tranche is bought at the previous close and, once d >= hold, one is sold at this close
            n = len(r_tr)
            cost = (round_trip_cost / 2) / n            # buy cost of the tranche opened on d-1
            if d - hold >= 0:
                cost += (round_trip_cost / 2) / n       # sell cost of the tranche opened on d-hold
            gross.append(g)
            net.append(g - cost)
        ok = member[d] & np.isfinite(score[d])
        n_ok = int(ok.sum())
        if n_ok == 0:
            continue
        k_top = max(1, int(n_ok * top_frac))
        s = np.where(ok, score[d], -np.inf)
        top = np.argpartition(-s, k_top - 1)[:k_top]
        weights[d, top] = 1.0 / k_top
    return np.array(net), np.array(gross)


def metrics(r):
    wealth = np.cumprod(1 + r)
    peak = np.maximum.accumulate(np.concatenate([[1.0], wealth]))[1:]
    return {'ar': 252 * r.mean(), 'mdd': float((1 - wealth / peak).max()),
            'sr': float(np.sqrt(252) * r.mean() / r.std(ddof=1)),
            'ar_geometric': float(wealth[-1] ** (252 / len(r)) - 1), 'n_days': int(len(r))}


def overlap_series(score, member, fwd, hold=20, top_frac=0.2, round_trip_cost=0.001):
    """The official code's own series (mean 20-day forward return of the day's top 20%,
    divided by 20), with the 0.1% taken off each purchase. Summed as the official code does."""
    out = []
    for d in range(score.shape[0]):
        ok = member[d] & np.isfinite(score[d]) & np.isfinite(fwd[d])
        n_ok = int(ok.sum())
        if n_ok == 0:
            out.append(0.0); continue
        k_top = max(1, int(n_ok * top_frac))
        s = np.where(ok, score[d], -np.inf)
        top = np.argpartition(-s, k_top - 1)[:k_top]
        out.append((fwd[d, top].mean() - round_trip_cost) / hold)
    r = np.array(out)
    cum = 1 + np.cumsum(r)
    return {'ar': float(r.mean() * len(r) / 3), 'mdd': float((1 - cum / np.maximum.accumulate(cum)).max())}


def load_prices(stock_ids, dates, qlib_path, extra=25):
    import qlib
    from qlib.data import D
    qlib.init(provider_uri=qlib_path, region='us' if 'us_data' in qlib_path else 'cn')
    cal = D.calendar(freq='day')
    i0 = cal.searchsorted(pd.Timestamp(dates[0])); i1 = cal.searchsorted(pd.Timestamp(dates[-1]))
    df = D.features(list(stock_ids), ['$close'], start_time=cal[i0 - 1], end_time=cal[min(len(cal) - 1, i1 + extra)], freq='day')
    px = df['$close'].unstack(level=0).reindex(columns=list(stock_ids))
    px = px.reindex(cal[i0 - 1:min(len(cal) - 1, i1 + extra) + 1]).ffill()
    return px


def main():
    p = argparse.ArgumentParser()
    p.add_argument('pred')
    p.add_argument('--qlib_path', required=True)
    p.add_argument('--hold', type=int, default=20)
    p.add_argument('--top_frac', type=float, default=0.2)
    p.add_argument('--cost', type=float, default=0.001)
    p.add_argument('--out', default=None)
    a = p.parse_args()

    z = torch.load(a.pred)
    dates = pd.to_datetime(z['dates'])
    sel = (dates >= z['test_start']) & (dates <= z['test_end'])
    score = z['pred'].numpy().astype(float)[sel]
    member = z['member'].numpy()[sel]
    tdates = dates[sel]
    px = load_prices(z['stock_ids'], [str(tdates[0].date()), str(tdates[-1].date())], a.qlib_path, extra=a.hold + 5)
    ret_all = px.pct_change()
    ret = ret_all.reindex(tdates).values
    pos = px.index.get_indexer(tdates)
    fwd = px.values[pos + a.hold] / px.values[pos] - 1

    res = {}
    net, gross = tranche_backtest(score, member, ret, a.hold, a.top_frac, a.cost)
    res['net'] = metrics(net); res['gross'] = metrics(gross)
    # reference: every index member, same holding rule, no cost
    _, allg = tranche_backtest(np.where(member, 1.0, np.nan), member, ret, a.hold, 1.0, 0.0)
    res['all_members_gross'] = metrics(allg)
    res['official_series_net'] = overlap_series(score, member, fwd, a.hold, a.top_frac, a.cost)
    res['official_series_gross'] = overlap_series(score, member, fwd, a.hold, a.top_frac, 0.0)
    res['period'] = [str(tdates[0].date()), str(tdates[-1].date())]
    print(json.dumps(res, indent=1))
    if a.out:
        json.dump(res, open(a.out, 'w'), indent=1)


if __name__ == '__main__':
    main()
