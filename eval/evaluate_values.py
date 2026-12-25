"""Evaluate factors given as saved VALUES (not expressions) with the same protocol as eval/evaluate_pool.py.

For frameworks whose expression language is not AlphaPROBE's, e.g. QuantaAlpha: its library is first exported
to an .npz of values by scripts/export_qa_values.py. The values are restricted
to the index members of each day, normalized by day, and then go through the same factor selection,
expanding regression and metrics as an AlphaPROBE pool.

Run from alpha-mining/ (AlphaPROBE environment):
  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py VALUES.npz \
      --instruments csi300 --qlib_path data/qlib/cn_data --out X.json --save_pred X.pred.pt
"""
import argparse
import json

import numpy as np
import pandas as pd
import torch

from alphagen.data import expression as exp_module
from alphagen.utils.correlation import batch_pearsonr
from alphagen.utils.pytorch_utils import normalize_by_day
from alphagen_qlib.stock_data import StockData
from alpha_knowledge.alpha_knowledge_trainer import get_tensor_metrics
from gan.utils.builder import exprs2tensor
import fast_eval as fe


def main():
    p = argparse.ArgumentParser()
    p.add_argument('library')
    p.add_argument('--instruments', default='csi300')
    p.add_argument('--qlib_path', required=True)
    p.add_argument('--valid_start', default='2021-01-01')
    p.add_argument('--valid_end', default='2022-06-30')
    p.add_argument('--test_start', default='2022-07-01')
    p.add_argument('--test_end', default='2025-06-30')
    p.add_argument('--threshold_ric', type=float, default=0.015)
    p.add_argument('--threshold_ricir', type=float, default=0.15)
    p.add_argument('--n_factors', type=int, default=15)
    p.add_argument('--chunk_size', type=int, default=180)
    p.add_argument('--label_days', type=int, default=20)
    p.add_argument('--linear_dep_tol', type=float, default=1e-10)
    p.add_argument('--out', default=None)
    p.add_argument('--save_pred', default=None)
    args = p.parse_args()

    close = exp_module.Feature(exp_module.FeatureType.CLOSE)
    target = exp_module.Ref(close, -args.label_days) / close - 1
    data_all = StockData(instrument=args.instruments, start_time='2010-01-01', end_time=args.test_end, qlib_path=args.qlib_path)
    data_valid = StockData(instrument=args.instruments, start_time=args.valid_start, end_time=args.valid_end, qlib_path=args.qlib_path)
    data_test = StockData(instrument=args.instruments, start_time=args.test_start, end_time=args.test_end, qlib_path=args.qlib_path)
    tgt = exprs2tensor([target], data_all, normalize=False)
    y = tgt[..., 0]
    T = y.shape[0]
    b = data_all.max_backtrack_days
    dates = pd.DatetimeIndex(data_all._dates[b:b + T])
    stocks = list(data_all._stock_ids)
    close_idx = [f.name.lower() for f in data_all._features].index('close')
    member = torch.isfinite(data_all.data[b:b + T, close_idx, :])

    z = np.load(args.library, allow_pickle=False)          # written by scripts/export_qa_values.py
    lib = z['names']
    z_dates = pd.DatetimeIndex(z['dates']); z_stocks = list(z['stocks'])
    cols, names, skipped = [], [], json.loads(str(z['skipped']))
    for k, name in enumerate(lib):
        w = pd.DataFrame(z['values'][k], index=z_dates, columns=z_stocks).reindex(index=dates, columns=stocks)
        x = torch.tensor(w.values, dtype=torch.float, device=y.device)
        x[~torch.isfinite(x)] = torch.nan
        x[~member] = torch.nan                      # index members only, as an index-filtered expression would give
        if torch.isfinite(x).sum() == 0 or torch.nan_to_num(normalize_by_day(x.clone())).abs().sum() == 0:
            skipped.append((str(name), 'no usable values'))
            continue
        cols.append(normalize_by_day(x))
        names.append(str(name))
    print(f'factors in library {len(lib)}, used {len(cols)}, skipped {len(skipped)}: {skipped[:5]}')
    fct = torch.stack(cols, dim=-1)

    ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(fct[..., i], y), nan=0.) for i in range(fct.shape[-1])], dim=-1)
    ric_s = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    start_day = T - (data_valid.n_days + data_test.n_days)
    pred, n_fallback = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start_day, args, progress=False)
    valid, _ = get_tensor_metrics(pred[:data_valid.n_days], tgt[start_day:start_day + data_valid.n_days, :, 0], 0, args)
    test, _ = get_tensor_metrics(pred[data_valid.n_days:], tgt[start_day + data_valid.n_days:, :, 0], 0, args)
    pd.set_option('display.width', None)
    print(pd.DataFrame([valid, test], index=['Validation', 'Test']).round(4))
    te = slice(start_day + data_valid.n_days, T)
    single = [dict(name=n, test_ric=float(ric_s[te, i].mean()), test_ricir=float(ric_s[te, i].mean() / (ric_s[te, i].std() + 1e-9)),
                   mine_ric=float(ric_s[:start_day - 20, i].mean())) for i, n in enumerate(names)]
    if args.save_pred:
        torch.save({'pred': pred.cpu(), 'dates': [str(d.date()) for d in dates[start_day:]], 'stock_ids': stocks,
                    'member': member[start_day:].cpu(), 'test_start': args.test_start, 'test_end': args.test_end}, args.save_pred)
    if args.out:
        json.dump({'validation': valid, 'test': test, 'n_fallback_days': n_fallback, 'n_factors': len(cols),
                   'n_library': len(lib), 'skipped': skipped, 'single_factor': single}, open(args.out, 'w'), indent=2)


if __name__ == '__main__':
    main()
