"""Why do pools from different models score differently? Per-factor and per-pool statistics.
Run: PYTHONPATH=third_party/AlphaPROBE/src:eval env/bin/python analysis/pool_diagnosis.py
"""
import glob, json, os, re, sys
import torch
from alphagen.data import expression as exp_module
from alphagen.data.tree import ExpressionParser
from alphagen.utils.correlation import batch_pearsonr
from alphagen_qlib.stock_data import StockData
from gan.utils.builder import exprs2tensor
import fast_eval as fe

ROOT = '/path/to/alpha-check'
POOLS = ROOT + '/pools'
def plain(e):
    return re.sub(r'(?<![\w.])\d+(?:\.\d+)?e-?\d+', lambda m: format(float(m.group()), '.12f').rstrip('0'), e)

INST = os.environ.get('INST', 'csi300'); QLIB = os.environ.get('QLIB', 'cn_data')   # INST=sp500 QLIB=us_data for the US pools
parser = ExpressionParser()
data = StockData(instrument=INST, start_time='2010-01-01', end_time='2025-06-30', qlib_path=ROOT + '/data/qlib/' + QLIB)
close = exp_module.Feature(exp_module.FeatureType.CLOSE)
y = exprs2tensor([exp_module.Ref(close, -20) / close - 1], data, normalize=False)[..., 0]
dates = [str(d)[:10] for d in data._dates[data.max_backtrack_days:data.max_backtrack_days + y.shape[0]]]
def idx(d): return next(i for i, x in enumerate(dates) if x >= d)
tr = slice(0, idx('2021-01-01') - 20)          # mining period (labels end before 2021)
te = slice(idx('2022-07-01'), len(dates))

IT = os.environ.get('POOL_IT', '20')      # which saved pool of a run: pool_<IT>.json (20 = final)
SUF = ('' if INST == 'csi300' else f'_{INST}') + ('' if IT == '20' else f'_it{IT}')
rows = []
for tag in sys.argv[1:] or sorted(os.path.basename(p) for p in glob.glob(POOLS + f'/{INST}_*')):
    f = f'{POOLS}/{tag}/pool_{IT}.json' if tag != f'{INST}_seed_only' else ROOT + '/analysis/seed_pool/pool_seed_w10.json'
    if not os.path.exists(f): continue
    strs = json.load(open(f))['exprs']
    fct = exprs2tensor([parser.parse(plain(e)) for e in strs], data, normalize=True)
    ric = torch.nan_to_num(fe.fast_factor_spearman(fct, y), nan=0.)          # [T, F]
    def stat(sl):
        m, s = ric[sl].mean(0), ric[sl].std(0)
        return m, m / s
    m_tr, ir_tr = stat(tr); m_te, ir_te = stat(te)
    # mean absolute pairwise correlation between factors, over a sample of test days
    days = list(range(te.start, te.stop, 10)); cs = []
    for d in days:
        x = torch.nan_to_num(fct[d]); x = x[:, x.std(0) > 0]
        c = torch.corrcoef(x.T).abs(); n = c.shape[0]
        cs.append(((c.sum() - n) / (n * (n - 1))).item())
    ntok = [len(re.findall(r'[A-Za-z_$]+|\d+\.?\d*', s)) for s in strs]
    wins = [int(w) for s in strs for w in re.findall(r',(\d+)\)', s)]
    usable_tr = ((m_tr.abs() > 0.015) & (ir_tr.abs() > 0.15)).sum().item()
    keep = ((m_tr.abs() > 0.015) & (ir_tr.abs() > 0.15))
    same_sign = (torch.sign(m_tr[keep]) == torch.sign(m_te[keep])).float().mean().item() if keep.any() else float('nan')
    rows.append(dict(tag=tag.replace(INST + '_', ''), n=len(strs), tok=sum(ntok) / len(ntok),
                     win=sum(wins) / max(len(wins), 1), vol=sum('$volume' in s for s in strs),
                     tr_absric=m_tr.abs().mean().item() * 100, te_absric=m_te.abs().mean().item() * 100,
                     tr_absir=ir_tr.abs().mean().item() * 100, te_absir=ir_te.abs().mean().item() * 100,
                     usable=usable_tr, same_sign=same_sign, corr=sum(cs) / len(cs),
                     decay=(m_te * torch.sign(m_tr)).mean().item() * 100))
    json.dump([dict(expr=s, tr_ric=a, te_ric=b, tr_ir=c, te_ir=d) for s, a, b, c, d in
               zip(strs, m_tr.tolist(), m_te.tolist(), ir_tr.tolist(), ir_te.tolist())],
              open(f'{ROOT}/analysis/factors_{tag}' + ('' if IT == '20' else f'_it{IT}') + '.json', 'w'), indent=1)
    r = rows[-1]; print(' '.join(f'{k}={v:.2f}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
json.dump(rows, open(ROOT + f'/analysis/pool_diagnosis{SUF}.json', 'w'), indent=1)
