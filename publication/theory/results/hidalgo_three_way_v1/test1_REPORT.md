# Test 1 Report: Hidalgo Capability Traps & Unconditional-vs-Conditional Convergence

**Protocol:** `publication/theory/specs/hidalgo_three_way_v1.md` (frozen prior to implementation)  
**Seeds:** `201001–201050` (50 independent worlds per cell)  
**Grid:** 4 `b*` × 2 `init_state` × 4 `N` × 3 `arm` = **96 cells × 50 seeds = 4,800 worlds**  
**Horizon:** 1,000 years (`late` averaged over `y >= 500`), constant expected learning lifetime `L = 45.50185`, 5-year post-abandonment retry cooldown, `V=5, A=12, m=2, cap=3, c_step=0.1, f=1`, `pay=20`, `budget=100`.

---

## Verification & Integrity

- **Unit tests (`test_test1_traps.py`):** 4/4 passed (`0.130s`), Python 3.9 syntax verified via `/opt/homebrew/bin/python3.9 -m py_compile`.
  - Exact exhaustive DFS + Dijkstra + `components/model.py` solver confirm `nominal = 6` (`cost[target] = 1.2`) and exact minimax bottlenecks `b* = 2, 3, 4, 5`:
    - `b*=2`: Dijkstra path `a1(2) -> a2(2) -> a3(2) -> a4(2) -> target(2)` (max jump 2); full spec chain `a1(2) -> a2(2) -> a3(2) -> a4(2) -> a5(2) -> target(1)` (max jump 2).
    - `b*=3`: Dijkstra path `a1(3) -> a2(3) -> target(2)` (max jump 3); full spec chain `a1(3) -> a2(3) -> a3(2) -> target(1)` (max jump 3).
    - `b*=4`: Dijkstra path `a1(4) -> target(3)` (max jump 4); full spec chain `a1(4) -> a2(3) -> target(1)` (max jump 4).
    - `b*=5`: `a1(5) -> target(2)` (max jump 5).
    - *(Because the last auxiliary in `b*=2,3,4` shares the target's exact component set, jumping straight to `target` ties on bottleneck and wins on Dijkstra `rank_sum`; under `minrank` tie-breaking in simulation, learners acquire the auxiliary first because it precedes `target` in the node list.)*
  - `init_state='empty'` starts with `held == 0` for all agents (`slots_capacity = 0` at `y=0`); `init_state='endowed'` starts with all active skills held (`slots_capacity = 3N` at `y=0`).
  - Per-adult slot cap conservation verified across all 4,800 worlds: `MAX_PROVIDER_USE = 3`, `slots_spent <= slots_capacity` in every world.
  - 5-year post-abandonment retry cooldown verified across all 4,800 worlds: `MAX_RETRY_VIOLATION = 0`.
- **Execution:** `test1_traps.py --workers 2` completed in `33.0s` (Python 3.10.2, numpy 1.24.3, numba 0.57.0).
- **Checksums & Replay:**
  - `SHA256(test1_worlds.csv) = f49601b2b184a491b00930bc1692d1fda6125d70e46f4a7bb5761fcbfe4a0d1d`
  - 2-cell full replay (`(b*=2, empty, N=25, tau10_moderate)` and `(b*=5, endowed, N=200, tau10_free)`, 50 seeds each = 100 worlds): **bit-for-bit identical** (`sha256 = c49dea817b839e93cbee73d8b1183b4c461c8124154223658992aeb66871af0d`).

---

## Core Findings

### 1. Zero Bistable Hysteresis Under 5-Year Retry — Conditional Convergence in *Level*, Not Initial Endowment

Across all **48** seed-paired hysteresis contrasts (`endowed - empty`, 5,000-replicate percentile bootstrap):
- Mean difference: **`+0.0004`**, range **`[-0.0045, +0.0070]`**; only **3 / 48** CIs marginally exclude 0 (consistent with the 5% false-positive rate under the null; max `|diff|` among those 3 is `0.0035`).
- Every single `empty` world reached the target within the 1,000-year horizon (`n_reached_target = 50/50` in all 48 empty cells; mean `first_target` ranges from `1.4 yr` at `b*=3, N=200` to `18.5 yr` at `b*=5, N=25, tau0_free`).
- Thus, with finite-budget fresh retries every 5 years, initial endowment creates **no long-run hysteresis**: `empty` and `endowed` populations converge to the **same stationary prevalence** determined by `(b*, τ, regime)`.
- Instead, Hidalgo's bottleneck `b*` governs a sharp **level trap** between unconditional full convergence and low-level trap:

| `b*` | `tau0_free` `late` | `tau10_free` `late` | `tau10_moderate` `late` | `converged` (empty) | `persist` (endowed) | `never_zero` (endowed, N=25→200) |
|---:|---:|---:|---:|---:|---:|---:|
| 2 | 0.950–0.951 | 0.980 | 0.980 | 1.00 | 1.00 | 1.00 → 1.00 |
| 3 | 0.888–0.890 | 0.947–0.948 | 0.947–0.948 | 1.00 | 1.00 | 1.00 → 1.00 |
| 4 | 0.577–0.585 | 0.758–0.765 | 0.758–0.765 | 1.00 | 1.00 | 1.00 → 1.00 |
| 5 | 0.142–0.153 | 0.188–0.195 | 0.145–0.155 | 0.00 | 0.00 | 0.18–0.58 → 1.00 |

### 2. Three-Way Trap-Escape Hierarchy: Hidalgo `b*` ≫ Trey `τ` ≫ Henrich `N`

| Lever (contrast family) | # Contrasts | # 95% CI excl. 0 | `late` difference range | Interpretation |
|---|---:|---:|---:|---|
| **Hidalgo `b*`** (lowering by 1) | 72 | **72 / 72** | **`+0.0323` to `+0.6163`** | Dominant lever at every `N` and `τ`. |
| **Trey `τ`** (`0 → 10`) | 64 | **56 / 64** | **`-0.0039` to `+0.1872`** | All 32/32 `free` and all 24/24 `moderate` at `b*≤4` positive; 0/8 `moderate` at `b*=5`. |
| **Provisioning** (`free − moderate` at `τ=10`) | 32 | 9 / 32 | `-0.0026` to `+0.0433` | Near zero for `b*≤4`; all 8/8 at `b*=5` (`+0.0368` to `+0.0433`). |
| **Henrich `N`** (`25 → 200`) | 24 | 2 / 24 | `-0.0071` to `+0.0026` | Null for stationary `late` prevalence; reduces noise & speeds discovery. |
| **Hysteresis** (`endowed − empty`) | 48 | 3 / 48 | `-0.0045` to `+0.0070` | Null under 5-year retry cooldown. |

**Hidalgo `b*` step-down breakdown:**
- **`b*: 5 → 4`**: `+0.4314` to `+0.4390` (`tau0_free`), `+0.5678` to `+0.5772` (`tau10_free`), **`+0.6079` to `+0.6163`** (`tau10_moderate`).
- **`b*: 4 → 3`**: `+0.3051` to `+0.3109` (`tau0_free`), `+0.1823` to `+0.1883` (`tau10_free` and `tau10_moderate`).
- **`b*: 3 → 2`**: `+0.0605` to `+0.0623` (`tau0_free`), `+0.0323` to `+0.0331` (`tau10_free` and `tau10_moderate`).

### 3. Slot-Debited Provisioning Cancels the `τ=10` Gain Specifically Inside the `b*=5` Trap

A striking interaction emerges in `tau10_moderate` (where each supported youth debits 1 of a skilled adult's `cap=3` slots):
- For **`b* = 2, 3, 4`**, skilled adults are plentiful (`slots_spent / slots_capacity ≈ 0.087–0.098` at `N=200`, `support_rate >= 0.997`), so `tau10_moderate` preserves **100%** of the `tau10_free` gain (peak lift **`+0.1858` to `+0.1872`** at `b*=4`).
- For **`b* = 5`**, only ~15% of adults hold `a1`, so provisioning youths consumes **38.5–51.6%** of all adult teaching slots (`support_rate = 0.8390` at `N=25, empty` rising to `0.9815` at `N=200, empty`). Even at `N=200` where nearly all youths are supported, the lost teaching multiplier (`m=2`) **completely erases** the `τ=10` gain:
  - `tau10_free` (`b*=5`): `late = 0.1877–0.1952` (`+0.0375` to `+0.0490` vs `tau0_free`, 8/8 CIs exclude 0).
  - `tau10_moderate` (`b*=5`): `late = 0.1449–0.1554` (`-0.0039` to `+0.0097` vs `tau0_free`, **0/8** CIs exclude 0).
  - `free − moderate` (`b*=5`): **`+0.0368` to `+0.0433`** (8/8 CIs exclude 0).

### 4. Role of Population Size (`N = 25 → 200`)

Although `N` has **zero stationary effect on `late` prevalence** (22/24 CIs include 0; max magnitude `0.0071`), larger bands strongly stabilize transient dynamics:
- At `b*=5, empty, tau0_free`: `sd_late` drops `0.0350 → 0.0141`, and `mean_first_target` drops **`18.50 yr → 1.60 yr`**.
- At `b*=5, endowed`: `never_zero` rises from `0.24` (`tau0_free`), `0.58` (`tau10_free`), and `0.18` (`tau10_moderate`) at `N=25` to **`1.00`** across all three arms at `N=200`.

---

## Output Files

- `publication/theory/hidalgo_three_way/test1_traps.py`
- `publication/theory/hidalgo_three_way/test_test1_traps.py`
- `publication/theory/results/hidalgo_three_way_v1/test1_worlds.csv` (4,800 rows)
- `publication/theory/results/hidalgo_three_way_v1/test1_summary.csv` (96 rows)
- `publication/theory/results/hidalgo_three_way_v1/test1_contrasts.csv` (376 rows)
- `publication/theory/results/hidalgo_three_way_v1/test1_REPORT.md`
