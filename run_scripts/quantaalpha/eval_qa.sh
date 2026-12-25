#!/bin/bash
# Evaluate every finished QuantaAlpha run (tags qa_*) with the common evaluator and the paper-rule backtest.
# Waits while qa_runs/queue_qa.sh is still running; safe to run again (finished evaluations are skipped).
ROOT=/path/to/alpha-check
cd $ROOT
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4
while :; do
  for tag in $(grep -o "\[QA\] END qa_[A-Za-z0-9_]*" runs/queue.log | awk '{print $3}' | sort -u); do
    out=runs/$tag
    [ -s $out.fast_eval.json ] && continue
    lib=third_party/QuantaAlpha/data/factorlib/all_factors_library_$tag.json
    [ -s $lib ] || continue
    env_qa/bin/python scripts/export_qa_values.py $lib qa_runs/results/$tag.values.npz > $out.fast_eval.log 2>&1
    PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py qa_runs/results/$tag.values.npz \
        --instruments csi300 --qlib_path data/qlib/cn_data --out $out.fast_eval.json --save_pred $out.pred.pt >> $out.fast_eval.log 2>&1
    ev=$?
    env/bin/python -W ignore eval/paper_backtest.py $out.pred.pt --qlib_path data/qlib/cn_data --out $out.paper_backtest.json > $out.paper_backtest.log 2>&1
    echo "$(date '+%F %T') [QAEVAL] $tag exit=$ev backtest_exit=$? $(tr -d '\n ' < $out.fast_eval.json 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*')" >> runs/queue.log
  done
  pgrep -f "queue_qa[.]sh" > /dev/null || break
  sleep 120
done
