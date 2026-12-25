"""Build QuantaAlpha's price-volume file (daily_pv.h5) from our own qlib A-share data.

Same columns and layout as third_party/QuantaAlpha/quantaalpha/factors/data_template/generate.py,
but from 2009-01-01 (the official script starts in 2015) so that mining can use 2010-2020,
the period AlphaPROBE mines on. Run with the QuantaAlpha environment:
  env_qa/bin/python scripts/make_quantaalpha_h5.py
"""
import qlib
from qlib.data import D

ROOT = '/path/to/alpha-check'
qlib.init(provider_uri=ROOT + '/data/qlib/cn_data')
fields = ["$open", "$close", "$high", "$low", "$volume"]
data = D.features(D.instruments(), fields, start_time='2009-01-01', end_time='2025-06-30', freq="day").swaplevel().sort_index()
data["$return"] = data.groupby(level=0)["$close"].pct_change().fillna(0)   # level 0 = datetime, as in the official script
print(data.shape, data.index.names, data.index.get_level_values(0).min(), data.index.get_level_values(0).max())
data.to_hdf(ROOT + '/qa_runs/data_full/daily_pv.h5', key="data")
some = data.reset_index()["instrument"].unique()[:100]
debug = data.swaplevel().loc[some].swaplevel().sort_index()
debug.to_hdf(ROOT + '/qa_runs/data_debug/daily_pv.h5', key="data")
print('debug', debug.shape)
