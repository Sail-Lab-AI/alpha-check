"""Overview figure of the paper, laid out like a table: one row per finding.
Columns: what the re-evaluation varies | the finding | a small plot of the CSI300 data behind it | the AlphaCheck checks.
Run from alpha-mining/:  env/bin/python analysis/make_overview.py   -> paper/figures/overview.pdf (+ .png)
(Earlier designs: make_overview_v1.py, _v2.py, _v3.py.)"""
import json, os, re, sys, collections, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
import make_tables as T
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

R = T.R
BLUE, ORANGE, GREEN, INK, GREY, RULE = '#257de0', '#f47230', '#00a383', '#191919', '#666666', '#d9d9d9'
plt.rcParams.update({'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'font.size': 7.5, 'pdf.fonttype': 42})
MODELS = ['deepseek31', 'haiku55', 'opus55', 'fable52']
ic = lambda meth, mod: st.mean(T.col(('csi300', meth, mod), 'ic'))
SEED = json.load(open(R + 'analysis/seed_pool/seed_csi300.fast_eval.json'))['test']['ic'] * 100
ROWS = [('Runs and factor order', 'Noise is as large as reported gains', ['C3  Order-averaged score', 'C4  Run spread']),
        ('Amount of search', 'More search brings no consistent gain', ['C5  Course of the search']),
        ('Framework and model', 'The model matters less with a framework', ['C1  Seed reference', 'C2  Matched baseline', 'C8  Cost']),
        ('Pools and components', 'Frameworks constrain what is written', ['C7  Single factors']),
        ('Period', 'The period decides which side wins', ['C6  Later period'])]
W, H = 6.75, 2.6
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
XA, XF, XP, XC = 0.08, 1.52, 3.72, 5.32; PW = 1.42          # column starts (inches), plot width
top, foot = H - 0.36, 0.06; rh = (top - foot) / len(ROWS)
# column heads: a coloured bar per contribution, a grey label under it
for x0, x1, c, t, sub in ((XA, XF - 0.14, BLUE, '1  Re-evaluation', 'what is varied'), (XF, XC - 0.14, ORANGE, '2  Findings', 'on CSI300, with the data behind each'),
                          (XC, W - 0.08, GREEN, '3  AlphaCheck', 'checks derived from the finding')):
    ax.plot([x0, x1], [H - 0.04, H - 0.04], color=c, lw=2.2, solid_capstyle='butt')
    ax.text(x0, H - 0.16, t, fontsize=8.6, fontweight='bold', color=c, va='center')
    ax.text(x0, H - 0.29, sub, fontsize=6.8, color=GREY, va='center', style='italic')
ax.plot([XP + 0.06], [H - 0.29], 'o', color=BLUE, ms=3); ax.text(XP + 0.14, H - 0.29, 'naive loop', fontsize=6.8, color=GREY, va='center')
ax.plot([XP + 0.72], [H - 0.29], 'o', color=ORANGE, ms=3); ax.text(XP + 0.80, H - 0.29, 'framework', fontsize=6.8, color=GREY, va='center')
def mini(x, y, w, h):
    a = fig.add_axes([x / W, y / H, w / W, h / H]); a.set_xticks([]); a.set_yticks([]); a.patch.set_alpha(0)
    for s in a.spines.values(): s.set_visible(False)
    return a
plots = []
for i, (a, f, checks) in enumerate(ROWS):
    y = top - (i + 1) * rh; yc = y + rh / 2
    ax.plot([XA, W - 0.08], [y + rh, y + rh], color=RULE, lw=0.5)
    ax.text(XA, yc, a, fontsize=7.6, color=INK, va='center')
    ax.text(XF, yc, f'F{i + 1}', fontsize=7.8, fontweight='bold', color=ORANGE, va='center')
    ax.text(XF + 0.20, yc, f, fontsize=7.8, color=INK, va='center')
    plots.append(mini(XP, y + 0.05, PW, rh - 0.10))
    n = len(checks); ph = 0.118; g = 0.022; y0 = yc + (n * ph + (n - 1) * g) / 2
    for j, c in enumerate(checks):
        cy = y0 - (j + 1) * ph - j * g
        ax.add_patch(FancyBboxPatch((XC, cy), W - 0.08 - XC, ph, boxstyle='round,pad=0,rounding_size=0.05', fc='#e6f4ef', ec='none'))
        ax.text(XC + 0.06, cy + ph / 2 - 0.004, c[:2], fontsize=6.7, fontweight='bold', color=GREEN, va='center')
        ax.text(XC + 0.27, cy + ph / 2 - 0.004, c[4:], fontsize=6.7, color=INK, va='center')
ax.plot([XA, W - 0.08], [foot, foot], color=RULE, lw=0.5)
lab = dict(fontsize=6.2, color=GREY, va='center')
# F1: ranges of the two noise sources and of the gain that papers report (IC points)
p = plots[0]
for k, (name, lo, hi, c) in enumerate([('file order', 0.50, 0.82, '#9a9a9a'), ('new run', 0.48, 1.09, '#9a9a9a'), ('reported gain', 0.82, 0.96, INK)]):
    p.plot([lo, hi], [2 - k] * 2, color=c, lw=2.6, solid_capstyle='round'); p.text(1.22, 2 - k, name, ha='left', **lab)
p.set_xlim(0.35, 2.3); p.set_ylim(-0.7, 2.7)
# F2: fit to the mining period and test IC along the search, change from the seed pool (mean over models and methods)
p = plots[1]; d1 = collections.defaultdict(list); d20 = collections.defaultdict(list)
for fn, d in (('pool_diagnosis_it1.json', d1), ('pool_diagnosis.json', d20)):
    for r in json.load(open(R + 'analysis/' + fn)):
        mm = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+$', r['tag'])
        if mm: d[(mm[2], mm[1])].append(r['tr_absric'])
seed_mine = json.load(open(R + 'analysis/pool_diagnosis_itseed.json'))[0]['tr_absric']
cfgs = [(me, mo) for me in ('naive', 'paper_emb4b') for mo in MODELS]
mine = [seed_mine] + [st.mean(st.mean(d[c]) for c in cfgs) for d in (d1, d20)]
test = [SEED] + [st.mean(T.traj(me, mo)[0][k] for me, mo in cfgs) for k in range(5)]
nz = lambda v: [x - v[0] for x in v]
p.plot([0, 15, 300], nz(mine), color='#9a9a9a', lw=1.2, ls=(0, (3, 1.5))); p.plot([0, 15, 75, 150, 225, 300], nz(test), color=INK, lw=1.4)
p.text(312, nz(mine)[-1], 'mining period', ha='left', **lab); p.text(312, nz(test)[-1], 'test period', ha='left', **lab)
p.set_xlim(-8, 620); p.set_ylim(-0.6, max(nz(mine)) + 0.4)
# F3: test IC of the four models without and with the framework;  F4: expressions with volume per pool of 50
vol = collections.defaultdict(list)
for r in json.load(open(R + 'analysis/pool_diagnosis.json')):
    mm = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+$', r['tag'])
    if mm: vol[(mm[2], mm[1])].append(r['vol'])
for p, val, note, xl in ((plots[2], lambda me, m: ic(me, m), 'test IC', (3.0, 8.4)), (plots[3], lambda me, m: st.mean(vol[(me, m)]), 'volume factors', (14, 96))):
    for yv, meth, c in ((1, 'naive', BLUE), (0, 'paper_emb4b', ORANGE)):
        v = [val(meth, m) for m in MODELS]; p.plot([min(v), max(v)], [yv, yv], color=c, lw=2.2, alpha=0.25, solid_capstyle='round'); p.plot(v, [yv] * 4, 'o', color=c, ms=3.6, mec='white', mew=0.4)
    p.text(xl[0] + 0.60 * (xl[1] - xl[0]), 0.5, note, ha='left', **lab); p.set_xlim(*xl); p.set_ylim(-0.8, 1.8)
# F5: configuration means on the test period and on the 16 months after it
p = plots[4]; PC = json.load(open(R + 'analysis/postcutoff.json'))
later = lambda o: (o['T1']['ic'] * o['T1']['days'] + o['T2']['ic'] * o['T2']['days']) / (o['T1']['days'] + o['T2']['days'])
for meth, c in (('paper_emb4b', ORANGE), ('naive', BLUE)):
    for m in MODELS:
        v = [o for t, o in PC.items() if t.startswith(f'csi300_{m}_{meth}_r')]; hot = (meth, m) == ('naive', 'fable52')
        p.plot([0, 1], [st.mean(o['T0']['ic'] for o in v), st.mean(later(o) for o in v)], '-o', color=c, lw=1.5 if hot else 0.7, ms=3.2 if hot else 2.2, alpha=1 if hot else 0.45, zorder=3 if hot else 2)
p.plot([-0.1, 1.1], [0, 0], color=RULE, lw=0.5, zorder=0); p.text(-0.1, 4.6, 'test', ha='right', **lab); p.text(1.1, -1.1, '16 months after', ha='left', **lab)
p.set_xlim(-0.45, 2.0); p.set_ylim(-3.6, 6.8)
fig.savefig(R + 'paper/figures/overview.pdf'); fig.savefig(R + 'paper/figures/overview.png', dpi=220)
