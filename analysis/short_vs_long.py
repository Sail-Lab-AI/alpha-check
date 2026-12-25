"""Several short searches against one long search, at the same number of model calls.
For each configuration with n finished CSI300 runs: take the pool saved after iteration j = 20 // n of
every run (n * j * 15 calls in all, at most 300), merge the pools (duplicates removed, no further
selection) and evaluate the merged pool like any other pool: test IC of the first 15 passing factors,
mean over 40 random orders. Compare with the shuffled IC of the single 300-call pools
(analysis/order_sensitivity_*.json). No model calls.
Run: CUDA_VISIBLE_DEVICES= PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python analysis/short_vs_long.py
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
OUT = ROOT + '/analysis/short_vs_long.json'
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

def test_ic(fct, ic_s, ric_s):
    pred, _ = fe.fast_adaptive_combination(fct, tgt, ic_s, ric_s, start, args, progress=False)
    m, _ = get_tensor_metrics(pred[nv:], tgt[start + nv:, :, 0], 0, args)
    return m['ic'] * 100

out = json.load(open(OUT)) if os.path.exists(OUT) else []
done = {r['config'] for r in out}
g = torch.Generator().manual_seed(0)
configs = [f'csi300_{m}_{k}' for k in ('naive', 'paper_emb4b') for m in ('deepseek31', 'haiku55', 'fable52', 'opus55')]
for cfg in configs:
    if cfg in done: continue
    tags = sorted(os.path.basename(f)[:-len('.fast_eval.json')] for f in glob.glob(f'{ROOT}/runs/{cfg}_r*.fast_eval.json'))
    n = len(tags); j = max(1, 20 // n)
    strs, seen = [], set()
    for t in tags:
        for e in json.load(open(f'{POOLS}/{t}/pool_{j}.json'))['exprs']:
            if e not in seen: seen.add(e); strs.append(e)
    fct = exprs2tensor([parser.parse(plain(e)) for e in strs], data_all, normalize=True)
    ic_s = torch.stack([torch.nan_to_num(batch_pearsonr(fct[..., i], y), nan=0.) for i in range(fct.shape[-1])], dim=-1)
    ric_s = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)
    sh = []
    for _ in range(40):
        p = torch.randperm(fct.shape[-1], generator=g).to(fct.device)
        sh.append(test_ic(fct[..., p], ic_s[:, p], ric_s[:, p]))
    r = dict(config=cfg, n_runs=n, iteration=j, calls=n * j * 15, n_factors=len(strs),
             shuffled_mean=st.mean(sh), shuffled_sd=st.stdev(sh), shuffled_se=st.stdev(sh) / 40 ** 0.5)
    out.append(r); print(r, flush=True)
    json.dump(out, open(OUT, 'w'), indent=1)
