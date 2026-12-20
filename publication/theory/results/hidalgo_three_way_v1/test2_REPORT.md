# Test 2 Report: Endogenous Surplus Reinvestment (Hidalgo Riccati Feedback × Trey Juvenility)

**Protocol:** `publication/theory/specs/hidalgo_three_way_v1.md` (Test 2, frozen prospective design)  
**Seeds:** `202001–202050` (50 independent worlds per cell)  
**Grid:** 3 scaffolds (`disjoint`, `mid`, `shared`) × 2 initial states (`empty`, `endowed`) × 2 population sizes (`N` ∈ {25, 100}) × 2 Riccati bonus multipliers (`bonus` ∈ {1, 3}) × 5 regimes (`(τ=0, c=0)`, `(τ=10, c=0)`, `(τ=10, c=10)`, `(τ=10, c=30)`, `(τ=10, c=60)`) = **120 cells × 50 seeds = 6,000 worlds**  
**Code:** `publication/theory/hidalgo_three_way/test2_reinvestment.py` (unit tests: `test_test2_reinvestment.py`, 9/9 passed)  
**Runtime:** 40.2 s (`--workers 2`, `numba.njit(cache=True)`, Python 3.10.2 / numpy 1.24.3 / numba 0.57.0; Python 3.9 AST clean)  
**Checksum:** `SHA256(test2_worlds.csv) = 45c802b096e9be78ec53cd0ee5783d00c45e1702e93910619da7cad384c85338`

## 1. Graph Construction & Verification Gate

All three scaffolds share identical target difficulty (5 nominal steps, `pay=20`, `budget=100`, `cap=3` teaching slots/skilled adult) and identical auxiliary count/payoff/step-count multiset (`3` auxiliaries, step counts `{3, 4, 5}`, `pay=20`, `budget=100`):

- **`disjoint` (`b* = 5`):** `components/model.py` `graph('disjoint')`, `rank_sum = 1563.0`, `overlap = 0`.
- **`mid` (`b* = 4`):** components `c0(3), c1(1)` + disjoint `other_cord(2), other_shaft(1), other_point(1), other_adhesive(2)`; `bow:[c0,c1]` (5), `a1:[c0]` (4, bridge), `net:[other_cord]` (3), `spear:[other_shaft,other_point,other_adhesive]` (5); `rank_sum = 326.0`, `overlap = 1`.
- **`shared` (`b* = 3`):** `components/model.py` `graph('shared')`, `rank_sum = 89.0`, `overlap = 4`.

Verification checks (all passed):
- Exact bottleneck verified independently by both `components/model.py:graph_metrics` and a standalone exhaustive Dijkstra solver: `b* == 3, 4, 5` for `shared`, `mid`, `disjoint`.
- Endogenous surplus conservation & cap: `max_support_excess == 0` across all 6,000 worlds; synthetic 2-year zero-adult/zero-surplus test confirms `supported_total == 0` when `c_youth > 0` and `supported_total == juvenile_years` (`support_rate == 1.0`) when `c_youth == 0`.
- Teaching-slot conservation: `max_provider_use == 3` (`<= cap = 3`) across all 6,000 worlds.
- Deterministic replay: 12/12 sampled rows across `test2_worlds.csv` reproduced identically (`abs_tol = 1e-12`).
- Note on `persistence`: uses the exact `components_v3.py` rule (`never zero in y=0..999 AND late >= 0.5`). For `empty` starts, `nt == 0` at `y = 0` unless an adult acquires the target in year 0 (happens in 6% of `shared, N=25` and 28% of `shared, N=100` worlds). `late_persist` (`never zero in y >= 500 AND late >= 0.5`) and `converged` (`late >= 0.5`) are reported alongside `persistence` in `test2_summary.csv`.
- Note on `tau = 0`: zero juvenile-years occur (`juvenile_years == 0`), so `support_rate` is recorded as empty/`NaN` rather than `1.0`.

## 2. Headline Findings

### Finding A — Prespecified cost grid (`c_youth ≤ 60`) sits largely in the non-binding surplus-rich regime
Across all 4,800 `τ = 10` worlds, the pooled adult-to-juvenile ratio is **3.8000** (late half: **3.7880**). Even in `disjoint (b*=5)` starting from `empty`, adults hold **2.12–2.14 auxiliary products** on average (`late_surplus_per_adult ≈ 46.5–47.0` at `bonus=1`), providing roughly **177 surplus per juvenile**—nearly **3×** the tightest prespecified cost `c_youth = 60`.

| `c_youth` | Denied juvenile-years (of 15,625,008) | Late denied (of 7,832,004) | Worlds with any denial (of 1,200) |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| 10 | 28 | 0 | 12 |
| 30 | 212 | 0 | 100 |
| 60 | 2,412 | 729 | 382 |

Total denials across all 4,800 `τ = 10` worlds: **2,652 / 62,500,032 (0.0042%)**. Consequently, `support_rate` stays between `0.9979` and `1.0000` in every cell, and moving from `c = 0` to `c = 60` leaves `late` target prevalence essentially unchanged (`|Δ| ≤ 0.004`).

### Finding B — Strong scaffold gradient (`b* = 3 > 4 > 5`) and non-monotonic juvenility lift (peaks at `b* = 4`)
Late target prevalence (and `late_aux_products`, `converged`, `late_persist`) under `τ = 10, c = 60, bonus = 1` vs `τ = 0, c = 0, bonus = 1`:

| Scaffold (`b*`) | `init_state` | `N` | `late` (`τ=0, free`) | `late` (`τ=10, c=60`) | `support_rate` (`τ=10, c=60`) | `late_aux_products` (`τ=10, c=60`) | `converged` | `persistence` (endowed) |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `disjoint` (5) | empty | 25 | 0.1251 | 0.1761 | 0.9979 | 2.137 | 0.00 | — |
| `disjoint` (5) | empty | 100 | 0.1379 | 0.1790 | 1.0000 | 2.141 | 0.00 | — |
| `disjoint` (5) | endowed | 25 | 0.1324 | 0.1724 | 0.9985 | 2.128 | 0.00 | 0.00 |
| `disjoint` (5) | endowed | 100 | 0.1348 | 0.1852 | 1.0000 | 2.146 | 0.00 | 0.00 |
| `mid` (4) | empty | 25 | 0.5599 | 0.7313 | 0.9985 | 2.008 | 1.00 | — |
| `mid` (4) | empty | 100 | 0.5632 | 0.7323 | 0.9999 | 2.020 | 1.00 | — |
| `mid` (4) | endowed | 25 | 0.5631 | 0.7298 | 0.9996 | 1.999 | 1.00 | 1.00 |
| `mid` (4) | endowed | 100 | 0.5632 | 0.7332 | 1.0000 | 2.026 | 1.00 | 1.00 |
| `shared` (3) | empty | 25 | 0.9329 | 0.9711 | 0.9998 | 2.811 | 1.00 | — |
| `shared` (3) | empty | 100 | 0.9325 | 0.9709 | 1.0000 | 2.812 | 1.00 | — |
| `shared` (3) | endowed | 25 | 0.9328 | 0.9710 | 1.0000 | 2.820 | 1.00 | 1.00 |
| `shared` (3) | endowed | 100 | 0.9323 | 0.9709 | 1.0000 | 2.813 | 1.00 | 1.00 |

- **`τ = 10` juvenility boost (`tau10_free_minus_tau0_free`, `bonus = 1`):**
  - `disjoint` (`b* = 5`): `+0.0439` to `+0.0522` (still far below 50%)
  - `mid` (`b* = 4`): **`+0.1685` to `+0.1731`** (largest lift—at the intermediate barrier)
  - `shared` (`b* = 3`): `+0.0382` to `+0.0385` (near ceiling)
- **No hysteresis (`endowed_minus_empty`, `τ = 10, c = 60`):** every 95% bootstrap CI spans zero (e.g., `disjoint N=25 bonus=1`: `−0.0037 [−0.0150, +0.0080]`; `mid N=25 bonus=1`: `−0.0015 [−0.0092, +0.0055]`; `shared N=25 bonus=1`: `−0.0001 [−0.0006, +0.0003]`).

### Finding C — Seed-paired 5,000-replicate percentile bootstrap contrasts (`τ = 10, c = 60`)

| Contrast | Metric | `init_state` | `N` | `bonus` | Diff | 95% Bootstrap CI |
|---|---|---|---:|---:|---:|---|
| `shared − disjoint` | `late` | empty | 25 | 1 | +0.7950 | [+0.7886, +0.8017] |
| `shared − disjoint` | `late` | empty | 100 | 1 | +0.7919 | [+0.7862, +0.7977] |
| `shared − disjoint` | `late` | endowed | 25 | 1 | +0.7986 | [+0.7895, +0.8080] |
| `shared − disjoint` | `late` | endowed | 100 | 1 | +0.7857 | [+0.7804, +0.7909] |
| `mid − disjoint` | `late` | empty | 25 | 1 | +0.5552 | [+0.5464, +0.5643] |
| `shared − mid` | `late` | empty | 25 | 1 | +0.2398 | [+0.2344, +0.2456] |
| `shared − disjoint` | `support_rate` | empty | 25 | 1 | +0.0019 | [+0.0014, +0.0024] |
| `shared − disjoint` | `support_rate` | empty | 25 | 3 | +0.0009 | [+0.0006, +0.0012] |
| `shared − disjoint` | `support_rate` | endowed | 25 | 1 | +0.0015 | [+0.0010, +0.0020] |
| `shared − disjoint` | `late_aux_products` | empty | 25 | 1 | +0.6733 | [+0.6607, +0.6861] |
| `bonus3 − bonus1` | `late_surplus_per_adult` | empty | 25 | — | +8.07 (disjoint), +33.98 (mid), +39.96 (shared) | all CIs exclude 0 |
| `bonus3 − bonus1` | `support_rate` | empty | 25 | — | +0.0010 (disjoint), +0.0008 (mid), +0.00004 (shared) | all CIs exclude 0 |
| `bonus3 − bonus1` | `late` | endowed | 25 | — | +0.0029 (disjoint), +0.0035 (mid), 0.0000 (shared) | mid CI [+0.0007, +0.0070] |
| `riccati × scaffold` | `late` | empty | 25 | — | +0.0023 | [−0.0047, +0.0094] |

## 3. Interpretation & Limitation

Within the frozen prospective grid (`c_youth ∈ {0, 10, 30, 60}`), **the Riccati surplus multiplier (`bonus = 3` vs `1`) strongly amplifies adult surplus (+8 to +40 per adult) and removes small transient/small-`N` funding denials (`support_rate` increases by up to +0.0010, CIs excluding 0 at `N = 25`), but does not trigger a large prevalence bifurcation** because auxiliary products alone (`~46.5` surplus/adult across `~3.8` adults per juvenile ≈ `177` surplus/juvenile) already cover nearly 100% of youth provisioning even in the `disjoint (b* = 5)` scaffold.

A follow-up (post-hoc, separately labeled) sweep spanning higher provisioning costs—roughly `c_youth ∈ {150, 200, 250, 300}`—would directly enter the binding Riccati region where `disjoint` cannot self-fund `τ = 10` juvenility while `shared` (and `bonus = 3`) can.
