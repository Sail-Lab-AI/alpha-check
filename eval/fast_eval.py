"""Fast drop-in replacements for the slow parts of AlphaPROBE's final evaluation.

The original code (third_party/AlphaPROBE/src/alpha_knowledge/alpha_knowledge_trainer.py,
AlphaKnowledgeLogger.load_test_res) is slow for two reasons:

1. Rank correlation builds a [days, stocks, stocks] tensor to average tied ranks,
   and recomputes the target's ranks for every factor.
2. The expanding-window regression rebuilds the full history matrix for every test
   day and runs two SVDs plus a least-squares solve on it.

This module computes the same quantities with a sort-based tied rank and with
cumulative Gram matrices. A day whose Gram matrix is ill-conditioned gets a minimum-norm solution
(see fast_adaptive_combination; the original path for such days is numerically unstable).

Needs third_party/AlphaPROBE/src on sys.path.
"""
from typing import List, Optional, Tuple

import pandas as pd
import torch
from torch import Tensor

from alphagen.utils.correlation import _batch_pearsonr_given_mask, _mask_either_nan


# ---------------------------------------------------------------- rank correlation

def fast_rank_data(x: Tensor, nan_mask: Tensor) -> Tensor:
    """Average 0-based ranks per row with ties sharing their mean rank; masked entries 0.

    Same result as alphagen.utils.correlation._rank_data, in O(s log s) per row.
    """
    d, s = x.shape
    sorted_vals, order = x.sort(dim=1)
    idx = torch.arange(s, device=x.device, dtype=torch.float64).expand(d, s)
    new_group = torch.ones(d, s, dtype=torch.bool, device=x.device)
    new_group[:, 1:] = sorted_vals[:, 1:] != sorted_vals[:, :-1]
    first = torch.where(new_group, idx, torch.zeros_like(idx)).cummax(dim=1).values
    group_end = torch.ones(d, s, dtype=torch.bool, device=x.device)
    group_end[:, :-1] = new_group[:, 1:]
    last = torch.where(group_end, idx, torch.full_like(idx, s - 1))
    last = last.flip(1).cummin(dim=1).values.flip(1)
    avg = ((first + last) / 2).to(torch.float32)
    rank = torch.empty_like(avg)
    rank.scatter_(1, order, avg)
    rank[nan_mask] = 0
    return rank


def fast_batch_spearmanr(x: Tensor, y: Tensor) -> Tensor:
    x, y, n, nan_mask = _mask_either_nan(x, y)
    return _batch_pearsonr_given_mask(fast_rank_data(x, nan_mask), fast_rank_data(y, nan_mask), n, nan_mask)


def fast_factor_spearman(fct: Tensor, y: Tensor) -> Tensor:
    """Daily rank IC of every factor against one target. fct [T,S,F], y [T,S] -> [T,F].

    The target's ranks are reused across factors whenever a factor has no NaN of its own.
    """
    y_nan = y.isnan()
    n_y = (~y_nan).sum(dim=1)
    y_masked = y.clone()
    ry_shared = fast_rank_data(y_masked, y_nan)
    out = []
    for i in range(fct.shape[-1]):
        x = fct[..., i]
        if x.isnan().any():
            out.append(fast_batch_spearmanr(x, y))
            continue
        xm = x.clone()
        xm[y_nan] = torch.nan
        out.append(_batch_pearsonr_given_mask(fast_rank_data(xm, y_nan), ry_shared, n_y, y_nan))
    return torch.stack(out, dim=-1)


# ---------------------------------------------------------------- factor selection

def select_factors(ic_s: Tensor, ric_s: Tensor, end: int, args) -> List[int]:
    """Factor choice for one day, copied from the original loop (window is [0, end))."""
    cur_ric = ric_s[0:end]
    ric_mean = cur_ric.mean(dim=0)
    ric_std = cur_ric.std(dim=0)
    ricir = ric_mean / ric_std
    metrics_df = pd.DataFrame({'ric': ric_mean.cpu().numpy(), 'ricir': ricir.cpu().numpy()})
    good = metrics_df[(metrics_df['ric'].abs() > args.threshold_ric) & (metrics_df['ricir'].abs() > args.threshold_ricir)]
    if len(good) < 1:
        good = metrics_df.reindex(metrics_df.ricir.abs().sort_values(ascending=False).index).iloc[:1]
    return good.iloc[:args.n_factors].index.to_list()


# ---------------------------------------------------------------- regression

def reference_day_pred(fct: Tensor, tgt: Tensor, cur: int, end: int, good_idx: List[int], args) -> Tensor:
    """One day's prediction with the original code path (slow)."""
    from alpha_knowledge.alpha_knowledge_trainer import (
        remove_linearly_dependent_cols, remove_linearly_dependent_rows)
    x = fct[0:end, :, good_idx]
    y = tgt[0:end, :, :]
    to_pred = fct[cur, :, good_idx]
    y = y.reshape(-1, y.shape[-1])
    x = x.reshape(-1, x.shape[-1])
    valid_mask = torch.isfinite(y)[:, 0]
    y = y[valid_mask]
    x = x[valid_mask]
    to_pred = torch.nan_to_num(to_pred, nan=0.)
    x, to_pred, _ = remove_linearly_dependent_cols(x, to_pred, tol=args.linear_dep_tol)
    x, y, to_pred, _ = remove_linearly_dependent_rows(x, y, to_pred, tol=args.linear_dep_tol)
    x = torch.cat([x, torch.ones_like(x[..., 0:1])], dim=-1)
    to_pred = torch.cat([to_pred, torch.ones_like(to_pred[..., 0:1])], dim=-1)
    try:
        coef = torch.linalg.lstsq(x, y).solution
        pred = to_pred @ coef
    except Exception as e:  # same fallback as the original
        print(f"Warning: Regression failed with error {e}, using zero prediction")
        pred = torch.zeros_like(to_pred[:, 0:1])
    return pred[:, 0]


def cumulative_gram(fct: Tensor, tgt: Tensor, chunk: int = 64) -> Tuple[Tensor, Tensor]:
    """cumG[t] = sum over days <= t of X_d^T X_d, cumc[t] likewise for X_d^T y_d.

    X_d is the day's [S, F+1] factor matrix with a ones column; rows whose target is
    not finite are left out, as in the original.
    """
    T, S, F = fct.shape
    y = tgt[..., 0]
    G = torch.zeros(T, F + 1, F + 1, dtype=torch.float64, device=fct.device)
    c = torch.zeros(T, F + 1, dtype=torch.float64, device=fct.device)
    for a in range(0, T, chunk):
        b = min(T, a + chunk)
        valid = torch.isfinite(y[a:b])
        X = torch.cat([fct[a:b], torch.ones(b - a, S, 1, dtype=fct.dtype, device=fct.device)], dim=-1).double()
        X = X * valid[..., None]
        yy = torch.where(valid, y[a:b], torch.zeros_like(y[a:b])).double()
        G[a:b] = torch.einsum('tsi,tsj->tij', X, X)
        c[a:b] = torch.einsum('tsi,ts->ti', X, yy)
    return G.cumsum(dim=0), c.cumsum(dim=0)


def min_norm_solve(G: Tensor, c: Tensor, rcond: float = 1e-10) -> Tensor:
    """Minimum-norm least-squares coefficients from a singular or ill-conditioned Gram matrix (float64).

    The Gram matrix is scaled to unit diagonal, its eigenvalues below rcond times the largest are dropped,
    and the pseudo-inverse is applied. With exactly dependent factors (e.g. a factor and its negative) the
    fitted values are those of ordinary least squares on any maximal independent subset, so the prediction
    does not depend on the order of the factors, on the device or on rounding in a rank test.
    """
    d = G.diagonal().clamp_min(1e-300).rsqrt()
    ev, V = torch.linalg.eigh(G * d[:, None] * d[None, :])
    keep = ev > rcond * ev[-1]
    inv = torch.where(keep, 1.0 / ev.clamp_min(1e-300), torch.zeros_like(ev))
    return d * (V @ (inv * (V.T @ (d * c))))


def fast_adaptive_combination(fct: Tensor, tgt: Tensor, ic_s: Tensor, ric_s: Tensor,
                              start_day: int, args, cond_limit: float = 1e-10,
                              progress: bool = False, stable: bool = True) -> Tuple[Tensor, int]:
    """Expanding-window regression predictions for days [start_day, T).

    Returns (predictions [T - start_day, S], number of ill-conditioned days).
    On an ill-conditioned day the original code removes dependent columns with a float32 rank test and calls
    lstsq, whose result on such days changes with the device and with small changes of the input (one run moved
    from an IC of 2.5 to 5.6). With stable=True (default since 2026-12-25) these days get the minimum-norm solution
    of min_norm_solve instead; stable=False keeps the original path. Days that are well-conditioned are untouched.
    """
    T, S, F = fct.shape
    shift = args.label_days + 1
    cumG, cumc = cumulative_gram(fct, tgt)
    preds = []
    n_fallback = 0
    days = range(start_day, T)
    if progress:
        from tqdm import tqdm
        days = tqdm(days)
    for cur in days:
        end = cur - shift
        good_idx = select_factors(ic_s, ric_s, end, args)
        idx = torch.tensor(good_idx + [F], device=fct.device)
        Gs = cumG[end - 1][idx][:, idx]
        cs = cumc[end - 1][idx]
        ok = bool(torch.isfinite(Gs).all()) and bool(torch.isfinite(cs).all())
        if ok:
            ev = torch.linalg.eigvalsh(Gs)
            ok = bool(ev[0] > cond_limit * ev[-1])
        if not ok:
            n_fallback += 1
            if stable and bool(torch.isfinite(Gs).all()) and bool(torch.isfinite(cs).all()):
                coef = min_norm_solve(Gs, cs, cond_limit)
                to_pred = torch.nan_to_num(fct[cur, :, good_idx], nan=0.).double()
                to_pred = torch.cat([to_pred, torch.ones(S, 1, dtype=torch.float64, device=fct.device)], dim=-1)
                preds.append((to_pred @ coef).to(fct.dtype))
            else:
                preds.append(reference_day_pred(fct, tgt, cur, end, good_idx, args))
            continue
        coef = torch.linalg.solve(Gs, cs)
        to_pred = torch.nan_to_num(fct[cur, :, good_idx], nan=0.).double()
        to_pred = torch.cat([to_pred, torch.ones(S, 1, dtype=torch.float64, device=fct.device)], dim=-1)
        preds.append((to_pred @ coef).to(fct.dtype))
    return torch.stack(preds, dim=0), n_fallback
