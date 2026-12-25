#!/bin/bash
# Same evaluation as analysis/postcutoff_values.sh, on the GPU, in reverse order, for runs that no other job has started
# (a run is taken when its .log does not exist yet). Used on 2026-12-24 to shorten the wait; GPU and CPU results agree to about 1e-5.
cd "$(dirname "$0")/.." || exit 1
for tag in $(ls analysis/postcutoff/values/*.values.npz | xargs -n1 basename | sed 's/.values.npz//' | sort -r); do
  out=analysis/postcutoff/$tag; [ -e "$out.log" ] && continue
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=1 PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore eval/evaluate_values.py analysis/postcutoff/values/$tag.values.npz \
    --instruments csi300 --qlib_path data/qlib/cn_data --test_end 2026-10-28 --out "$out.json" --save_pred "$out.pred.pt" > "$out.log" 2>&1 || echo "FAIL $tag"
  echo "cpu-rev $tag $(date +%T)"
done
