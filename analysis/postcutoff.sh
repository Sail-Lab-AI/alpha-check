#!/bin/bash
# Re-evaluate saved CSI300 pools with the test window extended past the models' training cutoff (June 2026).
# No model calls. Run from alpha-mining/:  bash analysis/postcutoff.sh
cd "$(dirname "$0")/.." || exit 1
mkdir -p analysis/postcutoff
one() {
  tag=$1; pool=$2; out=analysis/postcutoff/$tag
  [ -s "$out.json" ] && return
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=3 PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore eval/evaluate_pool.py "$pool" \
    --instruments csi300 --qlib_path data/qlib/cn_data --test_end 2026-10-28 --out "$out.json" --save_pred "$out.pred.pt" > "$out.log" 2>&1 \
    || echo "FAIL $tag"
}
export -f one
{ for f in runs/csi300_*_naive_r*.fast_eval.json runs/csi300_*_paper_emb4b_r*.fast_eval.json runs/csi300_*_nv-parent_r*.fast_eval.json; do
    tag=$(basename "$f" .fast_eval.json); echo "$tag pools/$tag/pool_20.json"; done
  echo "seed_csi300 analysis/seed_pool/pool_seed_w10.json"; } | xargs -P 5 -L 1 bash -c 'one "$0" "$1"'
echo DONE
