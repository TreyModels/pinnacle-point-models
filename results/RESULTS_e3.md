# E3 results: an opaque production chain and the break-even teaching multiplier

Pre-registration: `docs/prereg/e3_opaque.md` (commit 9ee27da, before any production run). Model: `models/opaque/e3.py`.
Driver `mc_e3.py`, analysis `analyze_e3.py`, 6 unit tests (all pass). Raw worlds: `results/e3/e3_worlds.jsonl`
(60,900 worlds). Tables: `results/e3/tables.md`, `results/e3/summary.json`. Production took 8 minutes on this Mac.
Model years are not calibrated to real dates. Note: `RESULTS_p19.md` was not in this checkout, so I read P21 only.

Labels: **[R]** result scored as pre-registered. **[A]** an assumption built into the model. **[PH]** post hoc.

## The measured lift, from the papers' own tables

I read both tables in the full text (Europe PMC copies). I did not work from abstracts alone.

**Morgan et al. 2015, Nature Communications 6:6029, Table 1** (first person in a chain; n = 37 to 38 per condition;
medians with 95% credible intervals). Ratio is against reverse engineering (no teaching):

| Measure | Reverse engineering | Imitation | Gesture | Verbal | Gesture / verbal ratio |
|---|---|---|---|---|---|
| Total flake quality | 13.0 [9.2, 17.9] | 15.7 | 19.8 [14.6, 26.7] | 23.6 [17.0, 31.9] | 1.5 / 1.8 |
| Viable flakes per minute | 1.96 | 1.98 | 2.95 | 3.37 | 1.5 / 1.7 |
| Share of flakes viable | 0.55 | 0.58 | 0.72 | 0.73 | 1.3 / 1.3 |
| Chance a hit gives a viable flake | 0.03 [0.02, 0.05] | 0.04 | 0.07 [0.05, 0.10] | 0.10 [0.07, 0.16] | 2.3 / 3.3 |

Imitation alone gave about 1.0 to 1.3 times. The effect of teaching fell along the chain: by the fifth person, gesture
and verbal teaching were near the no-teaching level (Fig 2g,h). That loss is not in my model.

**Cataldo et al. 2018, PLoS ONE 13:e0191071, Table 1** (71 people; no instruction n = 10, gesture 27, speech only 23,
full language 11; means):

| Measure | No instruction | Gesture | Speech only | Full language |
|---|---|---|---|---|
| Total flake quality | 1.7 | 3.0 (1.8x) | 2.1 (1.2x) | 3.8 (2.2x) |
| Share of flakes viable | 0.15 | 0.27 (1.8x) | 0.19 (1.3x) | 0.30 (2.0x) |
| Viable flakes | 4.3 | 5.8 (1.35x) | 3.3 (0.8x) | 5.6 (1.3x) |
| Total cutting edge (mm) | 18.8 | 24.7 (1.3x) | 18.6 (1.0x) | 28.7 (1.5x) |

Speech alone did no better than no instruction. Gesture carried the effect. Full language added nothing over gesture.

So "about 2x" holds for quality and viable share (1.5 to 2.2). The lift on the chance of a viable flake per hit is
larger (2.3 to 3.3), but that is one of six measures with wide intervals. I use **2.0** as the central bar and **3.3** as
the upper bar. These are lifts in skilled output on a task with visible feedback. Treating them as a lift in the
rate of learning an opaque chain is my step [A].

## Main result: break-even m by chain length k

Rule: a world persists if the recipe is held in all 1,000 years and by at least half of adults in years 501 to 1000.
100 worlds per cell. Break-even m is where the share of persisting worlds first reaches 0.5. 95% interval from Wilson
bounds on each share. Solo years = median years one person needs alone (V^k + 1) / 2 / 12 attempts a year.
Values of m above 10 are interpolated between sparse grid points (15, 30, 100, 300, 1000). Read them to a factor of
about 2. **[R]**

| k | Solo learning time (years) | Break-even m, f = 0 | Break-even m, f = 1 (main) | Break-even m, f = 4 |
|---|---|---|---|---|
| 1 | 0.2 | none needed | none needed | none needed |
| 2 | 1.1 | none needed | none needed | none needed |
| 3 | 5.2 | none needed | none needed (interval <=1 to <=1) | none needed with teaching; solo persists in 84% (76 to 90) |
| 4 | 26 | 1.61 (1.55 to 1.66) | 2.47 (2.44 to 2.50) | 5.45 (5.35 to 5.55) |
| 5 | 130 | 9.0 (8.9 to 9.2) | 19 (18 to 20) | 52 (49 to 54) |
| 6 | 651 | 55 (54 to 56) | 104 (84 to 124) | 173 (170 to 177) |
| 7 | 3,255 | 379 (316 to 436) | 548 (535 to 561) | above 1,000 |
| 8 | 16,276 | above 1,000 | above 1,000 | above 1,000 |

f is the extra cost of a failed run, as a multiple of a run's own cost (0, 1, 4). The narrow intervals are real but
narrow because persistence is close to a switch. At most settings the share is 0 or 1, and flips within one grid step
(for example at k = 4, f = 1, m = 2 gives 0 of 100 persisting and m = 3 gives 96 of 100). The break-even is a cliff, not
a slope. It sits where the time to learn (V^k / 2 / (12 m) years) falls below a lifetime and the learner's spending
cap. **[R]**

## Where the measured lift is enough

Bars: 2.0 central, 3.3 upper. Verdicts as pre-set. **[R]**

- **k = 1 to 3: no teaching needed.** Solo trial and error persists. One cost: at f = 4 and k = 3, solo persists in
  only 84% of worlds (76 to 90) and any teaching at m = 2 fixes it. Silent observation (m = 1.2) also fixes it, 100%
  (96 to 100). This is the only cell where observation differs from solo.
- **k = 4: borderline, and it depends on the failure cost.**
  - f = 0: enough at the central bar (1.61, top of interval 1.66).
  - f = 1: **not enough at 2.0** (2.47, interval 2.44 to 2.50, wholly above 2), enough at the upper bar 3.3. With
    the knapping per-hit lift (3.3) it works. With the quality lift (about 2) it does not. Near-miss in the sense that the
    gap is small.
  - f = 4: not enough at either bar (5.45).
- **k = 5 and above: not enough at any failure cost.** Break-even m is 9 to 52 at k = 5, and 55 or more at k = 6.
  Even the largest measured lift (3.3) is far short.

So the measured teaching lift covers chains up to about 3 or 4 hidden steps. Past that, a 2x gain does not change
the odds, because the search space grows five-fold per step while the lift is a fixed factor.

## Opaque trigger and observation

- **Smallest k where solo fails:** k = 4 at f = 0 and f = 1; k = 3 starts failing at f = 4 (84%).
- **Smallest k where m* > 2:** k = 4 at f = 1 and f = 4; k = 5 at f = 0. **[R]**
- **Observation (m = 1.2) is no better than solo** in every cell except f = 4, k = 3. A lift of 1.2 cannot move a cliff
  that needs 2 or more. This matches Morgan's finding that imitation gave little. **[R]**

## Sensitivity (f = 1, one change at a time, 50 worlds, k = 3 to 7)

Break-even m by k = 4 / 5 / 6 / 7 (values above 10 are coarse):

| Change | Solo years at k = 4 | k = 4 | k = 5 | k = 6 | k = 7 |
|---|---|---|---|---|---|
| Main (V = 5, A = 12, W = 5) | 26 | 2.5 | 19 | 104 | 548 |
| V = 4 settings a step | 11 | 1.2 | 5.3 | 22 | 173 |
| V = 6 settings a step | 54 | 5.4 | 55 | 300 | above 1,000 |
| Spending cap W = 2 | 26 | 5.5 | 53 | 173 | above 1,000 |
| Spending cap W = 10 | 26 | 1.6 | 9.0 | 55 | 390 |
| 6 attempts a year | 52 | 3.2 | 21 | 151 | 548 |
| 24 attempts a year | 13 | 2.4 | 13 | 55 | 548 |

The pattern holds: the lift is enough at k = 4 only if each step is easy (V = 4) or people tolerate a large spending
cap (W = 10, break-even 1.6). At V = 4 the lift suffices through k = 4 and is borderline at k = 5 (5.3). The cut
between "enough" and "not enough" moves by one step in k across these changes. It never moves by three. **[R]**

## Near-misses

- k = 4, f = 1: 2.47 against the 2.0 bar. Interval entirely above, so a miss, but a small one.
- k = 4, f = 0, W = 10: 1.6, enough. At W = 2 it needs 5.5. The spending cap alone moves k = 4 across the bar.
- k = 5, V = 4: 5.3, above the upper bar of 3.3 but close to the measured per-hit range.
- Observation at k = 3, f = 4 (the only cell where 1.2 matters).

## Assumptions that move results (repeat of the pre-registration)

- V, A, W, step cost and payoff are typed in. They were swept one at a time only. **[A]**
- Giving up by a spending cap is a modelling choice and moves the k = 4 verdict (W = 2 against 10). **[A]**
- Teaching is free to the teacher and perfect in fidelity. A learner holds the recipe only by succeeding. Morgan found
  the teaching gain fell along chains. Including that would raise the break-even m. This favours teaching. **[A]**
- The lift is applied as a multiplier on progress per attempt across the whole chain. The knapping lift is on
  output for a task with visible feedback, not on search through an opaque space. This also favours teaching. **[A]**
- Failed runs give no information about which step failed. If people can learn partly from the direction of error
  (too hot shatters, too cool does nothing), the search is shorter and break-even m falls. **[A]**
- Persistence is a switch (0 or 1) in most cells, so intervals on m* are narrow and say little about model uncertainty.
  Sensitivity runs show the real spread.

## What would change this

- Evidence that heat-treatment or adhesive recipes could be learned step by step, with a signal after each step.
- A teaching experiment on an opaque, multi-step task with delayed feedback, measuring the lift directly.

## Post hoc

- The 14-point grid (1 to 10 and then 15 to 1,000) was fixed in the pre-registration. The coarse spacing above 10 was
  not planned as a limit and is flagged above. **[PH]**
- The remark that observation matters only at f = 4, k = 3 was found by scanning all cells after the run. **[PH]**
