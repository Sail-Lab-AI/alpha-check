"""Prints the audit results of reports/all_*/report.json in the layout of the paper's tables. Run from toolkit/: python reports/compare.py"""
import glob, json, os, re, statistics as st
def L(p):
    try: return json.load(open(p))
    except Exception: return None
f = lambda x, d=2: '  n/a' if x is None else f'{x:+.{d}f}'
print('C2/C3  cell | n | method | base | diff | t | shuf diff | shuf t | order sd m/b | run sd m/b | run sd shuffled m/b | passing/day m')
for p in sorted(glob.glob('reports/all_*/report.json')):
    R = L(p); C = R['checks']; n = os.path.basename(os.path.dirname(p))[4:]
    c2, c3, c4 = C['C2_matched_baseline'], C['C3_order_sensitivity'], C['C4_noise']
    pp = st.mean(r['passing_per_day'] for r in R['runs']['method'])
    print(f"{n:22s} {c2['n_method']}/{c2['n_baseline']} {c2['method_mean']:6.2f} {c2['baseline_mean']:6.2f} {f(c2['difference'])} {f(c2['welch_t'],1)} "
          f"{f(c3.get('difference_shuffled'))} {f(c3.get('welch_t_shuffled'),1)} | {f(c4['method'].get('order_sd'))} {f(c4['baseline'].get('order_sd'))} | "
          f"{f(c4['method']['run_sd'])} {f(c4['baseline']['run_sd'])} | {f(c4['method'].get('run_sd_shuffled'))} {f(c4['baseline'].get('run_sd_shuffled'))} | {pp:.1f} "
          f"seed {C['C1_seed_reference']['test']:.2f} warn={len(R['warnings'])} sec={R['seconds']:.0f}")
print('\nC5 course: cell group | 15 75 150 225 final | final-15')
for p in sorted(glob.glob('reports/all_*/report.json')):
    R = L(p); c = R['checks'].get('C5_course_of_search'); n = os.path.basename(os.path.dirname(p))[4:]
    if not c: continue
    for g in ('method', 'baseline'):
        if not c.get(g) or not c[g].get('course'): continue
        co = c[g]['course']; print(f"{n:22s} {g:8s} " + ' '.join(f"{k}:{v['test']:.2f}({v['n']})" for k, v in co.items()), {k: v for k, v in c[g].items() if k != 'course' and not isinstance(v, (dict, list))})
print('\nC6 later: cell | test m/b | later m/b | diff later | t | corr | seed later')
for p in sorted(glob.glob('reports/all_*/report.json')):
    R = L(p); c = R['checks'].get('C6_later_period'); n = os.path.basename(os.path.dirname(p))[4:]
    if not c: continue
    print(f"{n:22s} {c['method']['test_mean']:.2f} {c['baseline']['test_mean']:.2f} | {c['method']['later_mean']:+.2f} {c['baseline']['later_mean']:+.2f} | {f(c.get('difference_later'))} {f(c.get('welch_t_later'),1)} | {f(c.get('corr_test_later_across_runs'))} | {c.get('seed_pool',{}).get('later')} days {c['days']}")
print('\nC7 factors: cell group | tokens vol corr mining test usable | C8 calls in out usd')
for p in sorted(glob.glob('reports/all_*/report.json')):
    R = L(p); c = R['checks']['C7_factor_level']; c8 = R['checks'].get('C8_cost') or {}; n = os.path.basename(os.path.dirname(p))[4:]
    for g in ('method', 'baseline'):
        x = c[g]; y = c8.get(g) or {}
        print(f"{n:22s} {g:8s} " + ' '.join(f"{k}={x[k]:.2f}" for k in ('tokens', 'with_volume', 'mean_abs_corr', 'mining_abs_ric', 'test_abs_ric', 'usable_on_mining') if isinstance(x.get(k), (int, float))),
              '|', ' '.join(f"{k}={y[k]:.2f}" for k in ('calls', 'input_tokens', 'output_tokens', 'usd') if isinstance(y.get(k), (int, float))))
print('\nwarnings')
for p in sorted(glob.glob('reports/all_*/report.json')):
    R = L(p); print(os.path.basename(os.path.dirname(p))[4:], R['warnings'])
