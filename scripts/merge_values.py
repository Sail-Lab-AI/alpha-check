"""Pool the factor values of several runs into one .npz for eval/evaluate_values.py.
  env_qa/bin/python scripts/merge_values.py OUT.npz IN1.npz IN2.npz ...
Arrays whose first dimension is the number of factors are concatenated (names get a t<i>_ prefix);
all other arrays (stocks, dates, ...) must be identical across inputs and are copied from the first."""
import sys, json
import numpy as np
out, ins = sys.argv[1], sys.argv[2:]
zs = [np.load(f, allow_pickle=False) for f in ins]
n = [len(z['names']) for z in zs]
res = {}
for k in zs[0].files:
    a0 = zs[0][k]
    if k == 'skipped':   # JSON list of [name, reason], one per input: concatenate
        res[k] = np.array(json.dumps([[f"t{i}_{x[0]}", x[1]] for i, z in enumerate(zs) for x in json.loads(str(z[k]))]))
    elif a0.shape[:1] == (n[0],) and all(z[k].shape[:1] == (m,) for z, m in zip(zs, n)):
        parts = [z[k] for z in zs]
        if k == 'names':
            parts = [np.array([f"t{i}_{x}" for x in p]) for i, p in enumerate(parts)]
        res[k] = np.concatenate(parts)
    else:
        assert all(np.array_equal(z[k], a0) for z in zs), f"{k} differs between inputs"
        res[k] = a0
np.savez_compressed(out, **res)
print("merged", n, "->", len(res['names']), "factors")
