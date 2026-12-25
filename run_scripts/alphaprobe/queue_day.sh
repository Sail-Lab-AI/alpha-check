#!/bin/bash
# 2026-12-21 queue: AlphaPROBE (GPU) and naive loop (CPU), paper setting, Claude models only.
#   CSI500 r0..r4 (new stock pool) and CSI300 r5..r9 (brings CSI300 to n=10).
# Usage: runs/queue_day.sh <worker-name> <gpu|cpu> <csi500|csi300>   (third argument = which pool this worker takes first)
# A lock dir per tag keeps workers from taking the same job; finished tags are skipped.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
W=${1:-w}; KIND=${2:-gpu}; FIRST=${3:-csi500}
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
if [ "$KIND" = cpu ]; then export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4; fi

run_job() {  # tag model instruments
  local tag=$1 model=$2 inst=$3 out=$ROOT/runs/$1
  if [ -s "$out.fast_eval.json" ]; then return; fi
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || return
  say "[$W] START $tag model=$model instruments=$inst kind=$KIND"
  if [ "$KIND" = cpu ]; then
    ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 28800 "$PY" train_new_work.py \
        --instruments "$inst" --cuda 9 --search_time 20 --log_freq 1 --skip_eval --naive \
        --train_start 2010-01-01 --max_length 40 --run_tag "$tag" > "$out.log" 2>&1 )
  else
    ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 28800 "$PY" train_new_work.py \
        --instruments "$inst" --cuda 0 --search_time 20 --log_freq 1 --skip_eval \
        --train_start 2010-01-01 --max_length 40 --run_tag "$tag" \
        --embedding_model_name "$ROOT/models/Qwen3-Embedding-4B" > "$out.log" 2>&1 )
  fi
  say "[$W] MINED $tag exit=$? guard_hits=$(grep -c '\[run-guard\]' "$out.log") inserted=$(grep -c 'Inserted new expression' "$out.log")"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then say "FAIL $tag produced no pool_20.json"; return; fi
  ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
      --instruments "$inst" --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1 )
  local ev=$?
  ( cd "$ROOT" && "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[$W] EVAL $tag exit=$ev backtest_exit=$? $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
}

suffix=paper_emb4b; [ "$KIND" = cpu ] && suffix=naive
pool_jobs() {  # instruments, run numbers...
  local inst=$1; shift
  for r in "$@"; do
    run_job ${inst}_fable52_${suffix}_r$r claude-fable-5-2 $inst
    run_job ${inst}_opus55_${suffix}_r$r claude-opus-5-5 $inst
    run_job ${inst}_haiku55_${suffix}_r$r claude-haiku-5-5 $inst
  done
}
say "[$W] WORKER BEGIN (day queue, $KIND, first=$FIRST)"
if [ "$FIRST" = csi500 ]; then pool_jobs csi500 0 1 2 3 4; pool_jobs csi300 5 6 7 8 9
else pool_jobs csi300 5 6 7 8 9; pool_jobs csi500 0 1 2 3 4; fi
say "[$W] WORKER END (day queue, $KIND)"
