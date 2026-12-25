#!/bin/bash
# Run one AlphaAgent S&P 500 trial again after a failed attempt (same steps as aa_trial in runs/queue_us_frameworks.sh).
# Usage: aa_runs/retry_trial.sh <trial tag> <model>
ROOT=/path/to/alpha-check; cd $ROOT
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 LOKY_MAX_CPU_COUNT=4
aa_runs/run_aa.sh $1 $2 aa_runs/config_paper.env "Price-Volume Factor Mining" > aa_runs/results/$1.stdout 2>&1
echo "$(date '+%F %T') [USFW] MINED(retry) $1 exit=$? calls=$(wc -l < aa_runs/results/$1_llm_usage.jsonl 2>/dev/null)" >> runs/queue.log
PYTHONPATH=third_party/AlphaAgent env_qa/bin/python scripts/export_aa_values.py aa_runs/results/$1 aa_runs/results/$1.values.npz \
    --data qa_runs/data_full_us/daily_pv.h5 --instruments data/qlib/us_data/instruments/sp500.txt --check > aa_runs/results/$1.fast_eval.log 2>&1 \
  && rm -rf aa_runs/results/$1/pickle_cache aa_runs/results/$1/workspace
