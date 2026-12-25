"""The audit: checks C1 to C8 on the runs of a method and of a matched baseline."""
import json
import os
import statistics as st
import time

import numpy as np
import torch

from .engine import Market, get_tensor_metrics


def mean(x): return float(np.mean(x)) if len(x) else None
def sd(x): return float(st.stdev(x)) if len(x) > 1 else None


def welch(x, y):
    if len(x) < 2 or len(y) < 2:
        return None
    v = st.variance(x) / len(x) + st.variance(y) / len(y)
    return float((np.mean(x) - np.mean(y)) / v ** .5) if v > 0 else None


def score_pool(mk, pool, metric='ic', shuffles=0, seed=0, backtest=False):
    """Headline numbers of one pool on one Market. All ICs are multiplied by 100."""
    pred, nfb = mk.combine(pool)
    m = mk.metrics(pred)
    r = dict(path=str(pool.path), kind=pool.kind, n_factors=pool.n, n_fallback_days=nfb, periods=m)
    r['passing_per_day'], r['passing_max'] = mk.passing_count(pool)
    for k in m:
        r[k] = 100 * m[k][metric]
    if shuffles:
        if r['passing_max'] <= mk.args.n_factors:
            r['order'] = dict(applicable=False, reason=f"at most {r['passing_max']} factors pass the thresholds on a test day, "
                              f"not more than the {mk.args.n_factors} that are used, so the order cannot change the selection")
        else:
            g = torch.Generator().manual_seed(seed)
            te = mk.seg['test']; sl = slice(te.start - mk.start_day, te.stop - mk.start_day)
            def one(**kw):
                p, _ = mk.combine(pool, **kw)
                mm, _ = get_tensor_metrics(p[sl], mk.y[te], 0, mk.args)
                return 100 * mm[metric]
            sh = [one(perm=torch.randperm(pool.n, generator=g).tolist()) for _ in range(shuffles)]
            r['order'] = dict(applicable=True, saved=r['test'], shuffled_mean=mean(sh), shuffled_sd=sd(sh), shuffled_min=min(sh),
                              shuffled_max=max(sh), all_passing=one(n_factors=pool.n), n_orders=shuffles, seed=seed)
    if backtest:
        r['backtest'] = mk.backtest(pred)
    return r


def read_usage(files, prices=None):
    files = [files] if isinstance(files, str) else list(files)
    n = i = o = 0; cost = 0.0; priced = True
    for f in files:
        for line in open(f):
            try: u = json.loads(line)
            except ValueError: continue
            ti = (u.get('input_tokens') or 0) + (u.get('cache_read_input_tokens') or 0) + (u.get('cache_creation_input_tokens') or 0)
            to = u.get('output_tokens') or 0
            n += 1; i += ti; o += to
            p = (prices or {}).get(u.get('model'))
            if p: cost += (ti * p[0] + to * p[1]) / 1e6
            else: priced = False
    return dict(calls=n, input_tokens=i, output_tokens=o, usd=cost if (prices and priced) else None)


def audit(man, base='.', log=print, cache=None):
    """cache: a directory; the result of every pool is stored there and reused when the audit is run again
    with the same pool file and settings, so an interrupted audit does not start from zero."""
    t0 = time.time()
    P = lambda x: x if os.path.isabs(x) else os.path.normpath(os.path.join(base, x))
    if cache: os.makedirs(cache, exist_ok=True)
    def cached(tag, path, extra, fn):
        if not cache: return fn()
        import hashlib
        st_ = os.stat(P(path))
        key = json.dumps([tag, P(path), st_.st_size, int(st_.st_mtime), man['market'], P(man['qlib_path']), man.get('periods', {}),
                          man.get('metric', 'ic'), man.get('label_days', 20), man.get('n_factors', 15), extra], sort_keys=True, default=str)
        fn_ = os.path.join(cache, hashlib.sha1(key.encode()).hexdigest() + '.json')
        if os.path.exists(fn_):
            try: return json.load(open(fn_))
            except ValueError: pass
        r = fn(); json.dump(r, open(fn_ + '.tmp', 'w'), default=str); os.replace(fn_ + '.tmp', fn_)
        return r
    per = man.get('periods', {}); metric = man.get('metric', 'ic'); K = int(man.get('order_shuffles', 20)); seed = int(man.get('seed', 0))
    kw = dict(label_days=man.get('label_days', 20), n_factors=man.get('n_factors', 15), device=man.get('device'))
    mk = Market(man['market'], P(man['qlib_path']), per, **kw)
    groups = [g for g in ('method', 'baseline') if man.get(g)]
    R = dict(manifest=man, metric=metric, device=str(mk.y.device), checks={}, warnings=[])
    W = R['warnings'].append
    runs = {g: [] for g in groups}

    # ---- standard pass: final pools (C2, C3, C4, C7), snapshots (C5), seed pool (C1)
    seed_res = None
    if man.get('seed_pool'):
        pool = mk.load(P(man['seed_pool']))
        seed_res = score_pool(mk, pool, metric, K, seed, backtest=man.get('backtest', True))
        seed_res['factors'] = mk.factor_stats(pool); del pool
        log(f"seed pool: test {metric} {seed_res['test']:.2f}")
    for g in groups:
        for k, run in enumerate(man[g]['runs']):
            run = {'pool': run} if isinstance(run, str) else run
            # a group may set its own order_shuffles / backtest (e.g. 0 / false for a baseline that was audited before)
            Kg = int(man[g].get('order_shuffles', K)); bt = man[g].get('backtest', man.get('backtest', True))
            def final(run=run, k=k, Kg=Kg, bt=bt):
                pool = mk.load(P(run['pool']))
                r = score_pool(mk, pool, metric, Kg, seed + k, backtest=bt)
                r['factors'] = mk.factor_stats(pool)
                return r
            r = cached('final', run['pool'], [Kg, seed + k, bool(bt)], final)
            r['snapshots'] = {}
            for lab, sp in (run.get('snapshots') or {}).items():
                if not os.path.exists(P(sp)): W(f'snapshot not found: {sp}'); continue
                def snap(sp=sp):
                    s = mk.load(P(sp)); pr, _ = mk.combine(s)
                    return dict(test=100 * mk.metrics(pr)['test'][metric], n_factors=s.n,
                                mining_abs_ric=100 * s.ric_s[mk.mining].mean(0).abs().mean().item())
                r['snapshots'][str(lab)] = cached('snapshot', sp, [], snap)
            if run.get('usage'):
                u = run['usage']; r['usage'] = read_usage([P(x) for x in ([u] if isinstance(u, str) else u)], man.get('prices'))
            runs[g].append(r)
            log(f"{g} run {k}: test {metric} {r['test']:.2f}" + (f", shuffled {r['order']['shuffled_mean']:.2f} (sd {r['order']['shuffled_sd']:.2f})"
                if r.get('order', {}).get('applicable') else ''))
    R['runs'] = runs; R['seed_pool'] = seed_res
    C = R['checks']
    col = lambda g, f: [f(r) for r in runs.get(g, [])]
    T = {g: col(g, lambda r: r['test']) for g in groups}

    # C1
    C['C1_seed_reference'] = None if seed_res is None else dict(
        test=seed_res['test'], test_ric=100 * seed_res['periods']['test']['ric'],
        net_ar=seed_res.get('backtest', {}).get('net', {}).get('ar'),
        **{f'{g}_minus_seed': mean(T[g]) - seed_res['test'] for g in groups},
        **{f'{g}_runs_above_seed': int(sum(v > seed_res['test'] for v in T[g])) for g in groups})
    # C2
    if len(groups) == 2:
        for g in groups:
            if len(T[g]) < 3: W(f'C2: {g} has {len(T[g])} run(s); at least 3 are needed for a comparison')
        C['C2_matched_baseline'] = dict(method_mean=mean(T['method']), method_sd=sd(T['method']), n_method=len(T['method']),
                                        baseline_mean=mean(T['baseline']), baseline_sd=sd(T['baseline']), n_baseline=len(T['baseline']),
                                        difference=mean(T['method']) - mean(T['baseline']), welch_t=welch(T['method'], T['baseline']))
    else:
        W('C2: no baseline runs given; the method is not compared with a matched baseline')
    # C3
    c3 = {}
    for g in groups:
        o = [r['order'] for r in runs[g] if r.get('order', {}).get('applicable')]
        na = [r['order']['reason'] for r in runs[g] if r.get('order') and not r['order']['applicable']]
        c3[g] = dict(applicable=len(o), not_applicable=len(na), reason=na[0] if na else None,
                     saved_mean=mean([x['saved'] for x in o]), shuffled_mean=mean([x['shuffled_mean'] for x in o]),
                     order_sd=mean([x['shuffled_sd'] for x in o]), all_passing_mean=mean([x['all_passing'] for x in o]),
                     shuffled_means=[x['shuffled_mean'] for x in o])
    if len(groups) == 2 and c3['method']['applicable'] > 1 and c3['baseline']['applicable'] > 1:
        a, b = c3['method']['shuffled_means'], c3['baseline']['shuffled_means']
        c3['difference_shuffled'] = mean(a) - mean(b); c3['welch_t_shuffled'] = welch(a, b)
    C['C3_order_sensitivity'] = c3
    # C4
    c4 = {g: dict(run_sd=sd(T[g]), run_sd_shuffled=sd(c3[g]['shuffled_means']), order_sd=c3[g]['order_sd'], n=len(T[g])) for g in groups}
    if 'C2_matched_baseline' in C:
        d = C['C2_matched_baseline']['difference']; t = C['C2_matched_baseline']['welch_t']
        osd = [c3[g]['order_sd'] for g in groups if c3[g]['order_sd'] is not None]
        c4['difference'] = d
        c4['within_run_noise'] = None if t is None else bool(abs(t) < 2)
        c4['within_order_noise'] = bool(abs(d) < max(osd)) if osd else None
        if c4['within_run_noise']: W(f'C4: the difference to the baseline ({d:+.2f}) is less than two standard errors of the run-to-run spread')
        if c4['within_order_noise']: W(f'C4: the difference to the baseline ({d:+.2f}) is smaller than the standard deviation that '
                                       f'the factor order alone gives one pool ({max(osd):.2f})')
    C['C4_noise'] = c4
    # C5
    c5 = {}
    for g in groups:
        labs = []
        for r in runs[g]:
            for l in r['snapshots']:
                if l not in labs: labs.append(l)
        if not labs: continue
        rows = {l: dict(test=mean([r['snapshots'][l]['test'] for r in runs[g] if l in r['snapshots']]),
                        mining_abs_ric=mean([r['snapshots'][l]['mining_abs_ric'] for r in runs[g] if l in r['snapshots']]),
                        n=sum(l in r['snapshots'] for r in runs[g])) for l in labs}
        rows['final'] = dict(test=mean(T[g]), mining_abs_ric=mean([r['factors']['mining_abs_ric'] for r in runs[g]]), n=len(T[g]))
        pairs = [(r['test'] - r['snapshots'][labs[0]]['test']) for r in runs[g] if labs[0] in r['snapshots']]
        c5[g] = dict(course=rows, first_snapshot=labs[0], final_minus_first=mean(pairs), final_minus_first_sd=sd(pairs),
                     mining_final_minus_first=rows['final']['mining_abs_ric'] - rows[labs[0]]['mining_abs_ric'])
    C['C5_course_of_search'] = c5 or None
    # C7
    keys = ['mining_abs_ric', 'test_abs_ric', 'test_ric_with_mining_sign', 'usable_on_mining', 'sign_kept', 'mean_abs_corr', 'tokens', 'with_volume']
    C['C7_factor_level'] = {g: {k: mean([r['factors'][k] for r in runs[g] if r['factors'].get(k) is not None]) for k in keys} for g in groups}
    if seed_res: C['C7_factor_level']['seed_pool'] = {k: seed_res['factors'].get(k) for k in keys}
    # C8
    c8 = {}
    for g in groups:
        u = [r['usage'] for r in runs[g] if r.get('usage')]
        if u: c8[g] = dict(runs_with_log=len(u), calls=mean([x['calls'] for x in u]), input_tokens=mean([x['input_tokens'] for x in u]),
                           output_tokens=mean([x['output_tokens'] for x in u]),
                           usd=mean([x['usd'] for x in u]) if all(x['usd'] is not None for x in u) else None)
    C['C8_cost'] = c8 or None
    if not c8: W('C8: no usage logs given; cost is not reported')

    # ---- later pass (C6): the same final pools on a window after the test period
    later_end = per.get('later_end')
    if later_end:
        del mk
        if torch.cuda.is_available(): torch.cuda.empty_cache()
        kwl = dict(kw, device=man.get('later_device', kw.get('device')))      # optional: device of the later pass
        ml = Market(man['market'], P(man['qlib_path']), per, end=str(later_end), **kwl)
        L = {}; TP = {}
        def later(path):
            pool = ml.load(P(path)); pr, _ = ml.combine(pool); m = ml.metrics(pr)
            m['later'].update(ml.price_ic(pr, 'later'))      # after the test period: IC from prices over the index members
            tp = ml.price_ic(pr, 'test')
            f = ml.factor_stats(pool)
            return dict(later=100 * m['later'][metric], later_ric=100 * m['later']['ric'], days=m['later']['days'],
                        test_recomputed=100 * m['test'][metric], test_price=100 * tp[metric], later_abs_ric=f.get('later_abs_ric'),
                        min_daily_pred_std=m['later']['min_daily_pred_std'])
        for g in groups:
            L[g] = []; TP[g] = []
            for k, run in enumerate(man[g]['runs']):
                run = {'pool': run} if isinstance(run, str) else run
                x = cached('later', run['pool'], [str(later_end), 'price2', str(man.get('later_device'))], lambda run=run: later(run['pool'])); runs[g][k]['later'] = x; L[g].append(x['later']); TP[g].append(x['test_price'])
                log(f"{g} run {k}: later {metric} {x['later']:.2f}")
        c6 = dict(window=[str(ml.dates[ml.seg['later'].start].date()), str(ml.dates[ml.seg['later'].stop - 1].date())],
                  days=int(ml.seg['later'].stop - ml.seg['later'].start), label_days_note=
                  'the label of a day needs prices label_days later; the data must reach that far past later_end')
        if man.get('seed_pool'): c6['seed_pool'] = later(man['seed_pool'])
        for g in groups: c6[g] = dict(test_mean=mean(TP[g]), later_mean=mean(L[g]), later_sd=sd(L[g]), n=len(L[g]))
        if len(groups) == 2:
            c6['difference_test'] = mean(TP['method']) - mean(TP['baseline']); c6['welch_t_test'] = welch(TP['method'], TP['baseline'])
            c6['difference_later'] = mean(L['method']) - mean(L['baseline']); c6['welch_t_later'] = welch(L['method'], L['baseline'])
            c6['sign_kept'] = bool(c6['difference_test'] * c6['difference_later'] > 0)
            if not c6['sign_kept']: W('C6: the sign of the difference to the baseline changes after the test period')
        a = sum((T[g] for g in groups), []); b = sum((L[g] for g in groups), [])
        if len(a) > 2:
            c6['corr_test_later_across_runs'] = float(np.corrcoef(a, b)[0, 1]); c6['corr_n'] = len(a)
        C['C6_later_period'] = c6
    else:
        C['C6_later_period'] = None; W('C6: no later_end given; nothing is evaluated after the test period')
    for g in groups:
        for r in runs[g]:
            if min(v['min_daily_pred_std'] for v in r['periods'].values()) < 1e-3 and metric == 'ic':
                W('the prediction is nearly constant on some days, where the official Pearson IC is a covariance: use metric: ric'); break
    R['seconds'] = time.time() - t0
    return R


# -------------------------------------------------------------------- report
def f(x, d=2, plus=False):
    return 'n/a' if x is None or (isinstance(x, float) and x != x) else (f'{x:+.{d}f}' if plus else f'{x:.{d}f}')


def report_md(R):
    C = R['checks']; man = R['manifest']; M = R['metric']; groups = list(R['runs'])
    name = {g: man[g].get('name', g) for g in groups}
    per = man.get('periods', {})
    L = [f"# alphacheck audit: {name.get('method', '')}", '',
         f"Market `{man['market']}`, headline score: test {'rank IC' if M == 'ric' else 'IC'} x 100 of the combined signal "
         f"(20-day label unless changed). Test period {per.get('test_start', '2022-07-01')} to {per.get('test_end', '2025-06-30')}.", '']
    if R['warnings']:
        L += ['## Warnings', ''] + [f'- {w}' for w in R['warnings']] + ['']
    L += ['## Runs', '', f'| Group | Run | Test {M} | Rank IC | Shuffled mean | Order sd | Net AR % | MDD % | SR |', '|---|---|---|---|---|---|---|---|---|']
    def row(lab, k, r):
        o = r.get('order', {}); b = r.get('backtest', {}).get('net', {})
        return (f"| {lab} | {k} | {f(r['test'])} | {f(100 * r['periods']['test']['ric'])} | {f(o.get('shuffled_mean'))} | {f(o.get('shuffled_sd'))} | "
                f"{f(None if not b else 100 * b['ar'])} | {f(None if not b else 100 * b['mdd'], 1)} | {f(b.get('sr'))} |")
    if R['seed_pool']: L.append(row('seed pool', '-', R['seed_pool']))
    for g in groups: L += [row(name[g], k, r) for k, r in enumerate(R['runs'][g])]
    L.append('')
    c = C['C1_seed_reference']; L += ['## C1 Seed reference: does the search beat its starting pool?', '']
    L += ['Not run: no seed pool given.', ''] if not c else [f"Seed pool without any model call: {f(c['test'])}. " + ' '.join(
        f"{name[g]}: mean {f(c[g + '_minus_seed'], plus=True)} against the seed pool, {c[g + '_runs_above_seed']} of {len(R['runs'][g])} runs above it."
        for g in groups), '']
    c = C.get('C2_matched_baseline'); L += ['## C2 Matched baseline: is the gain from the method or from the model?', '']
    L += ['Not run: no baseline.', ''] if not c else [
        f"{name['method']}: {f(c['method_mean'])} (sd {f(c['method_sd'])}, n={c['n_method']}). {name['baseline']}: {f(c['baseline_mean'])} "
        f"(sd {f(c['baseline_sd'])}, n={c['n_baseline']}). Difference {f(c['difference'], plus=True)}, Welch t {f(c['welch_t'], 1, True)} (uncorrected).", '']
    c = C['C3_order_sensitivity']; L += ['## C3 Order sensitivity: does the score depend on the order of the pool file?', '']
    for g in groups:
        x = c[g]
        if x['applicable']:
            L.append(f"{name[g]}: saved order {f(x['saved_mean'])}, mean over random orders {f(x['shuffled_mean'])}, "
                     f"sd from the order alone {f(x['order_sd'])}, all passing factors {f(x['all_passing_mean'])} ({x['applicable']} pools).")
        if x['not_applicable']: L.append(f"{name[g]}: not applicable for {x['not_applicable']} pool(s): {x['reason']}.")
    if 'difference_shuffled' in c: L.append(f"Difference on the shuffled score: {f(c['difference_shuffled'], plus=True)}, Welch t {f(c['welch_t_shuffled'], 1, True)}.")
    L.append('')
    c = C['C4_noise']; L += ['## C4 Noise: is the difference larger than the spread?', '']
    for g in groups: L.append(f"{name[g]}: sd between runs {f(c[g]['run_sd'])} (saved order), {f(c[g]['run_sd_shuffled'])} (averaged over orders); sd from the order within a pool {f(c[g]['order_sd'])}.")
    if 'difference' in c: L.append(f"Difference {f(c['difference'], plus=True)}: within run-to-run noise (|t| < 2): {c['within_run_noise']}; smaller than the order sd of one pool: {c['within_order_noise']}.")
    L.append('')
    c = C['C5_course_of_search']; L += ['## C5 Course of the search: what do later calls add?', '']
    if not c: L += ['Not run: no snapshots given.', '']
    else:
        for g, x in c.items():
            L += [f'{name[g]}:', '', f'| Snapshot | Test {M} | Single-factor abs. rank IC, mining period | Runs |', '|---|---|---|---|']
            L += [f"| {l} | {f(v['test'])} | {f(v['mining_abs_ric'])} | {v['n']} |" for l, v in x['course'].items()]
            L += ['', f"Final minus snapshot {x['first_snapshot']}: test {f(x['final_minus_first'], plus=True)} (sd over runs {f(x['final_minus_first_sd'])}); "
                  f"mining-period single-factor rank IC {f(x['mining_final_minus_first'], plus=True)}.", '']
    c = C['C6_later_period']; L += ['## C6 Later period: does the order of the test period last?', '']
    if not c: L += ['Not run: no later_end given.', '']
    else:
        L.append(f"Window {c['window'][0]} to {c['window'][1]} ({c['days']} days), same pools, no new model calls.")
        if 'seed_pool' in c: L.append(f"Seed pool: {f(c['seed_pool']['later'])}.")
        for g in groups: L.append(f"{name[g]}: test {f(c[g]['test_mean'])}, later {f(c[g]['later_mean'])} (sd {f(c[g]['later_sd'])}, n={c[g]['n']}).")
        if 'difference_later' in c: L.append(f"Difference on the test period {f(c['difference_test'], plus=True)}, later {f(c['difference_later'], plus=True)} (Welch t {f(c['welch_t_later'], 1, True)}); sign kept: {c['sign_kept']}.")
        if 'corr_test_later_across_runs' in c: L.append(f"Correlation across the {c['corr_n']} runs between test score and later score: {f(c['corr_test_later_across_runs'])}.")
        L.append('')
    c = C['C7_factor_level']; L += ['## C7 Factor level: do the single factors hold up after the mining period?', '',
        '| Pools | Abs. rank IC mining | Abs. rank IC test | Usable on mining | Sign kept | Abs. corr. | Tokens | With volume |', '|---|---|---|---|---|---|---|---|']
    for g, x in c.items():
        L.append(f"| {name.get(g, 'seed pool')} | {f(x['mining_abs_ric'])} | {f(x['test_abs_ric'])} | {f(x['usable_on_mining'], 1)} | {f(x['sign_kept'])} | {f(x['mean_abs_corr'])} | {f(x['tokens'], 1)} | {f(x['with_volume'], 1)} |")
    L.append('')
    c = C['C8_cost']; L += ['## C8 Cost', '']
    if not c: L += ['Not run: no usage logs given.', '']
    else:
        for g, x in c.items():
            L.append(f"{name[g]}: {f(x['calls'], 0)} calls, {f(x['input_tokens'] / 1e6)}M input and {f(x['output_tokens'] / 1e6)}M output tokens per run"
                     + (f", {f(x['usd'])} USD at the prices of the manifest." if x['usd'] is not None else '; no price given for this model.'))
        L.append('')
    L.append(f"Runtime {R['seconds']:.0f} s on device {R.get('device', 'n/a')}.")
    return '\n'.join(L) + '\n'
