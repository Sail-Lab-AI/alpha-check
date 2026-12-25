#!/bin/bash
# Second half of analysis/postcutoff_values_all.sh after an interruption: QuantaAlpha recompute, then evaluation and checks.
cd "$(dirname "$0")/.." || exit 1
ARGS=""; for f in qa_runs/results/qa_csi300_*_h20_r[0-2].values.npz; do ARGS="$ARGS qa:$f"; done
PYTHONPATH=third_party/QuantaAlpha:third_party/AlphaAgent env_qa/bin/python -W ignore scripts/recompute_values_later.py --out_dir analysis/postcutoff/values --jobs 4 $ARGS > analysis/postcutoff/values/recompute_qa.log 2>&1
echo "RECOMPUTE qa exit=$? $(date '+%F %T')"
bash analysis/postcutoff_values.sh
env/bin/python -W ignore analysis/postcutoff_values_check.py > analysis/postcutoff/values/check.log 2>&1
echo "ALL DONE exit=$? $(date '+%F %T')"
