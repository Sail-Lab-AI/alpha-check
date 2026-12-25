#!/bin/bash
# Export and evaluate one finished AlphaAgent run with the common evaluator (same protocol as qa_runs/eval_qa.sh).
# Usage: aa_runs/eval_aa.sh <tag> [--clean]   writes aa_runs/results/<tag>.values.npz, .values.factors.json, .fast_eval.json, .pred.pt
# --clean: after a successful export, delete the run's pickle_cache/ and workspace/ (about 0.9 GB per mining round:
#          the in-loop factor values). The session snapshots in log/ are kept, so the export can be repeated (without --check).
ROOT=/path/to/alpha-check
cd $ROOT
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 LOKY_MAX_CPU_COUNT=4
tag=$1; out=aa_runs/results/$tag
PYTHONPATH=third_party/AlphaAgent env_qa/bin/python scripts/export_aa_values.py $out $out.values.npz --check > $out.fast_eval.log 2>&1 || { echo "export failed, see $out.fast_eval.log"; exit 1; }
PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_values.py $out.values.npz \
    --instruments csi300 --qlib_path data/qlib/cn_data --out $out.fast_eval.json --save_pred $out.pred.pt >> $out.fast_eval.log 2>&1
ev=$?
[ "$2" = "--clean" ] && [ -s $out.values.npz ] && rm -rf $out/pickle_cache $out/workspace
env/bin/python -W ignore eval/paper_backtest.py $out.pred.pt --qlib_path data/qlib/cn_data --out $out.paper_backtest.json > $out.paper_backtest.log 2>&1
echo "$(date '+%F %T') [AAEVAL] $tag exit=$ev backtest_exit=$? $(tr -d '\n ' < $out.fast_eval.json 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*')" >> aa_runs/queue.log
exit $ev
