#!/bin/bash
# After the overnight queue: if the first full run's original evaluation did not finish
# (its res.txt is empty), redo that original evaluation so the fast evaluator can be checked.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
D=$(ls -d "$PROBE"/data/knowledge_logs/pool_50/*_50_20_0.006_*)
while pgrep -f "runs/queue.sh" > /dev/null; do sleep 60; done
if [ -s "$D/res.txt" ]; then
  echo "$(date '+%F %T') ORIGINAL EVAL already present in $D/res.txt" >> "$ROOT/runs/queue.log"
else
  echo "$(date '+%F %T') ORIGINAL EVAL START (first full run's pool)" >> "$ROOT/runs/queue.log"
  ( cd "$PROBE" && PYTHONPATH=src timeout 14400 "$ROOT/env/bin/python" "$ROOT/eval/original_eval.py" \
      "$D/pool_20.json" "$ROOT/runs/full_csi300_opus55_seed0.original_eval.txt" > "$ROOT/runs/full_csi300_opus55_seed0.original_eval.log" 2>&1 )
  echo "$(date '+%F %T') ORIGINAL EVAL exit=$?" >> "$ROOT/runs/queue.log"
fi
