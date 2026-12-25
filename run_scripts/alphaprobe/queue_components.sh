#!/bin/bash
# Component study: the naive loop with ONE component changed (train_new_work.py --naive --naive_variant X), CSI300, CPU.
#   nofeedback = no performance information (random pool factors, no IC numbers)      -> component G, backtest feedback
#   parent     = one random pool factor to refine instead of the ten best             -> components A/H, narrow context
#   memory     = also shows the last 10 rejected expressions with the reason          -> component E, search memory
#   hypothesis = a written market hypothesis before the expressions                   -> component D, hypothesis first
# The base variant is the existing naive loop (tags csi300_<model>_naive_r*). Weak model = Haiku 5.5, strong = Fable 5.2.
# Usage: runs/queue_components.sh <worker-name>
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE; PY=$ROOT/env/bin/python; QLOG=$ROOT/runs/queue.log
W=${1:-w}
export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
run_job() {  # tag model variant
  local tag=$1 model=$2 variant=$3 out=$ROOT/runs/$1
  [ -s "$out.fast_eval.json" ] && return
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || return
  say "[$W] START $tag model=$model variant=$variant (naive loop, CPU)"
  ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 28800 "$PY" train_new_work.py \
      --instruments csi300 --cuda 9 --search_time 20 --log_freq 1 --skip_eval --naive --naive_variant "$variant" \
      --train_start 2010-01-01 --max_length 40 --run_tag "$tag" > "$out.log" 2>&1 )
  say "[$W] MINED $tag exit=$? inserted=$(grep -c 'Inserted new expression' "$out.log")"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then say "FAIL $tag produced no pool_20.json"; return; fi
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1 )
  local ev=$?
  ( cd "$ROOT" && "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[$W] EVAL $tag exit=$ev $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
}
say "[$W] WORKER BEGIN (components)"
for r in 0 1 2; do
  for v in nofeedback parent memory hypothesis; do
    run_job csi300_fable52_nv-${v}_r$r claude-fable-5-2 $v
    run_job csi300_haiku55_nv-${v}_r$r claude-haiku-5-5 $v
  done
done
say "[$W] WORKER END (components)"
