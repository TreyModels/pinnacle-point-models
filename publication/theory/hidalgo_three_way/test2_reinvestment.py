"""Test 2: Endogenous Surplus Reinvestment (Hidalgo Riccati Feedback x Trey Juvenility).

Implements the frozen prospective protocol in
publication/theory/specs/hidalgo_three_way_v1.md (Test 2, seeds 202001-202050).
Python 3.9 compatible; numba.njit(cache=True) accelerated.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from numba import njit

_THEORY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_THEORY_DIR / 'three_way_v3'))
sys.path.insert(0, str(_THEORY_DIR / 'components'))

from design import calibrated_adult_survival, lifetime_mean  # noqa: E402
import model as old  # noqa: E402

OUT_DEFAULT = _THEORY_DIR / 'results' / 'hidalgo_three_way_v1'
SEEDS = tuple(range(202001, 202051))
SCAFFOLDS = ('disjoint', 'mid', 'shared')
INIT_STATES = ('empty', 'endowed')
POPS = (25, 100)
BONUSES = (1, 3)
REGIMES = ((0, 0), (10, 0), (10, 10), (10, 30), (10, 60))
YEARS = 1000
BOOTSTRAP_REPS = 5000
BOOTSTRAP_SEED = 202900


def mid_graph():
    """Matched 5-step target graph with exact bottleneck b* == 4.

    Active target components: c0(3), c1(1).
    Products (4 total, all pay=20, budget=100, assembly=1):
      - bow (target): [c0, c1] -> 3+1+1 = 5 steps
      - a1 (bridge aux): [c0] -> 3+1 = 4 steps
      - net (disjoint aux): [other_cord(2)] -> 2+1 = 3 steps
      - spear (disjoint aux): [other_shaft(1), other_point(1), other_adhesive(2)] -> 5 steps
    Auxiliary nominal step multiset is {3, 4, 5}, matching shared and disjoint.
    """
    names = [
        'c0', 'c1', 'other_cord', 'other_shaft', 'other_point', 'other_adhesive',
        'bow', 'a1', 'net', 'spear',
    ]
    base = [3, 1, 2, 1, 1, 2, 1, 1, 1, 1]
    reqs = [
        [], [], [], [], [], [],
        [0, 1],
        [0],
        [2],
        [3, 4, 5],
    ]
    prod = [False] * 6 + [True] * 4
    pay = [20.0 if p else 0.0 for p in prod]
    eligible = list(prod)
    initial = [True] * len(names)
    budgets = [5.0 * p for p in pay]
    return dict(
        names=names,
        base=base,
        reqs=reqs,
        prod=prod,
        target=names.index('bow'),
        pay=pay,
        eligible=eligible,
        budgets=budgets,
        initial=initial,
    )


def build_graph(scaffold):
    if scaffold in ('shared', 'disjoint'):
        return old.graph(scaffold)
    if scaffold == 'mid':
        return mid_graph()
    raise ValueError('unknown scaffold: ' + str(scaffold))


def exact_bottleneck(net):
    return old.graph_metrics(net)['bottleneck']


@njit(cache=True)
def eligible_retry(year, deadline, age, tau):
    return deadline > 0 and year >= deadline and age >= tau


@njit(cache=True)
def core(base, req, gives, elig, pay, budget, initial, prod, target,
         u, seed, tau, qj, qa, c_youth, bonus_mult, endowed):
    np.random.seed(seed)
    years, N = u.shape
    n = len(base)
    A = 12.0
    V = 5.0
    m = 2.0
    cap = 3

    cost = np.empty(n)
    init_mask = 0
    teachmask = 0
    auxmask = 0
    for j in range(n):
        steps = base[j]
        for c in range(n):
            if req[j, c]:
                steps += base[c]
        cost[j] = steps * 0.2
        if initial[j]:
            init_mask |= 1 << j
        if elig[j]:
            teachmask |= 1 << j
            for c in range(n):
                if req[j, c]:
                    teachmask |= 1 << c
        if prod[j] and j != target:
            auxmask |= 1 << j

    start_mask = init_mask if endowed else 0
    held = np.full(N, start_mask, np.int64)
    gone = np.zeros(N, np.int64)
    tgt = np.full(N, -1, np.int64)
    need = np.zeros(N)
    effort = np.zeros(N)
    spent = np.zeros(N)
    age = np.full(N, tau, np.int64)
    retry = np.zeros((N, n), np.int64)
    birth = np.full(N, -1, np.int64)
    counts = np.zeros(n, np.int64)

    half = years // 2
    late = np.zeros(n)
    first_target = -1
    alive = True
    late_alive = True
    zero_years = 0
    late_zero_years = 0

    adult_obs = 0.0
    adult_skill = 0.0
    late_aux_sum = 0.0
    adult_years = 0.0
    late_adult_years = 0.0
    total_surplus = 0.0
    late_surplus = 0.0

    supported_total = 0
    denied_total = 0
    late_supported = 0
    late_denied = 0
    births = 0
    early_deaths = 0
    max_provider_use = 0
    max_support_excess = 0

    for y in range(years):
        counts[:] = 0
        adults = 0
        band_surplus = 0.0
        remaining = np.zeros(N, np.int64)
        order = np.random.permutation(N)

        for i in range(N):
            if age[i] >= tau:
                adults += 1
                if held[i] & teachmask:
                    remaining[i] = cap
                s_i = 0.0
                for j in range(n):
                    if held[i] & (1 << j):
                        counts[j] += 1
                        if prod[j]:
                            if j == target:
                                s_i += pay[j] * bonus_mult
                            else:
                                s_i += pay[j]
                band_surplus += s_i

        adult_years += adults
        total_surplus += band_surplus
        if y >= half:
            late_adult_years += adults
            late_surplus += band_surplus

        capacity = remaining.sum()
        issued = remaining.copy()

        # Endogenous surplus-funded youth provisioning (independent of teaching slots).
        if c_youth <= 0.0:
            max_supported = N
        else:
            max_supported = int(math.floor(band_surplus / c_youth))

        support = np.zeros(N, np.bool_)
        ns = 0
        requested = 0
        for z in range(N):
            i = order[z]
            if age[i] < tau:
                requested += 1
                if c_youth <= 0.0 or ns < max_supported:
                    support[i] = True
                    ns += 1

        if c_youth > 0.0:
            if band_surplus == 0.0:
                assert ns == 0
            assert ns <= max_supported
            if ns > max_supported:
                max_support_excess = max(max_support_excess, ns - max_supported)
        else:
            assert ns == requested

        supported_total += ns
        denied_total += requested - ns
        if y >= half:
            late_supported += ns
            late_denied += requested - ns

        used_teaching = 0
        for ii in range(N):
            i = order[ii]
            for j in range(n):
                if eligible_retry(y, retry[i, j], age[i], tau):
                    gone[i] &= ~(1 << j)
                    retry[i, j] = 0
            bonus = A if (support[i] and age[i] < tau) else 0.0
            left = A + bonus
            for _ in range(8):
                if left < 1e-9:
                    break
                if tgt[i] < 0:
                    j, rank = old.choose(
                        held[i], gone[i], n, elig, base, req, pay, cost,
                        counts, 0, N, V, A, m,
                    )
                    if j < 0:
                        break
                    tgt[i] = j
                    effort[i] = 0.0
                    spent[i] = 0.0
                    need[i] = 1.0 + np.floor(np.random.random() * rank)
                j = tgt[i]
                mult = 1.0
                for zz in range(N):
                    teacher = order[zz]
                    if teacher != i and remaining[teacher] > 0 and (held[teacher] & (1 << j)):
                        remaining[teacher] -= 1
                        mult = m
                        used_teaching += 1
                        break
                allowed = min(left, max(0.0, (budget[j] - spent[i]) / cost[j]) + bonus)
                needed = max(0.0, need[i] - effort[i]) / mult
                step = min(allowed, needed)
                sub = min(step, bonus)
                bonus -= sub
                effort[i] += step * mult
                spent[i] += (step - sub) * cost[j]
                left -= step
                if needed <= allowed + 1e-10:
                    new = gives[j] & ~held[i]
                    held[i] |= gives[j]
                    tgt[i] = -1
                    if (new & (1 << target)) and birth[i] >= 0 and first_target < 0:
                        first_target = y
                elif spent[i] >= budget[j] - 1e-10 and bonus <= 1e-10:
                    gone[i] |= 1 << j
                    tgt[i] = -1
                    retry[i, j] = y + 5
                else:
                    break

        assert used_teaching + remaining.sum() == capacity
        for i in range(N):
            used_i = issued[i] - remaining[i]
            assert 0 <= remaining[i] <= issued[i]
            assert 0 <= used_i <= cap
            if used_i > max_provider_use:
                max_provider_use = used_i

        # Observe before mortality.
        nt = 0
        for i in range(N):
            if held[i] & (1 << target):
                nt += 1
        if nt == 0:
            alive = False
            zero_years += 1
            if y >= half:
                late_alive = False
                late_zero_years += 1

        if y >= half:
            for i in range(N):
                for j in range(n):
                    if held[i] & (1 << j):
                        late[j] += 1.0
                if age[i] >= tau:
                    adult_obs += 1.0
                    if held[i] & (1 << target):
                        adult_skill += 1.0
                    h_aux = held[i] & auxmask
                    for j in range(n):
                        if h_aux & (1 << j):
                            late_aux_sum += 1.0

        # Mortality & aging.
        for i in range(N):
            q = qj if age[i] < tau else qa
            if u[y, i] < 1.0 - q:
                if age[i] < tau:
                    early_deaths += 1
                held[i] = 0
                gone[i] = 0
                tgt[i] = -1
                effort[i] = 0.0
                spent[i] = 0.0
                need[i] = 0.0
                age[i] = 0
                birth[i] = y + 1
                retry[i, :] = 0
                births += 1
            else:
                age[i] += 1

    late /= N * (years - half)
    juv_years = supported_total + denied_total
    late_juv_years = late_supported + late_denied
    support_rate = float(supported_total) / float(juv_years) if juv_years > 0 else math.nan
    late_support_rate = float(late_supported) / float(late_juv_years) if late_juv_years > 0 else math.nan
    mean_surplus = total_surplus / adult_years if adult_years > 0.0 else math.nan
    late_surplus_pa = late_surplus / late_adult_years if late_adult_years > 0.0 else math.nan
    late_aux_pa = late_aux_sum / adult_obs if adult_obs > 0.0 else math.nan
    adult_late = adult_skill / adult_obs if adult_obs > 0.0 else math.nan
    persist = 1.0 if (alive and late[target] >= 0.5) else 0.0
    late_persist = 1.0 if (late_alive and late[target] >= 0.5) else 0.0
    converged = 1.0 if late[target] >= 0.5 else 0.0

    return (
        late[target],
        persist,
        late_persist,
        converged,
        adult_late,
        support_rate,
        late_support_rate,
        mean_surplus,
        late_surplus_pa,
        late_aux_pa,
        float(first_target),
        float(supported_total),
        float(denied_total),
        float(juv_years),
        float(late_supported),
        float(late_juv_years),
        adult_years,
        late_adult_years,
        total_surplus,
        late_surplus,
        float(zero_years),
        float(late_zero_years),
        float(early_deaths),
        float(births),
        float(max_provider_use),
        float(max_support_excess),
    )


OUT_KEYS = (
    'late',
    'persist',
    'late_persist',
    'converged',
    'adult_late',
    'support_rate',
    'late_support_rate',
    'mean_surplus_per_adult',
    'late_surplus_per_adult',
    'late_aux_products',
    'first_target',
    'supported_total',
    'denied_total',
    'juvenile_years',
    'late_supported',
    'late_juvenile_years',
    'adult_years',
    'late_adult_years',
    'total_surplus',
    'late_surplus',
    'zero_years',
    'late_zero_years',
    'early_deaths',
    'births',
    'max_provider_use',
    'max_support_excess',
)


def simulate(scaffold, seed, *, years=YEARS, pop=25, tau=0, c_youth=0.0,
             bonus=1, init_state='endowed'):
    if init_state not in INIT_STATES:
        raise ValueError('invalid init_state: ' + str(init_state))
    net = build_graph(scaffold)
    q0 = math.exp(-1.0 / 45.0)
    qj = math.exp(-1.0 / 90.0)
    L = lifetime_mean(0, qj, q0)
    qa = calibrated_adult_survival(tau, qj, L)
    u = np.random.default_rng([seed, 935]).random((years, pop))
    res = core(
        *old.arrays(net),
        u,
        int(seed),
        int(tau),
        qj,
        qa,
        float(c_youth),
        float(bonus),
        init_state == 'endowed',
    )
    out = dict(zip(OUT_KEYS, map(float, res)))
    out['b_star'] = int(exact_bottleneck(net))
    return out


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
    res = simulate(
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


def write_csv(path, rows):
    fieldnames = list(rows[0].keys())
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def sha256_file(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


CELL_KEYS = ('scaffold', 'b_star', 'init_state', 'N', 'bonus', 'tau', 'c_youth')


def _to_float(val):
    return math.nan if val == '' or val is None else float(val)


def analyze(out_dir):
    worlds_path = out_dir / 'test2_worlds.csv'
    with worlds_path.open() as f:
        rows = list(csv.DictReader(f))

    float_cols = (
        'late', 'persist', 'late_persist', 'converged', 'adult_late',
        'support_rate', 'late_support_rate',
        'mean_surplus_per_adult', 'late_surplus_per_adult', 'late_aux_products',
        'first_target', 'supported_total', 'denied_total', 'juvenile_years',
        'late_supported', 'late_juvenile_years', 'adult_years', 'late_adult_years',
        'total_surplus', 'late_surplus', 'zero_years', 'late_zero_years',
        'early_deaths', 'births', 'max_provider_use', 'max_support_excess',
    )
    for r in rows:
        for k in ('b_star', 'N', 'bonus', 'tau', 'c_youth', 'seed'):
            r[k] = int(r[k])
        for k in float_cols:
            r[k] = _to_float(r[k])

    groups = {}
    for r in rows:
        groups.setdefault(tuple(r[k] for k in CELL_KEYS), []).append(r)

    summary = []
    for k in sorted(groups):
        g = groups[k]
        lates = np.array([x['late'] for x in g], dtype=float)
        supp_tot = sum(x['supported_total'] for x in g)
        juv_tot = sum(x['juvenile_years'] for x in g)
        lsupp_tot = sum(x['late_supported'] for x in g)
        ljuv_tot = sum(x['late_juvenile_years'] for x in g)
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
            mean_surplus_per_adult=float(np.mean([x['mean_surplus_per_adult'] for x in g])),
            late_surplus_per_adult=float(np.mean([x['late_surplus_per_adult'] for x in g])),
            late_aux_products=float(np.mean([x['late_aux_products'] for x in g])),
            mean_first_target=float(np.mean(firsts)) if firsts else '',
            frac_ever_target=float(len(firsts) / len(g)),
            max_provider_use=int(max(x['max_provider_use'] for x in g)),
            max_support_excess=int(max(x['max_support_excess'] for x in g)),
        )
        summary.append(rec)

    write_csv(out_dir / 'test2_summary.csv', summary)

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
        for v, s in vecs[1:]:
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
        for metric in ('late', 'late_surplus_per_adult'):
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
        for cy in (10, 30, 60):
            cp = cell_key(scaffold, init_state, pop, bonus, 10, cy)
            m = {**base_meta, 'tau': 10, 'c_youth': cy}
            add_contrast('regime', 'tau10_paid_minus_tau10_free', 'late', [cp, cf], (1.0, -1.0), m)
            add_contrast('regime', 'tau10_paid_minus_tau10_free', 'support_rate', [cp, cf], (1.0, -1.0), m)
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
        ks = [
            cell_key('shared', init_state, pop, 3, tau, c_youth),
            cell_key('shared', init_state, pop, 1, tau, c_youth),
            cell_key('disjoint', init_state, pop, 3, tau, c_youth),
            cell_key('disjoint', init_state, pop, 1, tau, c_youth),
        ]
        add_contrast('interaction', 'riccati_x_scaffold_shared_vs_disjoint',
                     'late', ks, (1.0, -1.0, -1.0, 1.0), meta)
        if tau == 10:
            add_contrast('interaction', 'riccati_x_scaffold_shared_vs_disjoint',
                         'support_rate', ks, (1.0, -1.0, -1.0, 1.0), meta)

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

    write_csv(out_dir / 'test2_contrasts.csv', contrasts)
    digest = sha256_file(worlds_path)
    print('Analyzed', len(rows), 'worlds,', len(summary), 'cells,', len(contrasts), 'contrasts')
    print('SHA256(test2_worlds.csv):', digest)
    return summary, contrasts, digest


def main():
    parser = argparse.ArgumentParser(description='Run Test 2: Endogenous Surplus Reinvestment')
    parser.add_argument('--workers', type=int, default=2)
    parser.add_argument('--output', type=Path, default=OUT_DEFAULT)
    parser.add_argument('--analyze-only', action='store_true')
    args = parser.parse_args()

    out_dir = args.output
    out_dir.mkdir(parents=True, exist_ok=True)

    if not args.analyze_only:
        t0 = time.time()
        # Warm up numba compilation in main process before spawning workers.
        _ = simulate('disjoint', 999999, years=10, pop=10, tau=10, c_youth=30.0, bonus=1, init_state='endowed')
        tasks = [(cfg, seed) for cfg in make_grid() for seed in SEEDS]
        rows = []
        with ProcessPoolExecutor(max_workers=args.workers) as ex:
            for i, row in enumerate(ex.map(run_task, tasks, chunksize=8), 1):
                rows.append(row)
                if i % 600 == 0:
                    print('progress', i, '/', len(tasks), f'({time.time() - t0:.1f}s)', flush=True)
        write_csv(out_dir / 'test2_worlds.csv', rows)
        print('Finished', len(rows), 'worlds in', f'{time.time() - t0:.1f}s', flush=True)

    analyze(out_dir)


if __name__ == '__main__':
    main()
