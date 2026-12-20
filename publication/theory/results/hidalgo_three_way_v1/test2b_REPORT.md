# Test 2b Report: Binding Riccati Follow-up (Endogenous Surplus Reinvestment)

**Label:** Post-hoc follow-up to Test 2 v1 (`c_youth ≤ 60` was non-binding in v1). Test 2 v1 files were NOT modified (`SHA256(test2_worlds.csv) = 45c802b096e9be78ec53cd0ee5783d00c45e1702e93910619da7cad384c85338`, unchanged).  
**Engine:** Exact reused engine from `publication/theory/hidalgo_three_way/test2_reinvestment.py`  
**Script:** `publication/theory/hidalgo_three_way/test2b_binding.py`  
**Seeds:** `202501–202550` (fresh disjoint 50 independent worlds/cell; bootstrap seed `202950`, 5,000 seed-paired percentile replicates)  
**Grid:** 3 scaffolds (`disjoint`, `mid`, `shared`) × 2 initial states (`empty`, `endowed`) × 2 population sizes (`N` ∈ {25, 100}) × 2 Riccati bonus multipliers (`bonus` ∈ {1, 3}) × 6 regimes (`(τ=0, c=0)`, `(τ=10, c=0)`, `(τ=10, c=150)`, `(τ=10, c=200)`, `(τ=10, c=250)`, `(τ=10, c=350)`) = **144 cells × 50 seeds = 7,200 worlds**  
**Runtime:** 22.5 s (`--workers 4`, `numba.njit(cache=True)`, Python 3.11.17 / numpy 2.4.6 / numba 0.68.1)  
**Checksum:** `SHA256(test2b_worlds.csv) = 931d5b5b928f3f4f3427a3715d8ae570a3d75a12d941aefd33ad5dc88b86402f`

## 1. Verification & Invariants

- **Teaching-slot conservation:** `max_provider_use == 3` (`≤ cap = 3`) across all 7,200 worlds.
- **Surplus conservation:** `max_support_excess == 0` across all 7,200 worlds.
- **NaN handling:** `nan_sr_tau10 == 0` (all 6,000 `τ = 10` worlds have positive juvenile-years); `nan_sr_tau0 == 1200` (all 1,200 `τ = 0` baseline worlds record empty/`NaN` for `support_rate`).
- **Demography (`τ = 10`):** pooled adult:juvenile = **3.8110** (late half: **3.7948**; total juvenile-years = 77,947,020).
- **Deterministic replay:** **6/6** sampled rows (`disjoint/mid/shared`, `empty/endowed`, `N ∈ {25, 100}`, `bonus ∈ {1, 3}`, `c_youth ∈ {0, 150, 200, 250, 350}`) reproduced identically (`abs_tol = 1e-12`).
- **Contrasts generated:** 2,004 total (`scaffold`: 624, `riccati`: 408, `hysteresis`: 336, `regime`: 408, `scale`: 132, `interaction`: 96).

## 2. Binding Surplus-Cost Regime (`τ = 10`)

Denials across the 1,200 worlds per `c_youth` level (15,589,404 juvenile-years; 7,820,928 late juvenile-years each):

| `c_youth` | Denied juvenile-years (%) | Late denied (%) | Worlds with any denial (of 1,200) |
|---:|---:|---:|---:|
| 0 | 0 (0.00%) | 0 (0.00%) | 0 |
| 150 | 369,122 (2.37%) | 179,695 (2.30%) | 1,053 |
| 200 | 1,242,881 (7.97%) | 616,580 (7.88%) | 1,147 |
| 250 | 2,509,897 (16.10%) | 1,256,146 (16.06%) | 1,195 |
| 350 | 5,036,222 (32.31%) | 2,529,691 (32.35%) | 1,200 |

Cell means (`empty`, `τ = 10`, `bonus = 1` vs `bonus = 3`):

| Scaffold (`b*`) | `N` | `c_youth` | `late` (`b=1`) | `late` (`b=3`) | `support_rate` (`b=1`) | `support_rate` (`b=3`) | `surp/adult` (`b=1`) | `surp/adult` (`b=3`) | `converged` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `disjoint` (5) | 25 | 0 | 0.1747 | 0.1747 | 1.0000 | 1.0000 | 46.51 | 54.70 | 0.00 |
| `disjoint` (5) | 25 | 150 | 0.1636 | 0.1770 | 0.8243 | 0.8824 | 46.20 | 54.60 | 0.00 |
| `disjoint` (5) | 25 | 200 | 0.1623 | 0.1598 | 0.6810 | 0.7538 | 46.10 | 53.72 | 0.00 |
| `disjoint` (5) | 25 | 250 | 0.1532 | 0.1469 | 0.5520 | 0.6265 | 46.06 | 52.73 | 0.00 |
| `disjoint` (5) | 25 | 350 | 0.1363 | 0.1444 | 0.3791 | 0.4440 | 45.65 | 52.49 | 0.00 |
| `disjoint` (5) | 100 | 150 | 0.1803 | 0.1867 | 0.9547 | 0.9847 | 47.00 | 55.77 | 0.00 |
| `disjoint` (5) | 100 | 200 | 0.1760 | 0.1796 | 0.8182 | 0.9009 | 46.80 | 55.28 | 0.00 |
| `disjoint` (5) | 100 | 250 | 0.1674 | 0.1718 | 0.6704 | 0.7691 | 46.57 | 54.85 | 0.00 |
| `disjoint` (5) | 100 | 350 | 0.1511 | 0.1601 | 0.4721 | 0.5494 | 46.02 | 53.94 | 0.00 |
| `mid` (4) | 25 | 0 | 0.7274 | 0.7274 | 1.0000 | 1.0000 | 56.70 | 90.14 | 1.00 |
| `mid` (4) | 25 | 150 | 0.7148 | 0.7338 | 0.8901 | 0.9807 | 56.05 | 90.72 | 1.00 |
| `mid` (4) | 25 | 200 | 0.6899 | 0.7234 | 0.7615 | 0.9385 | 54.89 | 89.83 | 1.00 |
| `mid` (4) | 25 | 250 | 0.6599 | 0.7085 | 0.6310 | 0.8648 | 53.66 | 88.26 | 1.00 |
| `mid` (4) | 25 | 350 | 0.6270 | 0.6793 | 0.4373 | 0.6953 | 52.15 | 85.97 | 1.00 |
| `mid` (4) | 100 | 150 | 0.7318 | 0.7340 | 0.9837 | 0.9973 | 57.07 | 90.97 | 1.00 |
| `mid` (4) | 100 | 200 | 0.7161 | 0.7312 | 0.9070 | 0.9919 | 56.24 | 90.62 | 1.00 |
| `mid` (4) | 100 | 250 | 0.6891 | 0.7273 | 0.7702 | 0.9737 | 54.99 | 90.26 | 1.00 |
| `mid` (4) | 100 | 350 | 0.6485 | 0.7062 | 0.5416 | 0.8485 | 53.24 | 88.40 | 1.00 |
| `shared` (3) | 25 | 0 | 0.9708 | 0.9708 | 1.0000 | 1.0000 | 76.07 | 116.07 | 1.00 |
| `shared` (3) | 25 | 150 | 0.9703 | 0.9707 | 0.9731 | 0.9976 | 76.09 | 116.28 | 1.00 |
| `shared` (3) | 25 | 200 | 0.9680 | 0.9703 | 0.9027 | 0.9874 | 75.83 | 116.01 | 1.00 |
| `shared` (3) | 25 | 250 | 0.9656 | 0.9695 | 0.8103 | 0.9551 | 75.51 | 116.13 | 1.00 |
| `shared` (3) | 25 | 350 | 0.9606 | 0.9668 | 0.6488 | 0.8610 | 75.00 | 115.74 | 1.00 |
| `shared` (3) | 100 | 150 | 0.9710 | 0.9710 | 0.9996 | 0.9999 | 76.20 | 116.23 | 1.00 |
| `shared` (3) | 100 | 200 | 0.9706 | 0.9710 | 0.9910 | 0.9998 | 76.14 | 116.21 | 1.00 |
| `shared` (3) | 100 | 250 | 0.9696 | 0.9710 | 0.9480 | 0.9988 | 75.99 | 116.23 | 1.00 |
| `shared` (3) | 100 | 350 | 0.9649 | 0.9703 | 0.7673 | 0.9711 | 75.34 | 116.09 | 1.00 |

## 3. Seed-Paired 5,000-Rep Percentile Bootstrap Contrasts

### 3.1 Scaffold Contrasts (`empty`, `bonus = 1`, `τ = 10`)

| Contrast | `N` | `c_youth` | `support_rate` Δ [95% CI] | `late` Δ [95% CI] |
|---|---:|---:|---|---|
| `shared − disjoint` | 25 | 150 | +0.1488 [+0.1440, +0.1535] | +0.8067 [+0.7968, +0.8163] |
| `shared − disjoint` | 25 | 200 | +0.2217 [+0.2174, +0.2258] | +0.8057 [+0.7963, +0.8150] |
| `shared − disjoint` | 25 | 250 | +0.2583 [+0.2546, +0.2620] | +0.8124 [+0.8023, +0.8226] |
| `shared − disjoint` | 25 | 350 | +0.2697 [+0.2671, +0.2723] | +0.8242 [+0.8168, +0.8315] |
| `shared − disjoint` | 100 | 150 | +0.0449 [+0.0420, +0.0478] | +0.7907 [+0.7864, +0.7951] |
| `shared − disjoint` | 100 | 200 | +0.1728 [+0.1685, +0.1773] | +0.7946 [+0.7896, +0.7997] |
| `shared − disjoint` | 100 | 250 | +0.2776 [+0.2745, +0.2807] | +0.8022 [+0.7979, +0.8065] |
| `shared − disjoint` | 100 | 350 | +0.2952 [+0.2931, +0.2972] | +0.8137 [+0.8094, +0.8179] |
| `mid − disjoint` | 25 | 150 | +0.0658 [+0.0622, +0.0693] | +0.5512 [+0.5400, +0.5620] |
| `mid − disjoint` | 25 | 200 | +0.0805 [+0.0768, +0.0841] | +0.5275 [+0.5173, +0.5383] |
| `mid − disjoint` | 25 | 250 | +0.0790 [+0.0753, +0.0826] | +0.5067 [+0.4956, +0.5179] |
| `mid − disjoint` | 25 | 350 | +0.0582 [+0.0544, +0.0620] | +0.4906 [+0.4807, +0.5005] |
| `mid − disjoint` | 100 | 150 | +0.0290 [+0.0272, +0.0310] | +0.5515 [+0.5467, +0.5565] |
| `mid − disjoint` | 100 | 200 | +0.0889 [+0.0867, +0.0911] | +0.5402 [+0.5353, +0.5450] |
| `mid − disjoint` | 100 | 250 | +0.0998 [+0.0975, +0.1021] | +0.5218 [+0.5159, +0.5276] |
| `mid − disjoint` | 100 | 350 | +0.0695 [+0.0669, +0.0722] | +0.4974 [+0.4917, +0.5033] |

### 3.2 Riccati Feedback (`bonus3 − bonus1`, `empty`, `τ = 10`)

| Scaffold | `N` | `c_youth` | `support_rate` Δ [95% CI] | `late` Δ [95% CI] |
|---|---:|---:|---|---|
| `disjoint` | 25 | 150 | +0.0581 [+0.0536, +0.0623] | +0.0133 [+0.0024, +0.0242] |
| `disjoint` | 25 | 200 | +0.0728 [+0.0678, +0.0773] | −0.0025 [−0.0160, +0.0113] |
| `disjoint` | 25 | 250 | +0.0745 [+0.0678, +0.0810] | −0.0064 [−0.0217, +0.0093] |
| `disjoint` | 25 | 350 | +0.0649 [+0.0598, +0.0703] | +0.0081 [−0.0040, +0.0203] |
| `disjoint` | 100 | 150 | +0.0300 [+0.0281, +0.0319] | +0.0064 [+0.0005, +0.0127] |
| `disjoint` | 100 | 200 | +0.0827 [+0.0799, +0.0856] | +0.0036 [−0.0025, +0.0097] |
| `disjoint` | 100 | 250 | +0.0988 [+0.0946, +0.1029] | +0.0044 [−0.0023, +0.0113] |
| `disjoint` | 100 | 350 | +0.0773 [+0.0747, +0.0799] | +0.0090 [+0.0024, +0.0154] |
| `mid` | 25 | 150 | +0.0906 [+0.0869, +0.0943] | +0.0190 [+0.0101, +0.0283] |
| `mid` | 25 | 200 | +0.1770 [+0.1716, +0.1823] | +0.0335 [+0.0253, +0.0415] |
| `mid` | 25 | 250 | +0.2338 [+0.2290, +0.2385] | +0.0486 [+0.0399, +0.0576] |
| `mid` | 25 | 350 | +0.2580 [+0.2532, +0.2628] | +0.0524 [+0.0432, +0.0615] |
| `mid` | 100 | 150 | +0.0136 [+0.0122, +0.0150] | +0.0022 [−0.0012, +0.0056] |
| `mid` | 100 | 200 | +0.0848 [+0.0807, +0.0889] | +0.0150 [+0.0110, +0.0191] |
| `mid` | 100 | 250 | +0.2035 [+0.1988, +0.2083] | +0.0381 [+0.0338, +0.0424] |
| `mid` | 100 | 350 | +0.3069 [+0.3042, +0.3096] | +0.0577 [+0.0530, +0.0623] |
| `shared` | 25 | 150 | +0.0245 [+0.0225, +0.0267] | +0.0004 [+0.0000, +0.0008] |
| `shared` | 25 | 200 | +0.0847 [+0.0814, +0.0879] | +0.0023 [+0.0018, +0.0028] |
| `shared` | 25 | 250 | +0.1447 [+0.1416, +0.1478] | +0.0039 [+0.0034, +0.0044] |
| `shared` | 25 | 350 | +0.2123 [+0.2094, +0.2152] | +0.0062 [+0.0058, +0.0067] |
| `shared` | 100 | 150 | +0.0003 [+0.0002, +0.0004] | −0.0000 [−0.0002, +0.0001] |
| `shared` | 100 | 200 | +0.0088 [+0.0078, +0.0099] | +0.0004 [+0.0002, +0.0006] |
| `shared` | 100 | 250 | +0.0508 [+0.0480, +0.0536] | +0.0014 [+0.0012, +0.0017] |
| `shared` | 100 | 350 | +0.2039 [+0.2005, +0.2072] | +0.0055 [+0.0052, +0.0057] |

Key `riccati × scaffold` interaction (`empty`): `mid vs disjoint` reaches **`+0.0550 [+0.0373, +0.0723]`** (`N=25, c=250`) and **`+0.0487 [+0.0405, +0.0571]`** (`N=100, c=350`) on `late`, and **`+0.2296 [+0.2253, +0.2336]`** (`N=100, c=350`) on `support_rate`. By contrast, `shared vs disjoint` on `late` is near zero at high cost (`N=25, c=350`: `−0.0018 [−0.0137, +0.0096]`; `N=100, c=350`: `−0.0036 [−0.0098, +0.0030]`) because `shared` remains buffered near ceiling even at `bonus = 1`.

### 3.3 Hysteresis / Bistability (`endowed − empty`, `τ = 10`, `c_youth ∈ {150, 200, 250, 350}`)

**Binding endogenous surplus does NOT create late-stage bistability:**

- `converged` (`late ≥ 0.5`) is identically `0.00` for every `disjoint` cell and `1.00` for every `mid` and `shared` cell across all regimes and initial states.
- `late`: only **2/48** CIs exclude 0 (consistent with ~5% false-positive rate): `disjoint, N=25, b=1, c=200` (`−0.0179 [−0.0320, −0.0044]`) and `shared, N=25, b=1, c=200` (`+0.0005 [+0.0000, +0.0010]`).
- `late_support_rate` (years 500–999): only **2/48** CIs exclude 0, both slightly negative (`disjoint, N=25, b=1, c=200`: `−0.0051 [−0.0095, −0.0005]`; `shared, N=25, b=3, c=350`: `−0.0016 [−0.0030, −0.0001]`).
- `late_surplus_per_adult`: only **2/48** CIs exclude 0 (`disjoint, N=25, b=1, c=200`: `−0.5338 [−0.9965, −0.0601]`; `shared, N=100, b=1, c=350`: `+0.1199 [+0.0341, +0.2070]`).
- Full-horizon `support_rate` (years 0–999): **48/48** CIs are positive (`+0.0001` to `+0.0343`), reflecting only the **transient startup advantage** of beginning at `y = 0` with full adult surplus rather than acquiring auxiliaries from scratch.

## 4. Synthesis

When youth provisioning cost enters the binding regime (`c_youth = 150–350`), denials rise to **32.31%** of juvenile-years (`c = 350`). Endogenous Riccati feedback (`bonus = 3` vs `1`) produces **large support-rate rescues across all scaffolds (up to +0.307)** and a **graded, intermediate-barrier prevalence rescue in `mid (b* = 4)` (up to +0.058 `late` at `c = 350`, cutting the `c = 350` cost penalty from `−0.084/−0.100` to `−0.026/−0.048`)**. It does **not** induce bistability (`endowed` and `empty` converge to the same late-stage equilibrium), because auxiliary products alone (`~46` surplus/adult) keep `late` above 0.62 in `mid` and above 0.96 in `shared` while `disjoint` remains below 0.19 even at `c = 0`.
