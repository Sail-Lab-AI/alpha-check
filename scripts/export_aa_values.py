"""Export the factors mined by one AlphaAgent run to one .npz of factor values for eval/evaluate_values.py.

An AlphaAgent run keeps no factor library file. Its factors are in the session snapshots that the loop pickles after
every step (aa_runs/results/<tag>/log/__session__/<round>/<step>): trace.hist holds, per finished round, the
hypothesis, the experiment (factor tasks + the final factor.py of each) and the feedback. Mining data stop at
2020-12-31, so the values are RE-COMPUTED here from the final expression of each factor on a price file that covers
the evaluation period, with the framework's own calculation code (the same factor.py template, run in a subprocess).

Runs in the QuantaAlpha environment (PyTables, and alphaagent must be importable):
  PYTHONPATH=third_party/AlphaAgent env_qa/bin/python scripts/export_aa_values.py aa_runs/results/TAG OUT.npz \
      [--data qa_runs/data_full/daily_pv.h5] [--instruments data/qlib/cn_data/instruments/csi300.txt] [--check]
Keeps only the stocks listed in the instruments file (default: all CSI300 members, past and present).
--check compares the re-computed values with the values the mining loop itself computed (result.h5 in the run's
workspace, up to 2020-12-31) and prints the largest difference per factor.
Also writes OUT.factors.json (round, name, expression, description, feedback decision of each factor).
"""
import argparse
import json
import os
import pickle
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = '/path/to/alpha-check'
p = argparse.ArgumentParser()
p.add_argument('run_dir')
p.add_argument('out')
p.add_argument('--data', default=ROOT + '/qa_runs/data_full/daily_pv.h5')
p.add_argument('--instruments', default=ROOT + '/data/qlib/cn_data/instruments/csi300.txt')
p.add_argument('--check', action='store_true')
p.add_argument('--timeout', type=int, default=3600)
args = p.parse_args()

tmp = tempfile.mkdtemp(prefix='aa_export_')
os.environ.setdefault('LOG_TRACE_PATH', tmp + '/log')        # importing alphaagent creates a log folder
os.environ.setdefault('WORKSPACE_PATH', tmp + '/workspace')
import numpy as np
import pandas as pd
import alphaagent.components.coder.factor_coder as fc

# latest snapshot = highest round, then highest step
sess = Path(args.run_dir) / 'log' / '__session__'
snaps = sorted(((int(f.parent.name), int(f.name.split('_')[0]), f) for f in sess.glob('*/*_*')), key=lambda t: t[:2])
loop = pickle.load(open(snaps[-1][2], 'rb'))
print(f'snapshot {snaps[-1][2]}, finished rounds: {len(loop.trace.hist)}')

template = (Path(fc.__file__).parent / 'template.jinjia2').read_text()
factors = []
for r, (hyp, exp, fb) in enumerate(loop.trace.hist):
    for task, ws in zip(exp.sub_tasks, exp.sub_workspace_list):
        code = (ws.code_dict or {}).get('factor.py') if ws is not None else None
        m = re.search(r'^\s*expr = "(.*)" # Your output factor expression', code or '', flags=re.M)
        factors.append(dict(round=r, name=task.factor_name, expression=m.group(1) if m else None,
                            proposed_expression=task.factor_expression, description=task.factor_description,
                            decision=bool(getattr(fb, 'decision', False)), hypothesis=str(getattr(hyp, 'hypothesis', '')),
                            workspace=str(ws.workspace_path) if ws is not None else None))

stocks = sorted({l.split()[0] for l in open(args.instruments) if l.strip()})
env = dict(os.environ, OMP_NUM_THREADS='4', LOKY_MAX_CPU_COUNT='4', CUDA_VISIBLE_DEVICES='',
           PYTHONPATH=str(Path(fc.__file__).resolve().parents[4]))   # absolute, the subprocess runs in another folder
names, vals, exprs, rounds, decisions, skipped, dates = [], [], [], [], [], [], None
for i, f in enumerate(factors):
    if not f['expression']:
        skipped.append([f['name'], 'no implemented expression']); continue
    if f['name'] in names:
        skipped.append([f['name'], 'duplicate factor name']); continue
    d = Path(tmp) / f'f{i}'
    d.mkdir()
    os.symlink(os.path.abspath(args.data), d / 'daily_pv.h5')
    # the same substitution the framework's jinja template does
    (d / 'factor.py').write_text(template.replace('{{ expression }}', f['expression']).replace('{{ factor_name }}', f['name']))
    try:
        subprocess.run([sys.executable, 'factor.py'], cwd=d, env=env, check=True, timeout=args.timeout,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        s = pd.read_hdf(d / 'result.h5')
        if isinstance(s, pd.DataFrame):
            s = s.iloc[:, 0]
        w = s[s.index.get_level_values('instrument').isin(stocks)].unstack(level='instrument').reindex(columns=stocks)
    except Exception as e:
        out = getattr(e, 'stdout', b'') or b''
        skipped.append([f['name'], (str(e)[:100] + ' | ' + out.decode(errors='ignore')[-200:])]); continue
    if args.check and f['workspace'] and (Path(f['workspace']) / 'result.h5').exists():
        o = pd.read_hdf(Path(f['workspace']) / 'result.h5')
        o = o.iloc[:, 0] if isinstance(o, pd.DataFrame) else o
        a, b = o.align(s, join='left')
        both = a.notna() & b.notna()
        f['check'] = dict(rows_in_loop=int(len(o)), nan_mismatch=int((a.notna() != b.notna()).sum()),
                          max_abs_diff=float((a[both] - b[both]).abs().max()) if both.any() else None)
        print('check', f['name'], f['check'], flush=True)
    if dates is None:
        dates = w.index
    names.append(f['name']); exprs.append(f['expression']); rounds.append(f['round']); decisions.append(f['decision'])
    vals.append(w.reindex(dates).values.astype(np.float32))
    (d / 'result.h5').unlink()

if not vals:
    sys.exit(f'no factor exported; factors in run {len(factors)}, skipped: {skipped}')
np.savez_compressed(args.out, values=np.stack(vals), names=np.array(names), stocks=np.array(stocks),
                    dates=np.array([str(d.date()) for d in dates]), skipped=json.dumps(skipped), exprs=np.array(exprs),
                    rounds=np.array(rounds), decisions=np.array(decisions))
json.dump(factors, open(re.sub(r'\.npz$', '', args.out) + '.factors.json', 'w'), indent=1, ensure_ascii=False)
print(f'factors in run {len(factors)}, exported {len(names)}, skipped {len(skipped)}: {skipped[:3]}')
shutil.rmtree(tmp, ignore_errors=True)
