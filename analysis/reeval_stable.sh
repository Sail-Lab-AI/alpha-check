#!/bin/bash
# 2026-12-25: re-evaluation of every result that had ill-conditioned days, with the stable solver of eval/fast_eval.py
# (min_norm_solve). These are the 18 QuantaAlpha / AlphaAgent CSI300 runs (10 of them affected; the other 8 must reproduce),
# their later-period versions, and the CSI500 seed pool. The old files are in analysis/before_stable_solver/.
cd "$(dirname "$0")/.." || exit 1
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=3 PYTHONPATH=third_party/AlphaPROBE/src:eval
one() {
  tag=$1; out=runs/$tag; fw=${tag%%_*}
  env/bin/python -W ignore eval/evaluate_values.py ${fw}_runs/results/$tag.values.npz --instruments csi300 --qlib_path data/qlib/cn_data \
      --out $out.fast_eval.json --save_pred $out.pred.pt > $out.fast_eval.stable.log 2>&1 || echo "FAIL eval $tag"
  env/bin/python -W ignore eval/paper_backtest.py $out.pred.pt --qlib_path data/qlib/cn_data --out $out.paper_backtest.json > $out.paper_backtest.log 2>&1 || echo "FAIL backtest $tag"
  o=analysis/postcutoff/$tag
  env/bin/python -W ignore eval/evaluate_values.py analysis/postcutoff/values/$tag.values.npz --instruments csi300 --qlib_path data/qlib/cn_data \
      --test_end 2026-10-28 --out $o.json --save_pred $o.pred.pt > $o.log 2>&1 || echo "FAIL later $tag"
  echo "ok $tag"
}
export -f one
ls runs/qa_csi300_*_r?.fast_eval.json runs/aa_csi300_*_r?.fast_eval.json | xargs -n1 basename | sed 's/.fast_eval.json//' | xargs -P 6 -L 1 bash -c 'one "$0"'
echo "DONE $(date '+%F %T')"
