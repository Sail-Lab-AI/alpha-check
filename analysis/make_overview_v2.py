"""Overview figure of the paper: the three contributions and how they correspond, row by row.
Left: what the re-evaluation varies. Middle: the finding it gives. Right: the AlphaCheck check derived from that finding.
Run from alpha-mining/:  env/bin/python analysis/make_overview.py   -> paper/figures/overview.pdf (+ .png)
The texts are written by hand; change ROWS when a result changes. (Earlier design: make_overview_v1.py.)"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BLUE, ORANGE, AQUA, INK, GREY, PALE = '#257de0', '#f47230', '#00a383', '#191919', '#666666', '#f4f5f7'
plt.rcParams.update({'font.size': 6.3, 'font.family': 'serif', 'pdf.fonttype': 42})
ROWS = [  # (what is varied, detail), (finding, numbers), [checks]
    (('Runs and factor order', 'repeated runs; 20 random orders\nof each pool file (RQ5)'),
     ('F1  Noise is as large as reported gains', 'file order: s.d. 0.5 to 0.8 IC points,\nas much as a new run'),
     [('C3', 'Order-averaged score'), ('C4', 'Run spread')]),
    (('Amount of search', 'pool after 15, 75, 150, 225\nand 300 calls (RQ2)'),
     ('F2  Search after 15 calls adds nothing', 'out of sample; it raises the fit to the\nmining period only'),
     [('C5', 'Course of the search')]),
    (('Framework and model', 'three frameworks and a naive loop,\nfour models, equal calls (RQ1)'),
     ('F3  A framework compresses model differences', 's.d. between models 1.2 without it, 0.5 with it;\nsame on the following 16 months'),
     [('C1', 'Seed reference'), ('C2', 'Matched naive baseline'), ('C8', 'Cost')]),
    (('Pools and components', 'what the pools contain; one shared\ncomponent added at a time (RQ3, RQ4)'),
     ('F4  It does so by constraining what is written', 'framework pools look alike for every model;\none random parent has the same effect'),
     [('C7', 'Single factors on both periods')]),
    (('Period', '16 months after the test period,\npartly after the training cutoff (RQ5)'),
     ('F5  Which side wins is decided by the period', 'test period: framework helps weak models, not\nstrong ones; reversed after it, nothing above zero'),
     [('C6', 'Later period')]),
]
W, H = 6.75, 2.62
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
def box(x, y, w, h, fc, ec, lw=0.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.04', fc=fc, ec=ec, lw=lw))
def arrow(x0, y0, x1, y1, c=GREY):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=6, lw=0.7, color=c, shrinkA=0, shrinkB=0))
X = [0.06, 2.20, 4.95]; CW = [1.90, 2.42, 1.74]      # three columns
top, foot = H - 0.30, 0.36
heads = [('Contribution 1: re-evaluation', 'what is varied, everything else shared', BLUE),
         ('Contribution 2: findings', 'what the variation shows (CSI300)', ORANGE),
         ('Contribution 3: AlphaCheck', 'the check derived from the finding', AQUA)]
for x, w, (t, sub, c) in zip(X, CW, heads):
    ax.text(x + 0.02, H - 0.10, t, fontsize=7.4, fontweight='bold', color=c, va='center')
    ax.text(x + 0.02, H - 0.225, sub, fontsize=6, color=GREY, va='center', style='italic')
rh = (top - foot) / len(ROWS); gap = 0.06
for i, ((a, ad), (f, fd), checks) in enumerate(ROWS):
    y = top - (i + 1) * rh + gap / 2; h = rh - gap; yc = y + h / 2
    box(X[0], y, CW[0], h, PALE, BLUE)
    ax.text(X[0] + 0.07, y + h - 0.085, a, fontsize=6.8, fontweight='bold', color=INK, va='center')
    ax.text(X[0] + 0.07, y + h / 2 - 0.075, ad, fontsize=5.7, color=GREY, va='center', linespacing=1.15)
    box(X[1], y, CW[1], h, '#fff4ee', ORANGE)
    ax.text(X[1] + 0.07, y + h - 0.085, f, fontsize=6.3, fontweight='bold', color=INK, va='center')
    ax.text(X[1] + 0.07, y + h / 2 - 0.075, fd, fontsize=5.7, color=GREY, va='center', linespacing=1.15)
    arrow(X[0] + CW[0] + 0.02, yc, X[1] - 0.02, yc)
    n = len(checks); ch = (h - 0.03 * (n - 1)) / n
    for j, (cid, cname) in enumerate(checks):
        cy = y + h - (j + 1) * ch - j * 0.03
        box(X[2], cy, CW[2], ch, '#eefaf6', AQUA)
        ax.text(X[2] + 0.07, cy + ch / 2, cid, fontsize=6.6, fontweight='bold', color=AQUA, va='center')
        ax.text(X[2] + 0.30, cy + ch / 2, cname, fontsize=6.3, color=INK, va='center')
        arrow(X[1] + CW[1] + 0.02, yc, X[2] - 0.02, cy + ch / 2, c=AQUA)
box(X[0], 0.05, W - 0.12, 0.24, INK, INK)
ax.text(W / 2, 0.17, 'A framework is a prior, not an optimizer: '
        'it narrows what is written, which reduces the role of the model, not the risk of the period', color='white', fontsize=6.6, ha='center', va='center')
fig.savefig('paper/figures/overview.pdf'); fig.savefig('paper/figures/overview.png', dpi=220)
