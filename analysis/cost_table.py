"""Calls, tokens and list-price cost per run, CSI300, from the llm_usage.jsonl logs.
   python3 analysis/cost_table.py [paper/tables]   -> prints a table, writes cost.tex if a directory is given"""
import json, glob, os, re, sys, collections, statistics as st
R = os.path.dirname(os.path.abspath(__file__)) + '/../'
PRICE = {'fable52': (8, 40), 'opus55': (4, 20), 'haiku55': (0.10, 0.50)}      # USD per million input / output tokens, list price
MOD = [('deepseek31', 'DeepSeek V3.1'), ('haiku55', 'Haiku 5.5'), ('fable52', 'Fable 5.2'), ('opus55', 'Opus 5.5')]
MET = [('paper_emb4b', 'AlphaPROBE'), ('naive', 'Naive loop'), ('nv-parent', '\\quad single parent'), ('qa', 'QuantaAlpha'), ('aa', 'AlphaAgent')]
def read(files):
    n = i = o = 0
    for f in files:
        for l in open(f):
            try: r = json.loads(l)
            except ValueError: continue
            n += 1; o += r.get('output_tokens') or 0
            i += (r.get('input_tokens') or 0) + (r.get('cache_read_input_tokens') or 0) + (r.get('cache_creation_input_tokens') or 0)
    return n, i, o
agg = collections.defaultdict(list); ic = collections.defaultdict(list)
for f in glob.glob(R + 'runs/*.fast_eval.json'):
    tag = os.path.basename(f)[:-len('.fast_eval.json')]
    m = re.match(r'csi300_(\w+?)_(paper_emb4b|naive|nv-\w+)_r(\d+)$', tag); q = re.match(r'(qa|aa)_csi300_(\w+?)_h20_r(\d+)$', tag)
    if m: key, files = (m[2], m[1]), [R + f'pools/{tag}/llm_usage.jsonl']
    elif q: key, files = (q[1], q[2]), glob.glob(R + f'{q[1]}_runs/results/{tag}_*llm_usage.jsonl') + glob.glob(R + f'{q[1]}_runs/results/{tag}_llm_usage.jsonl')
    else: continue
    files = sorted(set(x for x in files if os.path.exists(x)))
    if not files: print('no usage log', tag, file=sys.stderr); continue
    agg[key].append(read(files)); ic[key].append(json.load(open(f))['test']['ic'] * 100)
L = []
for meth, mname in MET:
    rows = []
    for mod, modname in MOD:
        v = agg.get((meth, mod))
        if not v: continue
        n, i, o = [st.mean(x[j] for x in v) for j in range(3)]
        p = PRICE.get(mod); cost = f'{(i * p[0] + o * p[1]) / 1e6:.2f}' if p else '--'
        rows.append(f'{mname} & {modname} & {len(v)} & {n:.0f} & {i/1e6:.2f} & {o/1e6:.2f} & {cost} & {st.mean(ic[(meth, mod)]):.2f} \\\\')
    if rows and L and not mname.startswith('\\quad'): L.append('\\midrule')
    L += rows
print('\n'.join(L))
if len(sys.argv) > 1: open(sys.argv[1] + '/cost.tex', 'w').write('\n'.join(L) + '\n')
