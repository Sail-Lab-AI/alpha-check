"""Check fast_eval against the original AlphaPROBE code on small synthetic data.

Run:  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/test_fast_eval.py
"""
from types import SimpleNamespace

import torch

torch.set_num_threads(1)

from alphagen.utils.correlation import _mask_either_nan, _rank_data, batch_pearsonr, batch_spearmanr
from alpha_knowledge.alpha_knowledge_trainer import chunk_batch_spearmanr, get_tensor_metrics
import fast_eval as fe


def make_data(seed, T=420, S=70, F=12, dup=False):
    g = torch.Generator().manual_seed(seed)
    fct = torch.randn(T, S, F, generator=g)
    fct[torch.rand(T, S, F, generator=g) < 0.15] = 0.0            # missing values are 0 after normalize_by_day
    fct[..., 3] = torch.round(fct[..., 3])                        # heavy ties
    beta = torch.randn(F, generator=g) * 0.05
    y = fct @ beta + torch.randn(T, S, generator=g)
    y[torch.rand(T, S, generator=g) < 0.1] = torch.nan            # suspended stocks
    y[-21:] = torch.nan                                           # no 20-day forward return at the end
    if dup == "exact":
        fct[..., 5] = fct[..., 4]                                 # exactly dependent factors
    elif dup == "near":
        fct[..., 5] = fct[..., 4] + 0.3 * torch.randn(T, S, generator=g)   # correlation about 0.95
    return fct, y[..., None]


def reference_combination(fct, tgt, ic_s, ric_s, start_day, args):
    shift = args.label_days + 1
    out = []
    for cur in range(start_day, fct.shape[0]):
        end = cur - shift
        out.append(fe.reference_day_pred(fct, tgt, cur, end, fe.select_factors(ic_s, ric_s, end, args), args))
    return torch.stack(out, dim=0)


def setup(seed, dup):
    fct, tgt = make_data(seed, dup=dup)
    y = tgt[..., 0]
    ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(fct[..., i], y), nan=0.) for i in range(fct.shape[-1])], -1)
    ric_s = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    return fct, tgt, ic_s, ric_s, 250


def main():
    args = SimpleNamespace(threshold_ric=0.015, threshold_ricir=0.15, n_factors=6, label_days=20,
                           linear_dep_tol=1e-10, chunk_size=180)

    # 1. tied ranks, with NaN
    for seed in range(3):
        fct, tgt = make_data(seed)
        x, y, n, m = _mask_either_nan(fct[..., 3], tgt[..., 0])
        assert torch.allclose(_rank_data(x, m), fe.fast_rank_data(x, m), atol=1e-4), "rank mismatch"
        xn = fct[..., 0].clone(); xn[torch.rand_like(xn) < 0.05] = torch.nan
        assert torch.allclose(batch_spearmanr(xn, tgt[..., 0]), fe.fast_batch_spearmanr(xn, tgt[..., 0]),
                              atol=1e-5, equal_nan=True), "spearman mismatch"
    print("ranks and spearman: match")

    # 2. per-factor daily rank IC
    fct, tgt = make_data(7)
    y = tgt[..., 0]
    ref = torch.stack([torch.nan_to_num(chunk_batch_spearmanr(fct[..., i], y, chunk_size=args.chunk_size), nan=0.)
                       for i in range(fct.shape[-1])], dim=-1)
    fast = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    print("factor rank IC max abs diff:", float((ref - fast).abs().max()))
    assert torch.allclose(ref, fast, atol=1e-5)

    # 3. expanding regression: independent factors, and two factors correlated at about 0.95
    for name, dup in (("independent factors", False), ("two factors correlated 0.95", "near")):
        fct, tgt, ic_s, ric_s, start_day = setup(11, dup)
        ref = reference_combination(fct, tgt, ic_s, ric_s, start_day, args)
        fast, n_fb = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start_day, args)
        diff = float((ref - fast).abs().max())
        scale = float(ref.abs().max())
        tgt_eval = tgt[start_day:, :, 0]
        m_ref, _ = get_tensor_metrics(ref, tgt_eval, 0, args)
        m_fast, _ = get_tensor_metrics(fast, tgt_eval, 0, args)
        worst = max(abs(m_ref[k] - m_fast[k]) for k in m_ref)
        print(f"{name}: pred max abs diff {diff:.2e} (pred scale {scale:.2e}), "
              f"days on original path {n_fb}/{ref.shape[0]}, worst metric diff {worst:.2e}, ic {m_ref['ic']:.4f}")
        assert diff < 1e-3 * scale + 1e-5, "prediction mismatch"
        assert worst < 1e-3, "metric mismatch"

    # 4. two identical factors. The original is not reproducible here: float32 least squares on a
    #    singular matrix. So only check that such days go to the original path and all other days match.
    fct, tgt, ic_s, ric_s, start_day = setup(11, "exact")
    shift = args.label_days + 1
    dup_days = [cur for cur in range(start_day, fct.shape[0])
                if {4, 5} <= set(fe.select_factors(ic_s, ric_s, cur - shift, args))]
    ref_a = reference_combination(fct, tgt, ic_s, ric_s, start_day, args)
    ref_b = reference_combination(fct, tgt, ic_s, ric_s, start_day, args)
    fast, n_fb = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start_day, args)
    other = [i for i in range(ref_a.shape[0]) if start_day + i not in dup_days]
    self_diff = float((ref_a - ref_b).abs().max())
    other_diff = float((ref_a[other] - fast[other]).abs().max())
    print(f"identical factors: {len(dup_days)} such days, {n_fb} sent to original path; "
          f"original vs itself max diff {self_diff:.2e}; fast vs original on the other days {other_diff:.2e}")
    assert n_fb == len(dup_days), "singular days must use the original path"
    assert other_diff < 1e-4, "prediction mismatch outside singular days"
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
