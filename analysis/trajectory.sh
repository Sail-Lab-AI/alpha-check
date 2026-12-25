#!/bin/bash
# Test IC along the search: evaluates the pool saved after iterations 1, 5, 10 and 15 of every finished CSI300
# AlphaPROBE / naive-loop run (iteration 20 is the final pool, already in runs/<tag>.fast_eval.json).
# Question: does more search raise the out-of-sample IC, or only the in-sample one?
# Starts when at most two naive-loop CPU workers are left, so it does not slow the mining runs. Safe to rerun.
ROOT=/path/to/alpha-check; cd $ROOT
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4
while [ "$(pgrep -fc 'queue_day.sh C[0-9] cpu')" -gt 2 ]; do sleep 300; done
for pass in 1 2; do
 for f in runs/csi300_*_naive_r*.fast_eval.json runs/csi300_*_paper_emb4b_r*.fast_eval.json; do
  tag=$(basename $f .fast_eval.json)
  for k in 1 5 10 15; do
    out=analysis/trajectory/${tag}_it$k.json; pool=pools/$tag/pool_$k.json
    [ -s $out ] && continue; [ -s $pool ] || continue
    PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python eval/evaluate_pool.py $pool --instruments csi300 \
      --qlib_path data/qlib/cn_data --out $out > analysis/trajectory/${tag}_it$k.log 2>&1
  done
 done
 [ $pass = 1 ] && sleep 7200   # second pass picks up runs that finished meanwhile
done
echo "$(date '+%F %T') [TRAJ] done" >> runs/queue.log
