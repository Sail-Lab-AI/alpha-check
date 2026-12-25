#!/bin/bash
# Naive loop baseline (train_new_work.py --naive), CSI300, paper setting, Claude models only.
# Runs on the CPU (the naive loop loads no embedding model), so it does not compete with GPU jobs.
# Usage: runs/queue_naive.sh <worker-name>. A lock dir per tag keeps workers apart; finished tags are skipped.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=5 MKL_NUM_THREADS=5
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
run_job() {  # tag model
  local tag=$1 model=$2 out=$ROOT/runs/$1
  if [ -s "$out.fast_eval.json" ]; then return; fi
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || return
  say "[$W] START $tag model=$model (naive loop, CPU)"
  ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 18000 "$PY" train_new_work.py \
      --instruments csi300 --cuda 9 --search_time 20 --log_freq 1 --skip_eval --naive \
      --train_start 2010-01-01 --max_length 40 --run_tag "$tag" > "$out.log" 2>&1 )
  say "[$W] MINED $tag exit=$? guard_hits=$(grep -c '\[run-guard\]' "$out.log") inserted=$(grep -c 'Inserted new expression' "$out.log")"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then say "FAIL $tag produced no pool_20.json"; return; fi
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1 )
  local ev=$?
  ( cd "$ROOT" && "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[$W] EVAL $tag exit=$ev backtest_exit=$? $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
}
W=${1:-w}
mkdir -p "$ROOT/runs/locks"
say "[$W] WORKER BEGIN (naive)"
for r in 0 1 2 3 4; do
  run_job csi300_haiku55_naive_r$r claude-haiku-5-5
  run_job csi300_fable52_naive_r$r claude-fable-5-2
  run_job csi300_opus55_naive_r$r claude-opus-5-5
done
say "[$W] WORKER END (naive)"
