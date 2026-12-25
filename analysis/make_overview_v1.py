"""Overview figure of the paper: one controlled setup, six ways of taking a framework apart, one reading.
Run from alpha-mining/:  env/bin/python analysis/make_overview.py   -> paper/figures/overview.pdf (+ .png)
The texts are written by hand; change CARDS when a result changes."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BLUE, ORANGE, AQUA, INK, GREY, PALE = '#257de0', '#f47230', '#00b894', '#191919', '#666666', '#f4f5f7'
plt.rcParams.update({'font.size': 6.3, 'font.family': 'serif', 'pdf.fonttype': 42})
CARDS = [  # axis that is varied, what is measured, what comes out
    ('1  Swap the model', 'same framework,\nfour models (RQ1)', 'A framework absorbs\nthe gain from a\nbetter model'),
    ('2  Shorten the search', 'pool after 15, 75, ...,\n300 calls (RQ2)', 'More search fits the\nmining period, not\nthe test period'),
    ('3  Open the pools', 'length, correlation,\nfactor IC (RQ3)', 'Framework pools look\nalike whatever the\nmodel'),
    ('4  Add one component', 'feedback, parent, memory,\nhypothesis (RQ4)', 'One random parent is\nenough for the weak\nmodel'),
    ('5  Repeat, reorder', 'runs, factor order,\npublished gains (RQ5)', 'Noise is as large as\nthe gains that papers\nreport'),
    ('6  Change the data', 'CSI500, S&P 500,\n16 later months (RQ5)', 'After the test period\nthe order reverses;\nno signal on S&P 500'),
]
W, H = 6.75, 2.35
fig = plt.figure(figsize=(W, H)); ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, W); ax.set_ylim(0, H); ax.axis('off')
def box(x, y, w, h, fc, ec, lw=0.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=0.05', fc=fc, ec=ec, lw=lw))
def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle='-|>', mutation_scale=7, lw=0.7, color=GREY, shrinkA=0, shrinkB=0))

# left: the setup
lx, lw_ = 0.06, 1.28
box(lx, 0.12, lw_, H - 0.24, PALE, GREY)
ax.text(lx + lw_ / 2, H - 0.27, 'One controlled setup', ha='center', va='center', fontsize=7.2, weight='bold', color=INK)
rows = [('Methods', 'AlphaPROBE, QuantaAlpha,\nAlphaAgent (official code)\nand a naive loop'), ('Models', 'DeepSeek V3.1, Haiku 5.5,\nOpus 5.5, Fable 5.2'),
        ('Budget', 'about 300 calls,\n3 to 10 runs per cell'), ('Evaluator', 'one for all methods,\ntest 2022-07 to 2025-06')]
y = H - 0.50
for k, v in rows:
    ax.text(lx + 0.08, y, k, ha='left', va='top', fontsize=6.3, weight='bold', color=BLUE)
    ax.text(lx + 0.08, y - 0.115, v, ha='left', va='top', fontsize=5.9, color=INK, linespacing=1.15)
    y -= 0.115 + 0.105 * (v.count('\n') + 1) + 0.075

# middle: six cards, 3 x 2
mx0, mx1 = lx + lw_ + 0.22, W - 1.52
cw = (mx1 - mx0 - 2 * 0.08) / 3; ch = (H - 0.24 - 0.10) / 2
for i, (title, what, finding) in enumerate(CARDS):
    cx = mx0 + (i % 3) * (cw + 0.08); cy = 0.12 + (1 - i // 3) * (ch + 0.10)
    box(cx, cy, cw, ch, 'white', GREY)
    ax.text(cx + 0.07, cy + ch - 0.10, title, ha='left', va='center', fontsize=6.0, weight='bold', color=INK)
    ax.text(cx + 0.07, cy + ch - 0.21, what, ha='left', va='top', fontsize=5.6, color=GREY, linespacing=1.15)
    ax.plot([cx + 0.07, cx + cw - 0.07], [cy + 0.47, cy + 0.47], color='#cccccc', lw=0.5)
    ax.text(cx + 0.07, cy + 0.24, finding, ha='left', va='center', fontsize=5.9, color=INK, linespacing=1.15)
arrow(lx + lw_ + 0.03, H / 2, mx0 - 0.03, H / 2)

# right: the reading
rx, rw = W - 1.30, 1.24
arrow(mx1 + 0.03, H / 2, rx - 0.03, H / 2)
box(rx, 0.12, rw, H - 0.24, '#fff4ec', ORANGE, 0.9)
ax.text(rx + rw / 2, H - 0.27, 'Reading', ha='center', va='center', fontsize=7.2, weight='bold', color=INK)
ax.text(rx + rw / 2, H - 0.68, 'A framework is a\nprior on what the\nmodel writes, not\nan optimizer.', ha='center', va='center', fontsize=6.9, weight='bold', color=ORANGE, linespacing=1.25)
ax.text(rx + 0.08, H - 1.02, 'It fixes the kind of pool\n(1, 3), and the search it\norganizes adds little out\nof sample (2, 4).\n\nThe result depends less\non the model: good where\nits default is poor, bad\nwhere the default suits\nthe period (6).\n\nReported gaps need more\nthan one run (5).',
        ha='left', va='top', fontsize=5.6, color=INK, linespacing=1.18)
fig.savefig('paper/figures/overview.pdf'); fig.savefig('paper/figures/overview.png', dpi=220)
