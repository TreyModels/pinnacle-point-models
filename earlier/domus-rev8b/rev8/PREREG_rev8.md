# Revision 8: preregistration (written before any rev8 run)

Date written: 2026-12-07, before any rev8 experiment was run. Only the regression test (all rev8 switches off reproduces rev7 exactly) and a 10% QUICK smoke test may precede it.

## What this tests
The Pinnacle Point reading (~164 ka): a persistent coastal shellfish windfall, a settled-ish coastal population that can exceed Dunbar's ~150, and the d'Errico et al. claim that durable markers (ochre, ornaments, body marking) are communication devices that make people legible to non-kin. Does adding lineage (ancestry labels), unequal provisioning, closure, stranger costs and markers change what the windfall does? Rev8 switches are all default off and are stylised assumptions, not fitted values.

## Setup (fixed)
Rev7 L3 base (sedentism, adult time, adolescent innovators), calibration7.json, 10x10 grid, burn-in 1500 y, windfall wfLow 1.6 on coast bands from year 1500, 3000 y after onset, 8 paired seeds (seed = 700003 + r*7919). Each cell is run with the windfall and without it (paired by seed). Dunbar = 150 (assumed, contested).

## Cells
- D (social structure): base | lin (linN 6, no tilt: label-only control) | earned (linN 6, tilt 1.5, kinRank 0) | inherited (tilt 1.5, kinRank 1) | inheritedElite (+eliteTake 0.2) | inheritedClosed (+closure 0.5).
- M (markers): strangerPen 0.5 with markers 0 vs 1 (markerCost 0.03).
- E (economy): wfDuty 0.5 | wfDuty 0.5 + wfNoStore 0.8 | wfNoStore 0.8 (windfall cells only).

## Outcomes
Complexity per person, skill, population, coast origin ratio, coast population and largest coast band (versus Dunbar), closed ties, stranger drops, extinctions. Windfall effect = windfall minus paired control, mean with 95% t interval.

## Predictions (directions, written first)
1. lin vs base: no difference (labels alone do nothing). If it differs, the label code has a side effect.
2. earned vs lin: windfall effect on complexity per person about zero or slightly positive.
3. inherited vs earned: lower complexity per person (interval below zero); rank decoupled from skill starves able lineages.
4. inheritedElite vs inherited: lower population and complexity.
5. inheritedClosed vs inherited: higher coast origin ratio, lower whole-world complexity.
6. Markers: with strangerPen 0.5, markers 1 beats markers 0 only where potential network exceeds 150, so the gain is larger with the windfall than without.
7. wfDuty 0.5: smaller windfall effect than duty 1. wfNoStore alone: about zero, because no stratified cell diverts surplus there.
8. Neanderthal-style control = windfall with strangerPen 0.5 and markers 0 (M cell): the windfall effect is smaller than with markers.

## Reading rules
Anything outside these cells and predictions is exploratory and labelled so. Intervals are for 8 seeds; a wrong prediction is reported as wrong. Nothing here shows rank existed at Pinnacle Point; the d'Errico paper puts stratification evidence near 45 ka.

## Addendum (2026-12-07, written AFTER the first full rev8 run, so exploratory)
Added a lifetime-contact measure (lcTrack): every 25th agent born after the origin event is followed to age 45. We record distinct people met as band mates (co-residence, the real encounters) and band mates plus all members of tied bands (a ceiling, not actual meetings). Reported: median of each and the share of lifetimes with more than 150 (Dunbar). Question: does the windfall push the share of lifetimes exceeding 150 co-resident contacts well above the no-windfall control? Tracking uses no random numbers, so trajectories are unchanged (the regression test with lcTrack off passes). Rerun of all 152 runs in results/rev8_lc; the first run is kept as results/rev8_first.
