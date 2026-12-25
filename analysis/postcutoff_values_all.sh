#!/bin/bash
# Whole chain for the later period of QuantaAlpha and AlphaAgent on CSI300 (no model calls):
# re-compute factor values past 2025-06-30 (scripts/recompute_values_later.py), evaluate them to 2026-10-28
# (analysis/postcutoff_values.sh), then check and summarize (analysis/postcutoff_values_check.py).
# Run from anywhere:  setsid nohup bash analysis/postcutoff_values_all.sh > analysis/postcutoff/values/all.log 2>&1 &
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=third_party/QuantaAlpha:third_party/AlphaAgent
for fw in aa qa; do
  ARGS=""; for f in ${fw}_runs/results/${fw}_csi300_*_h20_r[0-2].values.npz; do ARGS="$ARGS $fw:$f"; done
  env_qa/bin/python -W ignore scripts/recompute_values_later.py --out_dir analysis/postcutoff/values --jobs 4 $ARGS > analysis/postcutoff/values/recompute_$fw.log 2>&1
  echo "RECOMPUTE $fw exit=$? $(date '+%F %T')"
done
unset PYTHONPATH
bash analysis/postcutoff_values.sh
env/bin/python -W ignore analysis/postcutoff_values_check.py > analysis/postcutoff/values/check.log 2>&1
echo "ALL DONE exit=$? $(date '+%F %T')"
