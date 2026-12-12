# E1 results: carrier wave (bundling a frequent lunar practice with a rare survival rule)

Pre-registration: `docs/prereg/e1_carrier.md`. Code: `models/carrier/`. Cells: `results/e1/e1_cells.jsonl` (132 cells, 400 paired replicates each).
Full tables with every cell: `results/e1/tables.md`. Thresholds are descriptive. Graded effects come first.

## What was tested

The rare rule is the P22 ledger (return 50 to 3,000 years). The bundle adds a practice rehearsed 26 times a year. It earns no food.
Each rehearsal cuts the package's yearly drift. With link L, drift is divided by 1 + 26 L. At base fidelity 0.9, L = 0.03 gives
effective fidelity 0.944 and L = 1 gives 0.996. The bundle pays the rare rule's cost (0.05 V) plus an overhead (main 0.05 V).
It is scored against the best of null, persistence, solo and the unbundled rare rule, on survival and on net food.
The form of the link is our assumption. L is swept, not measured.

## Break-even link (main setting: f 0.9, overhead 0.05 V, tau 2, main severity)

The bundle wins on survival only when the cycle is long (R of 50 years or more) and the cue is clear (S of 2 or more).
Break-even L* by cell (survival):

| R | S = 2 | S = 3 |
|---|---|---|
| 50 | none | 0.048 |
| 100 | 0.024 | 0.052 |
| 150 | 0.062 | 0.005 |
| 300 | 0.033 | 0.012 |
| 600 | at or below 0.003 | at or below 0.003 |
| 1000 | 0.010 | at or below 0.003 |
| 3000 | 0.030 | 0.030 |

No win at S of 1 or less, none at R of 25 or less. **The break-even link is small: the median over the 13 winning cells is
about 0.03 (range at or below 0.003 to 0.062).** At L = 0.03 each rehearsal adds about 3% to the drift divisor, and 26 a year
cut drift by about 44%. The bundle does not need a strong link. It needs only a modest one, because a cheap rehearsal
habit, repeated 26 times a year, adds up.
Food break-even is similar: 17 winning cells, L* from 0.004 to 0.37, mostly 0.01 to 0.07.

## Graded effects (advantage over the best comparator, 95% interval)

Survival probability, main severity:
- L = 0.1, R = 300, S = 2: +0.105 [+0.061, +0.149] (best comparator: unbundled rare rule).
- L = 0.1, R = 1000, S = 3: +0.175 [+0.123, +0.227] (best comparator: null).
- L = 1, R = 600, S = 2: +0.195 [+0.136, +0.254]. L = 1, R = 1000, S = 3: +0.255 [+0.203, +0.307].
- L = 0.1, R = 50, S = 3: +0.055 [+0.025, +0.085].
- At short R and S = 3 the bundle loses badly: R = 1 gives -0.91 [-0.94, -0.89] against solo learners at every L. The overhead is wasted where solo learning works.

Net food (units of V per person-year), L = 1: R = 300, S = 2 +0.246 [+0.219, +0.273]; R = 600, S = 3 +0.329; R = 1000, S = 3 +0.776
(the last is against never acting, since the ledger has decayed away for the unbundled rule). At R of 10 or less the bundle never wins food.
At S = 0.5 the bundle never wins either score.

## Verdict (pre-set, main setting, R of 45 or more)

- Survival: **SUPPORTED** (13 winning cells, L* at or below 0.1 in all but none; the largest L* is 0.062).
- Food: **SUPPORTED** (17 winning cells).
- Mild severity: supported (12 cells). **Capped severity: REJECTED** (0 cells). When the loss from a missed event is capped at 1.0 ln, almost every arm survives and there is nothing to gain.
- Overhead: survival verdict holds at 0, 0.025 and 0.10 V (13 cells each). **At 0.20 V it is REJECTED (0 cells).** The practice must cost less than about the 0.10 V mark.
- f = 0.8, tau = 0.5 and tau = 8: all supported (13, 13, 14 cells). The verdict moves under 2 of 9 variants (capped severity, overhead 0.20).

## Near-misses (positive advantage, not a win)

31 survival cells and 17 food cells at the main setting have a positive advantage without meeting the bar. Examples:
R = 25, S = 3, L = 1 survival +0.010 [-0.012, +0.032]; R = 100, S = 1, L = 1 survival +0.018 [-0.006, +0.041]; R = 100, S = 1, L = 0.03 food +0.019 [-0.001, +0.039];
R = 50, S = 3, L = 0.03 survival +0.013 [-0.016, +0.041]. All lists are in `results/e1/tables.md`.

## Caveats

- The tiny L* at R of 600 to 1000 means the bundle wins at the weakest link tried. There the unbundled rule's ledger has decayed, and any bit of fidelity helps. Grid starts at 0.003, so the true threshold may be lower.
- The break-even is not smooth in R or S. Intervals overlap between neighbouring links, so treat L* as a band (about 0.01 to 0.06), not a point.
- Main severity makes survival near 0 for all arms at R of 25 or less. That is the structure of the variant (as in P22).
- The link form, the 26 rehearsals a year, and zero food from the practice are assumptions. The result says what link would be enough. It does not show the link exists.
- The ledger code includes P22's decay-before-decision fix, taken from the P22 worktree (uncommitted there). E1 depends on that fix.
