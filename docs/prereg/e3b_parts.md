# E3b pre-registration: reusable parts and the break-even teaching multiplier

Written 15 December 2026, before any outcome run. Builds on E3 (`docs/prereg/e3_opaque.md`, `results/RESULTS_e3.md`).
Code: `models/parts/e3b.py` (model), `mc_e3b.py` (driver), `test_e3b.py` (tests), `analyze_e3b.py` (analysis, written
before any outcome is read). `models/parts/e3.py` is an unchanged copy of `models/opaque/e3.py` (used by the tests).

## Question

E3 found that a k-step chain where the middle steps pay nothing needs a teaching boost m* of about 2.5 at k = 4,
19 at k = 5 and 100 or more at k = 6, while measured knapping lifts are about 2 to 3.3. A reviewer's idea: technology is a
network, not a ladder. A component such as cordage pays on its own and is reused in many products. If it is already known,
it is no longer a hidden step for the next product. How far does this lower m* for the bow, and is 2 to 3 then enough?

## Model (changes from E3 only; everything else is as in E3)

Default (no network) is one product with a k-step hidden chain. It reproduces E3 draw for draw (tested against stored E3 cells).

| Item | Value | Status |
|---|---|---|
| Components | cord (2 hidden steps), shaft (1), stave (1), point (1), adhesive (2), heated stone (1). Names and step counts are illustrative | [A] |
| Products | bow: the first j components in that order plus 1 assembly step. Chain length of the bow k = 1 + steps of those components. Sweep k = 4 (cord, shaft), 5 (+ stave), 6 (+ point), 8 (+ adhesive). Net: cord + 1 (k = 3). Snare: cord, stave + 1 (k = 4). Hafted spear: shaft, point, adhesive + 1 (k = 5). Illustrative | [A] |
| Number of other products sharing parts | n = 0, 1, 2, 3, added in the order net, snare, spear. Sharing per component then follows from the list (cord is used by up to 4 products) | swept |
| Standalone payoff of a component b | 0 (pure hidden step), 0.25, 0.5, 1, 2, 5, 10 days a year. Product payoff stays 20 days a year. Payoffs add: a person holding a product and a component earns both | swept |
| What can be learned alone | A skill with payoff above 0 can be learned alone (the learner sees it work): a component with b > 0, or any product. A component with b = 0 can be learned only inside a product that needs it | [A] |
| Search space | A skill a learner aims at has V^h attempts to first success (uniform draw, V = 5), where h = its steps not yet held. A product's h = assembly steps plus steps of required components not held | [A] |
| Holding | Learning a product gives the learner all its components. Components stay held for life. A person who dies is replaced by a novice who holds nothing | [A] |
| Learning policy | A learner aims at the not-yet-held, not-given-up skill with the smallest search space (ties: higher payoff). On success or giving up it picks the next one. Attempts left in a year carry to the next target (up to 8 targets a year) | [A] |
| Cost of an attempt | steps of the full run x 0.1 days x (1 + f). A product run pays for all its steps, held or not. Giving up on one skill: spending above W x that skill's payoff, then never again for that skill | [A] |
| Teaching | A holder of a skill teaches up to 3 learners of that skill a year at multiplier m, as E3. Free to the teacher, perfect fidelity | [A] |
| Start | everyone holds every skill. 1,000 years, 25 people, as E3 | [A] |

f = 1 in the main grid. f = 0 and 4 only in a reduced grid (b in {0, 1, 2}).

## Grid

Main: bow k in {4, 5, 6, 8} x n other products in {0, 1, 2, 3} x b in the 7 values above x m in {1, 1.5, 2, 2.5, 3, 3.3, 4, 5, 6, 8, 10, 15, 30, 100}
x 60 worlds (seeds 1 to 60). m = 1 is solo learning. Break-even rule and interval as E3 (smallest m at which the share of
persisting worlds reaches 0.5, log-linear between grid points, Wilson bounds). Persist rule as E3, applied to the bow.
The no-reuse corner (n = 0, b = 0) is E3's chain, rerun here as a check against `RESULTS_e3.md`.

Cascade loss: all four products, k = 5 and 6, b in {0, 0.5, 2}, m in {1, 2, 3}, 100 worlds, same seeds in all arms.
At year 300 one product (net, snare or spear) is removed: holders lose it, nobody learns it again, its payoff stops.
Parts already held stay held until their holders die. Control: nothing removed. Measure: persist share of the bow and of each other
product, drop minus control, with Newcombe 95% intervals for the difference. A cascade is called when the bow's share falls by
0.25 or more with an interval excluding 0 (a descriptive label, not a test).

Order of appearance: everyone starts with nothing. k = 5 and 6, n = 3, b in {0, 2}, m in {1, 2, 3}, 100 worlds. Report the median
first year each product is held by someone and by half the band, and the share of worlds where it appears.

## Verdicts (descriptive; effect sizes with intervals first)

1. Effect of reuse: break-even m for the bow with reuse (each n, b) against without (n = 0, b = 0), as a difference and a ratio.
   The interval of the ratio uses the lowest and highest ends of the two m* intervals, so it is wide on purpose.
2. Is the measured lift enough: bars 2.0 (central) and 3.3 (upper), as E3. Point m* <= 2.0 with interval top <= 2.0: clearly enough.
   Point <= 2.0 with interval top above: near-miss. Point in (2.0, 3.3]: enough only at the upper bar. Above 3.3: not enough.
3. Near-misses (a point on one side of a bar with the interval across it) are listed.
4. Because persistence is close to a switch, intervals on m* are narrow and say little about model error.
   The sensitivity to b, n and f is the real spread.

## Known assumptions that move results (to be repeated in the results)

The part list, step counts and who shares what are made up. The learning policy (smallest search first) is generous: it
assumes a learner sees which skills pay alone. Component knowledge needs no upkeep and costs nothing to carry. Standalone
payoffs are typed in, not derived. Teaching is free and perfect. Everything in E3's caveat list still applies.

## Smoke runs before this file

A few single-seed runs of 6 worlds each at m = 2, bow k = 4, 5, 6, to time the code: with n = 0 and b = 0 the bow died in all 6 worlds;
with b = 2 or n = 3 it persisted in all 6. Also 90 stored E3 cells re-run: identical. No parameter was changed after these.

## Amendment (15 December 2026, after about 7,000 cascade and order worlds were run, before any main-grid world)

The machine was shared with a heavy job (load average above 70), so the full grid would have taken about 4 hours. The grid was cut before any
main-grid result existed. Main grid: m in {1, 1.5, 2, 3, 3.3, 5, 10, 30, 100}; b in {0, 0.5, 1, 2, 5}; 30 worlds per cell (seeds 1 to 30);
other products n in {0, 1, 2, 3}; bow k in {4, 5, 6, 8}. The f = 0 and f = 4 grid is cut to k in {4, 5, 6}, n in {0, 3}, b in {0, 1, 2}.
Cascade and order runs stay at 100 worlds. In the order runs the "every year" persist rule cannot apply from an empty start
(nobody holds anything in year 0), so for them the table reports the share of worlds where half the band holds the product on average in years 501 to 1000.
