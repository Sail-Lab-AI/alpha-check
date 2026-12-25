"""Overview figure of the paper: the three contributions, row by row, with a small plot of real data for each finding
in place of text. Left: what the re-evaluation varies. Middle: the finding. Right: the AlphaCheck checks derived from it.
Run from alpha-mining/:  env/bin/python analysis/make_overview.py   -> paper/figures/overview.pdf (+ .png)
(Text-only designs: make_overview_v1.py, make_overview_v2.py.)"""
import json, os, re, sys, collections, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
import make_tables as T
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

R = T.R
BLUE, ORANGE, AQUA, INK, GREY, PALE = '#257de0', '#f47230', '#00a383', '#191919', '#777777', '#f4f5f7'
plt.rcParams.update({'font.size': 6.3, 'font.family': 'serif', 'pdf.fonttype': 42})
MODELS = ['deepseek31', 'haiku55', 'opus55', 'fable52']
ic = lambda meth, mod: st.mean(T.col(('csi300', meth, mod), 'ic'))
SEED = json.load(open(R + 'analysis/seed_pool/seed_csi300.fast_eval.json'))['test']['ic'] * 100
ROWS = [('Runs,\nfactor order', 'F1  Noise is as large as reported gains', [('C3', 'Order-averaged score'), ('C4', 'Run spread')]),
        ('Amount\nof search', 'F2  Search after 15 calls adds nothing', [('C5', 'Course of the search')]),
        ('Framework\n× model', 'F3  Frameworks compress model differences', [('C1', 'Seed reference'), ('C2', 'Matched baseline'), ('C8', 'Cost')]),
        ('Pools,\ncomponents', 'F4  They constrain what is written', [('C7', 'Single factors')]),
        ('Period', 'F5  The period decides which side wins', [('C6', 'Later period')])]
W, H = 6.75, 2.62
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
def box(x, y, w, h, fc, ec, lw=0.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.04', fc=fc, ec=ec, lw=lw))
def arrow(x0, y0, x1, y1, c=GREY):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=6, lw=0.7, color=c, shrinkA=0, shrinkB=0))
def mini(x, y, w, h):          # small axes inside the finding box, in inches
    a = fig.add_axes([x / W, y / H, w / W, h / H]); a.set_xticks([]); a.set_yticks([]); a.patch.set_alpha(0)
    for s in a.spines.values(): s.set_visible(False)
    return a
X = [0.06, 1.20, 5.06]; CW = [0.96, 3.68, 1.63]
top, foot = H - 0.30, 0.34
for x, (t, c) in zip(X, [('1 Re-evaluation', BLUE), ('2 Findings', ORANGE), ('3 AlphaCheck', AQUA)]):
    ax.text(x + 0.02, H - 0.14, t, fontsize=7.4, fontweight='bold', color=c, va='center')
ax.text(X[0] + 0.02, H - 0.265, 'what is varied', fontsize=5.8, color=GREY, va='center', style='italic')
ax.text(X[1] + 0.02, H - 0.265, 'what it shows (CSI300; blue: naive loop, orange: framework)', fontsize=5.8, color=GREY, va='center', style='italic')
ax.text(X[2] + 0.02, H - 0.265, 'the checks derived from it', fontsize=5.8, color=GREY, va='center', style='italic')
rh = (top - foot) / len(ROWS); gap = 0.06; PW = 1.32     # width of the plot area inside a finding box
plots = []
for i, (a, f, checks) in enumerate(ROWS):
    y = top - (i + 1) * rh + gap / 2; h = rh - gap; yc = y + h / 2
    box(X[0], y, CW[0], h, PALE, BLUE); ax.text(X[0] + CW[0] / 2, yc, a, fontsize=6.8, fontweight='bold', color=INK, va='center', ha='center', linespacing=1.1)
    box(X[1], y, CW[1], h, '#fff7f2', ORANGE); ax.text(X[1] + 0.08, yc, f, fontsize=6.6, fontweight='bold', color=INK, va='center')
    arrow(X[0] + CW[0] + 0.02, yc, X[1] - 0.02, yc)
    plots.append(mini(X[1] + CW[1] - PW - 0.06, y + 0.035, PW, h - 0.07))
    n = len(checks); ch = (h - 0.025 * (n - 1)) / n
    for j, (cid, cname) in enumerate(checks):
        cy = y + h - (j + 1) * ch - j * 0.025
        box(X[2], cy, CW[2], ch, '#eefaf6', AQUA)
        ax.text(X[2] + 0.07, cy + ch / 2, cid, fontsize=6.4, fontweight='bold', color=AQUA, va='center')
        ax.text(X[2] + 0.30, cy + ch / 2, cname, fontsize=6.2, color=INK, va='center')
        arrow(X[1] + CW[1] + 0.02, yc, X[2] - 0.02, cy + ch / 2, c=AQUA)
lab = dict(fontsize=5.4, color=GREY, va='center')
# F1: ranges of the two noise sources and of the gain that papers report (IC points)
p = plots[0]; ns = {r[0].split()[0]: r[1:] for r in T.noise_rows()} if hasattr(T, 'noise_rows') else None
rows = [('file order', 0.50, 0.82, GREY), ('new run', 0.48, 1.09, GREY), ('reported gain', 0.82, 0.96, INK)]
for k, (name, lo, hi, c) in enumerate(rows):
    p.plot([lo, hi], [2 - k] * 2, color=c, lw=3.2, solid_capstyle='round'); p.text(1.2, 2 - k, name, ha='left', **lab)
p.set_xlim(0.3, 2.2); p.set_ylim(-0.6, 2.6)
# F2: fit to the mining period and test IC along the search (mean over models and both methods)
p = plots[1]; d1 = collections.defaultdict(list); d20 = collections.defaultdict(list)
for fn, d in (('pool_diagnosis_it1.json', d1), ('pool_diagnosis.json', d20)):
    for r in json.load(open(R + 'analysis/' + fn)):
        mm = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+$', r['tag'])
        if mm: d[(mm[2], mm[1])].append(r['tr_absric'])
seed_mine = json.load(open(R + 'analysis/pool_diagnosis_itseed.json'))[0]['tr_absric']
cfgs = [(me, mo) for me in ('naive', 'paper_emb4b') for mo in MODELS]
mine = [seed_mine] + [st.mean(st.mean(d[c]) for c in cfgs) for d in (d1, d20)]
test = [SEED] + [st.mean(T.traj(me, mo)[0][k] for me, mo in cfgs) for k in range(5)]
nz = lambda v: [(x - v[0]) for x in v]
p.plot([0, 15, 300], nz(mine), color=GREY, lw=1.1, ls=(0, (3, 1.5))); p.plot([0, 15, 75, 150, 225, 300], nz(test), color=INK, lw=1.3)
p.axvline(15, color='#cccccc', lw=0.5, zorder=0)
p.text(310, nz(mine)[-1], 'mining period', ha='left', **lab); p.text(310, nz(test)[-1], 'test period', ha='left', **lab); p.text(15, -0.75, '15 calls', ha='center', **lab)
p.set_xlim(-10, 560); p.set_ylim(-1.1, max(nz(mine)) + 0.3)
# F3: test IC of the four models without and with the framework
p = plots[2]
for yv, meth, c, name in ((1, 'naive', BLUE, 'naive loop'), (0, 'paper_emb4b', ORANGE, 'framework')):
    v = [ic(meth, m) for m in MODELS]; p.plot([min(v), max(v)], [yv, yv], color=c, lw=0.8, alpha=0.6); p.plot(v, [yv] * 4, 'o', color=c, ms=3.4)
    p.text(6.1, yv, name, ha='left', **lab)
p.set_xlim(3.0, 7.6); p.set_ylim(-0.7, 1.7)
# F4: expressions with volume (of 50) in the pools of the four models
p = plots[3]; vol = collections.defaultdict(list)
for r in json.load(open(R + 'analysis/pool_diagnosis.json')):
    mm = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+$', r['tag'])
    if mm: vol[(mm[2], mm[1])].append(r['vol'])
for yv, meth, c in ((1, 'naive', BLUE), (0, 'paper_emb4b', ORANGE)):
    v = [st.mean(vol[(meth, m)]) for m in MODELS]; p.plot([min(v), max(v)], [yv, yv], color=c, lw=0.8, alpha=0.6); p.plot(v, [yv] * 4, 'o', color=c, ms=3.4)
p.text(56, 0.5, 'volume factors\nper pool of 50', ha='left', linespacing=1.05, **lab); p.set_xlim(12, 95); p.set_ylim(-0.7, 1.7)
# F5: configuration means on the test period and on the 16 months after it
p = plots[4]; PC = json.load(open(R + 'analysis/postcutoff.json'))
later = lambda o: (o['T1']['ic'] * o['T1']['days'] + o['T2']['ic'] * o['T2']['days']) / (o['T1']['days'] + o['T2']['days'])
for meth, c in (('naive', BLUE), ('paper_emb4b', ORANGE)):
    for m in MODELS:
        v = [o for t, o in PC.items() if t.startswith(f'csi300_{m}_{meth}_r')]
        p.plot([0, 1], [st.mean(o['T0']['ic'] for o in v), st.mean(later(o) for o in v)], '-o', color=c, lw=0.8, ms=2.6, alpha=0.9)
p.axhline(0, color='#cccccc', lw=0.5, zorder=0); p.text(-0.12, 4.6, 'test period', ha='right', **lab); p.text(1.12, -1.0, '16 months after', ha='left', **lab)
p.set_xlim(-1.5, 3.2); p.set_ylim(-3.4, 6.6)
box(X[0], 0.05, W - 0.12, 0.22, INK, INK)
ax.text(W / 2, 0.16, 'More prior than optimizer: a framework reduces the role of the model, not the risk of the period', color='white', fontsize=6.6, ha='center', va='center')
fig.savefig(R + 'paper/figures/overview.pdf'); fig.savefig(R + 'paper/figures/overview.png', dpi=220)
