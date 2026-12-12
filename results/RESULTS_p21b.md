# P21b results: how much must a mark say?

Pre-registration: `docs/prereg/p21b_marks.md` (commit aeba8c4, before the outcome run). Code: `models/niche/p21.py`,
`mc_p21b.py`, `analyze_p21b.py`. Tables: `results/p21b/tables.md`, `summary.json`. 6,375 worlds, 255 cells, 25 paired
seeds, no errors. Baseline worlds reused from P21. Labels: **[R]** result, **[A]** assumption, **[PH]** post hoc.
The MSA marks literature section was dropped on the coordinator's instruction (usage limit). The sources I could open
gave only abstract-level access, so I did not write it.

## Effect sizes (trace/baseline median relight, 95% interval) [R]

Main cell: priced, L = 3, M = 1,024, meeting gain 1, pointer use 0.5. Baseline median 9 years.

| Share of marks naming the cue (q) | Ratio | Median years |
|---|---|---|
| 0 (all say "ate here") | 1.22 (0.75-2.60) | 11 |
| 0.1 | 0.11 (0.07-0.20) | 1 |
| 0.2 to 1.0 | 0.11 (0.07-0.20) | 1 |

- The curve is a step, not a slope. At M = 1,024 one in ten informative marks is as good as all of them.
- Mark noise from 0 to 0.5 changed nothing at M = 1,024, at any pointer use from 0.25 to 1.0 (every ratio 0.11; the only
  visible cost is 8% of worlds never relit at noise 0.5, pointer 1.0, q = 0.5). Wrong marks are drawn at random, so a
  few correct marks stay in the pool and one relight in the first year is enough. **[R]**
- The ratio 0.11 is a ceiling: nearly every world relights in year 1. So the grid cannot say where between q = 0 and
  0.1 the step lies. **[PH]**

## Pre-set verdict [R]

q\* at noise 0, 0.1, 0.2 (M = 1,024, pointer 0.5) = 0.1, 0.1, 0.1. Headline q\* = 0.1, which is 0.25 or less.
**Verdict: robust.**

## Near-misses and the cases that do not pass

- **Hard search (M = 16,384).** q\* depends on pointer use. At pointer 0.5: none at noise 0, 0.5 at noise 0.1, 0.75 at
  noise 0.2, 0.5 at 0.35 and 0.5. At pointer 0.75 or 1.0 it is "none" almost everywhere. Intervals are wide there
  (many worlds are never relit). Under the same rule this cell would be fragile at noise 0.2 (q\* = 0.75). Secondary,
  no verdict was set. **[R]**
- **Pointer 1.0 at M = 16,384.** Ratios of 0.9 to 1.6 and 36% to 80% of worlds never relit, against 32% for baseline.
  This repeats P21's trap: when every search follows a mark, false marks soak up search. **[R]**
- **Worse than baseline.** 1 of 255 cells has the lower interval limit above 1: M = 16,384, q = 0.75, noise 0.5,
  pointer 1.0 (ratio 1.63, 1.02-2.01; 84% never relit against 32%). The point ratio is above 1 in 29 cells, all at
  M = 16,384 with pointer 0.75 or 1.0, except q = 0 at M = 1,024 (1.22, interval includes 1). **[R]**
- **Easy search (M = 64).** q\* is "none" because baseline already relights in about 1 year (ratio 1.00 at q = 0). Marks
  add nothing. **[R]**
- **q = 0 at M = 16,384.** Ratio 0.68 (0.27-1.13): "ate here" marks alone may help a little when search is hard, since
  they put the tide on the agenda. Interval includes 1. **[PH]**
- Noise is a share of naming marks that name a uniformly random cue. A systematic false cue was not tested. **[A]**

## What this means

The P21 niche result does not need marks to be reliable or fully informative at moderate search difficulty. It needs
some marks to name the cue, and it needs people not to follow marks blindly. It does need marks that carry the cue at
all (q = 0 gives nothing). At hard search it is more fragile, and it fails when every search follows a mark.
All of this stays inside the model: whether any MSA mark encoded a leading cue is untested here.
