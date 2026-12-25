"""Compression test of analysis/compression_test.py with one model left out at a time (CSI300, AlphaPROBE against the naive loop).
Run from alpha-mining/:  env/bin/python analysis/compression_leave_one_out.py   -> analysis/compression_leave_one_out.json"""
import json, glob
src = open('analysis/compression_test.py').read(); exec(src[:src.index('c3 = daily(')])
c3 = daily(sorted(glob.glob('analysis/postcutoff/csi300_*_naive_r?.pred.pt') + glob.glob('analysis/postcutoff/csi300_*_paper_emb4b_r?.pred.pt')), 'data/qlib/cn_data', False)
out = {}
for per, (a, b) in {'test': ('2022-07-01', '2025-06-30'), 'after': ('2025-07-01', '2026-10-28')}.items():
    for name, base, pat in (('4', ALL4, PAT), ('7', ALL4 + OLD, PAT7)):
        for drop in base:
            r = test(c3[a:b], groups_of(c3.columns, pat, [m for m in base if m != drop])); k = f'{per}|{name} models without {drop}'; out[k] = r
            p, x = r['point'], r['paper_emb4b']['between_sd']
            print(f"{k:38s} naive {p['naive']['between_sd']:.2f} fw {p['paper_emb4b']['between_sd']:.2f} diff {x['runs']['diff']:+.2f}  p runs {x['runs']['p']:.3f} days {x['days']['p']:.3f} joint {x['joint']['p']:.3f}", flush=True)
json.dump(out, open('analysis/compression_leave_one_out.json', 'w'), indent=1)
