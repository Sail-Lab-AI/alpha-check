#!/bin/bash
# Re-evaluate pooled AlphaAgent runs whose merge failed on 2026-12-22/23 (scripts/merge_values.py refused inputs
# with different "skipped" lists; fixed 2026-12-23). Usage: aa_runs/reeval_merged.sh <tag> ...
cd /path/to/alpha-check
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=6
for tag in "$@"; do
  parts=$(ls aa_runs/results/${tag}_t?.values.npz)
  [ -s aa_runs/results/$tag.values.npz ] || env_qa/bin/python scripts/merge_values.py aa_runs/results/$tag.values.npz $parts > runs/$tag.fast_eval.log 2>&1
  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py aa_runs/results/$tag.values.npz --instruments csi300 --qlib_path data/qlib/cn_data --out runs/$tag.fast_eval.json --save_pred runs/$tag.pred.pt >> runs/$tag.fast_eval.log 2>&1
  ev=$?
  env/bin/python -W ignore eval/paper_backtest.py runs/$tag.pred.pt --qlib_path data/qlib/cn_data --out runs/$tag.paper_backtest.json > runs/$tag.paper_backtest.log 2>&1
  echo "$(date '+%F %T') [AA] RE-EVAL $tag trials=$(echo $parts | wc -w) exit=$ev" >> runs/queue.log
done
