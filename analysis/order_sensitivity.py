"""How much does the combined test IC depend on the order of the factors in the pool file?
The original integrator takes the first 15 factors that pass its thresholds, in pool order.
For each pool: test IC as saved, for 20 random orders, and when all passing factors are used.
Run: PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python analysis/order_sensitivity.py
"""
import argparse, glob, json, os, re, statistics as st
import torch
from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen.utils.correlation import batch_pearsonr
from alphagen_qlib.stock_data import StockData
from alpha_knowledge.alpha_knowledge_trainer import get_tensor_metrics
from gan.utils.builder import exprs2tensor
import fast_eval as fe

ROOT = '/path/to/alpha-check'
POOLS = ROOT + '/pools'
Q = ROOT + '/data/qlib/cn_data'
def plain(e):
    return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)
args = argparse.Namespace(threshold_ric=0.015, threshold_ricir=0.15, n_factors=15, chunk_size=180,
                          label_days=20, linear_dep_tol=1e-10)
parser = ExpressionParser()
data_all = StockData(instrument='csi300', start_time='2010-01-01', end_time='2025-06-30', qlib_path=Q)
nv = StockData(instrument='csi300', start_time='2021-01-01', end_time='2022-06-30', qlib_path=Q).n_days
nt = StockData(instrument='csi300', start_time='2022-07-01', end_time='2025-06-30', qlib_path=Q).n_days
close = exp_module.Feature(exp_module.FeatureType.CLOSE)
tgt = exprs2tensor([exp_module.Ref(close, -20) / close - 1], data_all, normalize=False)
y = tgt[..., 0]
start = len(y) - (nv + nt)

def test_ic(fct, ic_s, ric_s, a):
    pred, _ = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start, a, progress=False)
    m, _ = get_tensor_metrics(pred[nv:], tgt[start + nv:, :, 0], 0, a)
    return m['ic'] * 100

out = []
g = torch.Generator().manual_seed(0)
for d in sorted(glob.glob(POOLS + '/csi300_*')):
    tag = os.path.basename(d)
    if not os.path.exists(d + '/pool_20.json'): continue
    strs = json.load(open(d + '/pool_20.json'))['exprs']
    fct = exprs2tensor([parser.parse(plain(e)) for e in strs], data_all, normalize=True)
    ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(fct[..., i], y), nan=0.) for i in range(fct.shape[-1])], dim=-1)
    ric_s = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    base = test_ic(fct, ic_s, ric_s, args)
    sh = []
    for _ in range(20):
        p = torch.randperm(fct.shape[-1], generator=g).to(fct.device)
        sh.append(test_ic(fct[..., p], ic_s[:, p], ric_s[:, p], args))
    a_all = argparse.Namespace(**{**vars(args), 'n_factors': 50})
    allf = test_ic(fct, ic_s, ric_s, a_all)
    r = dict(tag=tag.replace('csi300_', ''), saved_order=base, shuffled_mean=st.mean(sh), shuffled_sd=st.stdev(sh),
             shuffled_min=min(sh), shuffled_max=max(sh), all_factors=allf)
    out.append(r)
    print(' '.join(f'{k}={v:.2f}' if isinstance(v, float) else v.ljust(28) for k, v in r.items()), flush=True)
    json.dump(out, open(ROOT + '/analysis/order_sensitivity.json', 'w'), indent=1)
