# E3c pre-registration: an epistemic niche ratchet on E3's opaque chain

Written 15 December 2026, before any outcome run. Code: `models/opaque/e3c.py` (model, an option layer on `e3.py`),
`test_e3c.py` (unit tests), `mc_e3c.py` (driver, resumable), `analyze_e3c.py` (analysis, written before outcomes are read).
Parent results: `results/RESULTS_e3.md` (teaching alone stalls near 4 hidden steps), `results/RESULTS_p21.md` and
`results/RESULTS_p21b.md` (marks help only if they name the cue).

## Question

E3 found that teaching alone cannot carry an opaque chain past about four hidden steps: the break-even boost is 2.5 at
k = 4 and 19 at k = 5, while measured knapping lifts are about 2 to 3.3. Epistemic niche construction says that traces
(tallies, templates, marked objects) do more than store facts: learners raised among them can learn what they could not
learn bare. Can traces raise the chain length a small band keeps, without bigger brains? Is that a ratchet (reachable
length keeps growing), a ceiling, or does it collapse after shocks?

## Model (complete list; defaults reproduce E3)

E3's people, deaths, costs, giving-up rule and teaching rule are kept: N = 25, death hazard 1/45 from age 15, V = 5
settings a step, A = 12 attempts a year, attempt cost = steps x 0.1 days x (1 + f), f = 1, giving up after W = 5 years of
the recipe's payoff, teaching boost m for up to 3 learners per holder, teaching free and perfect. New in E3c, all off by
default (`ratchet=False`, `s=0`). **Unit test:** the default run equals `e3.run` for 7 settings, and 10+ stored cells of
`results/e3/e3_worlds.jsonl` reproduce.

| Item | Value | Status |
|---|---|---|
| Levels | Level L is a recipe with L steps. A person holds a level (0 = novice). The top level is the highest any person holds. Start: everyone holds level 1. Max level Kmax = 10 | [A] |
| Learning target | A learner aims at the top level (opaque search over V^h, h hidden steps). A person who holds L steps searches only the steps above L (so upgrading by one step is cheap, a novice's task is not). No partial recipe can be learned by stages: only the top recipe is in use | [A], the key assumption (a "ladder" control relaxes it) |
| Fallback | A learner who spends the budget on level T without success gives up on levels T and above for life, and aims at the next level down that someone holds. Budget = W x payoff of level T | [A] |
| Innovation | Each holder of the top level, each year, has probability r = 0.002 of finding the next step (a search of (V+1)/2 attempts at the new level's cost). At most one find a year | [A] |
| Payoff | A holder of level L earns 20 x (1 + g (L - 1)) days a year, g = 0.2. Learners earn nothing from the new level while they learn. Only earned payoffs: traces carry no payoff of their own, and trace-making, innovation and failed attempts cost days | [A] |
| Traces | Per step. If a step has no trace, with probability 0.5 a year a holder makes one at cost c_trace = 2 days (counted in net food). A trace is wrong with probability noise (default 0). For a learner a right trace makes the step count (1 - s) of a hidden step, a wrong trace (1 + s). s = trace strength, swept from 0 (no traces made, E3) to 1 | [A] |
| Decay | A trace that no learner is using disappears with probability d a year (default 0.05). Used traces are renewed | [A] |
| Teaching | As E3, greedy by level: a holder with level at or above the learner's target can teach 3 learners a year | [A] |
| Years | 2,000 | |

Trace making is a fixed policy of the band (it does not decide by cost). Its cost enters net food only. Trace cost is
therefore swept after the fact (c_trace = 0, 2, 10 days) from the count of traces made. **[A]**

**Shocks** (year 1,000, own random stream, so a shock world is identical to its no-shock partner until year 1,000):
population crash (a fraction 0.5, 0.8 or 0.9 of people removed; slots refill as novices at 10% a year); trace wipe (all
traces destroyed; "lost contact" is modelled as losing the marked places and traditions, not as a link to other bands, because
the model has one band); crash 0.8 plus wipe.

## Measures

- **K_half(t)**: the largest level held by at least half of the living people in year t.
- **Longest chain kept (K_kept)**: the largest level that K_half stays at or above for 100 years in a row.
- **Plateau**: mean K_half over years 1,801 to 2,000.
- **Ratchet growth**: mean K_half in 1,501 to 2,000 minus mean K_half in 501 to 1,000, per world.
- **Break-even trace strength s\***: for a given m, the smallest s at which at least half of worlds have K_kept >= 6,
  linear between grid points; interval from Wilson bounds of each share, as in E3. Reported for m = 2 and m = 3 and for the
  whole m grid.
- **Shock**: pre-shock level (years 901 to 1,000), lowest 10-year mean K_half in years 1,001 to 1,300, end level (years
  1,901 to 2,000); **collapse** = end level at least 2 below the pre-shock level; recovery = end minus pre.
- Net food per person per year, with trace costs, for the arm with traces against s = 0.

## Design

Main (f = 1, noise 0, d = 0.05, g = 0.2, r = 0.002): m in {1, 1.5, 2, 2.5, 3, 3.5, 4, 5} x s in {0, 0.1, 0.2, 0.3, 0.4,
0.5, 0.65, 0.8, 1} x 60 seeds = 4,320 worlds. Decay d in {0, 0.02, 0.2, 0.5, 1}, noise in {0.1, 0.25, 0.5}: m in {2, 3},
s in {0.3, 0.5, 0.8}, 40 seeds. Shocks (5 types) at m in {2, 3}, s in {0, 0.3, 0.5, 0.8}, 40 seeds (controls are main
worlds with the same seeds). Sensitivity, one change at a time, m in {2, 3}, s in {0, 0.5}, 40 seeds: V = 4, V = 6, W = 2,
W = 10, g = 0, g = 0.5, r = 0.0005, r = 0.008, f = 0, f = 4, A = 6, no fallback (quit for life, as E3), ladder (learners climb
one step at a time, which removes opacity).

## Verdicts (descriptive; effect sizes with 95% intervals first)

1. **Niche effect**: mean K_kept at s > 0 minus s = 0, per m, with a bootstrap 95% interval (2,000 resamples over seeds).
2. **Ratchet or ceiling**: ratchet growth with its bootstrap interval. Interval above 0: still climbing. Interval spanning
   0 and plateau below Kmax: ceiling. Plateau at Kmax: ratchet reached the cap.
3. **Does the measured lift reach k = 6?** s\* at m = 2 and m = 3. Reported with the share of worlds at that s.
4. **Collapse**: share of shock worlds that collapse, against the no-shock control, and mean recovery with interval.
5. **Decay and noise**: s\* at each d and noise level for m = 2 and 3.
6. Near-misses (point on one side of a line, interval across it) are listed. All thresholds (K_kept >= 6, collapse = 2
   levels, half of people) are chosen by me and are descriptive.

## Smoke runs before this file

Unit tests (short runs) and five single seed-1 timing runs of 2,000 years (m = 2, 3, 5; s = 0, 0.3, 0.5, 1). Their K_kept
values were glanced at (3 at s = 0, m = 2; 7 at s = 0.5). Nothing was tuned from them. No parameter above was changed
after those runs.

## Sources

Read in full (via the earlier E3 file): Morgan et al. 2015 and Cataldo et al. 2018 tables, as recorded in
`results/RESULTS_e3.md`. **Abstract or search-excerpt level only, not read in full:** Frank et al. 2008 (Cognition 108:819;
number words as a cognitive technology, Pirahã; a dispute over the finding exists), Dehaene and Cohen 2007 (Neuron 56;
neuronal recycling). Sterelny and Hiscock 2025 appeared in a search result only. I could not find or open the d'Errico,
Meneganzin and Colage 2026 paper; it is cited from the brief and not read. The model does not use any number from these
sources.

## Known assumptions that move results

No staged learning (opacity), the fallback rule, innovation rate, payoff growth g, traces made by fixed policy, trace
strength as a fraction of a step, and the wipe as "lost contact". Model years are not calibrated.
