# Corrected adult controls: exploratory results

Elapsed seconds: 56.8
Worlds: 9600

All 96 original validation configurations, 50 seeds each, C1 and C2 (9,600 worlds). 5,000 paired seed bootstrap resamples. Youth comparison and C1 rates come from archived v3; archive SHA-256 checks passed, and 12 cross-model/cost/scaffold youth replays agree exactly. All 9,600 worlds pass grant, slot and provider bounds. Results are outcome-informed and not independently preregistered.

## Focal free-support cells, constant life, N=25

- A disjoint dwell=0 rho=0.0 C1: youth 0.1766, adult 0.1315; youth − adult +0.0451 [+0.0358, +0.0541]; interior grants/birth 114.38/113.62; interior use/birth 114.20/100.73.
- A disjoint dwell=0 rho=0.0 C2: youth 0.1766, adult 0.1228; youth − adult +0.0538 [+0.0430, +0.0650]; interior grants/birth 114.38/90.64; interior use/birth 114.20/90.44.
- A shared dwell=0 rho=0.0 C1: youth 0.9708, adult 0.9313; youth − adult +0.0395 [+0.0386, +0.0403]; interior grants/birth 114.38/113.62; interior use/birth 87.38/23.62.
- A shared dwell=0 rho=0.0 C2: youth 0.9708, adult 0.9311; youth − adult +0.0397 [+0.0388, +0.0406]; interior grants/birth 114.38/0.00; interior use/birth 87.38/0.00.
- B none dwell=1 rho=0.5 C1: youth 0.2270, adult 0.1966; youth − adult +0.0304 [+0.0241, +0.0369]; interior grants/birth 114.18/114.16; interior use/birth 97.71/58.21.
- B none dwell=1 rho=0.5 C2: youth 0.2270, adult 0.2107; youth − adult +0.0163 [+0.0089, +0.0236]; interior grants/birth 114.18/77.95; interior use/birth 97.71/77.95.
- B trace dwell=1 rho=0.5 C1: youth 0.8674, adult 0.7429; youth − adult +0.1245 [+0.1216, +0.1273]; interior grants/birth 114.18/114.16; interior use/birth 59.94/10.70.
- B trace dwell=1 rho=0.5 C2: youth 0.8674, adult 0.7740; youth − adult +0.0935 [+0.0905, +0.0964]; interior grants/birth 114.18/24.22; interior use/birth 59.94/24.22.

## All cells by benchmark, cost and control

Counts indicate 95% paired percentile intervals entirely above zero / spanning zero / entirely below zero; no multiple-comparison adjustment.
- A, cost 0, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.993–1.005.
- A, cost 0, C2: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.000–0.800.
- A, cost 1, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.993–1.005.
- A, cost 1, C2: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.000–0.799.
- A, cost 2, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.486–0.503.
- A, cost 2, C2: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.000–0.809.
- B, cost 0, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.999–1.000.
- B, cost 0, C2: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.000–0.694.
- B, cost 1, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.399–1.000.
- B, cost 1, C2: [8, 4, 4] of 16 cells; adult/youth interior grant ratio range 0.000–0.738.
- B, cost 2, C1: [16, 0, 0] of 16 cells; adult/youth interior grant ratio range 0.354–0.487.
- B, cost 2, C2: [7, 5, 4] of 16 cells; adult/youth interior grant ratio range 0.000–0.751.

## Interpretation

C1 pays per supported adult-year, including after mastery, and may be denied or capped; archived grant calibration did not anticipate this rationing. C2 is limited to unskilled adults with an eligible active or new episode; it stops after ten supported years or mastery. Neither guarantees matched grants or use, so these are adult support policy comparisons, not isolated timing effects. In A, C2 may work on auxiliary products. B counts a whole allocated annual block as used when an episode is active; A counts attempts actually consumed. Starts with target holders, and all parameters and support slot costs are hypothetical. Shared seed IDs pair simulations but random paths can diverge. Interior cohort right censoring persists, and grant rates use aggregate births as denominators. Full cell-level prevalence, persistence, adult prevalence, paired intervals and grant/use accounting are in contrasts.csv; raw worlds in adult_worlds.csv. The archived youth, tau=0, interaction and calibration results remain as reported in v3; these new runs only replace the adult controls.
