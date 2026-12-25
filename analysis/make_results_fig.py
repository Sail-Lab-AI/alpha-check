"""Results figure of the paper (four panels), drawn from the same files as the tables it replaces in the main text
(tab:main, tab:framework, tab:componentresults, tab:later, which stay in the appendix).
(a) test IC of every method and model, CSI300; (b) framework minus naive loop on three stock pools;
(c) naive loop with one component changed, minus the unchanged loop; (d) framework minus naive loop on the test period and after it.
Run from alpha-mining/:  env/bin/python analysis/make_results_fig.py   -> paper/figures/results.pdf (+ .png)"""
import json, os, sys, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
import make_tables as T
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

R = T.R
BLUE, ORANGE, AQUA, YELLOW, INK, GREY, RULE = '#257de0', '#f47230', '#00b894', '#f2a600', '#191919', '#666666', '#d9d9d9'
plt.rcParams.update({'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'font.size': 7, 'axes.linewidth': 0.5, 'axes.edgecolor': GREY,
                     'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.color': GREY, 'ytick.color': GREY,
                     'xtick.labelcolor': INK, 'ytick.labelcolor': INK, 'hatch.linewidth': 0.6, 'pdf.fonttype': 42})
MOD = [('deepseek31', 'DeepSeek'), ('haiku55', 'Haiku'), ('opus55', 'Opus'), ('fable52', 'Fable')]
SEED = json.load(open(R + 'analysis/seed_pool/seed_csi300.fast_eval.json'))['test']['ic'] * 100
def ms(key, c='ic'):
    v = [x for x in T.col(key, c) if x is not None]; return (st.mean(v), st.stdev(v) if len(v) > 1 else 0.) if v else None
def diff(a, b, c='ic'):          # mean difference and its standard error over runs (Welch)
    x, y = T.col(a, c), T.col(b, c); return st.mean(x) - st.mean(y), (st.variance(x) / len(x) + st.variance(y) / len(y)) ** .5
def clean(ax):
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.tick_params(length=2, pad=1.5)
def title(ax, t): ax.set_title(t, fontsize=7.6, loc='left', pad=5, color=INK)
side = lambda d: ORANGE if d >= 0 else BLUE          # colour says which side is ahead
fig = plt.figure(figsize=(6.75, 1.95))
gs = fig.add_gridspec(1, 4, left=0.052, right=0.995, top=0.885, bottom=0.175, wspace=0.40, width_ratios=[1.45, 1.45, 1.2, 1.15])

# (a) every method and model
ax = fig.add_subplot(gs[0]); clean(ax)
METH = [('naive', 'Naive loop', BLUE, 'o'), ('paper_emb4b', 'AlphaPROBE', ORANGE, 's'), ('qa', 'QuantaAlpha', AQUA, '^'), ('aa', 'AlphaAgent', YELLOW, 'D')]
for i, (mod, _) in enumerate(MOD):
    for j, (meth, _, c, mk) in enumerate(METH):
        r = ms(('csi300', meth, mod))
        if r: ax.errorbar(i + (j - 1.5) * 0.17, r[0], yerr=r[1], fmt=mk, color=c, ms=3.6, lw=0.7, capsize=0, mec='white', mew=0.3, zorder=3)
ax.axhline(SEED, color=GREY, lw=0.6, ls=(0, (3, 2)), zorder=0)
ax.set_xticks(range(4), [l for _, l in MOD], fontsize=6.6); ax.set_xlim(-0.5, 3.5); ax.set_ylim(1.6, 9.6); ax.set_ylabel('Test IC ($\\times$100)', labelpad=2)
ax.legend([Line2D([], [], marker=mk, color=c, ls='', ms=3.6) for _, _, c, mk in METH] + [Line2D([], [], color=GREY, lw=0.6, ls=(0, (3, 2)))], [n for _, n, _, _ in METH] + ['Seed pool'], loc='upper left', ncol=2, frameon=False,
          fontsize=6.2, handletextpad=0.1, columnspacing=0.6, borderpad=0, labelspacing=0.25)
title(ax, '(a) All methods, test period')

# (b) framework minus naive loop, three stock pools
ax = fig.add_subplot(gs[1]); clean(ax); x = 0; ticks = []; labs = []
for pool, pname, c in (('csi300', 'CSI300', 'ic'), ('csi500', 'CSI500', 'ic'), ('sp500', 'S&P 500', 'ric')):
    x0 = x
    for mod, lab in MOD:
        if (pool, 'naive', mod) not in T.runs or (pool, 'paper_emb4b', mod) not in T.runs: continue
        d, se = diff((pool, 'paper_emb4b', mod), (pool, 'naive', mod), c)
        ax.bar(x, d, 0.7, color=side(d), zorder=2); ax.errorbar(x, d, yerr=1.96 * se, fmt='none', ecolor=INK, lw=0.7, zorder=3)
        ticks.append(x); labs.append(lab[:2]); x += 1
    ax.text((x0 + x - 1) / 2, 3.45, pname, ha='center', va='top', fontsize=6.6, color=INK); x += 0.7
ax.axhline(0, color=GREY, lw=0.5, zorder=1); ax.set_xticks(ticks, labs, fontsize=5.8); ax.set_ylim(-3.6, 3.6); ax.set_ylabel('IC points', labelpad=1)
ax.legend([Patch(fc=ORANGE), Patch(fc=BLUE)], ['framework ahead', 'naive loop ahead'], loc='lower left', frameon=False, fontsize=6.2, handlelength=0.9,
          handletextpad=0.3, borderpad=0, labelspacing=0.2)
title(ax, '(b) Framework minus naive loop')

# (c) one component changed, minus the unchanged naive loop
ax = fig.add_subplot(gs[2]); clean(ax)
VAR = [('nv-nofeedback', 'No\nfeedback'), ('nv-parent', 'Single\nparent'), ('nv-memory', 'Memory'), ('nv-hypothesis', 'Hypo-\nthesis')]
for i, (v, _) in enumerate(VAR):
    for j, (mod, hatch) in enumerate((('haiku55', None), ('fable52', '////'))):
        d, se = diff(('csi300', v, mod), ('csi300', 'naive', mod))
        ax.bar(i + (j - 0.5) * 0.38, d, 0.34, color=AQUA, hatch=hatch, edgecolor='white', lw=0, zorder=2)
        ax.errorbar(i + (j - 0.5) * 0.38, d, yerr=1.96 * se, fmt='none', ecolor=INK, lw=0.7, zorder=3)
ax.axhline(0, color=GREY, lw=0.5, zorder=1); ax.set_xticks(range(4), [l for _, l in VAR], fontsize=5.8); ax.set_ylim(-3.6, 3.6)
ax.legend([Patch(fc=AQUA), Patch(fc=AQUA, hatch='////', ec='white', lw=0)], ['Haiku', 'Fable'], loc='lower left', frameon=False, fontsize=6.2, handlelength=0.9,
          handletextpad=0.3, borderpad=0, labelspacing=0.2, ncol=2, columnspacing=0.8)
title(ax, '(c) One component changed')

# (d) framework minus naive loop, test period and the 16 months after it; whiskers: 95% block bootstrap over days
ax = fig.add_subplot(gs[3]); clean(ax); PU = json.load(open(R + 'analysis/period_uncertainty.json'))['diff']
for i, (mod, _) in enumerate(MOD):
    for j, (per, hatch) in enumerate((('test', None), ('after', '////'))):
        d, lo, hi = PU[f'{per}|{mod}']
        ax.bar(i + (j - 0.5) * 0.38, d, 0.34, color=side(d), hatch=hatch, edgecolor='white', lw=0, zorder=2)
        ax.errorbar(i + (j - 0.5) * 0.38, d, yerr=[[d - lo], [hi - d]], fmt='none', ecolor=INK, lw=0.7, zorder=3)
ax.axhline(0, color=GREY, lw=0.5, zorder=1); ax.set_xticks(range(4), [l[:2] for _, l in MOD], fontsize=5.8); ax.set_ylim(-3.6, 5.8)
ax.legend([Patch(fc='#bbbbbb'), Patch(fc='#bbbbbb', hatch='////', ec='white', lw=0)], ['test period', 'after it'], loc='upper left', frameon=False, fontsize=6.2,
          handlelength=0.9, handletextpad=0.3, borderpad=0, labelspacing=0.2)
title(ax, '(d) Test period and after')
fig.savefig(R + 'paper/figures/results.pdf'); fig.savefig(R + 'paper/figures/results.png', dpi=220)
