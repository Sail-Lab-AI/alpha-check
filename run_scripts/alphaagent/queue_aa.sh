#!/bin/bash
# AlphaAgent (official code, legacy-main), CSI300, 20-day label, in-loop data up to 2020.
# One "run" = 6 independent trials of 5 rounds (about 300 model calls, the budget of the other methods);
# the factors of the 6 trials are pooled and scored by the common evaluator -> runs/<tag>.fast_eval.json.
# Starts when at most one naive-loop CPU worker of queue_day.sh is left. Usage: aa_runs/queue_aa.sh tag:model ...
ROOT=/path/to/alpha-check; cd $ROOT
QLOG=$ROOT/runs/queue.log; say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 LOKY_MAX_CPU_COUNT=4
say "[AA] waiting for CPU"
while [ "$(pgrep -fc 'queue_day.sh C[0-9] cpu')" -gt 1 ]; do sleep 300; done
for job in "$@"; do
  tag=${job%%:*}; model=${job##*:}
  [ -s runs/$tag.fast_eval.json ] && continue
  parts=""
  for t in 0 1 2 3 4 5; do
    tt=${tag}_t$t
    if [ ! -s aa_runs/results/$tt.values.npz ]; then
      [ -e aa_runs/results/$tt ] && { say "[AA] SKIP $tt: folder exists without exported values"; continue; }
      say "[AA] START $tt model=$model"
      aa_runs/run_aa.sh $tt $model aa_runs/config_paper.env "Price-Volume Factor Mining" > aa_runs/results/$tt.stdout 2>&1
      say "[AA] MINED $tt exit=$? calls=$(wc -l < aa_runs/results/${tt}_llm_usage.jsonl 2>/dev/null)"
      aa_runs/eval_aa.sh $tt --clean > /dev/null 2>&1
    fi
    [ -s aa_runs/results/$tt.values.npz ] && parts="$parts aa_runs/results/$tt.values.npz"
  done
  [ -z "$parts" ] && { say "FAIL $tag: no trial produced factor values"; continue; }
  env_qa/bin/python scripts/merge_values.py aa_runs/results/$tag.values.npz $parts > runs/$tag.fast_eval.log 2>&1
  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py aa_runs/results/$tag.values.npz \
      --instruments csi300 --qlib_path data/qlib/cn_data --out runs/$tag.fast_eval.json --save_pred runs/$tag.pred.pt >> runs/$tag.fast_eval.log 2>&1
  ev=$?
  env/bin/python -W ignore eval/paper_backtest.py runs/$tag.pred.pt --qlib_path data/qlib/cn_data --out runs/$tag.paper_backtest.json > runs/$tag.paper_backtest.log 2>&1
  say "[AA] EVAL $tag trials=$(echo $parts | wc -w) exit=$ev $(tr -d '\n ' < runs/$tag.fast_eval.json 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*')"
done
say "[AA] QUEUE END"
