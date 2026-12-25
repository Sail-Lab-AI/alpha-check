#!/bin/bash
# Later period for QuantaAlpha and AlphaAgent (CSI300): evaluate the re-computed factor values
# (analysis/postcutoff/values/<tag>.values.npz, from scripts/recompute_values_later.py) with the test window extended to 2026-10-28.
# Outputs analysis/postcutoff/<tag>.{json,pred.pt,log}, same format as the pools.  Run from anywhere: bash analysis/postcutoff_values.sh
cd "$(dirname "$0")/.." || exit 1
one() {
  tag=$1; out=analysis/postcutoff/$tag; [ -s "$out.json" ] && return
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=2 PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore eval/evaluate_values.py analysis/postcutoff/values/$tag.values.npz \
    --instruments csi300 --qlib_path data/qlib/cn_data --test_end 2026-10-28 --out "$out.json" --save_pred "$out.pred.pt" > "$out.log" 2>&1 || echo "FAIL $tag"
}
export -f one
ls analysis/postcutoff/values/*.values.npz | xargs -n1 basename | sed 's/.values.npz//' | xargs -P 2 -L 1 bash -c 'one "$0"'
echo "DONE $(date '+%F %T')"
