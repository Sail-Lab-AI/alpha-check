"""Why Alpha158 scores lower in file order than in random orders: which factors the evaluator uses.
Run from toolkit/: ALPHAPROBE_SRC=... ../env/bin/python ../analysis/alpha158_order.py"""
import json, collections, re, sys
import numpy as np, torch
sys.path.insert(0, '.')
from alphacheck.engine import Market
man = json.load(open('examples/external_alpha158_csi300.json'))
mk = Market(man['market'], man['qlib_path'].replace('../../', '../'), man['periods'], label_days=20, n_factors=15)
pool = mk.load('../analysis/external/alpha158_csi300.values.npz')
mk._prepare(pool)
te = mk.seg['test']; sl = slice(te.start - mk.start_day, te.stop - mk.start_day)
P = pool.passing[sl]; names = pool.names
fam = lambda n: re.sub(r'\d+$', '', n)
ric_te = pool.ric_s[te].mean(0).cpu().numpy(); ric_mi = pool.ric_s[mk.mining].mean(0).cpu().numpy()
signed = 100 * ric_te * np.sign(ric_mi)          # test rank IC with the sign of the mining period
used = collections.Counter(); passing = collections.Counter()
for g in P:
    for i in g[:15]: used[i] += 1
    for i in g: passing[i] += 1
n = len(P)
U = [i for i, c in used.most_common() if c > n / 2]; A = [i for i, c in passing.most_common() if c > n / 2]; rest = [i for i in A if i not in U]
out = dict(days=n, used_most_days=[names[i] for i in sorted(U)], used_families=dict(collections.Counter(fam(names[i]) for i in U)),
           other_passing=[names[i] for i in sorted(rest)], other_families=dict(collections.Counter(fam(names[i]) for i in rest)),
           position_of_used=[int(i) for i in sorted(U)], position_of_other=[int(i) for i in sorted(rest)],
           mean_signed_test_ric_used=float(np.mean(signed[U])), mean_signed_test_ric_other=float(np.mean(signed[rest])),
           mean_abs_mining_ric_used=float(100 * np.abs(ric_mi[U]).mean()), mean_abs_mining_ric_other=float(100 * np.abs(ric_mi[rest]).mean()))
# correlation among the used and among the others (test days, every 10th)
def mcorr(idx):
    cs = []
    for d in range(te.start, te.stop, 10):
        x = torch.nan_to_num(pool.fct[d][:, idx]); x = x[:, x.std(0) > 0]
        c = torch.corrcoef(x.T).abs(); k = c.shape[0]
        cs.append(((c.sum() - k) / (k * k - k)).item())
    return float(np.mean(cs))
out['mean_abs_corr_used'] = mcorr(U); out['mean_abs_corr_other'] = mcorr(rest)
json.dump(out, open('../analysis/alpha158_order.json', 'w'), indent=1); print(json.dumps(out, indent=1))
