#!/bin/bash
# Start one QuantaAlpha mining run. Usage: qa_runs/run_qa.sh <tag> <model> <config.yaml> ["direction"]
ROOT=/path/to/alpha-check
cd $ROOT/third_party/QuantaAlpha
export PATH=$ROOT/env_qa/bin:$PATH EXPERIMENT_ID=$1 LLM_USAGE_LOG=$ROOT/qa_runs/results/$1_llm_usage.jsonl CONFIG_PATH=$3
export REASONING_MODEL=$2 CHAT_MODEL=$2
echo "$(date '+%F %T') [QA] START $1 model=$2 config=$3" >> $ROOT/runs/queue.log
timeout 36000 ./run.sh "${4:-Price-Volume Factor Mining}" "$1" > $ROOT/qa_runs/results/$1.log 2>&1
echo "$(date '+%F %T') [QA] END $1 exit=$? calls=$(wc -l < $LLM_USAGE_LOG) factors=$(grep -c factor_expression data/factorlib/all_factors_library_$1.json 2>/dev/null)" >> $ROOT/runs/queue.log
