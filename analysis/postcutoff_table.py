"""Table 'after the test period' from analysis/postcutoff.json -> paper/tables/later.tex
T0 = test period of the paper; later = 2025-07-01..2026-10-28 (T1 and T2 of postcutoff.py, weighted by days).
  python3 analysis/postcutoff_table.py paper/tables"""
import json, re, sys, collections, statistics as st
d = json.load(open('analysis/postcutoff.json'))
def later(o, c='ic'): return (o['T1'][c] * o['T1']['days'] + o['T2'][c] * o['T2']['days']) / (o['T1']['days'] + o['T2']['days'])
g = collections.defaultdict(list)
for t, o in d.items():
    m = re.match(r'csi300_(\w+?)_(paper_emb4b|naive)_r\d+$', t)
    if m: g[(m[2], m[1])].append((o['T0']['ic'], later(o), o['T1']['ic'], o['T2']['ic']))
def f(x): return f'${x:.2f}$' if x < 0 else f'{x:.2f}'
def diff(a, b): return f'${st.mean(a)-st.mean(b):+.2f}$ & ${(st.mean(a)-st.mean(b))/(st.variance(a)/len(a)+st.variance(b)/len(b))**.5:+.1f}$'
L = []
for mod, name in (('deepseek31', 'DeepSeek V3.1'), ('haiku55', 'Haiku 5.5'), ('fable52', 'Fable 5.2'), ('opus55', 'Opus 5.5')):
    a, b = g[('paper_emb4b', mod)], g[('naive', mod)]
    cols = [f'{name}']
    for j in (0, 1):
        x, y = [v[j] for v in a], [v[j] for v in b]
        cols += [f(st.mean(x)), f(st.mean(y)), diff(x, y)]
    L.append(' & '.join(cols) + ' \\\\')
    print(name, 'T1 fw/naive %.2f %.2f  T2 %.2f %.2f' % tuple(st.mean(v[j] for v in z) for j in (2, 3) for z in (a, b)))
s = d['seed_csi300']; L.append('\\midrule'); L.append(f"Seed pool & \\multicolumn{{2}}{{c}}{{{f(s['T0']['ic'])}}} & & & \\multicolumn{{2}}{{c}}{{{f(later(s))}}} & & \\\\")
print('\n'.join(L))
if len(sys.argv) > 1: open(sys.argv[1] + '/later.tex', 'w').write('\n'.join(L) + '\n')
