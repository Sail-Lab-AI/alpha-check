"""Export the 158 factors of qlib's Alpha158 feature set as one .npz of factor values for alphacheck.

Alpha158 is a hand-designed, public set that alpha-mining papers use as a baseline. It is not written in the
operator language of AlphaPROBE, so it enters alphacheck as factor values, like the factors of QuantaAlpha.

  env/bin/python scripts/export_alpha158_values.py OUT.npz [--qlib data/qlib/cn_data] [--market csi300]
      [--start 2009-01-01] [--end 2026-12-11]
Keeps the stocks of the instruments file of the market (all members, past and present).
"""
import argparse, json
import numpy as np
import qlib
from qlib.data import D
from qlib.contrib.data.loader import Alpha158DL

p = argparse.ArgumentParser()
p.add_argument('out'); p.add_argument('--qlib', default='data/qlib/cn_data'); p.add_argument('--market', default='csi300')
p.add_argument('--start', default='2009-01-01'); p.add_argument('--end', default='2026-12-11')
a = p.parse_args()
qlib.init(provider_uri=a.qlib, region='cn')
fields, names = Alpha158DL.get_feature_config()
stocks = sorted({l.split('\t')[0] for l in open(f'{a.qlib}/instruments/{a.market}.txt') if l.strip()})
df = D.features(stocks, fields, start_time=a.start, end_time=a.end, freq='day')
df.columns = names
dates = df.index.get_level_values('datetime').unique().sort_values()
stocks = sorted(df.index.get_level_values('instrument').unique())
vals = np.full((len(names), len(dates), len(stocks)), np.nan, dtype=np.float32)
for k, n in enumerate(names):
    w = df[n].unstack('instrument').reindex(index=dates, columns=stocks)
    vals[k] = w.values.astype(np.float32)
np.savez_compressed(a.out, values=vals, names=np.array(names), exprs=np.array(fields),
                    dates=np.array([d.strftime('%Y-%m-%d') for d in dates]), stocks=np.array(stocks), skipped=json.dumps([]))
print(vals.shape, dates[0].date(), dates[-1].date(), 'finite share', float(np.isfinite(vals).mean()))
