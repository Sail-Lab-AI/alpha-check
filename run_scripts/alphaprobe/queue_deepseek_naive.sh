#!/bin/bash
# Naive loop with DeepSeek V3.1 (the AlphaPROBE paper's model, through OpenRouter), CSI300, CPU, runs r0..r4.
# One-off exception agreed by the user on 2026-12-21: gives the "old model without the framework" side of the comparison.
# Usage: runs/queue_deepseek_naive.sh <worker-name>
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
W=${1:-w}
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
say "[$W] WORKER BEGIN (DeepSeek naive)"
for r in 0 1 2 3 4; do
  tag=csi300_deepseek31_naive_r$r; out=$ROOT/runs/$tag
  [ -s "$out.fast_eval.json" ] && continue
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || continue
  say "[$W] START $tag model=deepseek/deepseek-chat-v3.1 (naive loop, CPU)"
  ( cd "$PROBE" && LLM_MODEL=deepseek/deepseek-chat-v3.1 PYTHONPATH=src timeout 28800 "$PY" train_new_work.py \
      --instruments csi300 --cuda 9 --search_time 20 --log_freq 1 --skip_eval --naive \
      --train_start 2010-01-01 --max_length 40 --run_tag "$tag" > "$out.log" 2>&1 )
  say "[$W] MINED $tag exit=$? guard_hits=$(grep -c '\[run-guard\]' "$out.log") inserted=$(grep -c 'Inserted new expression' "$out.log")"
  pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then say "FAIL $tag produced no pool_20.json"; continue; fi
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1 )
  ev=$?
  ( cd "$ROOT" && "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[$W] EVAL $tag exit=$ev backtest_exit=$? $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
done
say "[$W] WORKER END (DeepSeek naive)"
