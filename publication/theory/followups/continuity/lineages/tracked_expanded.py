"""Test 3: Hidalgo Personbytes (Specialist Division of Labor) vs. Single-Head Mastery.

Implements the frozen prospective protocol in
publication/theory/specs/hidalgo_three_way_v1.md (Test 3) with exact
two-stage survival calibration and per-adult teaching/support slot
conservation matching publication/theory/three_way_v3/components_v3.py.

Python 3.9+ compatible; accelerated with numba.njit(cache=True).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import itertools
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Sequence, Tuple

import numpy as np
from numba import njit

THEORY_DIR = Path(__file__).resolve().parents[1]
THREE_WAY_V3_DIR = THEORY_DIR / "three_way_v3"
if str(THREE_WAY_V3_DIR) not in sys.path:
    sys.path.insert(0, str(THREE_WAY_V3_DIR))

from design import calibrated_adult_survival, lifetime_mean  # noqa: E402

RESULTS_DIR = THEORY_DIR / "results" / "hidalgo_three_way_v1"

ARCH_NAMES: Tuple[str, ...] = (
    "generalist",
    "specialist_random",
    "specialist_needed",
)
ARCH_TO_ID: Dict[str, int] = {name: idx for idx, name in enumerate(ARCH_NAMES)}

N_VALUES: Tuple[int, ...] = (10, 25, 50, 100, 200)
M_VALUES: Tuple[int, ...] = (4, 6)
K_MOD_VALUES: Tuple[int, ...] = (3, 4)
# (arm_label, tau, regime_id, regime_label)
ARMS: Tuple[Tuple[str, int, int, str], ...] = (
    ("tau0_free", 0, 0, "free"),
    ("tau10_free", 10, 0, "free"),
    ("tau10_moderate", 10, 1, "moderate"),
)
SEEDS: Tuple[int, ...] = tuple(range(203001, 203051))

# Shared frozen constants
V_ALPHA: float = 5.0
A_ATTEMPTS: float = 12.0
TEACH_MULT: float = 2.0
ADULT_CAP: int = 3
MODULE_PAY: float = 20.0
MODULE_BUDGET: float = 100.0
RETRY_COOLDOWN: int = 5
DEFAULT_YEARS: int = 1000
Q0_REF: float = math.exp(-1.0 / 45.0)
QJ_REF: float = math.exp(-1.0 / 90.0)
TARGET_LIFETIME: float = lifetime_mean(0, QJ_REF, Q0_REF)  # 45.5018518...

BOOT_REPS: int = 5000
BOOT_SEED: int = 203100


@njit(cache=True)
def eligible_retry(year: int, deadline: int, age: int, tau: int) -> bool:
    return deadline > 0 and year >= deadline and age >= tau


@njit(cache=True)
def popcount64(mask: int) -> int:
    c = 0
    x = mask
    while x > 0:
        x &= x - 1
        c += 1
    return c


@njit(cache=True)
def evaluate_collective_capability(
    held: np.ndarray,
    M: int,
    arch: int,
    holders_out: np.ndarray,
) -> Tuple[int, float, int]:
    """Compute exact collective capability and module coverage.

    - Generalist (arch == 0): capable == 1 iff at least one living agent
      holds ALL M modules simultaneously (popcount(held[i]) == M).
    - Specialist (arch in {1, 2}): capable == 1 iff EVERY module 0..M-1 has
      at least one living skilled holder (exact weak-link O-ring rule).

    Returns (capable, modules_covered_frac, min_holders).
    """
    N = held.shape[0]
    for j in range(M):
        holders_out[j] = 0
    any_full = 0
    for i in range(N):
        h = held[i]
        if popcount64(h) == M:
            any_full = 1
        for j in range(M):
            if (h & (1 << j)) != 0:
                holders_out[j] += 1
    covered = 0
    min_h = holders_out[0]
    for j in range(M):
        cj = holders_out[j]
        if cj >= 1:
            covered += 1
        if cj < min_h:
            min_h = cj
    if arch == 0:
        capable = any_full
    else:
        capable = 1 if min_h >= 1 else 0
    return capable, covered / float(M), min_h


@njit(cache=True)
def choose_module(
    held_mask: int,
    gone_mask: int,
    assigned_mod: int,
    M: int,
    arch: int,
) -> int:
    """Choose next module to attempt.

    - Generalist (arch == 0): lowest-index unmastered, non-abandoned module
      (all modules share equal rank 5**k_mod, pay, and cost, matching
      minrank tie-breaking in components/model.py).
    - Specialist (arch in {1, 2}): strictly restricted to assigned_mod.
    """
    if arch == 0:
        blocked = held_mask | gone_mask
        for j in range(M):
            if (blocked & (1 << j)) == 0:
                return j
        return -1
    bit = 1 << assigned_mod
    if ((held_mask | gone_mask) & bit) == 0:
        return assigned_mod
    return -1


@njit(cache=True)
def pick_scarcest_module(holders: np.ndarray, M: int, ties: np.ndarray) -> int:
    """Return index of module with fewest living holders; ties uniform random."""
    min_c = holders[0]
    for j in range(1, M):
        if holders[j] < min_c:
            min_c = holders[j]
    n_ties = 0
    for j in range(M):
        if holders[j] == min_c:
            ties[n_ties] = j
            n_ties += 1
    return ties[int(np.floor(np.random.random() * n_ties))]


@njit(cache=True)
def core(
    M: int,
    k_mod: int,
    arch: int,
    u: np.ndarray,
    seed: int,
    tau: int,
    qj: float,
    qa: float,
    regime: int, mortality_age, bonus_on, profile, limit, noise, fee, decay, switch,
):
    np.random.seed(seed)
    years, N = u.shape
    A = A_ATTEMPTS
    V = V_ALPHA
    m = TEACH_MULT
    cap = ADULT_CAP
    budget = MODULE_BUDGET
    cost = 0.2 * float(k_mod)
    rank = V ** float(k_mod)
    full_mask = (1 << M) - 1

    held = np.zeros(N, np.int64)
    assigned = np.full(N, -1, np.int64)
    if arch == 0:
        for i in range(N):
            held[i] = full_mask if limit==0 else 0
            for b in range(limit): held[i]|=1<<((i+b)%M)
    else:
        for i in range(N):
            mod_i = i % M
            assigned[i] = mod_i
            held[i] = 1 << mod_i

    ancestry = np.zeros((N, M), np.int64)
    for i in range(N):
        for j in range(M):
            if held[i] & (1 << j): ancestry[i,j] = np.int64(1) << i
    exp = np.zeros(N, np.int64)
    inherited = np.zeros(N, np.int64)
    metrics = np.zeros(10, np.float64)
    prev_post = np.zeros(M, np.int64)
    gone = np.zeros(N, np.int64)
    tgt = np.full(N, -1, np.int64)
    need = np.zeros(N, np.float64)
    effort = np.zeros(N, np.float64)
    spent = np.zeros(N, np.float64)
    age = np.full(N, 10, np.int64)
    if profile:
        for i in range(N):
            j = i%M if profile==1 else (0 if i==0 else 1+(i-1)%(M-1))
            held[i]=1<<j
            if arch!=0: assigned[i]=j
    retry = np.zeros((N, M), np.int64)
    birth = np.full(N, -1, np.int64)

    # Preallocated scratch buffers
    remaining = np.zeros(N, np.int64)
    issued = np.zeros(N, np.int64)
    support = np.zeros(N, np.bool_)
    holders = np.zeros(M, np.int64)
    ties = np.zeros(M, np.int64)
    died = np.zeros(N, np.bool_)
    order = np.arange(N, dtype=np.int64)

    # Accumulators
    late_start = years // 2
    collective_late_sum = 0.0
    collective_alive = True
    zero_years = 0
    covered_late_sum = 0.0
    min_holders_late_sum = 0.0
    mean_holders_late_sum = 0.0
    adult_obs = 0.0
    adult_skilled_obs = 0.0
    supported_total = 0.0
    denied_total = 0.0
    spent_slots = 0.0
    capacity_total = 0.0
    max_provider_use = 0
    births = 0.0
    early_deaths = 0.0
    abandoned_total = 0.0
    acquired_total = 0.0
    max_modules_held = 0
    max_attempt_iters = M + 2

    scores=np.zeros(4)
    continuous=np.ones(4)
    latecont=np.ones(4)
    last=np.full(N,-1,np.int64)
    output=np.zeros(2)
    for y in range(years):
        if decay>0:
            for i in range(N):
                for j in range(M):
                    if held[i] & (1<<j) and np.random.random()<decay: held[i]&=~(1<<j)

        # Fisher-Yates shuffle of agent order (matches uniform permutation)
        for idx in range(N - 1, 0, -1):
            sw = int(np.floor(np.random.random() * float(idx + 1)))
            tmp = order[idx]
            order[idx] = order[sw]
            order[sw] = tmp

        # Issue adult teaching/support capacity (max cap=3 per skilled adult)
        capacity = 0
        for i in range(N):
            issued[i] = 0
            remaining[i] = 0
            support[i] = False
            if age[i] >= tau and held[i] != 0:
                remaining[i] = cap
                issued[i] = cap
                capacity += cap

        # Juvenile support allocation phase
        ns = 0
        requested = 0
        for z in range(N):
            i = order[z]
            if age[i] >= tau:
                continue
            requested += 1
            if regime == 0:
                support[i] = True
                ns += 1
            else:
                for zz in range(N):
                    teacher = order[zz]
                    if teacher != i and remaining[teacher] > 0:
                        remaining[teacher] -= 1
                        support[i] = True
                        ns += 1
                        break

        debit = ns if regime > 0 else 0
        capacity_total += float(capacity)
        spent_slots += float(debit)
        supported_total += float(ns)
        denied_total += float(requested - ns)

        # Learning phase
        used_teaching = 0
        for ii in range(N):
            i = order[ii]
            for j in range(M):
                if eligible_retry(y, retry[i, j], age[i], tau):
                    gone[i] &= ~(1 << j)
                    retry[i, j] = 0

            bonus = A if (bonus_on and support[i] and age[i] < tau) else 0.0
            left = max(0.,A + bonus-fee*popcount64(held[i]))
            bonus=min(left,bonus)
            for _ in range(max_attempt_iters):
                if left < 1e-9:
                    break
                if tgt[i] < 0:
                    j = choose_module(held[i], gone[i], assigned[i], M, arch)
                    if limit>0:
                        j=-1
                        if popcount64(held[i])<limit:
                            best=N+1
                            count=0
                            for b in range(M):
                                if ((held[i]|gone[i])>>b)&1: continue
                                num=0
                                for h in held: num+=(h>>b)&1
                                if num<best:
                                    best=num
                                    count=0
                                if num==best:
                                    ties[count]=b
                                    count+=1
                            if count: j=ties[int(np.random.random()*count)]
                    if j < 0:
                        break
                    if last[i]>=0 and last[i]!=j:
                        left=max(0.,left-switch)
                        bonus=min(left,bonus)
                    last[i]=j
                    tgt[i] = j
                    exp[i] = 0
                    inherited[i] = 0
                    effort[i] = 0.0
                    spent[i] = 0.0
                    need[i] = 1.0 + np.floor(np.random.random() * rank)

                j = tgt[i]
                mult = 1.0
                for zz in range(N):
                    teacher = order[zz]
                    if (
                        teacher != i
                        and remaining[teacher] > 0
                        and (held[teacher] & (1 << j)) != 0
                    ):
                        remaining[teacher] -= 1
                        mult = m
                        exp[i] += 1
                        inherited[i] |= ancestry[teacher,j]
                        used_teaching += 1
                        break

                allowed = min(left, max(0.0, (budget - spent[i]) / cost) + bonus)
                needed = max(0.0, need[i] - effort[i]) / mult
                step = min(allowed, needed)
                sub = min(step, bonus)
                bonus -= sub
                effort[i] += step * mult
                spent[i] += (step - sub) * cost
                left -= step

                if needed <= allowed + 1e-10:
                    bit = 1 << j
                    if (held[i] & bit) == 0:
                        acquired_total += 1.0
                    held[i] |= bit
                    ancestry[i,j] = inherited[i]
                    metrics[0] += 1
                    metrics[1] += exp[i] > 0
                    metrics[2] += exp[i] == 0
                    metrics[3] += inherited[i] != 0
                    metrics[4] += exp[i]
                    tgt[i] = -1
                elif spent[i] >= budget - 1e-10 and bonus <= 1e-10:
                    gone[i] |= 1 << j
                    tgt[i] = -1
                    abandoned_total += 1.0
                    retry[i, j] = y + RETRY_COOLDOWN
                else:
                    break

        # Exact per-adult slot conservation checks
        rem_sum = 0
        for i in range(N):
            rem_sum += remaining[i]
            used_i = issued[i] - remaining[i]
            assert 0 <= remaining[i] <= issued[i]
            assert 0 <= used_i <= cap
            if used_i > max_provider_use:
                max_provider_use = used_i
            pc = popcount64(held[i])
            if pc > max_modules_held:
                max_modules_held = pc
            if arch != 0:
                assert pc <= 1
                if held[i] != 0:
                    assert held[i] == (1 << assigned[i])
        assert debit + used_teaching + rem_sum == capacity

        # Observe collective capability before mortality (matching components_v3)
        capable, covered_frac, min_h = evaluate_collective_capability(
            held, M, arch, holders
        )
        union=0
        solo=0
        for i in range(N):
            if age[i]>=10:
                union|=held[i]
                if held[i]==full_mask: solo=1
        vals=(int(capable),int(min_h>0),solo,int(union==full_mask))
        for b in range(4):
            if not vals[b]: continuous[b]=0
            if y>=late_start:
                scores[b]+=vals[b]
                if not vals[b]: latecont[b]=0
        if capable == 0:
            collective_alive = False
            zero_years += 1
        if y >= late_start:
            # Each worker divides one work unit evenly among skills; a single skill gets an optional 50% premium.
            supply=np.zeros(M)
            enhanced=np.zeros(M)
            for h in held:
                pc=popcount64(h)
                if pc:
                    for j in range(M):
                        if h&(1<<j):
                            supply[j]+=1./pc
                            enhanced[j]+=(1.5 if pc==1 else 1.)/pc
            output[0]+=np.min(supply)
            output[1]+=np.min(enhanced)
            collective_late_sum += float(capable)
            covered_late_sum += covered_frac
            min_holders_late_sum += float(min_h)
            total_h = 0
            for j in range(M):
                total_h += holders[j]
            mean_holders_late_sum += float(total_h) / float(M)
            for i in range(N):
                if age[i] >= tau:
                    adult_obs += 1.0
                    if arch == 0:
                        if held[i] == full_mask:
                            adult_skilled_obs += 1.0
                    else:
                        if held[i] != 0:
                            adult_skilled_obs += 1.0

        for j in range(M):
            now = 0
            founder_now = 0
            for i in range(N):
                if held[i] & (1 << j):
                    now += 1
                    if ancestry[i,j] != 0: founder_now += 1
            metrics[5] += now == 0
            metrics[6] += founder_now == 0
            if y > 0 and prev_post[j] == 0 and now > 0: metrics[9] += 1
        # Mortality & replacement (order-invariant holder counts for specialist_needed)
        n_died = 0
        for i in range(N):
            q = qj if age[i] < mortality_age else qa
            if u[y, i] < 1.0 - q:
                died[i] = True
                n_died += 1
                if age[i] < tau:
                    early_deaths += 1.0
                held[i] = 0
                for j in range(M): ancestry[i,j] = 0
                gone[i] = 0
                tgt[i] = -1
                effort[i] = 0.0
                spent[i] = 0.0
                need[i] = 0.0
                age[i] = 0
                last[i]=-1
                birth[i] = y + 1
                for j in range(M):
                    retry[i, j] = 0
                births += 1.0
            else:
                died[i] = False
                age[i] += 1

        for j in range(M):
            survivors = 0
            for i in range(N):
                if held[i] & (1 << j): survivors += 1
            prev_post[j] = survivors
            metrics[7] += survivors == 0
            metrics[8] += survivors == 0 and holders[j] > 0
        if n_died > 0 and arch != 0:
            if arch == 2:
                # Count current living skilled holders among survivors once per year
                for j in range(M):
                    holders[j] = 0
                for i in range(N):
                    h = held[i]
                    if h != 0:
                        for j in range(M):
                            if (h & (1 << j)) != 0:
                                holders[j] += 1
                for i in range(N):
                    if died[i]:
                        assigned[i] = pick_scarcest_module(holders, M, ties)
                        if noise>0 and np.random.random()<noise: assigned[i]=int(np.random.random()*M)
            else:
                for i in range(N):
                    if died[i]:
                        assigned[i] = int(np.floor(np.random.random() * float(M)))

    return np.concatenate((scores/(years//2),continuous,latecont,output/(years//2),metrics))

