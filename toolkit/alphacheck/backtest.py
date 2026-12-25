"""Backtest with the rule stated in the AlphaPROBE paper (Appendix A.1.3): buy the top 20% of stocks each
trading day, sell after 20 days, long only, round-trip cost 0.1%.

Assumptions that the paper leaves open:
- trades at the close of the signal day; each day's purchase is equal-weighted and held for `hold` days;
- the portfolio is the equal-weighted average of the open tranches;
- half of the cost when a tranche is bought, half when it is sold, on the whole tranche;
- suspended days and days after a stock leaves the data count as zero return; no price limits;
- AR = 252 * mean daily return, SR = sqrt(252) * mean / std, MDD on compounded wealth.
"""
import numpy as np
import pandas as pd


def tranche_backtest(score, member, ret, hold=20, top_frac=0.2, round_trip_cost=0.001):
    """score, member [T,S] on signal days; ret [T,S] close-to-close return INTO each day."""
    T, S = score.shape
    weights = np.zeros((T, S))
    net, gross = [], []
    for d in range(T):
        if d > 0:
            active = range(max(0, d - hold), d)
            r_tr = np.array([np.nansum(weights[k] * ret[d]) for k in active])
            for k in active:
                w = weights[k] * (1 + np.nan_to_num(ret[d]))
                weights[k] = w / w.sum() if w.sum() > 0 else w
            g = r_tr.mean(); n = len(r_tr)
            cost = (round_trip_cost / 2) / n
            if d - hold >= 0:
                cost += (round_trip_cost / 2) / n
            gross.append(g); net.append(g - cost)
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
    return {'ar': float(252 * r.mean()), 'mdd': float((1 - wealth / peak).max()),
            'sr': float(np.sqrt(252) * r.mean() / r.std(ddof=1)), 'n_days': int(len(r))}


def load_prices(stock_ids, first, last, extra=25):
    """Adjusted close from the qlib store that is already initialized (by the data loader)."""
    from qlib.data import D
    cal = D.calendar(freq='day')
    i0 = cal.searchsorted(pd.Timestamp(first)); i1 = cal.searchsorted(pd.Timestamp(last))
    hi = min(len(cal) - 1, i1 + extra)
    df = D.features(list(stock_ids), ['$close'], start_time=cal[i0 - 1], end_time=cal[hi], freq='day')
    px = df['$close'].unstack(level=0).reindex(columns=list(stock_ids))
    return px.reindex(cal[i0 - 1:hi + 1]).ffill()


def run(pred, member, dates, stock_ids, start, end, hold=20, top_frac=0.2, cost=0.001, px=None):
    """pred, member: numpy [T,S] on `dates`; backtest on the days start..end. Returns net, gross and the
    all-members reference (same holding rule, no cost)."""
    dates = pd.to_datetime(dates)
    sel = (dates >= start) & (dates <= end)
    score, mem, tdates = pred[sel].astype(float), member[sel], dates[sel]
    if px is None:
        px = load_prices(stock_ids, tdates[0], tdates[-1], extra=hold + 5)
    ret = px.pct_change().reindex(tdates).values
    net, gross = tranche_backtest(score, mem, ret, hold, top_frac, cost)
    _, allg = tranche_backtest(np.where(mem, 1.0, np.nan), mem, ret, hold, 1.0, 0.0)
    return {'net': metrics(net), 'gross': metrics(gross), 'all_members_gross': metrics(allg),
            'period': [str(tdates[0].date()), str(tdates[-1].date())]}
