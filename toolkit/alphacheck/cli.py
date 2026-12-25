"""Command line:  python -m alphacheck score POOL ...   |   python -m alphacheck audit MANIFEST ..."""
import argparse
import json
import os
import sys


def load_manifest(path):
    if path.endswith(('.yaml', '.yml')):
        import yaml
        return yaml.safe_load(open(path))
    return json.load(open(path))


def main(argv=None):
    ap = argparse.ArgumentParser(prog='alphacheck', description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    s = sub.add_parser('score', help='score one factor pool (expressions .json or values .npz)')
    s.add_argument('pool')
    s.add_argument('--market', default='csi300', help='qlib instrument list: csi300, csi500, sp500, ...')
    s.add_argument('--qlib_path', required=True)
    for k, d in (('mining_start', '2010-01-01'), ('valid_start', '2021-01-01'), ('valid_end', '2022-06-30'),
                 ('test_start', '2022-07-01'), ('test_end', '2025-06-30'), ('later_end', None)):
        s.add_argument('--' + k, default=d)
    s.add_argument('--label_days', type=int, default=20)
    s.add_argument('--n_factors', type=int, default=15)
    s.add_argument('--metric', choices=['ic', 'ric'], default='ic')
    s.add_argument('--order_shuffles', type=int, default=0, help='also score this many random factor orders')
    s.add_argument('--seed', type=int, default=0)
    s.add_argument('--no_backtest', action='store_true')
    s.add_argument('--device', default=None)
    s.add_argument('--out', default=None)
    a = sub.add_parser('audit', help='run checks C1 to C8 on the runs listed in a manifest (YAML or JSON)')
    a.add_argument('manifest')
    a.add_argument('--out', default=None, help='output directory (default: next to the manifest)')
    a.add_argument('--cache', default=None, help='directory for per-pool results, reused on a rerun (default: OUT/cache)')
    a.add_argument('--no_cache', action='store_true')
    args = ap.parse_args(argv)

    from . import checks
    from .engine import Market
    if args.cmd == 'score':
        per = {k: getattr(args, k) for k in ('mining_start', 'valid_start', 'valid_end', 'test_start', 'test_end', 'later_end')}
        mk = Market(args.market, args.qlib_path, per, label_days=args.label_days, n_factors=args.n_factors, device=args.device)
        r = checks.score_pool(mk, mk.load(args.pool), args.metric, args.order_shuffles, args.seed, backtest=not args.no_backtest)
        if args.later_end:
            del mk
            ml = Market(args.market, args.qlib_path, per, end=args.later_end, label_days=args.label_days, n_factors=args.n_factors, device=args.device)
            pr, _ = ml.combine(ml.load(args.pool)); r['periods']['later'] = ml.metrics(pr)['later']
        print(json.dumps(r, indent=1))
        if args.out: json.dump(r, open(args.out, 'w'), indent=1)
    else:
        man = load_manifest(args.manifest)
        out = args.out or os.path.splitext(args.manifest)[0] + '_report'
        os.makedirs(out, exist_ok=True)
        R = checks.audit(man, base=os.path.dirname(os.path.abspath(args.manifest)), log=lambda m: print(m, file=sys.stderr, flush=True),
                         cache=None if args.no_cache else (args.cache or os.path.join(out, 'cache')))
        json.dump(R, open(os.path.join(out, 'report.json'), 'w'), indent=1, default=str)
        md = checks.report_md(R); open(os.path.join(out, 'report.md'), 'w').write(md)
        print(md)


if __name__ == '__main__':
    main()
