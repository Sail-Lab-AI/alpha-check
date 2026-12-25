"""Evaluate a saved factor pool with the fast evaluator, using AlphaPROBE's own protocol.

Same data windows, normalization, factor selection and metrics as
AlphaKnowledgeLogger.load_test_res; only the rank correlation and the expanding
regression are computed by eval/fast_eval.py.

Run from alpha-mining/:
  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_pool.py POOL.json \
      --instruments csi300 --qlib_path data/qlib/cn_data
"""
import argparse
import json
import time

import pandas as pd
import torch

from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen.utils.correlation import batch_pearsonr
from alphagen_qlib.stock_data import StockData
from alpha_knowledge.alpha_knowledge_trainer import get_tensor_metrics
from gan.utils.builder import exprs2tensor
import fast_eval as fe


def main():
    p = argparse.ArgumentParser()
    p.add_argument('pool')
    p.add_argument('--instruments', default='csi300')
    p.add_argument('--qlib_path', required=True)
    p.add_argument('--valid_start', default='2021-01-01')
    p.add_argument('--valid_end', default='2022-06-30')
    p.add_argument('--test_start', default='2022-07-01')
    p.add_argument('--test_end', default='2025-06-30')
    # Same defaults as third_party/AlphaPROBE/train_new_work.py
    p.add_argument('--threshold_ric', type=float, default=0.015)
    p.add_argument('--threshold_ricir', type=float, default=0.15)
    p.add_argument('--n_factors', type=int, default=15)
    p.add_argument('--chunk_size', type=int, default=180)
    p.add_argument('--label_days', type=int, default=20)
    p.add_argument('--linear_dep_tol', type=float, default=1e-10)
    p.add_argument('--out', default=None, help='optional JSON file for the metrics')
    p.add_argument('--save_pred', default=None, help='optional .pt file for the daily predictions (input of eval/paper_backtest.py)')
    args = p.parse_args()

    t0 = time.time()
    parser = ExpressionParser()
    # Saved pools print small constants as "1e-06", which the parser does not read: write them as decimals.
    import re
    def _plain(e):
        return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)
    exprs = [parser.parse(_plain(e)) for e in json.load(open(args.pool))['exprs']]
    close = exp_module.Feature(exp_module.FeatureType.CLOSE)
    target = exp_module.Ref(close, -args.label_days) / close - 1

    data_all = StockData(instrument=args.instruments, start_time='2010-01-01', end_time=args.test_end, qlib_path=args.qlib_path)
    data_valid = StockData(instrument=args.instruments, start_time=args.valid_start, end_time=args.valid_end, qlib_path=args.qlib_path)
    data_test = StockData(instrument=args.instruments, start_time=args.test_start, end_time=args.test_end, qlib_path=args.qlib_path)

    fct = exprs2tensor(exprs, data_all, normalize=True)
    tgt = exprs2tensor([target], data_all, normalize=False)
    y = tgt[..., 0]
    ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(fct[..., i], y), nan=0.) for i in range(fct.shape[-1])], dim=-1)
    ric_s = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    t1 = time.time()

    start_day = len(fct) - (data_valid.n_days + data_test.n_days)
    pred, n_fallback = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start_day, args, progress=True)
    t2 = time.time()

    valid, _ = get_tensor_metrics(pred[:data_valid.n_days], tgt[start_day:start_day + data_valid.n_days, :, 0], 0, args)
    test, _ = get_tensor_metrics(pred[data_valid.n_days:], tgt[start_day + data_valid.n_days:, :, 0], 0, args)
    df = pd.DataFrame([valid, test], index=['Validation', 'Test'])
    pd.set_option('display.width', None)
    print(df.round(4))
    print(f"factors {fct.shape[-1]}, days {fct.shape[0]}, stocks {fct.shape[1]}; "
          f"days sent to the original regression path: {n_fallback}/{pred.shape[0]}")
    print(f"time: tensors and daily metrics {t1 - t0:.0f}s, combination {t2 - t1:.0f}s")
    if args.save_pred:
        b = data_all.max_backtrack_days + start_day
        close_idx = [f.name.lower() for f in data_all._features].index('close')
        torch.save({'pred': pred.cpu(),
                    'dates': [str(d.date()) for d in data_all._dates[b:b + pred.shape[0]]],
                    'stock_ids': list(data_all._stock_ids),
                    # index member on that day = the index-filtered loader has a close for it
                    'member': torch.isfinite(data_all.data[b:b + pred.shape[0], close_idx, :]).cpu(),
                    'test_start': args.test_start, 'test_end': args.test_end}, args.save_pred)
    if args.out:
        json.dump({'validation': valid, 'test': test, 'n_fallback_days': n_fallback,
                   'n_factors': int(fct.shape[-1])}, open(args.out, 'w'), indent=2)


if __name__ == '__main__':
    main()
