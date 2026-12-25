"""How much does the combined test IC depend on the order of the factors in the pool file?
The original integrator takes the first 15 factors that pass its thresholds, in pool order.
For each pool: test IC as saved, for 20 random orders, and when all passing factors are used.
v2: resumable, optional output name and tag regex, includes the seed pool.
Run: PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python analysis/order_sensitivity.py
"""
import argparse, glob, json, os, re, sys, statistics as st
import torch
from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen.utils.correlation import batch_pearsonr
from alphagen_qlib.stock_data import StockData
from alpha_knowledge.alpha_knowledge_trainer import get_tensor_metrics
from gan.utils.builder import exprs2tensor
import fast_eval as fe

ROOT = '/path/to/alpha-check'
INST = os.environ.get('INST', 'csi300')   # stock pool; pools are read from pool_50/<INST>_*
POOLS = ROOT + '/pools'
Q = ROOT + '/data/qlib/' + os.environ.get('QLIB', 'cn_data')
METRIC = os.environ.get('METRIC', 'ic')   # 'ric' for S&P 500, where the Pearson IC is unusable
def plain(e):
    return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)
args = argparse.Namespace(threshold_ric=0.015, threshold_ricir=0.15, n_factors=15, chunk_size=180,
                          label_days=20, linear_dep_tol=1e-10)
parser = ExpressionParser()
data_all = StockData(instrument=INST, start_time='2010-01-01', end_time='2025-06-30', qlib_path=Q)
nv = StockData(instrument=INST, start_time='2021-01-01', end_time='2022-06-30', qlib_path=Q).n_days
nt = StockData(instrument=INST, start_time='2022-07-01', end_time='2025-06-30', qlib_path=Q).n_days
close = exp_module.Feature(exp_module.FeatureType.CLOSE)
tgt = exprs2tensor([exp_module.Ref(close, -20) / close - 1], data_all, normalize=False)
y = tgt[..., 0]
start = len(y) - (nv + nt)

def test_ic(fct, ic_s, ric_s, a):
    pred, _ = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start, a, progress=False)
    m, _ = get_tensor_metrics(pred[nv:], tgt[start + nv:, :, 0], 0, a)
    return m[METRIC] * 100

OUT = ROOT + '/analysis/' + (sys.argv[1] if len(sys.argv) > 1 else 'order_sensitivity_v2.json')
FILT = sys.argv[2] if len(sys.argv) > 2 else '.'
out = json.load(open(OUT)) if os.path.exists(OUT) else []
done = {r['tag'] for r in out}
g = torch.Generator().manual_seed(0)
items = [(os.path.basename(d), d + '/pool_20.json') for d in sorted(glob.glob(POOLS + f'/{INST}_*'))] + [(f'{INST}_seed_only', ROOT + '/analysis/seed_pool/pool_seed_w10.json')]
for tag, pf in items:
    if not os.path.exists(pf) or not re.search(FILT, tag) or tag.replace(INST + '_', '') in done: continue
    strs = json.load(open(pf))['exprs']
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
    r = dict(tag=tag.replace(INST + '_', ''), saved_order=base, shuffled_mean=st.mean(sh), shuffled_sd=st.stdev(sh),
             shuffled_min=min(sh), shuffled_max=max(sh), all_factors=allf)
    out.append(r)
    print(' '.join(f'{k}={v:.2f}' if isinstance(v, float) else v.ljust(28) for k, v in r.items()), flush=True)
    json.dump(out, open(OUT, 'w'), indent=1)
