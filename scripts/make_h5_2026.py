"""Price-volume file for re-computing QuantaAlpha / AlphaAgent factor values AFTER the test period.
Same code as scripts/make_quantaalpha_h5.py (including the official $return, grouped by date), end date 2026-12-11.
Writes qa_runs/data_full_2026/daily_pv.h5 (new folder; the mining files are not touched) and checks that the rows up to
2025-06-30 equal qa_runs/data_full/daily_pv.h5.   Run: env_qa/bin/python scripts/make_h5_2026.py"""
import qlib, pandas as pd, numpy as np
from qlib.data import D
ROOT = '/path/to/alpha-check'
qlib.init(provider_uri=ROOT + '/data/qlib/cn_data')
fields = ["$open", "$close", "$high", "$low", "$volume"]
data = D.features(D.instruments(), fields, start_time='2009-01-01', end_time='2026-12-11', freq="day").swaplevel().sort_index()
data["$return"] = data.groupby(level=0)["$close"].pct_change().fillna(0)   # level 0 = datetime, as in the official script
print(data.shape, data.index.get_level_values(0).min(), data.index.get_level_values(0).max())
data.to_hdf(ROOT + '/qa_runs/data_full_2026/daily_pv.h5', key="data")
old = pd.read_hdf(ROOT + '/qa_runs/data_full/daily_pv.h5', key='data')
new = data[data.index.get_level_values(0) <= '2025-06-30']
print('rows old/new up to 2025-06-30:', len(old), len(new), 'same index:', old.index.equals(new.index))
if old.index.equals(new.index):
    for c in old.columns:
        a, b = old[c].values, new[c].values; ok = (a == b) | (np.isnan(a) & np.isnan(b))
        print(c, 'differing rows:', int((~ok).sum()))
