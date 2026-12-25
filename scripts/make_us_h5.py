"""Price-volume files (daily_pv.h5) for QuantaAlpha and AlphaAgent from our qlib US data (S&P 500 members, past and present).
Same layout as scripts/make_quantaalpha_h5.py and scripts/make_alphaagent_h5.py: QuantaAlpha's file runs to 2025-06-30,
AlphaAgent's stops at 2020-12-31 (nothing the mining loop sees comes from after the mining period).
  env_qa/bin/python scripts/make_us_h5.py"""
import shutil
import qlib
from qlib.data import D
ROOT = '/path/to/alpha-check'
qlib.init(provider_uri=ROOT + '/data/qlib/us_data', region='us')
fields = ["$open", "$close", "$high", "$low", "$volume"]
for name, end in (('qa_runs', '2025-06-30'), ('aa_runs', '2020-12-31')):
    data = D.features(D.instruments('sp500'), fields, start_time='2009-01-01', end_time=end, freq="day").swaplevel().sort_index()
    data["$return"] = data.groupby(level=0)["$close"].pct_change().fillna(0)   # level 0 = datetime, as in the official scripts
    print(name, data.shape, data.index.names, data.index.get_level_values(0).min(), data.index.get_level_values(0).max(), data.index.get_level_values(1).nunique())
    data.to_hdf(f'{ROOT}/{name}/data_full_us/daily_pv.h5', key="data")
    some = data.reset_index()["instrument"].unique()[:100]
    data.swaplevel().loc[some].swaplevel().sort_index().to_hdf(f'{ROOT}/{name}/data_debug_us/daily_pv.h5', key="data")
    for d in ('data_full_us', 'data_debug_us'): shutil.copy(f'{ROOT}/{name}/data_full/README.md', f'{ROOT}/{name}/{d}/README.md')
