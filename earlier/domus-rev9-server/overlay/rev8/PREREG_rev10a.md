# Revision 10a: preregistration (written 2026-12-07 before any rev10a run)

Parameter changes only; no model code changes (the model is the rev9 code, regression-tested). Only a QUICK smoke test precedes this file.

## Question
Rev9 found no durable elite and no clear windfall effect on complexity per person, but the mobile cell raised the coast-origin ratio (1.56 vs about 1.22). Is it contact (migration, smaller bands) rather than stratification that matters?

## Design
Rev9 L3 base, linN 6, lcTrack on, burn-in 1500 y, windfall wfLow 1.6 on the coast from year 1500, 3000 y after, 12 seeds (seed = 910007 + r*7919). Migration mig in {0.03, 0.10, 0.20}, fission threshold in {40, 70}. Structures: ctrl (no windfall, tide off), S0 (public ladder), S1 (encoded 0.7, codeCost 1, markers, hoard 0.8, debt take .3 lag 8 moka .3). Measured at +300, +750, +1500, +3000 years.

## Predictions
1. P1: in S0, migration 0.20 vs 0.03 raises the windfall effect on complexity per person at the end (positive difference), at both fission values.
2. P2: fission 40 vs 70 lowers the share of lifetimes with more than 150 band mates.
3. P3: migration 0.20 vs 0.03 raises the coast-origin ratio in S0.
4. P4: the benefit of contact (high minus low migration) is smaller in S1 than in S0 (stratification costs).
Everything else (timing differences across the four dates, band size, population) is exploratory.

## Reading rules
Predictions are scored right or wrong as written; intervals are 95% t intervals over seeds; results are about the model, not Pinnacle Point.
