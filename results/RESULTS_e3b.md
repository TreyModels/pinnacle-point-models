# E3b results: reusable parts and the break-even teaching multiplier

Pre-registration: `docs/prereg/e3b_parts.md` (commit fbce635, before any outcome run; the grid cut is an amendment in the same file).
Model: `models/parts/e3b.py`. Driver `mc_e3b.py`, analysis `analyze_e3b.py`, 7 unit tests (all pass), including one that
re-runs stored E3 cells and gets identical output. Raw worlds: `results/e3b/e3b_worlds.jsonl` (40,320 worlds). Tables:
`results/e3b/tables.md`, `results/e3b/summary.json`. Model years are not calibrated to real dates.

Labels: **[R]** result scored as pre-registered. **[A]** an assumption built into the model. **[PH]** post hoc.

## What was built

E3's opaque chain, extended to a small network. The part list and who shares what are illustrative, not data.
Parts: cord (2 hidden steps), shaft, stave, point, adhesive (2), heated stone. Products: net (cord), snare (cord, stave),
hafted spear (shaft, point, adhesive) and the bow (the first parts in that list, plus one assembly step). Bow chain length
k = 4, 5, 6 or 8 hidden steps. A part with a standalone payoff above 0 can be learned on its own, so it is not hidden.
A part with payoff 0 can only be learned inside a product that needs it. Learners aim first at whatever has the smallest
search space, and parts they hold shorten the search for the next product. Earned payoffs only. Product payoff is 20 days a year.

With no network the code reproduces E3 exactly. At k = 4, 5, 6 with no reuse the bow needs m* of 2.5, 17 and 93 here
(E3: 2.47, 19, 104). The small gaps come from a coarser m grid and 30 worlds a cell. **[R]**

## Main result: the bow's break-even m, with and without reuse (f = 1)

Without reuse (no other product, parts pay nothing): **k = 4: 2.5 (2.4 to 2.6). k = 5: 17 (16 to 19). k = 6: 93 (67 to above 100).
k = 8: above 100.** The measured 2.0 does not work at any of these. At k = 4 the 3.3 bar works. **[R]**

With reuse, the break-even m for the bow:

| Bow k | No reuse | One other product, parts pay 0 (net only) | Two or three other products, parts pay 0 | Any sharing, parts pay 0.5 days a year or more |
|---|---|---|---|---|
| 4 | 2.5 (2.4 to 2.6) | 1 or less | 1 or less | 1 or less |
| 5 | 17 (16 to 19) | 1 or less | 1 or less | 1 or less |
| 6 | 93 (67 to >100) | **4.0 (3.9 to 4.2)** | 1 or less | 1 or less |
| 8 | >100 | >100 | **17 (16 to 19)** | 1 or less (also with no sharing) |

"1 or less" means solo learning already persists in at least half of worlds. Ratios against the no-reuse cell: 2.5x at k = 4,
17x at k = 5, 93x at k = 6 (interval 67x to 100x or more). The ratio interval is wide on purpose (full table in `tables.md`).
Two things stand out.

1. **Reuse helps a lot, in two ways.** Stepping stones: if cheap products (the net, k = 3) put cord in people's hands, the bow
   no longer has cord as a hidden step. Standalone payoff: if cord pays by itself, it is learned alone, then the bow is short.
   A standalone payoff of 0.5 days a year (2.5% of a product's payoff) was enough in every case in the grid. I did not test
   lower values after the amendment, so the true threshold lies between 0 and 0.5. **[R]**
2. **Reuse is not magic.** If the parts are not cheap, the problem moves. At k = 8 the adhesive (2 steps) exists only inside the
   spear and the bow. With only the net and snare as stepping stones, five hidden steps remain, and the bow needs m = 17,
   the same as an unaided k = 5 chain. With one other product (net) at k = 6, m* is 4.0. **[R]**

## Is the measured 2 to 3x enough once parts are reused?

Bars: 2.0 central, 3.3 upper. **[R]**

- **k = 4 and 5: yes**, with any sharing (even one other product) or any standalone payoff. No teaching boost is needed at all. Without
  reuse it is not enough at 2.0 at k = 4 (2.5) and far from enough at k = 5 (17).
- **k = 6: yes with two or more sharing products or a standalone payoff.** With only the net sharing cord it is **not enough** (4.0,
  interval wholly above the 3.3 upper bar). A small miss in factor terms.
- **k = 8: only with a standalone payoff.** With sharing alone it is not enough (17 or more).

Persistence share at m = 2 (bow, f = 1, 30 worlds): no reuse 0.00 (0.00 to 0.11) at k = 4, 5, 6, 8. With net, snare and spear sharing
and parts paying 0, it is 1.00 (0.89 to 1.00) at k = 4, 5 and 6, and 0.00 at k = 8.

## Failure cost (f = 0 and f = 4, k = 4 to 6, 30 worlds, reduced grid)

Break-even m for the bow with no reuse: f = 0: 1.6, 7.8, 55. f = 4: 6.6, 51, above 100 (k = 4, 5, 6).
With three other products sharing parts (parts pay 0): at most 1 for k = 4 and 5 at both f, and 1.7 at k = 6, f = 4.
With any standalone payoff of 1 or 2: 1 or less everywhere. The reuse effect does not depend on the failure cost. **[R]**

## Order in which products appear (start from nothing, 100 worlds)

Parts pay 0, k = 5 and 6, all four products, m = 1 (solo learning). Medians are the first year anyone holds the product, then the
first year half the band holds it:

| Product | k = 5 | k = 6 |
|---|---|---|
| Net | year 0, then year 5 | year 0, then year 5 |
| Snare | 1, then 6 | 1, then 6 |
| Bow | 2, then 7 | 3, then 14 |
| Spear | 7, never reaches half the band in the median world; held late in 0% of worlds | 7, then 30; held late in 13% of worlds |

The order follows search size: net, snare, bow, spear. The bow appears before the spear even though it needs more
parts, because the net and snare supply cord and stave. At m = 3 the spear reaches half the band by year 88 in the median k = 5 world but holds late in only 7% of them, and it holds late in
100% of k = 6 worlds. With a standalone payoff of 2 everything appears within 1 to 3 years and holds. The order is set by my
"smallest search first" rule, so read it as a consequence of that rule, not an observation. **[A]**

## Cascade loss (100 worlds a cell, same seeds, one product removed at year 300)

When parts pay 0, **losing the net destroys the bow**: bow persistence falls from 1.00 to 0.00 (difference -1.00, 95% interval
-1.00 to -0.95) at k = 5 and 6 with m = 1 and m = 2. The snare falls too (net removed: 0.00). Losing the snare also kills the bow at k = 6
(all m, including m = 3) and the snare itself. The reason: cord (and stave) are then learnable only by a k = 4 chain, which needs
m of about 2.5. Cord only persists because the net teaches it cheaply. Losing the spear costs nothing (it never carried the others).
At k = 5 with m = 3, no loss costs the bow anything (3 is above that chain's break-even). **[R]**

When parts pay 0.5 days a year or more, **there is no cascade**: every removal leaves the bow at 1.00 (interval for the difference
-0.04 to +0.04), at every m tested. Standalone use keeps parts alive without the products. So the network makes technology
fragile only if parts have no use of their own. **[R]**

## Near-misses

- Bow k = 6 with the net only: 4.0 (3.9 to 4.2) against the 3.3 bar.
- Bow k = 4 with no reuse: 2.5 (2.4 to 2.6) against 2.0 (same as E3).
- k = 8 with a standalone payoff of 0.5 and no sharing: solo persists in 70% (52 to 83) of worlds, close to the 0.5 line.
- k = 8 with sharing only: 17 (16 to 19), far from any bar.

## Assumptions that move results (repeat, with new ones)

- Part list, step counts and who shares what are made up. **[A]**
- **Stepping stones must themselves be easy.** The net is a 3-step chain that solo learning already holds. If every shared part
  sat inside a hard chain, reuse would help much less. I did not test hard stepping stones. **[A]**
- The learner is assumed to see which skills pay alone and to pick the smallest search first. That is generous. It is also
  how the order of appearance arises. **[A]**
- Parts stay known for life and cost nothing to hold. **[A]**
- Standalone payoffs are typed in, not derived. **[A]**
- Teaching is free and perfect, and the lift applies to the whole chain, as in E3. All E3 caveats still apply. **[A]**
- Persistence is close to a switch, so the intervals on m* are narrow and say little about model error. The spread across b, n and f is the real uncertainty.

## What would change this

- Evidence that Middle Stone Age parts (cordage, adhesive) were used on their own before products that needed them.
- A teaching experiment on a two-product task where one product's skill carries into the other.
- A test with hard stepping stones, and with part payoffs below 0.5 days a year.

## Post hoc

- The grid was cut from 14 m values, 7 payoff values and 60 worlds to 9, 5 and 30, because another job loaded the machine. Done before any main-grid result existed. See the amendment in the pre-registration. **[PH]**
- In the emergence runs the pre-registered "held in every year" rule cannot apply from an empty start, so the table uses "held by half the band on average in years 501 to 1000". **[PH]**
- The cascade table also lists the other products' persistence for each removal. The reading that losing the snare kills the bow only at k = 6 came from scanning the table. **[PH]**
