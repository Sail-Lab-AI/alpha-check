"""Mean absolute rank IC of the single factors of each CSI300 pool by period (no combination model).
Mining 2010-2020; T0 = test period of the paper; T1 = 2025-07..2026-06; T2 = after the training cutoff, 2026-07..2026-10-28.
Run: CUDA_VISIBLE_DEVICES= PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python analysis/postcutoff_factors.py"""
import glob, json, os, re, sys
import torch
from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen_qlib.stock_data import StockData
from gan.utils.builder import exprs2tensor
import fast_eval as fe
ROOT = '/path/to/alpha-check'; POOLS = ROOT + '/pools'
def plain(e): return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)
parser = ExpressionParser()
data = StockData(instrument='csi300', start_time='2010-01-01', end_time='2026-10-28', qlib_path=ROOT + '/data/qlib/cn_data')
close = exp_module.Feature(exp_module.FeatureType.CLOSE)
y = exprs2tensor([exp_module.Ref(close, -20) / close - 1], data, normalize=False)[..., 0]
dates = [str(d)[:10] for d in data._dates[data.max_backtrack_days:data.max_backtrack_days + y.shape[0]]]
def idx(d): return next((i for i, x in enumerate(dates) if x >= d), len(dates))
SL = dict(mining=slice(0, idx('2021-01-01') - 20), T0=slice(idx('2022-07-01'), idx('2025-07-01')),
          T1=slice(idx('2025-07-01'), idx('2026-07-01')), T2=slice(idx('2026-07-01'), len(dates)))
tags = ['csi300_seed_only'] + sorted(os.path.basename(f)[:-len('.fast_eval.json')] for f in glob.glob(ROOT + '/runs/csi300_*_r*.fast_eval.json')
                                     if re.search(r'_(naive|paper_emb4b|nv-parent)_r\d+\.', f))
out = {}
for tag in tags:
    f = f'{POOLS}/{tag}/pool_20.json' if tag != 'csi300_seed_only' else ROOT + '/analysis/seed_pool/pool_seed_w10.json'
    strs = json.load(open(f))['exprs']
    fct = exprs2tensor([parser.parse(plain(e)) for e in strs], data, normalize=True)
    ric = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    m = {k: ric[s].mean(0) for k, s in SL.items()}; sg = torch.sign(m['mining'])
    out[tag] = {k: dict(absric=100 * v.abs().mean().item(), signed=100 * (v * sg).mean().item()) for k, v in m.items()}
    print(tag, ' '.join(f"{k} {v['absric']:.2f}/{v['signed']:.2f}" for k, v in out[tag].items()), flush=True)
    json.dump(out, open(ROOT + '/analysis/postcutoff_factors.json', 'w'), indent=1)
