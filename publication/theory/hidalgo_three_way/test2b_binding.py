"""Test 2b: Binding Riccati Follow-up (Endogenous Surplus Reinvestment).

Post-hoc follow-up to Test 2 v1 sweeping the binding surplus-cost regime
c_youth in {0, 150, 200, 250, 350} at tau=10 (plus tau=0, c=0 baseline)
with fresh disjoint seeds 202501-202550 (50 worlds/cell; 144 cells = 7,200 worlds).

Reuses the exact tested simulation engine from test2_reinvestment.py without
modifying or overwriting any Test 2 v1 files.
Python 3.9 compatible; numba.njit(cache=True) accelerated.
"""
from __future__ import annotations

import argparse
import csv
import itertools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

_THIS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_THIS_DIR))

import test2_reinvestment as t2  # noqa: E402

OUT_DEFAULT = t2.OUT_DEFAULT
SEEDS = tuple(range(202501, 202551))
SCAFFOLDS = t2.SCAFFOLDS
INIT_STATES = t2.INIT_STATES
POPS = t2.POPS
BONUSES = t2.BONUSES
REGIMES = ((0, 0), (10, 0), (10, 150), (10, 200), (10, 250), (10, 350))
PAID_COSTS = (150, 200, 250, 350)
YEARS = t2.YEARS
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 202950

OUT_KEYS = t2.OUT_KEYS
CELL_KEYS = t2.CELL_KEYS

WORLDS_FILE = 'test2b_worlds.csv'
SUMMARY_FILE = 'test2b_summary.csv'
CONTRASTS_FILE = 'test2b_contrasts.csv'
REPORT_FILE = 'test2b_REPORT.md'


def make_grid():
    for scaffold, init_state, pop, bonus, (tau, c_youth) in itertools.product(
        SCAFFOLDS, INIT_STATES, POPS, BONUSES, REGIMES
    ):
        yield dict(
            scaffold=scaffold,
            init_state=init_state,
            N=pop,
            bonus=bonus,
            tau=tau,
            c_youth=c_youth,
        )


def run_task(task):
    cfg, seed = task
    res = t2.simulate(
        cfg['scaffold'],
        seed,
        years=YEARS,
        pop=cfg['N'],
        tau=cfg['tau'],
        c_youth=cfg['c_youth'],
        bonus=cfg['bonus'],
        init_state=cfg['init_state'],
    )
    row = {
        'scaffold': cfg['scaffold'],
        'b_star': res['b_star'],
        'init_state': cfg['init_state'],
        'N': cfg['N'],
        'bonus': cfg['bonus'],
        'tau': cfg['tau'],
        'c_youth': cfg['c_youth'],
        'seed': seed,
    }
    for k in OUT_KEYS:
        v = res[k]
        row[k] = '' if math.isnan(v) else v
    return row


def load_worlds(worlds_path):
    with worlds_path.open() as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ('b_star', 'N', 'bonus', 'tau', 'c_youth', 'seed'):
            r[k] = int(r[k])
        for k in OUT_KEYS:
            r[k] = t2._to_float(r[k])
    return rows


def replay_verify(worlds_path, n_samples=6, abs_tol=1e-12):
    """Deterministically replay n_samples spread across test2b_worlds.csv."""
    rows = load_worlds(worlds_path)
    # Pick 6 well-spread rows spanning scaffolds, init_states, N, bonuses, and binding costs.
    targets = [
        ('disjoint', 'empty', 25, 1, 10, 150),
        ('disjoint', 'endowed', 100, 3, 10, 200),
        ('mid', 'empty', 25, 1, 10, 250),
        ('mid', 'endowed', 100, 3, 10, 350),
        ('shared', 'empty', 25, 3, 10, 250),
        ('shared', 'endowed', 100, 1, 0, 0),
    ]
    by_key = {}
    for r in rows:
        ck = (r['scaffold'], r['init_state'], r['N'], r['bonus'], r['tau'], r['c_youth'])
        by_key.setdefault(ck, []).append(r)

    chosen = []
    for i, ck in enumerate(targets[:n_samples]):
        g = sorted(by_key[ck], key=lambda x: x['seed'])
        chosen.append(g[(i * 9) % len(g)])

    results = []
    for r in chosen:
        replay = t2.simulate(
            r['scaffold'],
            r['seed'],
            years=YEARS,
            pop=r['N'],
            tau=r['tau'],
            c_youth=r['c_youth'],
            bonus=r['bonus'],
            init_state=r['init_state'],
        )
        max_err = 0.0
        assert replay['b_star'] == r['b_star']
        for k in OUT_KEYS:
            a = r[k]
            b = replay[k]
            if math.isnan(a) and math.isnan(b):
                continue
            assert not (math.isnan(a) or math.isnan(b)), f'NaN mismatch on {k}'
            err = abs(a - b)
            if err > max_err:
                max_err = err
            assert err <= abs_tol, f'Replay mismatch on {k}: {a} vs {b} (err={err})'
        results.append({
            'scaffold': r['scaffold'],
            'init_state': r['init_state'],
            'N': r['N'],
            'bonus': r['bonus'],
            'tau': r['tau'],
            'c_youth': r['c_youth'],
            'seed': r['seed'],
            'late': r['late'],
            'support_rate': r['support_rate'],
            'max_abs_err': max_err,
        })
    print(f'Replay verification passed: {len(results)}/{n_samples} rows (abs_tol={abs_tol})')
    return results


def analyze(out_dir):
    worlds_path = out_dir / WORLDS_FILE
    rows = load_worlds(worlds_path)

    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in CELL_KEYS), []).append(r)

    summary = []
    for k in sorted(groups):
        g = groups[k]
        lates = np.array([x['late'] for x in g], dtype=float)
        supp_tot = sum(x['supported_total'] for x in g)
        juv_tot = sum(x['juvenile_years'] for x in g)
        denied_tot = sum(x['denied_total'] for x in g)
        lsupp_tot = sum(x['late_supported'] for x in g)
        ljuv_tot = sum(x['late_juvenile_years'] for x in g)
        ldenied_tot = ljuv_tot - lsupp_tot
        sr_vals = np.array([x['support_rate'] for x in g], dtype=float)
        lsr_vals = np.array([x['late_support_rate'] for x in g], dtype=float)
        firsts = [x['first_target'] for x in g if x['first_target'] >= 0]

        mean_sr = float(np.nanmean(sr_vals)) if np.any(~np.isnan(sr_vals)) else ''
        pooled_sr = (supp_tot / juv_tot) if juv_tot > 0 else ''
        mean_lsr = float(np.nanmean(lsr_vals)) if np.any(~np.isnan(lsr_vals)) else ''
        pooled_lsr = (lsupp_tot / ljuv_tot) if ljuv_tot > 0 else ''

        rec = dict(zip(CELL_KEYS, k))
        rec.update(
            n=len(g),
            mean_late=float(np.mean(lates)),
            sd_late=float(np.std(lates, ddof=1)),
            persistence=float(np.mean([x['persist'] for x in g])),
            late_persist=float(np.mean([x['late_persist'] for x in g])),
            converged=float(np.mean([x['converged'] for x in g])),
            adult_late=float(np.mean([x['adult_late'] for x in g])),
            support_rate=mean_sr,
            support_rate_pooled=pooled_sr,
            late_support_rate=mean_lsr,
            late_support_rate_pooled=pooled_lsr,
            denied_total=int(denied_tot),
            juvenile_years=int(juv_tot),
            late_denied=int(ldenied_tot),
            late_juvenile_years=int(ljuv_tot),
            mean_surplus_per_adult=float(np.mean([x['mean_surplus_per_adult'] for x in g])),
            late_surplus_per_adult=float(np.mean([x['late_surplus_per_adult'] for x in g])),
            late_aux_products=float(np.mean([x['late_aux_products'] for x in g])),
            mean_first_target=float(np.mean(firsts)) if firsts else '',
            frac_ever_target=float(len(firsts) / len(g)),
            max_provider_use=int(max(x['max_provider_use'] for x in g)),
            max_support_excess=int(max(x['max_support_excess'] for x in g)),
        )
        summary.append(rec)

    t2.write_csv(out_dir / SUMMARY_FILE, summary)

    # Seed-paired percentile bootstrap (5,000 replicates).
    rng = np.random.default_rng(BOOTSTRAP_SEED)
    b_map = {'disjoint': 5, 'mid': 4, 'shared': 3}

    def cell_key(scaffold, init_state, pop, bonus, tau, c_youth):
        return (scaffold, b_map[scaffold], init_state, pop, bonus, tau, c_youth)

    def metric_vec(ck, metric):
        g = sorted(groups[ck], key=lambda x: x['seed'])
        return np.array([x[metric] for x in g], dtype=float), [x['seed'] for x in g]

    contrasts = []

    def add_contrast(family, label, metric, ks, weights, meta):
        vecs = [metric_vec(ck, metric) for ck in ks]
        seeds0 = vecs[0][1]
        for _, s in vecs[1:]:
            assert s == seeds0
        delta = np.zeros(len(seeds0), dtype=float)
        for (v, _), w in zip(vecs, weights):
            delta += w * v
        if np.any(np.isnan(delta)):
            return
        idx = rng.integers(len(delta), size=(BOOTSTRAP_REPS, len(delta)))
        boot = delta[idx].mean(axis=1)
        lo, hi = np.quantile(boot, (0.025, 0.975))
        rec = {
            'family': family,
            'contrast': label,
            'metric': metric,
            'scaffold': meta.get('scaffold', 'compare'),
            'init_state': meta.get('init_state', 'compare'),
            'N': meta.get('N', ''),
            'bonus': meta.get('bonus', ''),
            'tau': meta.get('tau', ''),
            'c_youth': meta.get('c_youth', ''),
            'n': len(delta),
            'difference': float(delta.mean()),
            'ci95_low': float(lo),
            'ci95_high': float(hi),
        }
        contrasts.append(rec)

    # 1. Scaffold contrasts: shared vs disjoint, mid vs disjoint, shared vs mid.
    for init_state, pop, bonus, (tau, c_youth) in itertools.product(
        INIT_STATES, POPS, BONUSES, REGIMES
    ):
        meta = dict(init_state=init_state, N=pop, bonus=bonus, tau=tau, c_youth=c_youth)
        ks_sd = [cell_key('shared', init_state, pop, bonus, tau, c_youth),
                 cell_key('disjoint', init_state, pop, bonus, tau, c_youth)]
        ks_md = [cell_key('mid', init_state, pop, bonus, tau, c_youth),
                 cell_key('disjoint', init_state, pop, bonus, tau, c_youth)]
        ks_sm = [cell_key('shared', init_state, pop, bonus, tau, c_youth),
                 cell_key('mid', init_state, pop, bonus, tau, c_youth)]
        for metric in ('late', 'persist', 'late_surplus_per_adult', 'late_aux_products'):
            add_contrast('scaffold', 'shared_minus_disjoint', metric, ks_sd, (1.0, -1.0), meta)
        for metric in ('late', 'late_surplus_per_adult'):
            add_contrast('scaffold', 'mid_minus_disjoint', metric, ks_md, (1.0, -1.0), meta)
            add_contrast('scaffold', 'shared_minus_mid', metric, ks_sm, (1.0, -1.0), meta)
        if tau == 10:
            for metric in ('support_rate', 'late_support_rate'):
                add_contrast('scaffold', 'shared_minus_disjoint', metric, ks_sd, (1.0, -1.0), meta)
                add_contrast('scaffold', 'mid_minus_disjoint', metric, ks_md, (1.0, -1.0), meta)
                add_contrast('scaffold', 'shared_minus_mid', metric, ks_sm, (1.0, -1.0), meta)

    # 2. Riccati feedback contrasts: bonus=3 minus bonus=1.
    for scaffold, init_state, pop, (tau, c_youth) in itertools.product(
        SCAFFOLDS, INIT_STATES, POPS, REGIMES
    ):
        meta = dict(scaffold=scaffold, init_state=init_state, N=pop, tau=tau, c_youth=c_youth)
        ks = [cell_key(scaffold, init_state, pop, 3, tau, c_youth),
              cell_key(scaffold, init_state, pop, 1, tau, c_youth)]
        for metric in ('late', 'persist', 'mean_surplus_per_adult', 'late_surplus_per_adult'):
            add_contrast('riccati', 'bonus3_minus_bonus1', metric, ks, (1.0, -1.0), meta)
        if tau == 10:
            for metric in ('support_rate', 'late_support_rate'):
                add_contrast('riccati', 'bonus3_minus_bonus1', metric, ks, (1.0, -1.0), meta)

    # 3. Initial state (hysteresis) contrasts: endowed minus empty.
    for scaffold, pop, bonus, (tau, c_youth) in itertools.product(
        SCAFFOLDS, POPS, BONUSES, REGIMES
    ):
        meta = dict(scaffold=scaffold, N=pop, bonus=bonus, tau=tau, c_youth=c_youth)
        ks = [cell_key(scaffold, 'endowed', pop, bonus, tau, c_youth),
              cell_key(scaffold, 'empty', pop, bonus, tau, c_youth)]
        for metric in ('late', 'persist', 'late_surplus_per_adult'):
            add_contrast('hysteresis', 'endowed_minus_empty', metric, ks, (1.0, -1.0), meta)
        if tau == 10:
            for metric in ('support_rate', 'late_support_rate'):
                add_contrast('hysteresis', 'endowed_minus_empty', metric, ks, (1.0, -1.0), meta)

    # 4. Regime contrasts: tau=10 vs tau=0 free; paid vs free at tau=10.
    for scaffold, init_state, pop, bonus in itertools.product(
        SCAFFOLDS, INIT_STATES, POPS, BONUSES
    ):
        base_meta = dict(scaffold=scaffold, init_state=init_state, N=pop, bonus=bonus)
        c0 = cell_key(scaffold, init_state, pop, bonus, 0, 0)
        cf = cell_key(scaffold, init_state, pop, bonus, 10, 0)
        add_contrast('regime', 'tau10_free_minus_tau0_free', 'late', [cf, c0], (1.0, -1.0),
                     {**base_meta, 'tau': 10, 'c_youth': 0})
        for cy in PAID_COSTS:
            cp = cell_key(scaffold, init_state, pop, bonus, 10, cy)
            m = {**base_meta, 'tau': 10, 'c_youth': cy}
            add_contrast('regime', 'tau10_paid_minus_tau10_free', 'late', [cp, cf], (1.0, -1.0), m)
            add_contrast('regime', 'tau10_paid_minus_tau10_free', 'support_rate', [cp, cf], (1.0, -1.0), m)
            add_contrast('regime', 'tau10_paid_minus_tau10_free', 'late_support_rate', [cp, cf], (1.0, -1.0), m)
            add_contrast('regime', 'tau10_paid_minus_tau0_free', 'late', [cp, c0], (1.0, -1.0), m)

    # 5. Demographic scale contrasts: N=100 minus N=25.
    for scaffold, init_state, bonus, (tau, c_youth) in itertools.product(
        SCAFFOLDS, INIT_STATES, BONUSES, REGIMES
    ):
        meta = dict(scaffold=scaffold, init_state=init_state, bonus=bonus, tau=tau, c_youth=c_youth)
        ks = [cell_key(scaffold, init_state, 100, bonus, tau, c_youth),
              cell_key(scaffold, init_state, 25, bonus, tau, c_youth)]
        add_contrast('scale', 'N100_minus_N25', 'late', ks, (1.0, -1.0), meta)
        if tau == 10:
            add_contrast('scale', 'N100_minus_N25', 'support_rate', ks, (1.0, -1.0), meta)

    # 6. Key 2-way interactions.
    for init_state, pop, (tau, c_youth) in itertools.product(INIT_STATES, POPS, REGIMES):
        meta = dict(init_state=init_state, N=pop, tau=tau, c_youth=c_youth)
        ks_sd = [
            cell_key('shared', init_state, pop, 3, tau, c_youth),
            cell_key('shared', init_state, pop, 1, tau, c_youth),
            cell_key('disjoint', init_state, pop, 3, tau, c_youth),
            cell_key('disjoint', init_state, pop, 1, tau, c_youth),
        ]
        ks_md = [
            cell_key('mid', init_state, pop, 3, tau, c_youth),
            cell_key('mid', init_state, pop, 1, tau, c_youth),
            cell_key('disjoint', init_state, pop, 3, tau, c_youth),
            cell_key('disjoint', init_state, pop, 1, tau, c_youth),
        ]
        add_contrast('interaction', 'riccati_x_scaffold_shared_vs_disjoint',
                     'late', ks_sd, (1.0, -1.0, -1.0, 1.0), meta)
        add_contrast('interaction', 'riccati_x_scaffold_mid_vs_disjoint',
                     'late', ks_md, (1.0, -1.0, -1.0, 1.0), meta)
        if tau == 10:
            add_contrast('interaction', 'riccati_x_scaffold_shared_vs_disjoint',
                         'support_rate', ks_sd, (1.0, -1.0, -1.0, 1.0), meta)
            add_contrast('interaction', 'riccati_x_scaffold_mid_vs_disjoint',
                         'support_rate', ks_md, (1.0, -1.0, -1.0, 1.0), meta)

    for init_state, pop, bonus in itertools.product(INIT_STATES, POPS, BONUSES):
        meta = dict(init_state=init_state, N=pop, bonus=bonus, tau=10, c_youth=0)
        ks = [
            cell_key('shared', init_state, pop, bonus, 10, 0),
            cell_key('shared', init_state, pop, bonus, 0, 0),
            cell_key('disjoint', init_state, pop, bonus, 10, 0),
            cell_key('disjoint', init_state, pop, bonus, 0, 0),
        ]
        add_contrast('interaction', 'juvenility_x_scaffold_shared_vs_disjoint',
                     'late', ks, (1.0, -1.0, -1.0, 1.0), meta)

    t2.write_csv(out_dir / CONTRASTS_FILE, contrasts)
    digest = t2.sha256_file(worlds_path)
    print('Analyzed', len(rows), 'worlds,', len(summary), 'cells,', len(contrasts), 'contrasts')
    print(f'SHA256({WORLDS_FILE}):', digest)
    return summary, contrasts, digest


def main():
    parser = argparse.ArgumentParser(description='Run Test 2b: Binding Riccati Follow-up')
    parser.add_argument('--workers', type=int, default=4)
    parser.add_argument('--output', type=Path, default=OUT_DEFAULT)
    parser.add_argument('--analyze-only', action='store_true')
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()

    out_dir = args.output
    out_dir.mkdir(parents=True, exist_ok=True)

    if not args.analyze_only:
        t0 = time.time()
        # Warm up numba compilation in main process before spawning workers.
        _ = t2.simulate('disjoint', 999999, years=10, pop=10, tau=10, c_youth=200.0, bonus=1, init_state='endowed')
        tasks = [(cfg, seed) for cfg in make_grid() for seed in SEEDS]
        rows = []
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for i, row in enumerate(ex.map(run_task, tasks, chunksize=8), 1):
                rows.append(row)
                if i % 900 == 0:
                    print('progress', i, '/', len(tasks), f'({time.time() - t0:.1f}s)', flush=True)
        t2.write_csv(out_dir / WORLDS_FILE, rows)
        print('Finished', len(rows), 'worlds in', f'{time.time() - t0:.1f}s', flush=True)

    analyze(out_dir)
    if args.verify:
        replay_verify(out_dir / WORLDS_FILE, n_samples=6)


if __name__ == '__main__':
    main()
