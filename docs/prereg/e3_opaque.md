# E3 pre-registration: an opaque production chain and the break-even teaching multiplier

Written 13 December 2026, before any production run. Brief: `docs/brainstorm/2026-12-13-next-experiments.md`, section E3.
Code: `models/opaque/e3.py` (model), `mc_e3.py` (driver), `test_e3.py` (6 tests), `analyze_e3.py` (analysis, written before
any outcome is read). Note: `results/RESULTS_p19.md` is not in this checkout (P19 lived in a cloud session); P21 was read.

## Question

Each earlier positive result rested on a typed-in learning boost. Here the boost m is swept, not assumed. For a chain
of k hidden steps, what multiplier m on learning does it take for the technology to persist in a small band for 1,000
years, and is the lift measured in knapping teaching experiments enough?

## Model (complete list)

| Item | Value | Status |
|---|---|---|
| People | 25, adults from age 15, death hazard 1/45 a year (mean life 60). Each death is replaced by a novice aged 15 | [A], as P21 |
| Chain | k steps, V = 5 settings each, one right. A run pays only if all k are right. A failed run does not say which step failed (opaque) | [A] |
| Solo learning | One person needs N attempts to first success, N drawn once as uniform on 1..V^k (trial without repeats). A attempts a year, A = 12 | [A] |
| Implied solo learning time | (V^k + 1) / 2 / A years (median) | derived |
| Attempt cost | k x 0.1 days x (1 + f) per attempt: k steps of time and fuel, a failed run pays f extra. f swept 0, 1, 4 | [A] |
| Payoff | a person holding the recipe earns 20 days a year (about a tide rule in P21) | [A] |
| Giving up | a learner stops for life after spending W x 20 days, W = 5, with no success | [A] |
| Observe arm | learners progress at 1.2 per attempt when a holder is in the band. 1.2 is the imitation/emulation to reverse-engineering ratio for total flake quality in Morgan et al. 2015 (15.7 / 13.0) | [A], sourced |
| Teach arm | learners progress at m per attempt when taught. A holder teaches up to 3 learners a year. Learners beyond that progress at 1. Teaching costs the teacher nothing (generous to teaching). m is swept: 1, 1.5, 2, 3, 4, 5, 6, 8, 10 (the brief's range), then 15, 30, 100, 300, 1000 to find the break-even when it lies above 10 | swept |
| Solo arm | progress at 1 | |
| Start | everyone holds the recipe. 1,000 years | |
| Fidelity | a learner holds the recipe only by succeeding, so there is no copying loss. Morgan et al. found teaching gains fell along transmission chains; that loss is not in the model | caveat |

Grid: k 1 to 8, f in {0, 1, 4}, arms solo, observe, teach at 14 values of m; 100 worlds per cell (seeds 1 to 100).
Sensitivity (one change at a time, f = 1, k 3 to 7, 50 worlds): V = 4 or 6; W = 2 or 10; A = 6 or 24.
Seeds are not paired across arms (the teach arm draws a second random stream), except that m = 1 teach equals solo (tested).

## Measures

A world **persists** if someone holds the recipe in every one of the 1,000 years and at least half of adults hold it
on average in years 501 to 1000. Also reported: share of years with any holder, mean net food (payoff minus attempt costs).
**Break-even m** for a cell (k, f): the smallest m at which the share of persisting worlds reaches 0.5, log-linear
between grid points. Its 95% interval uses the Wilson interval of each share (upper bounds give the low end, lower bounds
the high end). "<=1" means solo learning already persists. ">1000" means no m on the grid works.

## Anchor: the measured lift

Read from the papers' own tables (via the full text in Europe PMC):
Morgan et al. 2015 Table 1 (position 1 of chains; n = 37 to 38 per condition) and Cataldo et al. 2018 Table 1
(n = 71). Ratios against no-instruction or reverse engineering are computed in the results file. Central measured lift
used as the bar: **2.0** (total flake quality: Morgan gestural 1.5, verbal 1.8; Cataldo gesture 1.8, full language 2.2).
Upper bar **3.3**: Morgan probability of a viable flake per hit, verbal against reverse engineering (0.10 / 0.03).

## Verdicts (descriptive; graded effects with intervals come first)

1. **Lift enough at k**: break-even m <= 2.0 (interval top <= 2.0 is "clearly enough"; point <= 2.0 with interval top
   above 2.0 is a near-miss).
2. **Enough only at the upper bar**: point m* in (2.0, 3.3].
3. **Not enough**: m* > 3.3. **Out of range**: m* > 10.
4. **Opaque trigger**: smallest k at which solo persistence share is below 0.5, and the smallest k at which m* > 2.
5. **Observation**: observe-arm persistence differs from solo if the Wilson intervals do not overlap.
Near-misses (a point on one side and an interval across the line) are listed.

## Known assumptions that move results (to be repeated in the results)

V, A, W, c_step and payoff are typed in and swept only one at a time. The step function in persistence (no learner
succeeds before the band dies out) makes m* sharp: it is where the time to learn drops below a lifetime and within the
spending cap. Giving up by a cost cap is a modelling choice. Teaching is free and perfect-fidelity. Model years are
not calibrated to real dates.

## Smoke runs before this file

Under 20 worlds a cell, k 1 to 8, m in {1, 2, 10, 100, 1000}: persistence flips from 1 to 0 between k = 3 and k = 4 solo.
One test bug fixed (the teach arm drew from the shared random stream; moved to a second stream so m = 1 equals solo).
No parameter was changed after seeing these.
