#!/bin/bash
# Runs detached next to the workers. When all workers have ended, it redoes any evaluation
# that is missing (e.g. it failed for lack of GPU memory) and writes one summary table.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
say() { echo "$(date '+%F %T') [finish] $*" >> "$QLOG"; }
say "waiting for workers"
while pgrep -f "queue_par.sh|queue_deepseek.sh" > /dev/null; do sleep 60; done
say "workers ended, checking evaluations"
for d in "$PROBE"/data/knowledge_logs/pool_50/csi300_*_emb4b_r*; do
  tag=$(basename "$d"); out=$ROOT/runs/$tag
  [ -s "$out.fast_eval.json" ] && continue
  pool=$d/pool_20.json
  if [ ! -s "$pool" ]; then say "NO FINAL POOL $tag (mining did not finish)"; continue; fi
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" > "$out.fast_eval.log" 2>&1 )
  say "RE-EVAL $tag exit=$?"
done
"$PY" - > "$ROOT/runs/summary_emb4b.md" <<'PYEOF'
import glob, json, os
print("| run | IC | ICIR | RIC | RICIR | ann. return | max drawdown |")
print("|---|---|---|---|---|---|---|")
print("| paper (DeepSeek V3.1) | 5.84 | 39.02 | 7.20 | 46.94 | 7.50% | 22.25% |")
for f in sorted(glob.glob("/path/to/alpha-check/runs/csi300_*_emb4b_r*.fast_eval.json")):
    t = json.load(open(f))["test"]
    tag = os.path.basename(f).replace(".fast_eval.json", "")
    print(f"| {tag} | {t['ic']*100:.2f} | {t['icir']*100:.2f} | {t['ric']*100:.2f} | {t['ricir']*100:.2f} | {t['ret']*100:.2f}% | {t['ret_mdd']*100:.2f}% |")
PYEOF
say "ALL DONE, summary in runs/summary_emb4b.md"
