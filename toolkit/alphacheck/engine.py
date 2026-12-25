"""Data, factor tensors, the combination model and the metrics.

The evaluation is the final evaluation of AlphaPROBE (Guo et al., 2026): on each day the factors whose past
rank IC and rank ICIR exceed fixed thresholds are selected, at most `n_factors` of them in pool order, and
combined by a linear regression fitted on all earlier days. The expression engine, the data loader and the
metric function are imported from the AlphaPROBE source tree (set ALPHAPROBE_SRC or PYTHONPATH).
"""
import argparse
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import torch

_src = os.environ.get('ALPHAPROBE_SRC')
if _src and _src not in sys.path:
    sys.path.insert(0, _src)
try:
    from alphagen.data import expression as exp_module
    from alphagen.data.tree import ExpressionParser
    from alphagen.utils.correlation import batch_pearsonr
    from alphagen.utils.pytorch_utils import normalize_by_day
    from alphagen_qlib.stock_data import StockData
    from alpha_knowledge.alpha_knowledge_trainer import get_tensor_metrics
except ImportError as e:  # pragma: no cover
    raise ImportError('alphacheck needs the AlphaPROBE source tree: set ALPHAPROBE_SRC=<AlphaPROBE>/src') from e
from . import fast_eval as fe

DEFAULT_PERIODS = dict(mining_start='2010-01-01', valid_start='2021-01-01', valid_end='2022-06-30',
                       test_start='2022-07-01', test_end='2025-06-30', later_end=None)


def plain(e):
    """Saved pools print small constants as 1e-06, which the parser does not read."""
    return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)


class Pool:
    def __init__(self, path, kind, names, fct, exprs=None, skipped=None):
        self.path, self.kind, self.names, self.fct, self.exprs, self.skipped = path, kind, names, fct, exprs, skipped or []
        self.ic_s = self.ric_s = self.cumG = self.cumc = self.passing = None

    @property
    def n(self):
        return self.fct.shape[-1]


class Market:
    """One stock pool and one set of period boundaries. `end` is the last evaluated day (test_end, or later_end)."""

    def __init__(self, market, qlib_path, periods=None, end=None, label_days=20, threshold_ric=0.015,
                 threshold_ricir=0.15, n_factors=15, device=None):
        p = dict(DEFAULT_PERIODS); p.update(periods or {})
        self.p, self.market, self.qlib_path = p, market, qlib_path
        self.end = end or p['test_end']
        self.args = argparse.Namespace(threshold_ric=threshold_ric, threshold_ricir=threshold_ricir, n_factors=n_factors,
                                       chunk_size=180, label_days=label_days, linear_dep_tol=1e-10)
        kw = dict(device=torch.device(device)) if device else {}
        self.data = StockData(instrument=market, start_time=p['mining_start'], end_time=self.end, qlib_path=qlib_path, **kw)
        close = exp_module.Feature(exp_module.FeatureType.CLOSE)
        tgt = exp_module.Ref(close, -label_days) / close - 1
        self.tgt = torch.stack([tgt.evaluate(self.data)], dim=-1)          # [T, S, 1], not normalized
        self.y = self.tgt[..., 0]
        self.T = self.y.shape[0]
        b = self.data.max_backtrack_days
        self.dates = pd.DatetimeIndex(self.data._dates[b:b + self.T])
        self.stocks = list(self.data._stock_ids)
        ci = [f.name.lower() for f in self.data._features].index('close')
        self.member = torch.isfinite(self.data.data[b:b + self.T, ci, :])   # index member on that day
        self.start_day = self.idx(p['valid_start'])                         # first predicted day
        self.mining = slice(0, self.start_day - label_days)                 # labels end before the validation period
        self.seg = {'validation': slice(self.start_day, self.idx(p['test_start'])),
                    'test': slice(self.idx(p['test_start']), self.idx_after(p['test_end']))}
        if pd.Timestamp(self.end) > pd.Timestamp(p['test_end']):
            self.seg['later'] = slice(self.idx_after(p['test_end']), self.T)
        self.parser = ExpressionParser()
        self._px = None

    def idx(self, d):
        return int(self.dates.searchsorted(pd.Timestamp(d), side='left'))

    def idx_after(self, d):
        return int(self.dates.searchsorted(pd.Timestamp(d), side='right'))

    # ---------------------------------------------------------------- pools
    def load(self, path):
        if str(path).endswith('.npz'):
            return self._load_values(path)
        strs = json.load(open(path))
        strs = strs['exprs'] if isinstance(strs, dict) else strs
        cols = [normalize_by_day(self.parser.parse(plain(e)).evaluate(self.data)) for e in strs]
        return self._daily(Pool(path, 'expressions', list(strs), torch.stack(cols, dim=-1), exprs=list(strs)))

    def _load_values(self, path):
        z = np.load(path, allow_pickle=False)
        zd, zs = pd.DatetimeIndex(z['dates']), list(z['stocks'])
        skipped = json.loads(str(z['skipped'])) if 'skipped' in z.files else []
        cols, names = [], []
        for k, name in enumerate(z['names']):
            w = pd.DataFrame(z['values'][k], index=zd, columns=zs).reindex(index=self.dates, columns=self.stocks)
            x = torch.tensor(w.values, dtype=torch.float, device=self.y.device)
            x[~torch.isfinite(x)] = torch.nan
            x[~self.member] = torch.nan
            if torch.isfinite(x).sum() == 0 or torch.nan_to_num(normalize_by_day(x.clone())).abs().sum() == 0:
                skipped.append((str(name), 'no usable values')); continue
            cols.append(normalize_by_day(x)); names.append(str(name))
        exprs = [str(e) for e in z['exprs']] if 'exprs' in z.files and len(z['exprs']) == len(z['names']) else None
        pool = Pool(path, 'values', names, torch.stack(cols, dim=-1), exprs=None, skipped=skipped)
        pool.covers_to = str(zd.max().date())
        return self._daily(pool)

    def _daily(self, pool):
        f, y = pool.fct, self.y
        pool.ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(f[..., i], y), nan=0.) for i in range(pool.n)], dim=-1)
        pool.ric_s = torch.nan_to_num(fe.fast_factor_spearman(f, y), nan=0.)
        return pool

    # ---------------------------------------------------------------- combination
    def _prepare(self, pool):
        if pool.cumG is not None:
            return
        pool.cumG, pool.cumc = fe.cumulative_gram(pool.fct, self.tgt)
        a_all = argparse.Namespace(**{**vars(self.args), 'n_factors': pool.n})
        shift = self.args.label_days + 1
        # factors that pass the thresholds on each predicted day, in pool order (the official selection code)
        pool.passing = [fe.select_factors(pool.ic_s, pool.ric_s, cur - shift, a_all) for cur in range(self.start_day, self.T)]

    def combine(self, pool, perm=None, n_factors=None, cond_limit=1e-10):
        """Predictions for days [start_day, T). perm: position of each factor in a hypothetical pool order
        (None = saved order). The first n_factors passing factors in that order are used."""
        self._prepare(pool)
        n = n_factors or self.args.n_factors
        F, S, shift = pool.n, pool.fct.shape[1], self.args.label_days + 1
        rank = None if perm is None else {int(f): r for r, f in enumerate(perm)}
        preds, n_fallback = [], 0
        for j, cur in enumerate(range(self.start_day, self.T)):
            good = pool.passing[j]
            if rank is not None:
                good = sorted(good, key=rank.__getitem__)
            good = good[:n]
            end = cur - shift
            idx = torch.tensor(good + [F], device=pool.fct.device)
            Gs = pool.cumG[end - 1][idx][:, idx]; cs = pool.cumc[end - 1][idx]
            ok = bool(torch.isfinite(Gs).all()) and bool(torch.isfinite(cs).all())
            if ok:
                ev = torch.linalg.eigvalsh(Gs); ok = bool(ev[0] > cond_limit * ev[-1])
            if not ok:
                n_fallback += 1
                if not (bool(torch.isfinite(Gs).all()) and bool(torch.isfinite(cs).all())):
                    preds.append(fe.reference_day_pred(pool.fct, self.tgt, cur, end, good, self.args)); continue
                coef = fe.min_norm_solve(Gs, cs, cond_limit)        # linearly dependent factors: stable minimum-norm solution
            else:
                coef = torch.linalg.solve(Gs, cs)
            x = torch.nan_to_num(pool.fct[cur, :, good], nan=0.).double()
            x = torch.cat([x, torch.ones(S, 1, dtype=torch.float64, device=x.device)], dim=-1)
            preds.append((x @ coef).to(pool.fct.dtype))
        return torch.stack(preds, dim=0), n_fallback

    def metrics(self, pred):
        """IC, rank IC, ICIR of the combined signal for each period (official metric function)."""
        out = {}
        for k, s in self.seg.items():
            if s.stop <= s.start:
                continue
            m, _ = get_tensor_metrics(pred[s.start - self.start_day:s.stop - self.start_day], self.y[s], 0, self.args)
            m = {q: m[q] for q in ('ic', 'ic_std', 'icir', 'ric', 'ric_std', 'ricir')}
            ps = pred[s.start - self.start_day:s.stop - self.start_day]
            m['days'] = int(s.stop - s.start)
            # the official Pearson IC is a covariance on days where the prediction's std is below 1e-3
            m['min_daily_pred_std'] = float(torch.nan_to_num(ps, nan=0.).std(dim=1).min())
            out[k] = m
        return out

    def passing_count(self, pool):
        self._prepare(pool)
        c = [len(g) for g in pool.passing[self.seg['test'].start - self.start_day:self.seg['test'].stop - self.start_day]]
        return (float(np.mean(c)), int(max(c))) if c else (float('nan'), 0)

    # ---------------------------------------------------------------- single factors
    def factor_stats(self, pool):
        ric = pool.ric_s
        te = self.seg['test']
        m_tr, m_te = ric[self.mining].mean(0), ric[te].mean(0)
        ir_tr = m_tr / ric[self.mining].std(0)
        keep = (m_tr.abs() > self.args.threshold_ric) & (ir_tr.abs() > self.args.threshold_ricir)
        cs = []
        for d in range(te.start, te.stop, 10):
            x = torch.nan_to_num(pool.fct[d]); x = x[:, x.std(0) > 0]
            if x.shape[1] < 2: continue
            c = torch.corrcoef(x.T).abs(); k = c.shape[0]
            cs.append(((c.sum() - k) / (k * (k - 1))).item())
        out = dict(n=pool.n, mining_abs_ric=100 * m_tr.abs().mean().item(), test_abs_ric=100 * m_te.abs().mean().item(),
                   test_ric_with_mining_sign=100 * (m_te * torch.sign(m_tr)).mean().item(),
                   usable_on_mining=int(keep.sum()),
                   sign_kept=(torch.sign(m_tr[keep]) == torch.sign(m_te[keep])).float().mean().item() if keep.any() else None,
                   mean_abs_corr=float(np.mean(cs)) if cs else None)
        if 'later' in self.seg:
            out['later_abs_ric'] = 100 * ric[self.seg['later']].mean(0).abs().mean().item()
        if pool.exprs:
            out['tokens'] = float(np.mean([len(re.findall(r'[A-Za-z_$]+|\d+\.?\d*', s)) for s in pool.exprs]))
            out['with_volume'] = int(sum('$volume' in s for s in pool.exprs))
        out['factors'] = [dict(name=nm, mining_ric=a, test_ric=b) for nm, a, b in zip(pool.names, m_tr.tolist(), m_te.tolist())]
        return out

    def price_ic(self, pred, period='later'):
        """IC and rank IC (x 1) of the combined signal on one period, from adjusted closing prices: Pearson and Spearman
        correlation over the index members of the day between the signal and the return over the next label_days days,
        averaged over days. Used after the test period, where it does not depend on how the label is stored."""
        import numpy as np
        from . import backtest as bt
        s = self.seg[period]; h = self.args.label_days
        px = bt.load_prices(self.stocks, self.dates[s.start], self.dates[s.stop - 1], extra=h + 5)
        v = px.values; pos = px.index.get_indexer(self.dates[s])
        fwd = v[pos + h] / v[pos] - 1
        pr = pred[s.start - self.start_day:s.stop - self.start_day].cpu().numpy().astype(float); mem = self.member[s].cpu().numpy()
        ic, ric = [], []
        for d in range(len(pos)):
            ok = mem[d] & np.isfinite(pr[d]) & np.isfinite(fwd[d])
            if ok.sum() > 20:
                a, b = pd.Series(pr[d, ok]), pd.Series(fwd[d, ok]); ic.append(a.corr(b)); ric.append(a.rank().corr(b.rank()))
        ic, ric = np.array(ic), np.array(ric)
        return dict(ic=float(np.nanmean(ic)), ric=float(np.nanmean(ric)), days=int(np.isfinite(ic).sum()))

    # ---------------------------------------------------------------- backtest
    def backtest(self, pred, hold=20, top_frac=0.2, cost=0.001):
        from . import backtest as bt
        te = self.seg['test']
        if self._px is None:
            self._px = bt.load_prices(self.stocks, self.dates[te.start], self.dates[te.stop - 1], extra=hold + 5)
        return bt.run(pred.cpu().numpy(), self.member[self.start_day:].cpu().numpy(), self.dates[self.start_day:], self.stocks,
                      self.dates[te.start], self.dates[te.stop - 1], hold, top_frac, cost, px=self._px)
