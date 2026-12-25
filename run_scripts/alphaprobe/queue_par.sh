#!/bin/bash
# Queue with the paper's embedding model (Qwen3-Embedding-4B), on GPU, several workers in parallel:
# Usage: runs/queue_par.sh <worker-name> [pid-of-running-r0-to-attach]. A lock dir per tag keeps workers from taking the same job. run mining jobs one after another, each followed by the fast evaluation.
# Usage: runs/queue.sh  (from anywhere). Jobs are listed at the bottom.
ROOT=/path/to/alpha-check
PROBE=$ROOT/third_party/AlphaPROBE
PY=$ROOT/env/bin/python
QLOG=$ROOT/runs/queue.log
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }

run_job() {  # tag model train_start max_length
  local tag=$1 model=$2 train_start=$3 maxlen=$4
  local out=$ROOT/runs/$tag
  if [ -s "$out.fast_eval.json" ]; then return; fi
  if [ "$tag" = "$ATTACH_TAG" ]; then
    say "[$W] ATTACH $tag waiting for pid $ATTACH_PID"
    while kill -0 "$ATTACH_PID" 2>/dev/null; do sleep 20; done
  else
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || return
  say "[$W] START $tag model=$model train_start=$train_start max_length=$maxlen"
  ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 18000 "$PY" train_new_work.py \
      --instruments csi300 --cuda 0 --search_time 20 --log_freq 1 --skip_eval \
      --train_start "$train_start" --max_length "$maxlen" --run_tag "$tag" --embedding_model_name "$ROOT/models/Qwen3-Embedding-4B" > "$out.log" 2>&1 )
  fi
  say "[$W] MINED $tag exit=$? guard_hits=$(grep -c '\[run-guard\]' "$out.log") inserted=$(grep -c 'Inserted new expression' "$out.log")"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then
    pool=$(ls -t "$PROBE"/data/knowledge_logs/pool_50/"$tag"/pool_*.json 2>/dev/null | head -1)
    say "WARN $tag has no pool_20.json, using latest: $pool"
  fi
  if [ -s "$pool" ]; then
    ( cd "$ROOT" && PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" \
        --instruments csi300 --qlib_path data/qlib/cn_data --out "$out.fast_eval.json" > "$out.fast_eval.log" 2>&1 )
    say "[$W] EVAL $tag exit=$? $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
  else
    say "FAIL $tag produced no pool"
  fi
}

W=${1:-w}; ATTACH_PID=$2; ATTACH_TAG=
[ -n "$ATTACH_PID" ] && ATTACH_TAG=csi300_opus55_paper_emb4b_r0
mkdir -p "$ROOT/runs/locks"
say "[$W] WORKER BEGIN"
for job in \
  "csi300_opus55_paper_emb4b_r0 claude-opus-5-5" \
  "csi300_opus55_paper_emb4b_r1 claude-opus-5-5" \
  "csi300_opus55_paper_emb4b_r2 claude-opus-5-5" \
  "csi300_fable52_paper_emb4b_r0 claude-fable-5-2" \
  "csi300_haiku55_paper_emb4b_r0 claude-haiku-5-5" \
  "csi300_fable52_paper_emb4b_r1 claude-fable-5-2" \
  "csi300_haiku55_paper_emb4b_r1 claude-haiku-5-5" \
  "csi300_fable52_paper_emb4b_r2 claude-fable-5-2" \
  "csi300_haiku55_paper_emb4b_r2 claude-haiku-5-5"; do
  set -- $job
  # only the attaching worker may handle the run that is already mining
  if [ "$1" = csi300_opus55_paper_emb4b_r0 ] && [ -z "$ATTACH_PID" ]; then continue; fi
  run_job "$1" "$2" 2010-01-01 40
done
say "[$W] WORKER END"
