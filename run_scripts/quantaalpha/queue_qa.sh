#!/bin/bash
# QuantaAlpha runs one after another (CPU). Stops if the first run ends with no backtested factor.
ROOT=/path/to/alpha-check
check() { $ROOT/env/bin/python -c "
import json,sys
d=json.load(open('$ROOT/third_party/QuantaAlpha/data/factorlib/all_factors_library_$1.json'))['factors']
n=sum(1 for v in d.values() if v.get('backtest_results'))
print(len(d),n); sys.exit(0 if n>0 else 1)" ; }
for job in "$@"; do
  tag=${job%%:*}; model=${job##*:}
  [ -s $ROOT/third_party/QuantaAlpha/data/factorlib/all_factors_library_$tag.json ] && continue
  $ROOT/qa_runs/run_qa.sh $tag $model configs/experiment_guide.yaml
  if ! r=$(check $tag 2>/dev/null); then echo "$(date '+%F %T') [QA] STOP queue: $tag has no backtested factor ($r)" >> $ROOT/runs/queue.log; exit 1; fi
  echo "$(date '+%F %T') [QA] OK $tag factors,with_backtest=$r" >> $ROOT/runs/queue.log
done
