#!/bin/bash
# S&P 500 counterparts of the CSI300 analyses on saved pools (AlphaPROBE and naive loop, 18 runs, plus the seed pool).
# No model calls. Outputs in analysis/us/. Run from anywhere:  setsid nohup bash analysis/us_analyses.sh &
#  traj : pool after iterations 1, 5, 10, 15 (iteration 20 is runs/<tag>.fast_eval.json)
#  later: final pools with the test window extended to 2026-10-28 (after the models' training cutoff)
#  order: rank IC over 20 random factor orders          diag: per-factor rank IC, mining period vs test period
ROOT=/path/to/alpha-check; cd $ROOT || exit 1
mkdir -p analysis/us/trajectory analysis/us/postcutoff
P=pools
ev() { # out pool [extra args]
  out=$1; pool=$2; shift 2; [ -s "$out.json" ] && return; [ -s "$pool" ] || return
  CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=3 PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore eval/evaluate_pool.py "$pool" \
    --instruments sp500 --qlib_path data/qlib/us_data --out "$out.json" "$@" > "$out.log" 2>&1 || echo "FAIL $out"
}
export -f ev
tags=$(ls -d $P/sp500_* | xargs -n1 basename)
( { for t in $tags; do for k in 1 5 10 15; do echo "analysis/us/trajectory/${t}_it$k $P/$t/pool_$k.json"; done; done; } \
    | xargs -P 4 -L 1 bash -c 'ev "$0" "$1"'; echo "TRAJ DONE $(date '+%F %T')" ) &
( { for t in $tags; do echo "analysis/us/postcutoff/$t $P/$t/pool_20.json"; done; echo "analysis/us/postcutoff/seed_sp500 analysis/seed_pool/pool_seed_w10.json"; } \
    | xargs -P 3 -L 1 bash -c 'ev "$0" "$1" --test_end 2026-10-28 --save_pred "$0.pred.pt"'; echo "LATER DONE $(date '+%F %T')" ) &
( INST=sp500 QLIB=us_data METRIC=ric PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore analysis/order_sensitivity_v2.py us/order_sensitivity.json \
    > analysis/us/order_sensitivity.log 2>&1; echo "ORDER DONE $(date '+%F %T')" ) &
( INST=sp500 QLIB=us_data PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python -W ignore analysis/pool_diagnosis.py \
    > analysis/us/pool_diagnosis.log 2>&1; echo "DIAG DONE $(date '+%F %T')" ) &
wait; echo "ALL DONE $(date '+%F %T')"
