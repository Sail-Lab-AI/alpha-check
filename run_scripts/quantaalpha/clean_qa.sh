#!/bin/bash
# Frees disk: a QuantaAlpha run leaves about 14 GB of caches (pickle_cache_<tag>, workspace_<tag>).
# Once a run's factor values are exported (results/<tag>.values.npz) and scored (runs/<tag>.fast_eval.json),
# the caches are no longer read by anything, so they are deleted. Loops while the QuantaAlpha queue is alive.
ROOT=/path/to/alpha-check; cd $ROOT/qa_runs
while :; do
  for d in results/pickle_cache_qa_*; do
    [ -d "$d" ] || continue
    t=${d#results/pickle_cache_}
    if [ -s results/$t.values.npz ] && [ -s $ROOT/runs/$t.fast_eval.json ] && [ -s $ROOT/runs/$t.paper_backtest.json ]; then
      rm -rf results/pickle_cache_$t results/workspace_$t
      echo "$(date '+%F %T') [QACLEAN] removed caches of $t" >> $ROOT/runs/queue.log
    fi
  done
  pgrep -f "queue_qa[.]sh" > /dev/null || pgrep -f "eval_qa[.]sh" > /dev/null || break
  sleep 300
done
