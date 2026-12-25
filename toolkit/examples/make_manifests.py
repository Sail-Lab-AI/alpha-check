"""Writes one manifest per cell of the paper from the run tags on disk (paths relative to this folder).
Run from toolkit/examples:  python make_manifests.py"""
import glob, json, os, re
ROOT = '../..'; P = ROOT + '/pools'
PRICES = {'claude-fable-5-2': [8, 40], 'claude-opus-5-5': [4, 20], 'claude-haiku-5-5': [0.10, 0.50], 'deepseek/deepseek-chat-v3.1': [0.25, 0.95]}
PER = dict(mining_start='2010-01-01', valid_start='2021-01-01', valid_end='2022-06-30', test_start='2022-07-01', test_end='2025-06-30')
MK = {'csi300': ('cn_data', 'ic', True), 'csi500': ('cn_data', 'ic', False), 'sp500': ('us_data', 'ric', True)}
NAME = {'deepseek31': 'DeepSeek V3.1', 'haiku55': 'Haiku 5.5', 'fable52': 'Fable 5.2', 'opus55': 'Opus 5.5'}
skipped = []
def expr_runs(tag_glob):
    out = []
    for d in sorted(glob.glob(f'{P}/{tag_glob}'), key=lambda x: int(re.search(r'_r(\d+)$', x)[1])):
        if not os.path.exists(d + '/pool_20.json'): skipped.append(os.path.basename(d)); continue
        r = dict(pool=d + '/pool_20.json', snapshots={str(15 * k): f'{d}/pool_{k}.json' for k in (1, 5, 10, 15) if os.path.exists(f'{d}/pool_{k}.json')})
        if os.path.exists(d + '/llm_usage.jsonl'): r['usage'] = d + '/llm_usage.jsonl'
        out.append(r)
    return out
def base(market, later):
    q, metric, _ = MK[market]; per = dict(PER)
    if later: per['later_end'] = '2026-10-28'
    return dict(market=market, qlib_path=f'{ROOT}/data/qlib/{q}', metric=metric, label_days=20, order_shuffles=20, seed=0, periods=per,
                seed_pool=ROOT + '/analysis/seed_pool/pool_seed_w10.json', prices=PRICES)
n = 0
for market, mods in (('csi300', ['deepseek31', 'haiku55', 'fable52', 'opus55']), ('csi500', ['haiku55', 'fable52', 'opus55']), ('sp500', ['haiku55', 'fable52', 'opus55'])):
    for mod in mods:
        m = base(market, MK[market][2])
        m['method'] = dict(name=f'AlphaPROBE, {NAME[mod]}', runs=expr_runs(f'{market}_{mod}_paper_emb4b_r*'))
        m['baseline'] = dict(name=f'Naive loop, {NAME[mod]}', runs=expr_runs(f'{market}_{mod}_naive_r*'))
        json.dump(m, open(f'all_{market}_{mod}.json', 'w'), indent=1); n += 1
for fw, folder, lab in (('qa', 'qa_runs', 'QuantaAlpha'), ('aa', 'aa_runs', 'AlphaAgent')):
    for mod in ('haiku55', 'fable52', 'opus55'):
        m = base('csi300', False)
        m['method'] = dict(name=f'{lab}, {NAME[mod]}', runs=[dict(pool=f'{ROOT}/{folder}/results/{fw}_csi300_{mod}_h20_r{k}.values.npz') for k in range(3)])
        m['baseline'] = dict(name=f'Naive loop, {NAME[mod]}', order_shuffles=0, backtest=False, runs=[dict(pool=r['pool']) for r in expr_runs(f'csi300_{mod}_naive_r*')])   # baseline order check: see all_csi300_<model>
        json.dump(m, open(f'all_csi300_{fw}_{mod}.json', 'w'), indent=1); n += 1
print(n, 'manifests; runs without a final pool (skipped):', sorted(set(skipped)))
