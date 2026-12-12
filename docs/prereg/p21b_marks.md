# P21b pre-registration: how much must a mark say?

Written 13 December 2026, before any outcome run. Follow-up to P21 (`docs/prereg/p21_niche.md`, `results/RESULTS_p21.md`).
Code: `models/niche/p21.py` (two new options), `models/niche/mc_p21b.py` (driver), `models/niche/test_p21.py`
(unit tests, including that stored P21 worlds reproduce), `models/niche/analyze_p21b.py` (analysis, written before any
outcome is read).

## Question

P21's niche result rests on one assumption: a mark names the cue that led the trip. Marks that say only "people ate
here" gave nothing (place/baseline 0.89). How much of that assumption must hold for marks to still relight the tide
rule fast? And does a wrong mark make things worse than no marks?

## New options (defaults reproduce P21)

| Option | Meaning | Default |
|---|---|---|
| `q_name` | share of marks that name the cue that led the trip. The rest are uninformative: they say "ate here" and work like P21's place marks (they put the tide on the agenda and name no cue) | 1.0 |
| `mark_noise` | share of cue-naming marks that name a wrong cue, drawn at random from the M candidates (as the decoy arm does) | 0.0 |
| `q_point` (existing) | share of tide searches by a visitor that test a mark's cue | 0.5 |

The mark content draws use their own random stream, so at the defaults a world is identical to P21. Unit test: stored
P21 trace and decoy worlds are reproduced exactly (relighting, shared days, food, mark counts).

## Design

Arm: trace only. Baseline worlds are reused from P21 (`results/p21/p21_worlds.jsonl`): marks cannot touch the baseline
arm, and the same seed gives the same tide, weather, moon and random stream. Priced slots, lead L = 3 days, meeting gain 1,
100-year break, 300 years of return, relighting censored at 300 and counted as 301. 25 paired seeds (1 to 25).

| Factor | Levels |
|---|---|
| q_name | 0, 0.1, 0.2, 0.35, 0.5, 0.75, 1 |
| mark_noise | 0, 0.1, 0.2, 0.35, 0.5 |
| q_point | 0.25, 0.5, 0.75, 1.0 |
| M (candidate cues) | 1,024 (main), 16,384 (hard) full cross; 64 (easy) reduced: q_point 0.5, noise 0 and 0.2 |

At q_name = 0 noise and pointer use have no effect, so that is one cell per M. Total 255 cells x 25 seeds = 6,375 worlds.
Search levels: "moderate" is M = 1,024 (P21's main level), "hard" is M = 16,384, "easy" is M = 64.

Timing: three seed-1 worlds were run before this file only to time the driver (M = 1,024 and 16,384). Their outcomes
were glanced at (one relit in 1 year, two never relit). Nothing was tuned from them.

## Measures and statistics

Per world: relighting time as in P21. Per cell: median relight of trace over median relight of baseline, with a paired
bootstrap 95% interval over seeds (2,000 resamples), the same estimator as P21's rule 1. Also shares of worlds lit
before the break and not relit within 300 years.

## Primary outcome and verdict (fixed in advance)

**q\*** for a given (M, noise, pointer) column = the smallest q_name on the grid at which the upper 95% limit of the
trace/baseline median relight ratio is below 0.5 (P21's rule 1 threshold) and stays below 0.5 at every larger q_name
on the grid. If the ratio dips below 0.5 at some q but a larger q fails, q\* is taken above that q and the dip is
reported. If never reached, q\* = "none".

Main cell: M = 1,024, q_point = 0.5, priced, L = 3, meeting gain 1. Headline q\* = the largest of q\* at noise 0, 0.1
and 0.2 (grid points; "noise up to 0.2").

| Verdict | Rule |
|---|---|
| **Robust** | headline q\* is 0.25 or less (on the grid: 0.1 or 0.2; q = 0 would mean marks need not name anything) |
| **Fragile** | headline q\* is 0.75 or more, or none |
| **In between** | headline q\* is 0.35 or 0.5: report the number |

All other columns (M = 64 and 16,384, other pointer use, noise 0.35 and 0.5) are secondary: reported with their q\*,
no verdict.

**Worse than baseline.** A cell shows marks worse than baseline if the lower 95% limit of the trace/baseline ratio is
above 1. Reported for every cell, with the count by M, noise and pointer use. Also reported: the share of worlds never
relit and never lit.

## Separate section, argument not result

A short section on what MSA material marks (middens, shell placement, cut marks, ochre, hearths, notched bones) could
plausibly encode about a leading cue, citing only sources actually read. It is labelled as argument. It does not feed
any number above.

## Assumptions carried over

Same as P21 (marks last 1,000 years on average; 5% of led good days leave a mark; model years not calibrated; a wrong
mark names a uniformly random cue, so it is wrong but not systematically misleading). One new one: an uninformative mark
still puts the tide on the agenda, as P21's place marks do. Noise cues do not get a separate "false mark" count beyond
P21's own (marks left after trips led by noise cues that passed a test by chance).
