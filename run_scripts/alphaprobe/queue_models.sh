#!/bin/bash
# 2026-12-24 night queue: more models on the model axis (user: "Claude 还有200刀 用了吧 今晚就用").
# CSI300, paper setting, AlphaPROBE (GPU, 4B embedding) and naive loop (CPU), r0..r2 per cell.
# Usage: runs/queue_models.sh <worker> <gpu|cpu> <tag:model> [<tag:model> ...]      e.g.  N1 cpu haiku45:claude-haiku-4-5-20251001
# Budget guard: before every job the cost of all jobs of this queue so far is added up from the usage logs
# (list prices in PRICE below); no new job starts once it reaches CAP dollars. A running job is not interrupted.
ROOT=/path/to/alpha-check; PROBE=$ROOT/third_party/AlphaPROBE; PY=$ROOT/env/bin/python; QLOG=$ROOT/runs/queue.log
W=$1; KIND=$2; shift 2; CAP=${CAP:-185}
say() { echo "$(date '+%F %T') $*" >> "$QLOG"; }
if [ "$KIND" = cpu ]; then export CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 MKL_NUM_THREADS=4; fi
spent() { $PY - <<'PY'
import glob, json
PRICE = {'haiku-4-5': (1, 5), 'sonnet-4-6': (3, 15), 'opus-4-5': (5, 25), 'opus-4-6': (5, 25), 'sonnet-5-6': (2, 10), 'sonnet-5-5': (2, 10), 'sonnet-5': (2, 10)}
tot = 0.0
for f in glob.glob('/path/to/alpha-check/pools/csi300_*_nm_*/llm_usage.jsonl'):
    for l in open(f):
        r = json.loads(l); p = next((v for k, v in PRICE.items() if k in r['model']), (10, 50))
        tot += (r['input_tokens'] + r.get('cache_creation_input_tokens', 0)) * p[0] / 1e6 + r['output_tokens'] * p[1] / 1e6
print(f'{tot:.2f}')
PY
}
run_job() {  # tag model
  local tag=$1 model=$2 out=$ROOT/runs/$1
  [ -s "$out.fast_eval.json" ] && return
  local s=$(spent); if [ "$(echo "$s >= $CAP" | bc)" = 1 ]; then say "[$W] BUDGET reached ($s USD >= $CAP), not starting $tag"; return; fi
  mkdir "$ROOT/runs/locks/$tag" 2>/dev/null || return
  if [ "$KIND" = gpu ]; then   # wait until the GPU has room for one mining process (about 19 GB)
    while [ "$(nvidia-smi --query-gpu=memory.free --format=csv,noheader,nounits | head -1)" -lt 19500 ]; do sleep 120; done
  fi
  say "[$W] START $tag model=$model kind=$KIND spent_so_far=$s"
  if [ "$KIND" = cpu ]; then
    ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 36000 "$PY" train_new_work.py --instruments csi300 --cuda 9 --search_time 20 --log_freq 1 --skip_eval --naive \
        --train_start 2010-01-01 --max_length 40 --run_tag "$tag" > "$out.log" 2>&1 )
  else
    ( cd "$PROBE" && LLM_MODEL=$model PYTHONPATH=src timeout 36000 "$PY" train_new_work.py --instruments csi300 --cuda 0 --search_time 20 --log_freq 1 --skip_eval \
        --train_start 2010-01-01 --max_length 40 --run_tag "$tag" --embedding_model_name "$ROOT/models/Qwen3-Embedding-4B" > "$out.log" 2>&1 )
  fi
  say "[$W] MINED $tag exit=$? inserted=$(grep -c 'Inserted new expression' "$out.log") calls=$(wc -l < $PROBE/data/knowledge_logs/pool_50/$tag/llm_usage.jsonl 2>/dev/null)"
  local pool=$PROBE/data/knowledge_logs/pool_50/$tag/pool_20.json
  if [ ! -s "$pool" ]; then say "FAIL $tag produced no pool_20.json"; return; fi
  # evaluated with the test window extended to 2026-10-28: the test-period numbers are unchanged, the later period comes for free
  ( cd "$ROOT" && CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" eval/evaluate_pool.py "$pool" --instruments csi300 --qlib_path data/qlib/cn_data \
      --out "$out.fast_eval.json" --save_pred "$out.pred.pt" > "$out.fast_eval.log" 2>&1
    CUDA_VISIBLE_DEVICES= OMP_NUM_THREADS=4 PYTHONPATH=third_party/AlphaPROBE/src:eval "$PY" -W ignore eval/evaluate_pool.py "$pool" --instruments csi300 --qlib_path data/qlib/cn_data \
      --test_end 2026-10-28 --out "analysis/postcutoff/$tag.json" --save_pred "analysis/postcutoff/$tag.pred.pt" > "analysis/postcutoff/$tag.log" 2>&1
    "$PY" -W ignore eval/paper_backtest.py "$out.pred.pt" --qlib_path data/qlib/cn_data --out "$out.paper_backtest.json" > "$out.paper_backtest.log" 2>&1 )
  say "[$W] EVAL $tag $(tr -d '\n ' < "$out.fast_eval.json" 2>/dev/null | grep -o '"test":{"ic":[^,]*,"ic_std":[^,]*,"icir":[^,]*,"ric":[^,]*' )"
}
suffix=nm_paper_emb4b; [ "$KIND" = cpu ] && suffix=nm_naive
say "[$W] WORKER BEGIN (model queue, $KIND, cap $CAP USD): $*"
for r in 0 1 2; do for tm in "$@"; do run_job csi300_${tm%%:*}_${suffix}_r$r ${tm#*:}; done; done
say "[$W] WORKER END (model queue, $KIND), spent $(spent) USD"
