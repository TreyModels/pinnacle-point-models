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
    regime: int,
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
            held[i] = full_mask
    else:
        for i in range(N):
            mod_i = i % M
            assigned[i] = mod_i
            held[i] = 1 << mod_i

    gone = np.zeros(N, np.int64)
    tgt = np.full(N, -1, np.int64)
    need = np.zeros(N, np.float64)
    effort = np.zeros(N, np.float64)
    spent = np.zeros(N, np.float64)
    age = np.full(N, tau, np.int64)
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

    for y in range(years):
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

            bonus = A if (support[i] and age[i] < tau) else 0.0
            left = A + bonus
            for _ in range(max_attempt_iters):
                if left < 1e-9:
                    break
                if tgt[i] < 0:
                    j = choose_module(held[i], gone[i], assigned[i], M, arch)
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
                    if (
                        teacher != i
                        and remaining[teacher] > 0
                        and (held[teacher] & (1 << j)) != 0
                    ):
                        remaining[teacher] -= 1
                        mult = m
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
        if capable == 0:
            collective_alive = False
            zero_years += 1
        if y >= late_start:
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

        # Mortality & replacement (order-invariant holder counts for specialist_needed)
        n_died = 0
        for i in range(N):
            q = qj if age[i] < tau else qa
            if u[y, i] < 1.0 - q:
                died[i] = True
                n_died += 1
                if age[i] < tau:
                    early_deaths += 1.0
                held[i] = 0
                gone[i] = 0
                tgt[i] = -1
                effort[i] = 0.0
                spent[i] = 0.0
                need[i] = 0.0
                age[i] = 0
                birth[i] = y + 1
                for j in range(M):
                    retry[i, j] = 0
                births += 1.0
            else:
                died[i] = False
                age[i] += 1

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
            else:
                for i in range(N):
                    if died[i]:
                        assigned[i] = int(np.floor(np.random.random() * float(M)))

    late_len = float(years - late_start)
    collective_late = collective_late_sum / late_len
    collective_persist = 1.0 if (collective_alive and collective_late >= 0.5) else 0.0
    mean_modules_covered = covered_late_sum / late_len
    mean_min_holders = min_holders_late_sum / late_len
    mean_holders_per_mod = mean_holders_late_sum / late_len
    adult_capable_rate = adult_skilled_obs / max(1.0, adult_obs)
    req_total = supported_total + denied_total
    support_rate = supported_total / req_total if req_total > 0.0 else 1.0

    return (
        collective_late,
        collective_persist,
        mean_modules_covered,
        mean_min_holders,
        mean_holders_per_mod,
        float(zero_years),
        adult_capable_rate,
        support_rate,
        supported_total,
        denied_total,
        spent_slots,
        capacity_total,
        float(max_provider_use),
        births,
        early_deaths,
        abandoned_total,
        acquired_total,
        float(max_modules_held),
    )


OUT_KEYS: Tuple[str, ...] = (
    "collective_late",
    "collective_persist",
    "mean_modules_covered",
    "mean_min_holders",
    "mean_holders_per_mod",
    "zero_years",
    "adult_capable_rate",
    "support_rate",
    "support",
    "denied",
    "slots_spent",
    "slots_capacity",
    "max_provider_use",
    "births",
    "early_deaths",
    "abandoned_total",
    "acquired_total",
    "max_modules_held",
)


def simulate(
    seed: int,
    *,
    pop: int = 25,
    architecture: str = "generalist",
    M: int = 4,
    k_mod: int = 3,
    tau: int = 0,
    regime: int = 0,
    years: int = DEFAULT_YEARS,
) -> Dict[str, float]:
    if architecture not in ARCH_TO_ID:
        raise ValueError(f"unknown architecture: {architecture}")
    if regime not in (0, 1):
        raise ValueError(f"unknown regime: {regime}")
    if M < 1 or M > 30:
        raise ValueError(f"M out of range: {M}")
    arch = ARCH_TO_ID[architecture]
    qa = calibrated_adult_survival(tau, QJ_REF, TARGET_LIFETIME)
    u = np.random.default_rng([seed, 935]).random((years, pop))
    res = core(M, k_mod, arch, u, seed, tau, QJ_REF, qa, regime)
    return dict(zip(OUT_KEYS, [float(v) for v in res]))


def run_task(task: Tuple[int, str, int, int, str, int, int, str, int]) -> Dict[str, object]:
    pop, arch, M, k_mod, arm_label, tau, regime, regime_label, seed = task
    out = simulate(
        seed,
        pop=pop,
        architecture=arch,
        M=M,
        k_mod=k_mod,
        tau=tau,
        regime=regime,
        years=DEFAULT_YEARS,
    )
    row: Dict[str, object] = {
        "N": pop,
        "architecture": arch,
        "M": M,
        "k_mod": k_mod,
        "arm": arm_label,
        "tau": tau,
        "regime": regime_label,
        "seed": seed,
    }
    row.update(out)
    return row


def write_csv(path: Path, rows: Sequence[Dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys())
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def build_summary(rows: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    keys = ("N", "architecture", "M", "k_mod", "arm", "tau", "regime")
    groups: Dict[Tuple[object, ...], List[Dict[str, object]]] = {}
    for r in rows:
        gk = tuple(r[k] for k in keys)
        groups.setdefault(gk, []).append(r)

    summary: List[Dict[str, object]] = []
    for gk in sorted(groups.keys()):
        g = groups[gk]
        sup = sum(float(x["support"]) for x in g)
        den = sum(float(x["denied"]) for x in g)
        rec: Dict[str, object] = dict(zip(keys, gk))
        rec.update(
            {
                "worlds": len(g),
                "mean_collective_late": float(np.mean([float(x["collective_late"]) for x in g])),
                "sd_collective_late": float(np.std([float(x["collective_late"]) for x in g], ddof=1)),
                "collective_persist": float(np.mean([float(x["collective_persist"]) for x in g])),
                "mean_modules_covered": float(np.mean([float(x["mean_modules_covered"]) for x in g])),
                "mean_min_holders": float(np.mean([float(x["mean_min_holders"]) for x in g])),
                "mean_holders_per_mod": float(np.mean([float(x["mean_holders_per_mod"]) for x in g])),
                "mean_zero_years": float(np.mean([float(x["zero_years"]) for x in g])),
                "mean_adult_capable_rate": float(np.mean([float(x["adult_capable_rate"]) for x in g])),
                "pooled_support_rate": sup / (sup + den) if (sup + den) > 0.0 else 1.0,
                "max_provider_use": int(max(float(x["max_provider_use"]) for x in g)),
                "max_modules_held": int(max(float(x["max_modules_held"]) for x in g)),
                "mean_abandoned": float(np.mean([float(x["abandoned_total"]) for x in g])),
                "mean_acquired": float(np.mean([float(x["acquired_total"]) for x in g])),
            }
        )
        summary.append(rec)
    return summary


def build_contrasts(rows: Sequence[Dict[str, object]]) -> List[Dict[str, object]]:
    # Index by (N, architecture, M, k_mod, arm)
    groups: Dict[Tuple[int, str, int, int, str], List[Dict[str, object]]] = {}
    for r in rows:
        gk = (int(r["N"]), str(r["architecture"]), int(r["M"]), int(r["k_mod"]), str(r["arm"]))
        groups.setdefault(gk, []).append(r)
    for gk in groups:
        groups[gk].sort(key=lambda x: int(x["seed"]))

    rng = np.random.default_rng(BOOT_SEED)
    idx_cache: Dict[int, np.ndarray] = {}
    contrasts: List[Dict[str, object]] = []

    def get_vec(key: Tuple[int, str, int, int, str], metric: str) -> Tuple[np.ndarray, List[int]]:
        g = groups[key]
        return (
            np.array([float(x[metric]) for x in g], dtype=np.float64),
            [int(x["seed"]) for x in g],
        )

    def add_contrast(
        family: str,
        contrast: str,
        metric: str,
        context: Dict[str, object],
        keys_and_weights: Sequence[Tuple[Tuple[int, str, int, int, str], float]],
    ) -> None:
        vecs = [get_vec(k, metric) for k, _ in keys_and_weights]
        seeds0 = vecs[0][1]
        for _, s in vecs[1:]:
            if s != seeds0:
                raise AssertionError("seed mismatch in paired bootstrap contrast")
        delta = np.zeros(len(seeds0), dtype=np.float64)
        for (v, _), (_, w) in zip(vecs, keys_and_weights):
            delta += w * v
        n = len(delta)
        if n not in idx_cache:
            idx_cache[n] = rng.integers(n, size=(BOOT_REPS, n))
        boot_means = delta[idx_cache[n]].mean(axis=1)
        lo, hi = np.quantile(boot_means, (0.025, 0.975))
        contrasts.append(
            {
                "family": family,
                "contrast": contrast,
                "metric": metric,
                "N": context.get("N", "all"),
                "architecture": context.get("architecture", "all"),
                "M": context.get("M", "all"),
                "k_mod": context.get("k_mod", "all"),
                "arm": context.get("arm", "all"),
                "n_pairs": n,
                "estimate": float(delta.mean()),
                "ci95_low": float(lo),
                "ci95_high": float(hi),
                "excludes_zero": int(lo > 0.0 or hi < 0.0),
            }
        )

    for metric in ("collective_late", "collective_persist"):
        # 1. Hidalgo: specialist vs generalist at every (N, M, k_mod, arm)
        for pop, M, k_mod, (arm, _, _, _) in itertools.product(N_VALUES, M_VALUES, K_MOD_VALUES, ARMS):
            ctx = {"N": pop, "M": M, "k_mod": k_mod, "arm": arm}
            add_contrast(
                "hidalgo_architecture",
                "spec_random_minus_generalist",
                metric,
                ctx,
                [((pop, "specialist_random", M, k_mod, arm), 1.0), ((pop, "generalist", M, k_mod, arm), -1.0)],
            )
            add_contrast(
                "hidalgo_architecture",
                "spec_needed_minus_generalist",
                metric,
                ctx,
                [((pop, "specialist_needed", M, k_mod, arm), 1.0), ((pop, "generalist", M, k_mod, arm), -1.0)],
            )
            add_contrast(
                "hidalgo_architecture",
                "spec_needed_minus_spec_random",
                metric,
                ctx,
                [((pop, "specialist_needed", M, k_mod, arm), 1.0), ((pop, "specialist_random", M, k_mod, arm), -1.0)],
            )

        # 2. Henrich: demographic scale N=10->200 and pairwise steps
        for arch, M, k_mod, (arm, _, _, _) in itertools.product(ARCH_NAMES, M_VALUES, K_MOD_VALUES, ARMS):
            ctx = {"architecture": arch, "M": M, "k_mod": k_mod, "arm": arm}
            add_contrast(
                "henrich_scale",
                "N200_minus_N10",
                metric,
                ctx,
                [((200, arch, M, k_mod, arm), 1.0), ((10, arch, M, k_mod, arm), -1.0)],
            )
            for n_lo, n_hi in ((10, 25), (25, 50), (50, 100), (100, 200)):
                add_contrast(
                    "henrich_scale_step",
                    f"N{n_hi}_minus_N{n_lo}",
                    metric,
                    ctx,
                    [((n_hi, arch, M, k_mod, arm), 1.0), ((n_lo, arch, M, k_mod, arm), -1.0)],
                )

        # 3. Trey: extended juvenility tau 0->10 (free & moderate) and provisioning cost
        for pop, arch, M, k_mod in itertools.product(N_VALUES, ARCH_NAMES, M_VALUES, K_MOD_VALUES):
            ctx = {"N": pop, "architecture": arch, "M": M, "k_mod": k_mod}
            add_contrast(
                "trey_juvenility",
                "tau10_free_minus_tau0_free",
                metric,
                ctx,
                [((pop, arch, M, k_mod, "tau10_free"), 1.0), ((pop, arch, M, k_mod, "tau0_free"), -1.0)],
            )
            add_contrast(
                "trey_juvenility",
                "tau10_moderate_minus_tau0_free",
                metric,
                ctx,
                [((pop, arch, M, k_mod, "tau10_moderate"), 1.0), ((pop, arch, M, k_mod, "tau0_free"), -1.0)],
            )
            add_contrast(
                "provisioning_cost",
                "tau10_free_minus_tau10_moderate",
                metric,
                ctx,
                [((pop, arch, M, k_mod, "tau10_free"), 1.0), ((pop, arch, M, k_mod, "tau10_moderate"), -1.0)],
            )

        # 4. Two-way Henrich x Hidalgo: (N200 - N10) under specialist minus generalist
        for M, k_mod, (arm, _, _, _) in itertools.product(M_VALUES, K_MOD_VALUES, ARMS):
            ctx = {"M": M, "k_mod": k_mod, "arm": arm, "N": "200-10"}
            for spec, cname in (
                ("specialist_random", "N200_minus_N10_x_spec_random_minus_gen"),
                ("specialist_needed", "N200_minus_N10_x_spec_needed_minus_gen"),
            ):
                add_contrast(
                    "henrich_x_hidalgo",
                    cname,
                    metric,
                    ctx,
                    [
                        ((200, spec, M, k_mod, arm), 1.0),
                        ((10, spec, M, k_mod, arm), -1.0),
                        ((200, "generalist", M, k_mod, arm), -1.0),
                        ((10, "generalist", M, k_mod, arm), 1.0),
                    ],
                )

        # 5. Two-way Trey x difficulty (k_mod=4 vs k_mod=3)
        for pop, arch, M in itertools.product(N_VALUES, ARCH_NAMES, M_VALUES):
            ctx = {"N": pop, "architecture": arch, "M": M, "k_mod": "4-3"}
            for arm, cname in (
                ("tau10_free", "tau10_free_minus_tau0_x_k4_minus_k3"),
                ("tau10_moderate", "tau10_mod_minus_tau0_x_k4_minus_k3"),
            ):
                add_contrast(
                    "trey_x_difficulty",
                    cname,
                    metric,
                    ctx,
                    [
                        ((pop, arch, M, 4, arm), 1.0),
                        ((pop, arch, M, 4, "tau0_free"), -1.0),
                        ((pop, arch, M, 3, arm), -1.0),
                        ((pop, arch, M, 3, "tau0_free"), 1.0),
                    ],
                )

        # 6. Two-way Hidalgo x Trey: (spec - gen) at tau=10 minus at tau=0
        for pop, M, k_mod in itertools.product(N_VALUES, M_VALUES, K_MOD_VALUES):
            ctx = {"N": pop, "M": M, "k_mod": k_mod}
            for spec in ("specialist_random", "specialist_needed"):
                short = "spec_random" if spec == "specialist_random" else "spec_needed"
                for arm, alabel in (("tau10_free", "free"), ("tau10_moderate", "mod")):
                    add_contrast(
                        "hidalgo_x_trey",
                        f"{short}_minus_gen_x_tau10_{alabel}_minus_tau0",
                        metric,
                        ctx,
                        [
                            ((pop, spec, M, k_mod, arm), 1.0),
                            ((pop, "generalist", M, k_mod, arm), -1.0),
                            ((pop, spec, M, k_mod, "tau0_free"), -1.0),
                            ((pop, "generalist", M, k_mod, "tau0_free"), 1.0),
                        ],
                    )

        # 7. Three-way contrasts
        for M in M_VALUES:
            for k_mod in K_MOD_VALUES:
                ctx = {"N": "200-10", "M": M, "k_mod": k_mod}
                for spec in ("specialist_random", "specialist_needed"):
                    short = "spec_random" if spec == "specialist_random" else "spec_needed"
                    for arm, alabel in (("tau10_free", "free"), ("tau10_moderate", "mod")):
                        add_contrast(
                            "three_way_N_x_arch_x_tau",
                            f"N200_minus_N10_x_{short}_minus_gen_x_tau10_{alabel}_minus_tau0",
                            metric,
                            ctx,
                            [
                                ((200, spec, M, k_mod, arm), 1.0),
                                ((200, "generalist", M, k_mod, arm), -1.0),
                                ((200, spec, M, k_mod, "tau0_free"), -1.0),
                                ((200, "generalist", M, k_mod, "tau0_free"), 1.0),
                                ((10, spec, M, k_mod, arm), -1.0),
                                ((10, "generalist", M, k_mod, arm), 1.0),
                                ((10, spec, M, k_mod, "tau0_free"), 1.0),
                                ((10, "generalist", M, k_mod, "tau0_free"), -1.0),
                            ],
                        )
            for arch in ARCH_NAMES:
                ctx = {"N": "200-10", "architecture": arch, "M": M, "k_mod": "4-3"}
                for arm, alabel in (("tau10_free", "free"), ("tau10_moderate", "mod")):
                    add_contrast(
                        "three_way_N_x_tau_x_k",
                        f"N200_minus_N10_x_tau10_{alabel}_minus_tau0_x_k4_minus_k3",
                        metric,
                        ctx,
                        [
                            ((200, arch, M, 4, arm), 1.0),
                            ((200, arch, M, 4, "tau0_free"), -1.0),
                            ((200, arch, M, 3, arm), -1.0),
                            ((200, arch, M, 3, "tau0_free"), 1.0),
                            ((10, arch, M, 4, arm), -1.0),
                            ((10, arch, M, 4, "tau0_free"), 1.0),
                            ((10, arch, M, 3, arm), 1.0),
                            ((10, arch, M, 3, "tau0_free"), -1.0),
                        ],
                    )
            for pop in N_VALUES:
                ctx = {"N": pop, "M": M, "k_mod": "4-3"}
                for spec in ("specialist_random", "specialist_needed"):
                    short = "spec_random" if spec == "specialist_random" else "spec_needed"
                    for arm, alabel in (("tau10_free", "free"), ("tau10_moderate", "mod")):
                        add_contrast(
                            "three_way_arch_x_tau_x_k",
                            f"{short}_minus_gen_x_tau10_{alabel}_minus_tau0_x_k4_minus_k3",
                            metric,
                            ctx,
                            [
                                ((pop, spec, M, 4, arm), 1.0),
                                ((pop, "generalist", M, 4, arm), -1.0),
                                ((pop, spec, M, 4, "tau0_free"), -1.0),
                                ((pop, "generalist", M, 4, "tau0_free"), 1.0),
                                ((pop, spec, M, 3, arm), -1.0),
                                ((pop, "generalist", M, 3, arm), 1.0),
                                ((pop, spec, M, 3, "tau0_free"), 1.0),
                                ((pop, "generalist", M, 3, "tau0_free"), -1.0),
                            ],
                        )

    return contrasts


def build_tasks() -> List[Tuple[int, str, int, int, str, int, int, str, int]]:
    tasks: List[Tuple[int, str, int, int, str, int, int, str, int]] = []
    for pop, arch, M, k_mod, (arm_label, tau, regime, regime_label) in itertools.product(
        N_VALUES, ARCH_NAMES, M_VALUES, K_MOD_VALUES, ARMS
    ):
        for seed in SEEDS:
            tasks.append((pop, arch, M, k_mod, arm_label, tau, regime, regime_label, seed))
    return tasks


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Hidalgo Test 3 (Personbytes).")
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--output", type=Path, default=RESULTS_DIR)
    args = parser.parse_args()

    out_dir: Path = args.output
    out_dir.mkdir(parents=True, exist_ok=True)

    # Warm up Numba compilation once in the main process before forking
    _ = simulate(SEEDS[0], pop=10, architecture="generalist", M=4, k_mod=3, tau=0, regime=0, years=5)
    _ = simulate(SEEDS[0], pop=10, architecture="specialist_needed", M=4, k_mod=3, tau=10, regime=1, years=5)

    tasks = build_tasks()
    print(f"Test 3: running {len(tasks)} worlds across {args.workers} workers...", flush=True)

    rows: List[Dict[str, object]] = []
    with ProcessPoolExecutor(max_workers=args.workers) as ex:
        for i, row in enumerate(ex.map(run_task, tasks, chunksize=25), 1):
            rows.append(row)
            if i % 1000 == 0 or i == len(tasks):
                print(f"  progress: {i} / {len(tasks)}", flush=True)

    worlds_path = out_dir / "test3_worlds.csv"
    summary_path = out_dir / "test3_summary.csv"
    contrasts_path = out_dir / "test3_contrasts.csv"

    write_csv(worlds_path, rows)
    summary = build_summary(rows)
    write_csv(summary_path, summary)
    contrasts = build_contrasts(rows)
    write_csv(contrasts_path, contrasts)

    digest = sha256_file(worlds_path)
    print(f"Done. worlds={len(rows)} cells={len(summary)} contrasts={len(contrasts)}", flush=True)
    print(f"SHA256(test3_worlds.csv) = {digest}", flush=True)


if __name__ == "__main__":
    main()
