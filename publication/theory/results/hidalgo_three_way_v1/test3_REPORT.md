# Test 3 Report: Hidalgo Personbytes (Specialist Division of Labor) vs. Single-Head Mastery

**Protocol:** `publication/theory/specs/hidalgo_three_way_v1.md` (Test 3, frozen prospectively)  
**Code:** `publication/theory/hidalgo_three_way/test3_personbytes.py`  
**Unit tests:** `publication/theory/hidalgo_three_way/test_test3_personbytes.py` (6/6 passed)  
**Environment:** Python 3.10.2, NumPy 1.24.3, Numba 0.57.0 (`@njit(cache=True)`, `--workers 2`, 28 s wall time)  
**Raw output:** `test3_worlds.csv` (9,000 worlds; 180 cells × 50 seeds `203001–203050`)  
**SHA-256 (`test3_worlds.csv`):** `56fe22df9570cd0198a471e40b3dd6432e7e4f494ee396d8561e1cf605a82775`  
**Summary & contrasts:** `test3_summary.csv` (180 cells), `test3_contrasts.csv` (1,544 seed-paired 5,000-replicate percentile bootstrap contrasts)

---

## Executive Summary

1. **Weak-link O-ring fragility dominates in tiny bands (`N=10`), flipping in favor of coordinated specialists at intermediate `N` when paired with extended juvenility (`tau=10`).** Under `M=6, k_mod=4`, generalists dominate at `N=10` (`0.492` vs `0.079` `specialist_needed` and `0.010` `specialist_random` at `tau=0`). At `N=25`, `tau=10` reverses the sign of `specialist_needed - generalist`: from **`-0.0464` `[-0.0822, -0.0123]`** at `tau=0` to **`+0.0740` `[+0.0536, +0.0952]`** (`tau10_free`) and **`+0.0816` `[+0.0582, +0.1064]`** (`tau10_moderate`).
2. **Scarcity-guided specialization rescues much of the O-ring penalty.** `specialist_needed` beats `specialist_random` across small/mid bands by up to **`+0.6639` `[+0.6355, +0.6917]`** (`M=6, k_mod=3, N=10, tau10_moderate`) and **`+0.3106` `[+0.2618, +0.3603]`** (`M=6, k_mod=4, N=25, tau0_free`).
3. **Henrich demographic scale (`N: 10→200`) benefits specialists disproportionately over generalists.** All 24 `henrich_x_hidalgo` two-way interaction 95% CIs exclude zero (range `+0.0027` to `+0.7983`). At `N=200`, every architecture reaches `collective_late = 1.000` and `collective_persist = 1.00` across all `(M, k_mod, arm)` cells.
4. **Why Trey's `tau=10` amplifies specialization more than single-head mastery:** At `M=6, k_mod=4, N=200`, `tau=10` boosts an individual specialist's adult mastery rate from `0.630–0.631` to **`0.898`** (`+0.27`), whereas a generalist's all-6 adult mastery rate rises only from `0.090` to **`0.128`** (`+0.04`).
5. **Provisioning cost (`free` vs `moderate`, `cap=3` total slots/skilled adult) is mild in endowed specialist/generalist bands:** minimum observed `support_rate` across all 9,000 worlds is `0.9491` (mean `0.992–1.000` across cells), and `max_provider_use <= 3` holds universally.

---

## Verification Checks

- Exact weak-link O-ring rule verified: missing 1 of `M` modules yields `collective_capability = 0` for specialists; distributed specialists covering all `M` modules yield `0` under `generalist`.
- Specialist 1-module cap verified: `max_modules_held = 1` across all 6,000 specialist worlds (`6` across generalist worlds).
- Per-adult slot conservation verified: `debit + used_teaching + sum(remaining) == capacity` and `0 <= used_i <= 3` asserted inside every simulated year; global `max_provider_use = 3`.
- Exact 5-year post-abandonment retry cooldown and constant expected learning lifetime `L = 45.50185` (`qa` calibrated via `design.calibrated_adult_survival`) verified in unit tests.
- Deterministic bit-for-bit replay verified in unit tests and against 6 sampled rows of `test3_worlds.csv`.

---

## Mean `collective_late` (`collective_persist` in parentheses)

### `M=4, k_mod=3`

| Arm | N | Generalist | Specialist Random | Specialist Needed | `cov_rand` | `cov_need` | `min_h_need` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tau0_free` | 10 | 1.000 (1.00) | 0.733 (0.00) | 0.988 (0.02) | 0.931 | 0.997 | 1.77 |
| `tau0_free` | 25 | 1.000 (1.00) | 0.996 (0.58) | 1.000 (0.98) | 0.999 | 1.000 | 5.11 |
| `tau0_free` | 50 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 10.72 |
| `tau0_free` | 100 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 22.02 |
| `tau0_free` | 200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 44.76 |
| `tau10_free` | 10 | 1.000 (1.00) | 0.706 (0.00) | 0.997 (0.24) | 0.924 | 0.999 | 1.88 |
| `tau10_free` | 25 | 1.000 (1.00) | 0.994 (0.54) | 1.000 (1.00) | 0.998 | 1.000 | 5.50 |
| `tau10_free` | 50–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 11.34–46.94 |
| `tau10_moderate` | 10 | 1.000 (1.00) | 0.706 (0.00) | 0.997 (0.26) | 0.924 | 0.999 | 1.88 |
| `tau10_moderate` | 25 | 1.000 (1.00) | 0.994 (0.54) | 1.000 (1.00) | 0.998 | 1.000 | 5.50 |
| `tau10_moderate` | 50–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 11.34–46.94 |

### `M=4, k_mod=4`

| Arm | N | Generalist | Specialist Random | Specialist Needed | `cov_rand` | `cov_need` | `min_h_need` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tau0_free` | 10 | 0.839 (0.02) | 0.286 (0.00) | 0.478 (0.00) | 0.752 | 0.822 | 0.52 |
| `tau0_free` | 25 | 0.995 (0.70) | 0.901 (0.02) | 0.984 (0.14) | 0.975 | 0.996 | 2.69 |
| `tau0_free` | 50 | 1.000 (1.00) | 0.999 (0.86) | 1.000 (0.98) | 1.000 | 1.000 | 6.34 |
| `tau0_free` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 13.58–28.38 |
| `tau10_free` | 10 | 0.894 (0.04) | 0.384 (0.00) | 0.754 (0.00) | 0.809 | 0.927 | 0.95 |
| `tau10_free` | 25 | 0.998 (0.82) | 0.972 (0.10) | 1.000 (0.80) | 0.993 | 1.000 | 3.80 |
| `tau10_free` | 50 | 1.000 (1.00) | 1.000 (0.98) | 1.000 (1.00) | 1.000 | 1.000 | 8.36 |
| `tau10_free` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 17.45–35.96 |
| `tau10_moderate` | 10 | 0.868 (0.02) | 0.387 (0.00) | 0.762 (0.00) | 0.814 | 0.928 | 0.95 |
| `tau10_moderate` | 25 | 1.000 (0.90) | 0.963 (0.10) | 0.999 (0.74) | 0.991 | 1.000 | 3.76 |
| `tau10_moderate` | 50 | 1.000 (1.00) | 1.000 (0.98) | 1.000 (1.00) | 1.000 | 1.000 | 8.32 |
| `tau10_moderate` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 17.45–35.96 |

### `M=6, k_mod=3`

| Arm | N | Generalist | Specialist Random | Specialist Needed | `cov_rand` | `cov_need` | `min_h_need` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tau0_free` | 10 | 1.000 (1.00) | 0.202 (0.00) | 0.790 (0.00) | 0.804 | 0.962 | 0.79 |
| `tau0_free` | 25 | 1.000 (1.00) | 0.917 (0.00) | 1.000 (0.92) | 0.986 | 1.000 | 3.04 |
| `tau0_free` | 50 | 1.000 (1.00) | 0.998 (0.82) | 1.000 (1.00) | 1.000 | 1.000 | 6.67 |
| `tau0_free` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 14.02–28.80 |
| `tau10_free` | 10 | 1.000 (1.00) | 0.231 (0.00) | 0.894 (0.00) | 0.818 | 0.982 | 0.89 |
| `tau10_free` | 25 | 1.000 (1.00) | 0.930 (0.00) | 1.000 (0.96) | 0.988 | 1.000 | 3.38 |
| `tau10_free` | 50 | 1.000 (1.00) | 0.999 (0.80) | 1.000 (1.00) | 1.000 | 1.000 | 7.17 |
| `tau10_free` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 14.91–30.46 |
| `tau10_moderate` | 10 | 1.000 (1.00) | 0.231 (0.00) | 0.895 (0.00) | 0.818 | 0.982 | 0.89 |
| `tau10_moderate` | 25 | 1.000 (1.00) | 0.930 (0.00) | 1.000 (0.96) | 0.988 | 1.000 | 3.38 |
| `tau10_moderate` | 50 | 1.000 (1.00) | 0.999 (0.80) | 1.000 (1.00) | 1.000 | 1.000 | 7.17 |
| `tau10_moderate` | 100–200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 14.91–30.46 |

### `M=6, k_mod=4`

| Arm | N | Generalist | Specialist Random | Specialist Needed | `cov_rand` | `cov_need` | `min_h_need` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `tau0_free` | 10 | 0.492 (0.00) | 0.010 (0.00) | 0.079 (0.00) | 0.553 | 0.640 | 0.08 |
| `tau0_free` | 25 | 0.881 (0.02) | 0.524 (0.00) | 0.834 (0.00) | 0.905 | 0.969 | 1.21 |
| `tau0_free` | 50 | 0.991 (0.62) | 0.965 (0.06) | 0.999 (0.76) | 0.994 | 1.000 | 3.52 |
| `tau0_free` | 100 | 1.000 (1.00) | 0.999 (0.96) | 1.000 (1.00) | 1.000 | 1.000 | 8.19 |
| `tau0_free` | 200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 17.68 |
| `tau10_free` | 10 | 0.510 (0.00) | 0.023 (0.00) | 0.218 (0.00) | 0.641 | 0.762 | 0.22 |
| `tau10_free` | 25 | 0.909 (0.02) | 0.687 (0.00) | 0.983 (0.04) | 0.943 | 0.997 | 2.04 |
| `tau10_free` | 50 | 0.993 (0.74) | 0.987 (0.46) | 1.000 (1.00) | 0.998 | 1.000 | 4.93 |
| `tau10_free` | 100 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 10.76 |
| `tau10_free` | 200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 22.60 |
| `tau10_moderate` | 10 | 0.492 (0.00) | 0.037 (0.00) | 0.217 (0.00) | 0.649 | 0.762 | 0.22 |
| `tau10_moderate` | 25 | 0.892 (0.04) | 0.714 (0.00) | 0.974 (0.00) | 0.948 | 0.996 | 1.97 |
| `tau10_moderate` | 50 | 0.995 (0.70) | 0.990 (0.44) | 1.000 (1.00) | 0.998 | 1.000 | 4.90 |
| `tau10_moderate` | 100 | 1.000 (0.98) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 10.75 |
| `tau10_moderate` | 200 | 1.000 (1.00) | 1.000 (1.00) | 1.000 (1.00) | 1.000 | 1.000 | 22.61 |

---

## Key Seed-Paired 5,000-Replicate Bootstrap Contrasts (`collective_late`)

### 1. Hidalgo × Trey Sign Reversal (`M=6, k_mod=4, N=25`)
| Contrast | Estimate | 95% CI |
| --- | ---: | ---: |
| `spec_needed - generalist` (`tau0_free`) | `-0.0464` | `[-0.0822, -0.0123]` |
| `spec_needed - generalist` (`tau10_free`) | `+0.0740` | `[+0.0536, +0.0952]` |
| `spec_needed - generalist` (`tau10_moderate`) | `+0.0816` | `[+0.0582, +0.1064]` |
| `(spec_needed - gen) × (tau10_free - tau0)` | `+0.1204` | `[+0.0832, +0.1602]` |
| `(spec_needed - gen) × (tau10_mod - tau0)` | `+0.1280` | `[+0.0908, +0.1664]` |
| `(spec_random - gen) × (tau10_free - tau0)` | `+0.1344` | `[+0.0813, +0.1912]` |
| `(spec_random - gen) × (tau10_mod - tau0)` | `+0.1791` | `[+0.1253, +0.2365]` |

On **`collective_persist`** at `N=50, M=6, k_mod=4`, `specialist_needed - generalist` is `+0.2600 [+0.1400, +0.3800]` (`tau10_free`) and `+0.3000 [+0.1800, +0.4400]` (`tau10_moderate`), vs `+0.1400 [-0.0400, +0.3200]` (`tau0_free`).

### 2. Henrich × Hidalgo (`N: 10→200`, specialist minus generalist)
| `M, k_mod` | Arm | `spec_random` Δ(ΔN) [95% CI] | `spec_needed` Δ(ΔN) [95% CI] |
| --- | --- | ---: | ---: |
| `4, 3` | `tau0_free` | `+0.2670 [+0.2338, +0.3008]` | `+0.0119 [+0.0089, +0.0152]` |
| `4, 4` | `tau0_free` | `+0.5523 [+0.5104, +0.5955]` | `+0.3602 [+0.3174, +0.4025]` |
| `4, 4` | `tau10_free` | `+0.5100 [+0.4590, +0.5633]` | `+0.1401 [+0.1044, +0.1767]` |
| `6, 3` | `tau0_free` | `+0.7983 [+0.7669, +0.8281]` | `+0.2095 [+0.1950, +0.2240]` |
| `6, 4` | `tau0_free` | `+0.4818 [+0.4255, +0.5376]` | `+0.4128 [+0.3547, +0.4697]` |
| `6, 4` | `tau10_free` | `+0.4873 [+0.4342, +0.5428]` | `+0.2925 [+0.2431, +0.3458]` |
| `6, 4` | `tau10_moderate` | `+0.4552 [+0.4020, +0.5099]` | `+0.2745 [+0.2285, +0.3211]` |

### 3. Trey × Difficulty (`tau: 0→10`, `k_mod=4` minus `k_mod=3`)
| `N, M` | Architecture | `tau10_free - tau0` [95% CI] | `tau10_mod - tau0` [95% CI] |
| --- | --- | ---: | ---: |
| `10, 4` | `generalist` | `+0.0555 [+0.0191, +0.0900]` | `+0.0296 [-0.0064, +0.0644]` |
| `10, 4` | `specialist_random` | `+0.1250 [+0.0659, +0.1821]` | `+0.1276 [+0.0656, +0.1929]` |
| `10, 4` | `specialist_needed` | `+0.2666 [+0.2176, +0.3173]` | `+0.2745 [+0.2301, +0.3199]` |
| `25, 6` | `generalist` | `+0.0282 [+0.0001, +0.0557]` | `+0.0115 [-0.0124, +0.0358]` |
| `25, 6` | `specialist_random` | `+0.1503 [+0.1017, +0.2010]` | `+0.1782 [+0.1306, +0.2321]` |
| `25, 6` | `specialist_needed` | `+0.1486 [+0.1244, +0.1750]` | `+0.1394 [+0.1142, +0.1656]` |

### 4. Three-Way Interactions (`collective_late`)
- `N200-N10 × (spec_needed - gen) × (tau10_free - tau0)` at `M=6, k_mod=4`: **`-0.1203` `[-0.1900, -0.0479]`** (`-0.1383 [-0.2014, -0.0733]` moderate) — extended juvenility shrinks the small-`N` deficit of scarcity-guided specialists relative to generalists while both reach `1.000` at `N=200`.
- `(spec_needed - gen) × (tau10_free - tau0) × (k4 - k3)` at `N=10, M=4`: **`+0.2111` `[+0.1512, +0.2751]`** (`+0.2449 [+0.1905, +0.3028]` moderate).

---

## Individual vs. Collective Mastery (`M=6, k_mod=4`, `mean_adult_capable_rate`)

| Arm | N=10 (gen / rand / need) | N=25 (gen / rand / need) | N=200 (gen / rand / need) |
| --- | ---: | ---: | ---: |
| `tau0_free` | `0.073 / 0.542 / 0.502` | `0.088 / 0.617 / 0.600` | `0.090 / 0.631 / 0.630` |
| `tau10_free` | `0.100 / 0.788 / 0.724` | `0.127 / 0.881 / 0.874` | `0.128 / 0.898 / 0.898` |
| `tau10_moderate` | `0.095 / 0.776 / 0.716` | `0.121 / 0.873 / 0.863` | `0.128 / 0.898 / 0.898` |
