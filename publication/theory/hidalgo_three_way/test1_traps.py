"""Test 1: Hidalgo Capability Traps & Unconditional-vs-Conditional Convergence.

Implements the frozen prospective protocol in
publication/theory/specs/hidalgo_three_way_v1.md (Test 1).

Python 3.9 compatible, numba.njit(cache=True) accelerated.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import heapq
import itertools
import math
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import numpy as np
from numba import njit

THEORY_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(THEORY_DIR / 'three_way_v3'))
sys.path.insert(0, str(THEORY_DIR / 'components'))

from design import calibrated_adult_survival, lifetime_mean  # noqa: E402
import model as old  # noqa: E402

OUT_DEFAULT = THEORY_DIR / 'results' / 'hidalgo_three_way_v1'
SEEDS = range(201001, 201051)
B_STARS = (2, 3, 4, 5)
INIT_STATES = ('empty', 'endowed')
POPULATIONS = (25, 50, 100, 200)
# (arm_label, tau, regime): regime 0 = free, regime 1 = moderate
ARMS: Tuple[Tuple[str, int, int], ...] = (
    ('tau0_free', 0, 0),
    ('tau10_free', 10, 0),
    ('tau10_moderate', 10, 1),
)
BOOT_REPS = 5000
BOOT_SEED = 201999


def make_graph(b_star: int, init_state: str = 'endowed') -> Dict:
    """Build matched 6-step target graph with exact minimax bottleneck b*.

    All four graphs have:
      - 6 nominal steps for target (5 component operations + 1 assembly step)
      - pay = 20.0, budget = 100.0 for all products (auxiliaries + target)
      - pay = 0.0, eligible = False for all components
      - base = 1 for every product (auxiliaries + target)
    """
    if init_state not in INIT_STATES:
        raise ValueError(f'Unknown init_state: {init_state}')

    if b_star == 2:
        # c0(1), c1(1), c2(1), c3(1), c4(1) -> sum 5 + assembly 1 = 6
        comp_names = ['c0', 'c1', 'c2', 'c3', 'c4']
        comp_base = [1, 1, 1, 1, 1]
        prods = [
            ('a1', [0]),
            ('a2', [0, 1]),
            ('a3', [0, 1, 2]),
            ('a4', [0, 1, 2, 3]),
            ('a5', [0, 1, 2, 3, 4]),
            ('target', [0, 1, 2, 3, 4]),
        ]
    elif b_star == 3:
        # c0(2), c1(1), c2(1), c3(1) -> sum 5 + assembly 1 = 6
        comp_names = ['c0', 'c1', 'c2', 'c3']
        comp_base = [2, 1, 1, 1]
        prods = [
            ('a1', [0]),
            ('a2', [0, 1, 2]),
            ('a3', [0, 1, 2, 3]),
            ('target', [0, 1, 2, 3]),
        ]
    elif b_star == 4:
        # c0(3), c1(1), c2(1) -> sum 5 + assembly 1 = 6
        comp_names = ['c0', 'c1', 'c2']
        comp_base = [3, 1, 1]
        prods = [
            ('a1', [0]),
            ('a2', [0, 1, 2]),
            ('target', [0, 1, 2]),
        ]
    elif b_star == 5:
        # c0(4), c1(1) -> sum 5 + assembly 1 = 6
        comp_names = ['c0', 'c1']
        comp_base = [4, 1]
        prods = [
            ('a1', [0]),
            ('target', [0, 1]),
        ]
    else:
        raise ValueError(f'b_star must be in (2, 3, 4, 5), got {b_star}')

    names = list(comp_names) + [p[0] for p in prods]
    base = list(comp_base) + [1] * len(prods)
    reqs: List[List[int]] = [[] for _ in comp_names] + [list(p[1]) for p in prods]
    is_prod = [False] * len(comp_names) + [True] * len(prods)
    pay = [20.0 if p else 0.0 for p in is_prod]
    eligible = [bool(p) for p in is_prod]
    budgets = [100.0 if p else 0.0 for p in is_prod]
    initial = [init_state == 'endowed'] * len(names)
    return dict(
        names=names,
        base=base,
        reqs=reqs,
        prod=is_prod,
        target=names.index('target'),
        pay=pay,
        eligible=eligible,
        budgets=budgets,
        initial=initial,
    )


def exact_minimax_solver(net: Dict) -> Dict:
    """Exhaustive minimax path solver over all reachable product states.

    Explores every eligible product-order state reachable from empty (0) and
    returns the exact minimum bottleneck b*, nominal target steps, an optimal
    product acquisition path, and its per-step jump sizes.
    """
    base, _req, gives, elig, *_ = old.arrays(net)
    n = len(base)
    target = net['target']
    names = net['names']
    reqs = net['reqs']
    nominal = int(base[target] + sum(base[c] for c in reqs[target]))

    # Standard Dijkstra on (bottleneck, total_expected_rank, num_steps)
    best: Dict[int, Tuple[int, float, int]] = {0: (0, 0.0, 0)}
    parent: Dict[int, Optional[Tuple[int, int, int]]] = {0: None}
    pq: List[Tuple[int, float, int, int]] = [(0, 0.0, 0, 0)]
    found_state: Optional[int] = None
    best_key: Optional[Tuple[int, float, int]] = None
    while pq:
        bn, tot, steps, state = heapq.heappop(pq)
        if best[state] != (bn, tot, steps):
            continue
        if state & (1 << target):
            found_state = state
            best_key = (bn, tot, steps)
            break
        for j in range(n):
            if not elig[j] or (state & (1 << j)):
                continue
            h = int(base[j] + sum(base[c] for c in reqs[j] if not (state & (1 << c))))
            ns = state | int(gives[j])
            key = (max(bn, h), tot + (5.0 ** h + 1.0) / 2.0, steps + 1)
            if ns not in best or key < best[ns]:
                best[ns] = key
                parent[ns] = (state, j, h)
                heapq.heappush(pq, (key[0], key[1], key[2], ns))

    # Independent exhaustive DFS/memoized verification over all states
    elig_nodes = [j for j in range(n) if elig[j]]
    memo: Dict[int, int] = {}

    def min_bn(state: int) -> int:
        if state & (1 << target):
            return 0
        if state in memo:
            return memo[state]
        ans = 10**9
        for j in elig_nodes:
            if state & (1 << j):
                continue
            h = int(base[j] + sum(base[c] for c in reqs[j] if not (state & (1 << c))))
            ns = state | int(gives[j])
            cand = max(h, min_bn(ns))
            if cand < ans:
                ans = cand
        memo[state] = ans
        return ans

    exhaustive_bn = min_bn(0)

    path: List[Tuple[str, int]] = []
    cur = found_state
    while cur is not None and parent[cur] is not None:
        prev_state, j, h = parent[cur]  # type: ignore[misc]
        path.append((names[j], h))
        cur = prev_state
    path.reverse()

    assert best_key is not None
    assert best_key[0] == exhaustive_bn
    return dict(
        nominal=nominal,
        bottleneck=int(exhaustive_bn),
        dijkstra_bottleneck=int(best_key[0]),
        rank_sum=float(best_key[1]),
        path=path,
        states_visited=len(memo),
    )


@njit(cache=True)
def eligible_retry(year: int, deadline: int, age: int, tau: int) -> bool:
    return deadline > 0 and year >= deadline and age >= tau


@njit(cache=True)
def core(base, req, gives, elig, pay, budget, initial, prod, target, u, seed, tau, qj, qa, regime):
    """Numba-accelerated simulation matching three_way_v3/components_v3.py arm=0.

    Differences from components_v3.core:
      - Records `first_target` on ANY agent's new acquisition of target (so empty
        initial adults discovering target are captured; in endowed initial adults
        already hold target so `new & (1<<target)` only triggers for born agents).
      - Also records `first_target_born`, `never_zero`, `empty_years`, `late_aux_mean`,
        `late_any_aux`, `first_any_aux`.
      - Fast-paths teacher-slot scans when `rem_sum == 0` (exact mathematical no-op).
    """
    np.random.seed(seed)
    years, N = u.shape
    n = len(base)
    A = 12.0
    V = 5.0
    m = 2.0
    cap = 3

    cost = np.empty(n)
    mask = 0
    teachmask = 0
    auxmask = 0
    n_aux = 0
    for j in range(n):
        steps = base[j]
        for c in range(n):
            if req[j, c]:
                steps += base[c]
        cost[j] = steps * 0.2
        if initial[j]:
            mask |= 1 << j
        if elig[j]:
            teachmask |= 1 << j
            for c in range(n):
                if req[j, c]:
                    teachmask |= 1 << c
        if prod[j] and j != target:
            auxmask |= 1 << j
            n_aux += 1

    held = np.full(N, mask, np.int64)
    gone = np.zeros(N, np.int64)
    tgt = np.full(N, -1, np.int64)
    need = np.zeros(N)
    effort = np.zeros(N)
    spent = np.zeros(N)
    age = np.full(N, tau, np.int64)
    retry = np.zeros((N, n), np.int64)
    birth = np.full(N, -1, np.int64)
    counts = np.zeros(n, np.int64)

    late_target = 0.0
    late_aux_total = 0.0
    late_any_aux = 0.0
    acq_target = 0
    abandoned_target = 0
    first_target = -1
    first_target_born = -1
    first_any_aux = -1
    alive = True
    empty_years = 0
    adult_skill = 0.0
    adult_obs = 0.0
    births = 0.0
    grants = 0.0
    used_bonus = 0.0
    supported_total = 0.0
    denied = 0.0
    spent_slots = 0.0
    capacity_total = 0.0
    early = 0.0
    max_provider_use = 0
    max_retry_violation = 0

    for y in range(years):
        counts[:] = 0
        remaining = np.zeros(N, np.int64)
        order = np.random.permutation(N)
        rem_sum = 0
        for i in range(N):
            if age[i] >= tau:
                if held[i] & teachmask:
                    remaining[i] = cap
                    rem_sum += cap
            for j in range(n):
                if held[i] & (1 << j):
                    counts[j] += 1
        capacity = rem_sum
        issued = remaining.copy()
        support = np.zeros(N, np.bool_)
        ns = 0
        requested = 0
        for z in range(N):
            i = order[z]
            if age[i] < tau:
                requested += 1
                if regime == 0:
                    support[i] = True
                    ns += 1
                elif rem_sum > 0:
                    for zz in range(N):
                        teacher = order[zz]
                        if teacher != i and remaining[teacher] > 0:
                            remaining[teacher] -= 1
                            rem_sum -= 1
                            support[i] = True
                            ns += 1
                            break
        debit = ns if regime > 0 else 0
        capacity_total += capacity
        spent_slots += debit
        supported_total += ns
        denied += requested - ns
        used_teaching = 0

        for ii in range(N):
            i = order[ii]
            for j in range(n):
                if eligible_retry(y, retry[i, j], age[i], tau):
                    gone[i] &= ~(1 << j)
                    retry[i, j] = 0
            bonus = A if (support[i] and age[i] < tau) else 0.0
            grants += bonus
            left = A + bonus
            for _ in range(8):
                if left < 1e-9:
                    break
                if tgt[i] < 0:
                    j, rank = old.choose(
                        held[i], gone[i], n, elig, base, req, pay, cost, counts, 0, N, V, A, m
                    )
                    if j < 0:
                        break
                    tgt[i] = j
                    effort[i] = 0.0
                    spent[i] = 0.0
                    need[i] = 1.0 + np.floor(np.random.random() * rank)
                j = tgt[i]
                mult = 1.0
                if rem_sum > 0 and counts[j] > 0:
                    for zz in range(N):
                        teacher = order[zz]
                        if teacher != i and remaining[teacher] > 0 and (held[teacher] & (1 << j)):
                            remaining[teacher] -= 1
                            rem_sum -= 1
                            mult = m
                            used_teaching += 1
                            break
                allowed = min(left, max(0.0, (budget[j] - spent[i]) / cost[j]) + bonus)
                needed = max(0.0, need[i] - effort[i]) / mult
                step = min(allowed, needed)
                sub = min(step, bonus)
                bonus -= sub
                used_bonus += sub
                effort[i] += step * mult
                spent[i] += (step - sub) * cost[j]
                left -= step
                if needed <= allowed + 1e-10:
                    new = gives[j] & ~held[i]
                    held[i] |= gives[j]
                    tgt[i] = -1
                    if new & (1 << target):
                        acq_target += 1
                        if first_target < 0:
                            first_target = y
                        if birth[i] >= 0 and first_target_born < 0:
                            first_target_born = y
                    if (new & auxmask) and first_any_aux < 0:
                        first_any_aux = y
                elif spent[i] >= budget[j] - 1e-10 and bonus <= 1e-10:
                    gone[i] |= 1 << j
                    tgt[i] = -1
                    if j == target:
                        abandoned_target += 1
                    retry[i, j] = y + 5
                else:
                    break

        assert debit + used_teaching + rem_sum == capacity
        assert rem_sum == remaining.sum()
        for i in range(N):
            assert 0 <= remaining[i] <= issued[i]
            used_i = issued[i] - remaining[i]
            assert 0 <= used_i <= cap
            if used_i > max_provider_use:
                max_provider_use = used_i
            for j in range(n):
                if retry[i, j] > 0 and y < retry[i, j] and (gone[i] & (1 << j)) == 0:
                    max_retry_violation += 1

        nt = 0
        for i in range(N):
            if held[i] & (1 << target):
                nt += 1
        if nt == 0:
            alive = False
            empty_years += 1
        if y >= years // 2:
            late_target += nt
            for i in range(N):
                h_aux = held[i] & auxmask
                if h_aux:
                    late_any_aux += 1.0
                    for q in range(n):
                        if h_aux & (1 << q):
                            late_aux_total += 1.0
                if age[i] >= tau:
                    adult_obs += 1.0
                    if held[i] & (1 << target):
                        adult_skill += 1.0
        for i in range(N):
            q = qj if age[i] < tau else qa
            if u[y, i] < 1.0 - q:
                if age[i] < tau:
                    early += 1.0
                held[i] = 0
                gone[i] = 0
                tgt[i] = -1
                effort[i] = 0.0
                spent[i] = 0.0
                need[i] = 0.0
                age[i] = 0
                birth[i] = y + 1
                retry[i, :] = 0
                births += 1.0
            else:
                age[i] += 1

    denom = float(N * (years - years // 2))
    late_frac = late_target / denom
    persist = 1.0 if (alive and late_frac >= 0.5) else 0.0
    converged = 1.0 if late_frac >= 0.5 else 0.0
    support_rate = supported_total / (supported_total + denied) if (supported_total + denied) > 0 else 1.0
    return (
        late_frac,
        persist,
        converged,
        1.0 if alive else 0.0,
        float(empty_years),
        adult_skill / max(1.0, adult_obs),
        float(first_target),
        float(first_target_born),
        float(first_any_aux),
        late_aux_total / denom,
        late_any_aux / denom,
        float(n_aux),
        float(acq_target),
        float(abandoned_target),
        grants,
        used_bonus,
        births,
        supported_total,
        denied,
        support_rate,
        spent_slots,
        capacity_total,
        early,
        float(max_provider_use),
        float(max_retry_violation),
    )


def simulate(
    b_star: int,
    init_state: str,
    seed: int,
    *,
    years: int = 1000,
    pop: int = 25,
    tau: int = 0,
    regime: int = 0,
) -> Dict[str, float]:
    net = make_graph(b_star, init_state=init_state)
    q0 = math.exp(-1.0 / 45.0)
    qj = math.exp(-1.0 / 90.0)
    L = lifetime_mean(0, qj, q0)
    qa = calibrated_adult_survival(tau, qj, L)
    u = np.random.default_rng([seed, 935]).random((years, pop))
    r = core(*old.arrays(net), u, seed, tau, qj, qa, regime)
    keys = (
        'late',
        'persist',
        'converged',
        'never_zero',
        'empty_years',
        'adult_late',
        'first_target',
        'first_target_born',
        'first_any_aux',
        'late_aux_mean',
        'late_any_aux',
        'n_aux',
        'acq_target',
        'abandoned_target',
        'granted',
        'used',
        'births',
        'support',
        'denied',
        'support_rate',
        'slots_spent',
        'slots_capacity',
        'early_deaths',
        'max_provider_use',
        'max_retry_violation',
    )
    out = dict(zip(keys, map(float, r)))
    out['late_aux_frac'] = out['late_aux_mean'] / out['n_aux'] if out['n_aux'] > 0 else 0.0
    return out


def _run_task(task: Tuple[int, str, int, str, int, int, int, int]) -> Dict:
    b_star, init_state, pop, arm_label, tau, regime, seed, years = task
    r = simulate(b_star, init_state, seed, years=years, pop=pop, tau=tau, regime=regime)
    return dict(
        b_star=b_star,
        init_state=init_state,
        N=pop,
        arm=arm_label,
        tau=tau,
        regime=regime,
        seed=seed,
        years=years,
        **r,
    )


def save_csv(path: Path, rows: Sequence[Dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def summarize(rows: Sequence[Dict]) -> List[Dict]:
    cell_keys = ('b_star', 'init_state', 'N', 'arm', 'tau', 'regime')
    groups: Dict[Tuple, List[Dict]] = {}
    for r in rows:
        k = tuple(r[c] for c in cell_keys)
        groups.setdefault(k, []).append(r)

    summary_rows: List[Dict] = []
    for k in sorted(groups.keys()):
        g = groups[k]
        late_vals = np.array([x['late'] for x in g], dtype=float)
        persist_vals = np.array([x['persist'] for x in g], dtype=float)
        conv_vals = np.array([x['converged'] for x in g], dtype=float)
        nz_vals = np.array([x['never_zero'] for x in g], dtype=float)
        adult_vals = np.array([x['adult_late'] for x in g], dtype=float)
        aux_vals = np.array([x['late_aux_mean'] for x in g], dtype=float)
        aux_frac_vals = np.array([x['late_aux_frac'] for x in g], dtype=float)
        any_aux_vals = np.array([x['late_any_aux'] for x in g], dtype=float)
        sup_tot = sum(x['support'] for x in g)
        den_tot = sum(x['denied'] for x in g)
        ft = np.array([x['first_target'] for x in g if x['first_target'] >= 0], dtype=float)
        ftb = np.array([x['first_target_born'] for x in g if x['first_target_born'] >= 0], dtype=float)
        fa = np.array([x['first_any_aux'] for x in g if x['first_any_aux'] >= 0], dtype=float)
        summary_rows.append(
            dict(
                b_star=k[0],
                init_state=k[1],
                N=k[2],
                arm=k[3],
                tau=k[4],
                regime=k[5],
                n=len(g),
                mean_late=float(late_vals.mean()),
                sd_late=float(late_vals.std(ddof=1)) if len(late_vals) > 1 else 0.0,
                median_late=float(np.median(late_vals)),
                persist_rate=float(persist_vals.mean()),
                converged_rate=float(conv_vals.mean()),
                never_zero_rate=float(nz_vals.mean()),
                mean_adult_late=float(adult_vals.mean()),
                n_reached_target=int(len(ft)),
                mean_first_target=float(ft.mean()) if len(ft) else '',
                median_first_target=float(np.median(ft)) if len(ft) else '',
                mean_first_target_born=float(ftb.mean()) if len(ftb) else '',
                mean_first_any_aux=float(fa.mean()) if len(fa) else '',
                mean_late_aux=float(aux_vals.mean()),
                mean_late_aux_frac=float(aux_frac_vals.mean()),
                mean_late_any_aux=float(any_aux_vals.mean()),
                support_rate=float(sup_tot / (sup_tot + den_tot)) if (sup_tot + den_tot) > 0 else 1.0,
                max_provider_use=int(max(x['max_provider_use'] for x in g)),
                max_retry_violation=int(max(x['max_retry_violation'] for x in g)),
            )
        )
    return summary_rows


def compute_contrasts(rows: Sequence[Dict], boot_reps: int = BOOT_REPS, boot_seed: int = BOOT_SEED) -> List[Dict]:
    cell_keys = ('b_star', 'init_state', 'N', 'arm')
    groups: Dict[Tuple, List[Dict]] = {}
    for r in rows:
        k = tuple(r[c] for c in cell_keys)
        groups.setdefault(k, []).append(r)
    for k in groups:
        groups[k].sort(key=lambda x: x['seed'])

    rng = np.random.default_rng(boot_seed)
    contrasts: List[Dict] = []

    def add_contrast(family: str, label: str, metric: str, k_a: Tuple, k_b: Tuple, context: Dict) -> None:
        ga = groups[k_a]
        gb = groups[k_b]
        seeds_a = [x['seed'] for x in ga]
        seeds_b = [x['seed'] for x in gb]
        assert seeds_a == seeds_b
        va = np.array([x[metric] for x in ga], dtype=float)
        vb = np.array([x[metric] for x in gb], dtype=float)
        delta = va - vb
        idx = rng.integers(len(delta), size=(boot_reps, len(delta)))
        boot = delta[idx].mean(axis=1)
        ci_lo, ci_hi = np.quantile(boot, (0.025, 0.975))
        contrasts.append(
            dict(
                family=family,
                contrast=label,
                metric=metric,
                b_star=context.get('b_star', ''),
                init_state=context.get('init_state', ''),
                N=context.get('N', ''),
                arm=context.get('arm', ''),
                cell_a=f'b{k_a[0]}_{k_a[1]}_N{k_a[2]}_{k_a[3]}',
                cell_b=f'b{k_b[0]}_{k_b[1]}_N{k_b[2]}_{k_b[3]}',
                n=len(delta),
                mean_a=float(va.mean()),
                mean_b=float(vb.mean()),
                difference=float(delta.mean()),
                ci95_low=float(ci_lo),
                ci95_high=float(ci_hi),
                excludes_zero=int(ci_lo > 0.0 or ci_hi < 0.0),
            )
        )

    arm_labels = [a[0] for a in ARMS]

    # 1. Hysteresis gap: endowed - empty (for every b*, N, arm)
    for b_star, pop, arm_label in itertools.product(B_STARS, POPULATIONS, arm_labels):
        ctx = dict(b_star=b_star, init_state='endowed_minus_empty', N=pop, arm=arm_label)
        add_contrast(
            'hysteresis',
            'endowed_minus_empty',
            'late',
            (b_star, 'endowed', pop, arm_label),
            (b_star, 'empty', pop, arm_label),
            ctx,
        )

    # 2. Henrich scale: N=200 minus N=25 (plus adjacent doublings)
    for b_star, init_state, arm_label in itertools.product(B_STARS, INIT_STATES, arm_labels):
        for n_hi, n_lo, lbl in (
            (200, 25, 'N200_minus_N25'),
            (50, 25, 'N50_minus_N25'),
            (100, 50, 'N100_minus_N50'),
            (200, 100, 'N200_minus_N100'),
        ):
            ctx = dict(b_star=b_star, init_state=init_state, N=f'{n_lo}->{n_hi}', arm=arm_label)
            add_contrast(
                'henrich_N',
                lbl,
                'late',
                (b_star, init_state, n_hi, arm_label),
                (b_star, init_state, n_lo, arm_label),
                ctx,
            )

    # 3. Hidalgo barrier lowering: b* minus (b* + 1)
    for b_star, init_state, pop, arm_label in itertools.product((2, 3, 4), INIT_STATES, POPULATIONS, arm_labels):
        ctx = dict(b_star=f'{b_star+1}->{b_star}', init_state=init_state, N=pop, arm=arm_label)
        add_contrast(
            'hidalgo_b',
            f'b{b_star}_minus_b{b_star+1}',
            'late',
            (b_star, init_state, pop, arm_label),
            (b_star + 1, init_state, pop, arm_label),
            ctx,
        )

    # 4. Trey juvenility: tau=10 vs tau=0, and free vs moderate
    for b_star, init_state, pop in itertools.product(B_STARS, INIT_STATES, POPULATIONS):
        ctx = dict(b_star=b_star, init_state=init_state, N=pop, arm='tau0->tau10_free')
        add_contrast(
            'trey_tau',
            'tau10_free_minus_tau0_free',
            'late',
            (b_star, init_state, pop, 'tau10_free'),
            (b_star, init_state, pop, 'tau0_free'),
            ctx,
        )
        ctx_m = dict(b_star=b_star, init_state=init_state, N=pop, arm='tau0->tau10_moderate')
        add_contrast(
            'trey_tau',
            'tau10_moderate_minus_tau0_free',
            'late',
            (b_star, init_state, pop, 'tau10_moderate'),
            (b_star, init_state, pop, 'tau0_free'),
            ctx_m,
        )
        ctx_p = dict(b_star=b_star, init_state=init_state, N=pop, arm='tau10_mod->tau10_free')
        add_contrast(
            'provisioning',
            'tau10_free_minus_tau10_moderate',
            'late',
            (b_star, init_state, pop, 'tau10_free'),
            (b_star, init_state, pop, 'tau10_moderate'),
            ctx_p,
        )

    # 5. Secondary binary outcomes (persist from endowed, converged from empty) for core 3-way levers
    for b_star, pop in itertools.product(B_STARS, POPULATIONS):
        add_contrast(
            'trey_tau_binary',
            'tau10_free_minus_tau0_free',
            'converged',
            (b_star, 'empty', pop, 'tau10_free'),
            (b_star, 'empty', pop, 'tau0_free'),
            dict(b_star=b_star, init_state='empty', N=pop, arm='tau0->tau10_free'),
        )
        add_contrast(
            'trey_tau_binary',
            'tau10_moderate_minus_tau0_free',
            'converged',
            (b_star, 'empty', pop, 'tau10_moderate'),
            (b_star, 'empty', pop, 'tau0_free'),
            dict(b_star=b_star, init_state='empty', N=pop, arm='tau0->tau10_moderate'),
        )
        add_contrast(
            'trey_tau_binary',
            'tau10_free_minus_tau0_free',
            'persist',
            (b_star, 'endowed', pop, 'tau10_free'),
            (b_star, 'endowed', pop, 'tau0_free'),
            dict(b_star=b_star, init_state='endowed', N=pop, arm='tau0->tau10_free'),
        )
        add_contrast(
            'trey_tau_binary',
            'tau10_moderate_minus_tau0_free',
            'persist',
            (b_star, 'endowed', pop, 'tau10_moderate'),
            (b_star, 'endowed', pop, 'tau0_free'),
            dict(b_star=b_star, init_state='endowed', N=pop, arm='tau0->tau10_moderate'),
        )

    return contrasts


def verify_two_cell_replay(rows: Sequence[Dict], years: int = 1000) -> Tuple[bool, str]:
    """Re-run 2 cells (all 50 seeds) and confirm exact bit-for-bit equality."""
    targets = [
        (2, 'empty', 25, 'tau10_moderate'),
        (5, 'endowed', 200, 'tau10_free'),
    ]
    by_key = {
        (r['b_star'], r['init_state'], r['N'], r['arm'], r['seed']): r
        for r in rows
    }
    h1 = hashlib.sha256()
    h2 = hashlib.sha256()
    for b_star, init_state, pop, arm_label in targets:
        tau, regime = [(t, reg) for lbl, t, reg in ARMS if lbl == arm_label][0]
        for seed in SEEDS:
            orig = by_key[(b_star, init_state, pop, arm_label, seed)]
            replay = _run_task((b_star, init_state, pop, arm_label, tau, regime, seed, years))
            line1 = repr(sorted(orig.items())).encode('utf-8')
            line2 = repr(sorted(replay.items())).encode('utf-8')
            h1.update(line1)
            h2.update(line2)
            if line1 != line2:
                return False, f'Mismatch at {(b_star, init_state, pop, arm_label, seed)}'
    return True, h2.hexdigest()


def run_all(workers: int = 2, out_dir: Path = OUT_DEFAULT, years: int = 1000) -> None:
    t0 = time.time()
    out_dir.mkdir(parents=True, exist_ok=True)

    # Assert exact bottlenecks before any simulation
    for b_star in B_STARS:
        gm = exact_minimax_solver(make_graph(b_star, 'endowed'))
        if gm['nominal'] != 6 or gm['bottleneck'] != b_star:
            raise AssertionError(f'Graph b*={b_star} failed verification: {gm}')

    # Warm up JIT compilation in the main process
    _ = simulate(2, 'empty', 999999, years=10, pop=10, tau=0, regime=0)

    tasks: List[Tuple[int, str, int, str, int, int, int, int]] = []
    for b_star, init_state, pop, (arm_label, tau, regime) in itertools.product(
        B_STARS, INIT_STATES, POPULATIONS, ARMS
    ):
        for seed in SEEDS:
            tasks.append((b_star, init_state, pop, arm_label, tau, regime, seed, years))

    rows: List[Dict] = []
    if workers <= 1:
        for i, task in enumerate(tasks, 1):
            rows.append(_run_task(task))
            if i % 600 == 0 or i == len(tasks):
                print(f'test1 {i}/{len(tasks)} ({time.time() - t0:.1f}s)', flush=True)
    else:
        with ProcessPoolExecutor(max_workers=workers) as ex:
            for i, row in enumerate(ex.map(_run_task, tasks, chunksize=8), 1):
                rows.append(row)
                if i % 600 == 0 or i == len(tasks):
                    print(f'test1 {i}/{len(tasks)} ({time.time() - t0:.1f}s)', flush=True)

    # Deterministic row ordering
    arm_order = {a[0]: idx for idx, a in enumerate(ARMS)}
    rows.sort(
        key=lambda r: (
            r['b_star'],
            r['init_state'],
            r['N'],
            arm_order[r['arm']],
            r['seed'],
        )
    )

    worlds_path = out_dir / 'test1_worlds.csv'
    summary_path = out_dir / 'test1_summary.csv'
    contrasts_path = out_dir / 'test1_contrasts.csv'
    save_csv(worlds_path, rows)

    summary_rows = summarize(rows)
    save_csv(summary_path, summary_rows)

    contrast_rows = compute_contrasts(rows)
    save_csv(contrasts_path, contrast_rows)

    worlds_sha = sha256_file(worlds_path)
    replay_ok, replay_sha = verify_two_cell_replay(rows, years=years)
    if not replay_ok:
        raise RuntimeError(f'Deterministic replay failed: {replay_sha}')

    # Re-check file-level invariants
    max_slots = max(r['max_provider_use'] for r in rows)
    max_retry_viol = max(r['max_retry_violation'] for r in rows)
    print(f'DONE {len(rows)} worlds, {len(summary_rows)} cells, {len(contrast_rows)} contrasts in {time.time() - t0:.1f}s', flush=True)
    print(f'SHA256(test1_worlds.csv) = {worlds_sha}', flush=True)
    print(f'REPLAY_2CELL_OK = {replay_ok} (sha256={replay_sha})', flush=True)
    print(f'MAX_PROVIDER_USE = {int(max_slots)}, MAX_RETRY_VIOLATION = {int(max_retry_viol)}', flush=True)


def main() -> None:
    p = argparse.ArgumentParser(description='Run Test 1: Hidalgo Capability Traps')
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--output', type=Path, default=OUT_DEFAULT)
    p.add_argument('--years', type=int, default=1000)
    args = p.parse_args()
    run_all(workers=args.workers, out_dir=args.output, years=args.years)


if __name__ == '__main__':
    main()
