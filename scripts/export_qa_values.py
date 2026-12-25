"""Export a QuantaAlpha factor library to one .npz of factor values for eval/evaluate_values.py.

Runs in the QuantaAlpha environment (it needs PyTables to read result.h5):
  env_qa/bin/python scripts/export_qa_values.py LIBRARY.json OUT.npz [instruments_file]
Keeps only the stocks listed in the instruments file (default: all CSI300 members, past and present).
"""
import json
import sys

import numpy as np
import pandas as pd

lib_path, out = sys.argv[1], sys.argv[2]
inst = sys.argv[3] if len(sys.argv) > 3 else '/path/to/alpha-check/data/qlib/cn_data/instruments/csi300.txt'
stocks = sorted({l.split()[0] for l in open(inst) if l.strip()})
lib = json.load(open(lib_path))['factors']
names, vals, skipped, dates = [], [], [], None
for v in lib.values():
    path = (v.get('cache_location') or {}).get('result_h5_path', '')
    try:
        s = pd.read_hdf(path)
        if isinstance(s, pd.DataFrame):
            s = s.iloc[:, 0]
        w = s[s.index.get_level_values('instrument').isin(stocks)].unstack(level='instrument').reindex(columns=stocks)
    except Exception as e:
        skipped.append([v.get('factor_name'), str(e)[:100]])
        continue
    if dates is None:
        dates = w.index
    names.append(v.get('factor_name'))
    vals.append(w.reindex(dates).values.astype(np.float32))
np.savez_compressed(out, values=np.stack(vals), names=np.array(names), stocks=np.array(stocks),
                    dates=np.array([str(d.date()) for d in dates]), skipped=json.dumps(skipped),
                    exprs=np.array([lib_v.get('factor_expression', '') for lib_v in lib.values() if lib_v.get('factor_name') in names][:len(names)]))
print(f'library {len(lib)}, exported {len(names)}, skipped {len(skipped)}: {skipped[:3]}')
