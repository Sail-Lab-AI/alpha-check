#!/bin/bash
# Overnight queue: run mining jobs one after another, each followed by the fast evaluation.
# Usage: runs/queue.sh  (from anywhere). Jobs are listed at the bottom.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }

run_job() {  # tag model train_start max_length
  local tag=$1 model=$2 train_start=$3 maxlen=$4
  local out=$ROOT/runs/$tag
  if [ -s "$out.fast_eval.json" ]; then say "SKIP $tag (already done)"; return; fi
  say "START $tag model=$model train_start=$train_start max_length=$maxlen"
  ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 18000 "$PY" train_new_work.py \
      --instruments csi300 --cuda 0 --search_time 20 --log_freq 1 --skip_eval \
      --train_start "$train_start" --max_length "$maxlen" --run_tag "$tag" > "$out.log" 2>&1 )
  say "MINED $tag exit=$? guard_hits=$(grep -c '\[run-guard\]' "$out.log") inserted=$(grep -c 'Inserted new expression' "$out.log")"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then
    pool=$(ls -t "$PROBE"/data/knowledge_logs/pool_50/"$tag"/pool_*.json 2>/dev/null | head -1)
    say "WARN $tag has no pool_20.json, using latest: $pool"
  fi
  if [ -s "$pool" ]; then
    ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
        --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" > "$out.fast_eval.log" 2>&1 )
    say "EVAL $tag exit=$? $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
  else
    say "FAIL $tag produced no pool"
  fi
}

# Wait for the run that is still using the CPU (original evaluation of the first full run).
while pgrep -f "search_time 20 --log_freq 20" > /dev/null; do sleep 30; done
say "QUEUE BEGIN"

# "paper" = settings stated in the AlphaPROBE paper (train from 2010, length limit 40).
# "default" = defaults of the released code (train from 2014, length limit 50).
run_job csi300_opus55_paper_r0   claude-opus-5-5  2010-01-01 40
run_job csi300_opus55_paper_r1   claude-opus-5-5  2010-01-01 40
run_job csi300_opus55_paper_r2   claude-opus-5-5  2010-01-01 40
run_job csi300_fable52_paper_r0  claude-fable-5-2 2010-01-01 40
run_job csi300_haiku55_paper_r0  claude-haiku-5-5 2010-01-01 40
run_job csi300_opus55_default_r1 claude-opus-5-5  2014-01-01 50
run_job csi300_fable52_paper_r1  claude-fable-5-2 2010-01-01 40
run_job csi300_haiku55_paper_r1  claude-haiku-5-5 2010-01-01 40
run_job csi300_opus55_default_r2 claude-opus-5-5  2014-01-01 50
say "QUEUE END"
