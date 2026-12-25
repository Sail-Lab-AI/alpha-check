#!/bin/bash
# AlphaPROBE with DeepSeek V3.1, CSI300, runs r3 and r4 (brings the paper's own model to n=5, to match its naive loop).
# Waits until the day queue's GPU workers have ended, because the 40 GB GPU holds two mining jobs only.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE; PY=$ROOT/env/bin/python; QLOG=$ROOT/runs/queue.log
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
say "[DS] waiting for the GPU workers of queue_day.sh to end"
while pgrep -f "queue_day.sh G[12] gpu" > /dev/null; do sleep 120; done
for r in 3 4; do
  tag=csi300_deepseek31_paper_emb4b_r$r; out=$ROOT/runs/$tag
  [ -s "$out.fast_eval.json" ] && continue
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || continue
  say "[DS] START $tag model=deepseek/deepseek-chat-v3.1"
  ( cd "$PROBE" && LLM_MODEL=deepseek/deepseek-chat-v3.1 PYTHONPATH=src timeout 28800 "$PY" train_new_work.py \
      --instruments csi300 --cuda 0 --search_time 20 --log_freq 1 --skip_eval \
      --train_start 2010-01-01 --max_length 40 --run_tag "$tag" --embedding_model_name "$ROOT/models/Qwen3-Embedding-4B" > "$out.log" 2>&1 )
  say "[DS] MINED $tag exit=$?"
  pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  [ -s "$pool" ] || { say "FAIL $tag produced no pool_20.json"; continue; }
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1 )
  ev=$?
  ( cd "$ROOT" && "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[DS] EVAL $tag exit=$ev $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
done
