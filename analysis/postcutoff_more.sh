#!/bin/bash
# Later period (test window extended to 2026-10-28) for the remaining saved CSI300 pools, no model calls:
# the three other component variants, then the pools along the search (iterations 1, 10, 5, 15) of AlphaPROBE and the naive loop.
# Outputs analysis/postcutoff/<tag>[ _itK ].{json,pred.pt,log}.  Run:  setsid nohup bash analysis/postcutoff_more.sh &
cd "$(dirname "$0")/.." || exit 1
P=pools
one() {
  out=analysis/postcutoff/$1; pool=$2
  [ -s "$out.json" ] && return; [ -s "$pool" ] || return
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=3 PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore eval/cpu_only.py eval/evaluate_pool.py "$pool" \
    --instruments csi300 --qlib_path data/qlib/cn_data --test_end 2026-10-28 --out "$out.json" --save_pred "$out.pred.pt" > "$out.log" 2>&1 || echo "FAIL $1"
}
export -f one
{ for f in runs/csi300_*_nv-nofeedback_r*.fast_eval.json runs/csi300_*_nv-memory_r*.fast_eval.json runs/csi300_*_nv-hypothesis_r*.fast_eval.json; do
    t=$(basename "$f" .fast_eval.json); echo "$t $P/$t/pool_20.json"; done
  for k in 1 10 5 15; do for f in runs/csi300_*_naive_r*.fast_eval.json runs/csi300_*_paper_emb4b_r*.fast_eval.json; do
    t=$(basename "$f" .fast_eval.json); echo "${t}_it$k $P/$t/pool_$k.json"; done; done; } | xargs -P 3 -L 1 bash -c 'one "$0" "$1"'
echo "DONE $(date '+%F %T')"
