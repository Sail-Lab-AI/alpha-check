"""Build AlphaAgent's price-volume files (daily_pv.h5) from our own qlib A-share data.

Same columns and layout as third_party/AlphaAgent/alphaagent/scenarios/qlib/experiment/factor_data_template/generate.py,
with two differences: it starts in 2009 (the official script starts in 2015) and it STOPS at 2020-12-31,
so that nothing the mining loop computes or sees comes from after the mining period (2010-2020).
Writes aa_runs/data_full/daily_pv.h5 (all stocks) and aa_runs/data_debug/daily_pv.h5 (first 100 stocks).

$return: the official script computes it with groupby(level=0) AFTER swaplevel, i.e. grouped by DATE, so the value is the
change of close from the previous STOCK on the same day, not a daily return. Default here = same as the official script
(as was done for QuantaAlpha). Pass --fix_return to group by stock instead.

Run with the QuantaAlpha environment:
  env_qa/bin/python scripts/make_alphaagent_h5.py [--fix_return] [--end 2020-12-31]
"""
import argparse
import shutil

import qlib
from qlib.data import D

ROOT = '/path/to/alpha-check'
p = argparse.ArgumentParser()
p.add_argument('--fix_return', action='store_true')
p.add_argument('--start', default='2009-01-01')
p.add_argument('--end', default='2020-12-31')
p.add_argument('--out', default=ROOT + '/aa_runs')
args = p.parse_args()

qlib.init(provider_uri=ROOT + '/data/qlib/cn_data')
fields = ["$open", "$close", "$high", "$low", "$volume"]
data = D.features(D.instruments(), fields, start_time=args.start, end_time=args.end, freq="day").swaplevel().sort_index()
level = 'instrument' if args.fix_return else 0      # level 0 = datetime, as in the official script
data["$return"] = data.groupby(level=level)["$close"].pct_change().fillna(0)
print(data.shape, data.index.names, data.index.get_level_values(0).min(), data.index.get_level_values(0).max(), 'fix_return', args.fix_return)
data.to_hdf(args.out + '/data_full/daily_pv.h5', key="data")
some = data.reset_index()["instrument"].unique()[:100]
debug = data.swaplevel().loc[some].swaplevel().sort_index()
debug.to_hdf(args.out + '/data_debug/daily_pv.h5', key="data")
print('debug', debug.shape)
readme = ROOT + '/third_party/AlphaAgent/alphaagent/scenarios/qlib/experiment/factor_data_template/README.md'
shutil.copy(readme, args.out + '/data_full/README.md')
shutil.copy(readme, args.out + '/data_debug/README.md')
