# Revision 9: preregistration (written 2026-12-07 before any rev9 run)

Only the off-state regression test and 10%-length QUICK smoke tests (to check the code runs) precede this file.

## Setup (fixed)
Rev7 L3 base, calibration7.json, linN 6, lcTrack on, burn-in 1500 y, windfall wfLow 1.6 on coast bands from year 1500, 3000 y after onset, 12 paired seeds (seed = 700003 + r*7919). Knowledge seeded in 3 adults of one lineage in the largest coast band when the windfall starts. Control cell T_ctrl: tide off, no windfall.

## Cells (exp9.js)
T0 public ladder | T1 encoded (opacity .7, codeCost 1, markers) | T2 = T1 + hoard .8 | T3 = T2 + debt (take .3, lag 8, moka .3) | T4 = T3 + keep .3 | T5 = T3 with lag 1 | T6 = T2 with opacity 0 | T7 = T2 + cheap forgeable marks | T8 = T2 + permanent marks | T9 = T2 + mark storage .3 | T10 = T3 without markers | T11 = T3 mobile (mig .15, fission 50) | T12 = T3 with rediscovery 5x harder | T13 = public ladder with rediscovery 5x harder.

## Predictions (directions)
1. T1 vs T0: slower spread and fewer keepers (encoding and opacity).
2. T2 vs T1: higher seed-lineage share of keepers (hoarding concentrates); lower keepers share.
3. T3 vs T2: debt adds concentration of gifts (fameTop above 0); complexity per person no higher than T2.
3b. T3 vs T5: delayed debt gives more durable concentration (higher seed share, later t50) than immediate repayment.
4. T6 vs T2: readable knowledge is rediscovered and hoarding fails (lower seed share).
5. T7 vs T2: cheap marks erode concentration (lower seed share); T8 stays near T2; T7 below T8.
6. T9 vs T2: fewer band loss events.
7. T10 vs T3: hoarding is less effective without markers where the potential network exceeds Dunbar's limit (lower seed share).
8. T11 vs T3: higher spread (more bands holding keepers), lower seed share.
9. If rediscovery is easy (T0-T11 default), keepers saturate near 100% in the public cell and no elite lasts; T12 and T13 are where durable concentration should appear. No cell is predicted to raise complexity per person above T0.
10. Lifetime contacts: with the windfall the share of lifetimes above 150 co-resident people exceeds the no-windfall control (from the rev8 addendum).

## Monte Carlo (mc9.js, 400 Latin-hypercube draws, 1 run each)
Parameters and ranges are in mc9.js. Reported: Spearman rank correlation of each parameter with each outcome, and the acceptance on model-internal targets stated here in advance: keepers 5-60% of coast adults, seed lineage holding 20-90% of keepers, at most 5 band losses ("scarce but persistent knowledge"). The archaeology gives no numbers for these; the targets express the verbal claim, so acceptance is a statement about the model, not a fit to data. Parameter ranges are assumptions.

## Reading rules
Predictions are scored right or wrong as written. Everything outside them is exploratory and labelled so. Intervals are 95% t intervals over seeds. Results do not show that rank, debt or encoded knowledge existed at Pinnacle Point.
