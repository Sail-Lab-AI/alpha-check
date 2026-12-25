#!/bin/bash
# QuantaAlpha and AlphaAgent on the S&P 500 (run scripts/set_market.sh us first; embedding server on port 8765 for QuantaAlpha).
# Usage: runs/queue_us_frameworks.sh qa|aa tag:model ...      one worker = the listed runs one after another
#   qa: tag qa_sp500_<model>_h20_rN, configs/experiment_guide.yaml (as on CSI300)
#   aa: tag aa_sp500_<model>_h20_rN, 6 trials of 5 rounds, two trials at a time, pooled (as on CSI300)
# Evaluation: common evaluator on S&P 500 members, same periods as all other methods -> runs/<tag>.fast_eval.json
ROOT=/path/to/alpha-check; cd $ROOT
QLOG=$ROOT/runs/queue.log; say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 LOKY_MAX_CPU_COUNT=4
INST=$ROOT/data/qlib/us_data/instruments/sp500.txt
evaluate() {  # tag, values.npz
  PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py $2 \
      --instruments sp500 --qlib_path data/qlib/us_data --out runs/$1.fast_eval.json --save_pred runs/$1.pred.pt >> runs/$1.fast_eval.log 2>&1
  local ev=$?
  env/bin/python -W ignore eval/paper_backtest.py runs/$1.pred.pt --qlib_path data/qlib/us_data --out runs/$1.paper_backtest.json > runs/$1.paper_backtest.log 2>&1
  say "[USFW] EVAL $1 exit=$ev $(tr -d '\n ' < runs/$1.fast_eval.json 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*')"
}
aa_trial() {  # trial tag, model
  [ -s aa_runs/results/$1.values.npz ] && return
  [ -e aa_runs/results/$1 ] && { say "[USFW] SKIP $1: folder exists without exported values"; return; }
  aa_runs/run_aa.sh $1 $2 aa_runs/config_paper.env "Price-Volume Factor Mining" > aa_runs/results/$1.stdout 2>&1
  say "[USFW] MINED $1 exit=$? calls=$(wc -l < aa_runs/results/$1_llm_usage.jsonl 2>/dev/null)"
  PYTHONPATH=third_party/AlphaAgent env_qa/bin/python scripts/export_aa_values.py aa_runs/results/$1 aa_runs/results/$1.values.npz \
      --data qa_runs/data_full_us/daily_pv.h5 --instruments $INST --check > aa_runs/results/$1.fast_eval.log 2>&1 \
    && rm -rf aa_runs/results/$1/pickle_cache aa_runs/results/$1/workspace
}
kind=$1; shift
for job in "$@"; do
  tag=${job%%:*}; model=${job##*:}
  [ -s runs/$tag.fast_eval.json ] && continue
  say "[USFW] START $tag model=$model"
  if [ "$kind" = qa ]; then
    lib=third_party/QuantaAlpha/data/factorlib/all_factors_library_$tag.json
    [ -s $lib ] || qa_runs/run_qa.sh $tag $model configs/experiment_guide.yaml
    [ -s $lib ] || { say "FAIL $tag: no factor library"; continue; }
    env_qa/bin/python scripts/export_qa_values.py $lib qa_runs/results/$tag.values.npz $INST > runs/$tag.fast_eval.log 2>&1
    evaluate $tag qa_runs/results/$tag.values.npz
  else
    for pair in "0 1" "2 3" "4 5"; do
      for t in $pair; do aa_trial ${tag}_t$t $model & done; wait
    done
    parts=$(ls aa_runs/results/${tag}_t[0-5].values.npz 2>/dev/null | tr '\n' ' ')
    [ -z "$parts" ] && { say "FAIL $tag: no trial produced factor values"; continue; }
    env_qa/bin/python scripts/merge_values.py aa_runs/results/$tag.values.npz $parts > runs/$tag.fast_eval.log 2>&1
    evaluate $tag aa_runs/results/$tag.values.npz
  fi
done
say "[USFW] WORKER END $kind $*"
