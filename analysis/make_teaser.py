"""Figure 1 of the paper (four panels), from the same result files as the tables.
Run from alpha-mining/:  env/bin/python analysis/make_teaser.py   -> paper/figures/teaser.pdf (+ .png)
"""
import json, os, re, sys, collections, statistics as st
sys.path.insert(0, os.path.dirname(__file__))
import make_tables as T
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

R = T.R
BLUE, ORANGE, AQUA, INK, GREY = '#257de0', '#f47230', '#00b894', '#191919', '#666666'
plt.rcParams.update({'font.size': 6.5, 'font.family': 'STIXGeneral', 'mathtext.fontset': 'stix', 'axes.linewidth': 0.5, 'axes.edgecolor': GREY,
                     'xtick.major.width': 0.5, 'ytick.major.width': 0.5, 'xtick.color': GREY, 'ytick.color': GREY,
                     'xtick.labelcolor': INK, 'ytick.labelcolor': INK, 'pdf.fonttype': 42})
ORDER = [('deepseek31', 'DeepSeek'), ('haiku55', 'Haiku'), ('opus55', 'Opus'), ('fable52', 'Fable')]
SEED = json.load(open(R + 'analysis/seed_pool/seed_csi300.fast_eval.json'))['test']['ic'] * 100
def mean_se(meth, mod):
    v = T.col(('csi300', meth, mod), 'ic'); return st.mean(v), st.stdev(v) / len(v) ** .5
def clean(ax):
    for s in ('top', 'right'): ax.spines[s].set_visible(False)
    ax.tick_params(length=2, pad=1.5)

fig = plt.figure(figsize=(6.75, 1.9))
gs = fig.add_gridspec(2, 5, left=0.045, right=0.99, top=0.84, bottom=0.165, wspace=0.55, hspace=0.25,
                      width_ratios=[1.3, 0.9, 0.95, 0.85, 1.05])

# (a) framework against naive loop, by model
ax = fig.add_subplot(gs[:, 0]); clean(ax)
for i, (mod, lab) in enumerate(ORDER):
    (a, ea), (b, eb) = mean_se('paper_emb4b', mod), mean_se('naive', mod)
    ax.plot([i, i], [a, b], color='#bbbbbb', lw=1, zorder=1)
    ax.errorbar(i, b, yerr=eb, fmt='o', color=BLUE, ms=4, lw=0.8, capsize=1.5, zorder=3, label='Naive loop' if i == 0 else None)
    ax.errorbar(i, a, yerr=ea, fmt='s', color=ORANGE, ms=4, lw=0.8, capsize=1.5, zorder=3, label='Framework' if i == 0 else None)
    ax.text(i + 0.14, (a + b) / 2, f'{a - b:+.1f}', va='center', ha='left', color=INK, fontsize=6.5,
            bbox=dict(fc='white', ec='none', pad=0.6), zorder=2)
ax.axhline(SEED, color=GREY, lw=0.6, ls=(0, (3, 2)), zorder=0); ax.text(3.55, SEED - 0.06, 'seed pool', ha='right', va='top', color=GREY, fontsize=6)
ax.set_xticks(range(4), [l for _, l in ORDER], fontsize=5.2); ax.set_xlim(-0.4, 3.6); ax.set_ylim(2.6, 6.6)
ax.set_ylabel('Test IC ($\\times$100)', labelpad=2)
ax.legend(loc='upper left', frameon=False, handletextpad=0.2, borderpad=0, fontsize=6.5)
ax.set_title('(a) Test period: framework\nagainst naive loop', fontsize=7, loc='left', pad=4, color=INK)

# (b) search budget: mining-period fit rises, test IC does not
d1 = collections.defaultdict(list); d20 = collections.defaultdict(list)
for fn, d in (('pool_diagnosis_it1.json', d1), ('pool_diagnosis.json', d20)):
    for r in json.load(open(R + 'analysis/' + fn)):
        mm = re.match(r'(\w+?)_(paper_emb4b|naive)_r\d+$', r['tag'])
        if mm: d[(mm[2], mm[1])].append(r['tr_absric'])
seed_mine = json.load(open(R + 'analysis/pool_diagnosis_itseed.json'))[0]['tr_absric']
top = fig.add_subplot(gs[0, 1]); bot = fig.add_subplot(gs[1, 1], sharex=top); clean(top); clean(bot)
for meth, c, mk in (('naive', BLUE, 'o'), ('paper_emb4b', ORANGE, 's')):
    mine = [seed_mine] + [st.mean(st.mean(d[(meth, mod)]) for mod, _ in ORDER) for d in (d1, d20)]
    top.plot([0, 15, 300], mine, color=c, marker=mk, ms=3, lw=1.2)
    test = [st.mean(T.traj(meth, mod)[0][k] for mod, _ in ORDER) for k in range(5)]
    bot.plot([0, 15, 75, 150, 225, 300], [SEED] + test, color=c, marker=mk, ms=3, lw=1.2)
top.set_ylim(1, 5); top.set_yticks([1, 3, 5]); bot.set_ylim(3.5, 5.3); bot.set_yticks([4, 5])
top.set_ylabel('Mining\nrank IC', labelpad=2); bot.set_ylabel('Test IC', labelpad=2)
plt.setp(top.get_xticklabels(), visible=False); bot.set_xticks([0, 75, 150, 225, 300]); bot.set_xlabel('Model calls', labelpad=1)
top.set_title('(b) More search fits\nthe mining period', fontsize=7, loc='left', pad=4, color=INK)

# (c) one prompt constraint against the framework
ax = fig.add_subplot(gs[:, 2]); clean(ax)
for i, mod in enumerate(('haiku55', 'fable52')):
    for meth, c, mk, lab, dx in (('naive', BLUE, 'o', 'Naive loop', -0.2), ('paper_emb4b', ORANGE, 's', 'Framework', 0),
                                 ('nv-parent', AQUA, 'D', 'Naive loop,\none random parent', 0.2)):
        a, e = mean_se(meth, mod)
        ax.errorbar(i + dx, a, yerr=e, fmt=mk, color=c, ms=4, lw=0.8, capsize=1.5, label=lab if i == 0 else None)
ax.axhline(SEED, color=GREY, lw=0.6, ls=(0, (3, 2)))
ax.set_xticks([0, 1], ['Haiku', 'Fable']); ax.set_xlim(-0.5, 1.5); ax.set_ylim(2.6, 6.6)
ax.legend(loc='lower right', frameon=False, handletextpad=0.2, borderpad=0, fontsize=6, labelspacing=0.25, handles=[ax.get_legend_handles_labels()[0][2]],
          labels=['Naive loop, one\nrandom parent'])
ax.set_title('(c) Test period: one\nprompt constraint', fontsize=7, loc='left', pad=4, color=INK)

# (d) noise against effect sizes (ranges, IC points)
ax = fig.add_subplot(gs[:, 3]); clean(ax)
osd, rsd = [], []
for meth in ('paper_emb4b', 'naive'):
    for mod, _ in ORDER:
        k = ('csi300', meth, mod); osd.append(T.m(T.col(k, 'shsd'))); rsd.append(st.stdev(T.col(k, 'ic')))
osd = [float(x) for x in osd]
eff = [abs(st.mean(T.col(('csi300', 'paper_emb4b', mod), 'ic')) - st.mean(T.col(('csi300', 'naive', mod), 'ic'))) for mod, _ in ORDER]
rows = [('Factor order (sd)', min(osd), max(osd), GREY), ('Run to run (sd)', min(rsd), max(rsd), GREY),
        ('Reported gain', 0.82, 0.96, INK), ('Framework effect', min(eff), max(eff), INK)]
for i, (lab, lo, hi, c) in enumerate(rows):
    y = len(rows) - 1 - i
    ax.plot([lo, hi], [y, y], color=c, lw=4, solid_capstyle='round')
    ax.text(hi + 0.22, y, f'{lo:.1f} to {hi:.1f}', va='center', ha='left', color=INK, fontsize=6.5)
    ax.text(0.04, y + 0.2, lab, va='bottom', ha='left', color=INK, fontsize=6.3)
ax.set_yticks([]); ax.spines['left'].set_visible(False); ax.set_ylim(-0.4, 3.75); ax.set_xlim(0, 3.1); ax.set_xticks([0, 1, 2, 3])
ax.set_xlabel('IC points', labelpad=1)
ax.set_title('(d) Noise against\nreported gain', fontsize=7, loc='left', pad=4, color=INK)

# (e) test period against the 16 months after it, configuration means (analysis/postcutoff.json: T0, and T1+T2 weighted by days)
PC = json.load(open(R + 'analysis/postcutoff.json'))
ax = fig.add_subplot(gs[:, 4]); clean(ax)
def later(o): return (o['T1']['ic'] * o['T1']['days'] + o['T2']['ic'] * o['T2']['days']) / (o['T1']['days'] + o['T2']['days'])
for meth, mk, col in (('naive', 'o', BLUE), ('paper_emb4b', 's', ORANGE)):
    for mod, lab in ORDER:
        v = [o for t, o in PC.items() if t.startswith(f'csi300_{mod}_{meth}_r')]
        x, y = st.mean(o['T0']['ic'] for o in v), st.mean(later(o) for o in v)
        ax.plot(x, y, mk, color=col, ms=4, zorder=3)
        if (meth, mod) == ('naive', 'fable52'): ax.text(x - 0.12, y, 'Fable,\nnaive loop', fontsize=5.6, color=INK, va='center', ha='right')
        if (meth, mod) == ('paper_emb4b', 'deepseek31'): ax.annotate('DeepSeek,\nframework', xy=(x, y + 0.12), xytext=(x + 0.5, 0.75), fontsize=5.6, color=INK, va='bottom', ha='center', arrowprops=dict(arrowstyle='-', color=GREY, lw=0.5, shrinkA=1, shrinkB=1))
ax.axhline(0, color=GREY, lw=0.6, ls=(0, (3, 2)), zorder=0)
ax.set_xlim(2.9, 6.9); ax.set_ylim(-3.2, 1.6); ax.set_xlabel('Test IC', labelpad=1); ax.set_ylabel('IC, 16 months after', labelpad=1)
ax.set_title('(e) Best on test,\nworst afterwards', fontsize=7, loc='left', pad=4, color=INK)

os.makedirs(R + 'paper/figures', exist_ok=True)
fig.savefig(R + 'paper/figures/teaser.pdf'); fig.savefig(R + 'paper/figures/teaser.png', dpi=220)
print('rows', [(r[0].replace('\n', ' '), round(r[1], 2), round(r[2], 2)) for r in rows])
