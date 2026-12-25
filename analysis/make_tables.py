"""All numbers of the paper tables from the result files. Uses every finished run of a configuration.
Run: python3 analysis/make_tables.py            (prints markdown; redirect to runs/summary_all.md)
Sources: runs/<tag>.fast_eval.json, runs/<tag>.paper_backtest.json, analysis/order_sensitivity_v2.json (CSI300),
analysis/order_sensitivity_csi500.json, analysis/trajectory/, analysis/pool_diagnosis.json, analysis/seed_pool/.
"""
import glob, json, os, re, collections, statistics as st

R = '/path/to/alpha-check/'
MODELS = [('deepseek31', 'DeepSeek V3.1'), ('haiku55', 'Haiku 5.5'), ('fable52', 'Fable 5.2'), ('opus55', 'Opus 5.5')]
METHODS = [('paper_emb4b', 'AlphaPROBE'), ('naive', 'Naive loop'), ('nv-nofeedback', 'No feedback'), ('nv-parent', 'Single parent'),
           ('nv-memory', 'Memory'), ('nv-hypothesis', 'Hypothesis first')]

def ms(v, d=2):
    v = [x for x in v if x is not None]
    if not v: return '--'
    return f'{st.mean(v):.{d}f}' + (f'±{st.stdev(v):.{d}f}' if len(v) > 1 else '')
def m(v, d=2):
    v = [x for x in v if x is not None]
    return f'{st.mean(v):.{d}f}' if v else '--'
def welch(a, b):
    if len(a) < 2 or len(b) < 2: return float('nan')
    return (st.mean(a) - st.mean(b)) / (st.variance(a) / len(a) + st.variance(b) / len(b)) ** .5

runs = collections.defaultdict(dict)          # (pool, method, model) -> {run: record}
for f in glob.glob(R + 'runs/*.fast_eval.json'):
    tag = os.path.basename(f)[:-len('.fast_eval.json')]
    mm = re.match(r'(csi300|csi500|sp500)_(\w+?)_(paper_emb4b|naive|nv-\w+)_r(\d+)$', tag) or \
         re.match(r'(qa|aa)_(csi300|sp500)_(\w+?)_h20_r(\d+)$', tag)
    if not mm: continue
    if mm[1] in ('qa', 'aa'): key, r = (mm[2], mm[1], mm[3]), int(mm[4])
    else: key, r = (mm[1], mm[3], mm[2]), int(mm[4])
    d = json.load(open(f)); rec = dict(ic=d['test']['ic'] * 100, ric=d['test']['ric'] * 100, vic=d['validation']['ic'] * 100,
                                       nf=d.get('n_library'))
    b = R + f'runs/{tag}.paper_backtest.json'
    if os.path.exists(b):
        n = json.load(open(b))['net']; rec.update(ar=n['ar'] * 100, mdd=n['mdd'] * 100, sr=n['sr'])
    runs[key][r] = rec
for fn in sorted(glob.glob(R + 'analysis/order_sensitivity_*.json')):
    pool = 'csi500' if 'csi500' in fn else 'csi300'
    if os.path.basename(fn) == 'order_sensitivity.json': continue      # first version, replaced by v2
    for o in json.load(open(fn)):
        mm = re.match(r'(\w+?)_(paper_emb4b|naive|nv-\w+)_r(\d+)$', o['tag'])
        if mm and int(mm[3]) in runs.get((pool, mm[2], mm[1]), {}):
            runs[(pool, mm[2], mm[1])][int(mm[3])].update(sh=o['shuffled_mean'], shsd=o['shuffled_sd'], allf=o['all_factors'],
                                                         shmin=o['shuffled_min'], shmax=o['shuffled_max'])
def col(key, c): return [runs[key][r].get(c) for r in sorted(runs[key])]


tr = collections.defaultdict(lambda: collections.defaultdict(dict))      # (method, model) -> iteration -> {run: test IC}
for f in glob.glob(R + 'analysis/trajectory/*.json'):
    mm = re.match(r'csi300_(\w+?)_(naive|paper_emb4b)_r(\d+)_it(\d+)', os.path.basename(f))
    if int(mm[3]) in runs[('csi300', mm[2], mm[1])]: tr[(mm[2], mm[1])][int(mm[4])][int(mm[3])] = json.load(open(f))['test']['ic'] * 100
def traj(meth, mod):
    """mean test IC after 1, 5, 10, 15, 20 iterations, paired difference 20 minus 1 and its t, over runs that have both"""
    k = ('csi300', meth, mod); t = tr[(meth, mod)]
    dv = [runs[k][r]['ic'] - v for r, v in t[1].items()]
    tt = st.mean(dv) / (st.stdev(dv) / len(dv) ** .5) if len(dv) > 1 else float('nan')
    return [st.mean(t[i].values()) for i in (1, 5, 10, 15)] + [st.mean(col(k, 'ic'))], st.mean(dv), tt, len(dv)
diag = collections.defaultdict(list)
for r in json.load(open(R + 'analysis/pool_diagnosis.json')):
    mm = re.match(r'(\w+?)_(paper_emb4b|naive|nv-\w+)_r\d+$', r['tag'])
    if mm: diag[(mm[2], mm[1])].append(r)
def dg(meth, mod, c): return st.mean(r[c] for r in diag[(meth, mod)])

def report():
    for pool in ('csi300', 'csi500', 'sp500'):
        print(f'\n## {pool}: all configurations\n')
        print('| Method | Model | n | Test IC | Rank IC | Shuffled IC (n) | Order sd | All-factor IC | AR % | MDD % | SR | Test IC per run | Shuffled per run |')
        print('|' + '---|' * 13)
        for meth, mname in METHODS + [('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')]:
            for mod, modname in MODELS:
                k = (pool, meth, mod)
                if k not in runs: continue
                sh = [x for x in col(k, 'sh') if x is not None]
                print(f"| {mname} | {modname} | {len(runs[k])} | {ms(col(k,'ic'))} | {m(col(k,'ric'))} | {ms(sh)} ({len(sh)}) | {m(col(k,'shsd'))} | "
                      f"{ms(col(k,'allf'))} | {ms(col(k,'ar'))} | {m(col(k,'mdd'),1)} | {m(col(k,'sr'))} | "
                      f"{' '.join(f'{x:.2f}' for x in col(k,'ic'))} | {' '.join(f'{x:.2f}' for x in sh)} |")

    for pool in ('csi300', 'csi500'):
        print(f'\n## {pool}: framework minus naive loop, same model (saved-order IC and shuffled IC, Welch t)\n')
        print('| Framework | Model | n fw / naive | IC fw | IC naive | diff | t | shuffled fw | shuffled naive | diff | t |')
        print('|' + '---|' * 11)
        for meth, mname in [('paper_emb4b', 'AlphaPROBE'), ('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')] + METHODS[2:]:
            for mod, modname in MODELS:
                a, b = (pool, meth, mod), (pool, 'naive', mod)
                if a not in runs or b not in runs: continue
                x, y = col(a, 'ic'), col(b, 'ic')
                xs, ys = [v for v in col(a, 'sh') if v is not None], [v for v in col(b, 'sh') if v is not None]
                s2 = f'{st.mean(xs):.2f} | {st.mean(ys):.2f} | {st.mean(xs)-st.mean(ys):+.2f} | {welch(xs, ys):.1f}' if xs and ys else '-- | -- | -- | --'
                print(f'| {mname} | {modname} | {len(x)} / {len(y)} | {st.mean(x):.2f} | {st.mean(y):.2f} | {st.mean(x)-st.mean(y):+.2f} | {welch(x, y):.1f} | {s2} |')

    print('\n## csi300: test IC along the search (saved order; iteration 20 = final pool), mean over runs\n')
    print('| Method | Model | n | 15 calls | 75 | 150 | 225 | 300 | 300 minus 15 | t (paired) |'); print('|' + '---|' * 10)
    for meth, mname in METHODS[:2]:
        for mod, modname in MODELS:
            if not tr[(meth, mod)]: continue
            v, d, tt, n = traj(meth, mod)
            print(f"| {mname} | {modname} | {n} | " + ' | '.join(f'{x:.2f}' for x in v) + f" | {d:+.2f} | {tt:.1f} |")

    print('\n## csi300: factor pools (analysis/pool_diagnosis.json), mean over pools\n')
    g = diag
    print('| Method | Model | pools | tokens | factors with volume (of 50) | mining abs RankIC | test abs RankIC | same sign | pairwise abs corr |'); print('|' + '---|' * 9)
    for meth, mname in METHODS:
        for mod, modname in MODELS:
            x = g.get((meth, mod))
            if not x: continue
            f = lambda c: st.mean(r[c] for r in x)
            print(f"| {mname} | {modname} | {len(x)} | {f('tok'):.1f} | {f('vol'):.0f} | {f('tr_absric'):.2f} | {f('te_absric'):.2f} | {f('same_sign'):.2f} | {f('corr'):.2f} |")

    print('\n## seed pools (no model calls)\n')
    for p in ('csi300', 'csi500', 'sp500'):
        d = json.load(open(R + f'analysis/seed_pool/seed_{p}.fast_eval.json')); b = json.load(open(R + f'analysis/seed_pool/seed_{p}.paper_backtest.json'))
        print(f"- {p}: test IC {d['test']['ic']*100:.2f}, RankIC {d['test']['ric']*100:.2f}, net AR {b['net']['ar']*100:.2f}%, MDD {b['net']['mdd']*100:.1f}%, SR {b['net']['sr']:.2f}; "
              f"all members equal weight AR {b['all_members_gross']['ar']*100:.2f}%")


def tex(out):
    """Table bodies for the paper: paper/tables/*.tex, read with \\input."""
    os.makedirs(out, exist_ok=True)
    pm = lambda v, d=2: ms(v, d).replace('±', '$\\pm$')
    def sgn(x, d=2): return f'${x:+.{d}f}$'
    def w(name, lines): open(f'{out}/{name}.tex', 'w').write('\n'.join(lines) + '\n'); print('wrote', name, len(lines))
    AP, NV = 'paper_emb4b', 'naive'
    # main CSI300 table
    sd = json.load(open(R + 'analysis/seed_pool/seed_csi300.fast_eval.json')); sb = json.load(open(R + 'analysis/seed_pool/seed_csi300.paper_backtest.json'))['net']
    L = [f"Seed pool, no calls & -- & 1 & {sd['test']['ic']*100:.2f} & {sd['test']['ric']*100:.2f} & {sd['test']['ic']*100:.2f} & {sb['ar']*100:.2f} & {sb['mdd']*100:.1f} & {sb['sr']:.2f} \\\\"]
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop'), ('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')]:
        L.append('\\midrule')
        for mod, modname in MODELS:
            k = ('csi300', meth, mod)
            if k not in runs: continue
            sh = [x for x in col(k, 'sh') if x is not None]
            L.append(f"{mname} & {modname} & {len(runs[k])} & {pm(col(k,'ic'))} & {m(col(k,'ric'))} & {pm(sh) if len(sh) == len(runs[k]) else '--'} & "
                     f"{pm(col(k,'ar'))} & {m(col(k,'mdd'),1)} & {m(col(k,'sr'))} \\\\")
    w('main', L)
    # framework against naive loop: saved-order test IC, and the difference again on the shuffled IC
    L = []
    for pool, pname in (('csi300', 'CSI300'), ('csi500', 'CSI500'), ('sp500', 'S\\&P 500 (rank IC)')):
        L.append(f'\\multicolumn{{8}}{{l}}{{\\emph{{{pname}}}}} \\\\')
        for mod, modname in MODELS:
            a, b = (pool, AP, mod), (pool, NV, mod)
            if a not in runs or b not in runs: continue
            c = 'ric' if pool == 'sp500' else 'ic'          # on the S&P 500 the Pearson IC is not usable
            x, y = col(a, c), col(b, c)
            xs, ys = [v for v in col(a, 'sh') if v is not None], [v for v in col(b, 'sh') if v is not None]
            s2 = f'{sgn(st.mean(xs)-st.mean(ys))} & {sgn(welch(xs, ys), 1)}' if len(xs) == len(x) and len(ys) == len(y) else '-- & --'
            nn = lambda v: f'${v:.2f}$' if v < 0 else f'{v:.2f}'
            L.append(f'{modname} & {len(x)} / {len(y)} & {nn(st.mean(x))} & {nn(st.mean(y))} & {sgn(st.mean(x)-st.mean(y))} & {sgn(welch(x, y), 1)} & {s2} \\\\')
        if pool != 'sp500': L.append('\\midrule')
    w('framework', L)
    # S&P 500: all four methods, rank IC and net return, difference to the naive loop
    L = []
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop'), ('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')]:
        if L: L.append('\\midrule')
        for mod, modname in MODELS:
            k, b = ('sp500', meth, mod), ('sp500', NV, mod)
            if k not in runs: continue
            x, y = col(k, 'ric'), col(b, 'ric')
            d = '-- & --' if meth == NV else f'{sgn(st.mean(x)-st.mean(y))} & {sgn(welch(x, y), 1)}'
            L.append(f"{mname} & {modname} & {len(x)} & ${st.mean(x):.2f} \\pm {st.stdev(x):.2f}$ & {d} & {m(col(k,'ar'))} & {m(col(k,'sr'))} \\\\")
    w('usframeworks', L)
    # course of the search
    L = []
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop')]:
        for mod, modname in MODELS:
            v, d, tt, n = traj(meth, mod)
            L.append(f"{mname} & {modname} & {n} & " + ' & '.join(f'{x:.2f}' for x in v) + f" & {sgn(d)} & {sgn(tt, 1)} \\\\")
        if meth == AP: L.append('\\midrule')
    w('trajectory', L)
    # factor pools
    L = []
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop')]:
        for mod, modname in MODELS:
            L.append(f"{mname} & {modname} & {dg(meth,mod,'tok'):.1f} & {dg(meth,mod,'vol'):.0f} & {dg(meth,mod,'corr'):.2f} & {dg(meth,mod,'tr_absric'):.2f} & {dg(meth,mod,'te_absric'):.2f} \\\\")
        if meth == AP: L.append('\\midrule')
    w('pools', L)
    # components
    L = []
    for meth, mname in [(NV, 'Naive loop'), ('nv-nofeedback', '\\quad no feedback'), ('nv-parent', '\\quad single parent'),
                        ('nv-memory', '\\quad with memory'), ('nv-hypothesis', '\\quad hypothesis first'), (AP, 'AlphaPROBE')]:
        cells = []
        for mod in ('haiku55', 'fable52'):
            k = ('csi300', meth, mod); sh = [x for x in col(k, 'sh') if x is not None]
            cells += [str(len(runs[k])), pm(col(k, 'ic')), pm(sh) if len(sh) == len(runs[k]) else '--', f"{dg(meth,mod,'tok'):.1f}", f"{dg(meth,mod,'te_absric'):.2f}"]
        if meth == AP: L.append('\\midrule')
        L.append(f'{mname} & ' + ' & '.join(cells) + ' \\\\')
        if meth == NV: L.append('\\midrule')
    w('components', L)
    # noise
    L = []
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop')]:
        for mod, modname in MODELS:
            k = ('csi300', meth, mod); sh = [x for x in col(k, 'sh') if x is not None]
            if len(sh) < 2: continue
            L.append(f"{mname} & {modname} & {m(col(k,'shsd'))} & {st.stdev(col(k,'ic')):.2f} & {st.stdev(sh):.2f} \\\\")
    w('noise', L)
    # CSI500 (appendix)
    sd = json.load(open(R + 'analysis/seed_pool/seed_csi500.fast_eval.json')); sb = json.load(open(R + 'analysis/seed_pool/seed_csi500.paper_backtest.json'))['net']
    L = [f"Seed pool, no calls & -- & 1 & {sd['test']['ic']*100:.2f} & {sd['test']['ric']*100:.2f} & {sd['test']['ic']*100:.2f} & {sb['ar']*100:.2f} & {sb['mdd']*100:.1f} & {sb['sr']:.2f} \\\\"]
    for meth, mname in [(AP, 'AlphaPROBE'), (NV, 'Naive loop')]:
        L.append('\\midrule')
        for mod, modname in MODELS:
            k = ('csi500', meth, mod)
            if k not in runs: continue
            sh = [x for x in col(k, 'sh') if x is not None]
            L.append(f"{mname} & {modname} & {len(runs[k])} & {pm(col(k,'ic'))} & {m(col(k,'ric'))} & {pm(sh) if len(sh) == len(runs[k]) else '--'} & "
                     f"{pm(col(k,'ar'))} & {m(col(k,'mdd'),1)} & {m(col(k,'sr'))} \\\\")
    w('csi500', L)
    # per-run values (appendix)
    L = []
    for pool, pname in (('csi300', 'CSI300'), ('csi500', 'CSI500')):
        for meth, mname in METHODS + [('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')]:
            for mod, modname in MODELS:
                k = (pool, meth, mod)
                if k not in runs: continue
                sh = [x for x in col(k, 'sh') if x is not None]
                L.append(f"{pname} & {mname}, {modname} & {', '.join(f'{x:.2f}' for x in col(k,'ic'))} & {', '.join(f'{x:.2f}' for x in sh) or '--'} \\\\")
        if pool == 'csi300': L.append('\\midrule')
    w('perrun', L)

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == '--tex': tex(sys.argv[2])
    else: report()
