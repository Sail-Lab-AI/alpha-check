#!/bin/bash
# Start one AlphaAgent mining run (official code, branch legacy-main, + patches/alphaagent_local.patch).
# Usage: aa_runs/run_aa.sh <tag> <model> <config.env> ["direction"]
#   tag        name of the run; everything it writes goes to aa_runs/results/<tag>/ and aa_runs/results/<tag>.log
#   model      used for both REASONING_MODEL (idea + factor agents) and CHAT_MODEL (debugging + feedback);
#              names starting with "claude" go through the Anthropic SDK (see alphaagent/oai/llm_utils.py)
#   config     shell file that sets ROUNDS (one round = 5 steps: propose, construct, calculate, backtest, feedback),
#              and optionally MAX_CALLS (hard stop on the number of model calls) and TIMEOUT_S
#   direction  optional initial market hypothesis; without it the first round starts with no direction
# Python environment: env_qa (shared with QuantaAlpha, nothing was installed into it for AlphaAgent).
ROOT=/path/to/alpha-check
AA=$ROOT/third_party/AlphaAgent
[ $# -ge 3 ] || { echo "usage: $0 <tag> <model> <config.env> [direction]"; exit 2; }
TAG=$1; MODEL=$2; CONF=$(readlink -f "$3")
[ -f "$CONF" ] || { echo "config $3 not found"; exit 2; }
ROUNDS=5; MAX_CALLS=0; TIMEOUT_S=36000
source "$CONF"
OUT=$ROOT/aa_runs/results/$TAG
[ -e "$OUT" ] && { echo "$OUT exists, choose a new tag"; exit 2; }   # a reused tag would reuse its pickle cache
mkdir -p "$OUT"
cd $AA
export PATH=$ROOT/env_qa/bin:$PATH PYTHONPATH=$AA
export OMP_NUM_THREADS=4 MKL_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 NUMEXPR_NUM_THREADS=4 LOKY_MAX_CPU_COUNT=4 CUDA_VISIBLE_DEVICES=
export REASONING_MODEL=$MODEL CHAT_MODEL=$MODEL                      # exported, so they win over anything in .env
export LLM_USAGE_LOG=$ROOT/aa_runs/results/${TAG}_llm_usage.jsonl LLM_MAX_CALLS=$MAX_CALLS
export LOG_TRACE_PATH=$OUT/log WORKSPACE_PATH=$OUT/workspace PICKLE_CACHE_FOLDER_PATH_STR=$OUT/pickle_cache
export FACTOR_MINING_TIMEOUT=$TIMEOUT_S
: > $LLM_USAGE_LOG
ARGS=(mine --step_n $((ROUNDS * 5)))
[ -n "$4" ] && ARGS+=(--direction "$4")
echo "$(date '+%F %T') [AA] START $TAG model=$MODEL config=$CONF rounds=$ROUNDS direction=${4:-none}" >> $ROOT/aa_runs/queue.log
python -c "from alphaagent.app.cli import app; app()" "${ARGS[@]}" > $ROOT/aa_runs/results/$TAG.log 2>&1
rc=$?
echo "$(date '+%F %T') [AA] END $TAG exit=$rc calls=$(wc -l < $LLM_USAGE_LOG) rounds_done=$(ls -d $OUT/log/__session__/*/4_feedback 2>/dev/null | wc -l)" >> $ROOT/aa_runs/queue.log
exit $rc
