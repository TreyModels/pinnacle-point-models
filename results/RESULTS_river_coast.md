# River vs Coast: can contact structure alone make a stable Nile and an unstable coast?

Pre-registration: `docs/prereg/river_coast.md`, with Amendment 1 (the Nile model). Both were committed before any outcome
was read. Code: `models/river_coast/` (`rc.py`, `timing.py`, drivers `mc_rc.py` and `mc_nile.py`, analyses `analyze_rc.py` and
`analyze_nile.py`, 4 unit tests, all pass; the 4 sampled run 1 worlds reproduce after the Nile options were added).
Tables: `results/river_coast/tables_nile.md`, `tables_run1.md`, `timing.txt`. Raw worlds (33,480) are not committed
(47 MB, seeded, rebuilt by the drivers). Model years are not calibrated.

Labels: **[R]** result scored as pre-registered. **[A]** an assumption built into the model. **[PH]** post hoc.

## Read this first: the archaeology is partly an effort and preservation artifact

The Nile Middle Stone Age looks conservative. The south coast looks inventive. Part of that contrast is how much work has
been done where, and what survived. The Nile valley has had much less targeted work than the south coast caves. North African
beads at Bizmoune, Morocco, about 140 ka, are among the oldest anywhere. So "the Nile is stable" may be partly a gap in the
record. This model asks only whether contact structure could make the two patterns. It cannot say the patterns are real.

## Short answer

- **Contact structure did not produce a Nile that keeps one method for tens of thousands of years.** In every regime methods
  turn over: a new method goes live about every 40 to 60 model years and a typical one lasts 60 to 90 years. Stasis does not
  appear at any contact rate, flood variability or teaching boost. Whatever holds a method for 70,000 years is outside this
  model (a low innovation rate, or a method that is not opaque). **[R]**
- **The Nile does beat the coast on fidelity.** Nile bands hold longer chains (mean level held by half of people 1.54, against
  0.69 on a coast with the same flood noise), methods last longer (84 against 61 years), the population recovers sooner after a crash
  (76 against 126 years) and total loss is rarer (0.1% against 0.8% of worlds with the top level below 2 after the crash). **[R]**
- **The coast does not flicker more. It flickers less.** SD of the top level is 0.47 on the coast and 0.59 on the Nile. The top
  level drops 1.8 times per 1,000 years on the coast and 3.2 on the Nile. New methods: 18 against 25 per 1,000 years.
  The prediction in the pre-registration (coast: more flicker, more turnover) **failed**. **[R]**
- **The coast's one win is a higher peak**, by 0.3 levels of 10. That is small and the cap of 10 is close.
- **Counting does not pay on the Nile and does pay at the spring-tide coast.** This follows from the typed-in cue errors. **[A]**

## What was built

E3c's opaque chain (teaching alone holds about 4 hidden steps, marks raise the ceiling) on 10 bands of 10 people. Each band's
teaching pool is itself plus the bands it meets that year. Learners aim at the top level in the pool. Holders of the top
level find the next step at a small rate and pay to try (investment 1x or 3x). A method is a lineage tag.
Same population, same teaching boost (m = 1, 2, 3.3), same marks options (s = 0, 0.4) in both regimes.

**Nile (main).** Bands strung along one line, neighbours meet with chance c_riv a year (0.1, 0.4, 0.9). A basin-wide flood height
each year (log-normal, lag-1 persistence 0.3, 90% of the variance shared along the river). **[A]** The Roda nilometer
(AD 622 onward) is the classic long record. I did not read it. A search for its variability and persistence found
only spectral studies (De Putter and others, 1998, abstract level). It stands in for Pleistocene variability. It is not a measure of it.
Food = 0.6 catfish + 0.4 tubers. Catfish supply rises steeply with flood height (to the power 1.5, the flooded margin is the spawning ground).
Tuber supply is steadier (to the power 0.3). Both are earned from the simulated flood. The mapping is typed in. **[A]**
Support for the food pair is Wadi Kubbaniya, which is Late Palaeolithic (about 20 to 12 ka), not Middle Stone Age: catfish (Clarias)
dominate the fish bone and charred nut-grass (Cyperus rotundus) tubers are common (search summaries only, not read in full).
**Stranding in drying pools was not confirmed in what I read.** A bad flood (food below half of normal) kills people that year with
chance 0.6 times the shortfall. Nowhere to go. In 4.3% of band-years food fell below that line with the best cue,
and in 8.4% when flood SD was 0.5. Neighbour contact can rise with the flood (c_pulse = 1): no effect on any outcome.

**Coast comparison.** Each pair of bands meets rarely (0.05 or 0.3 meetings a year). Poisson gatherings (0.1, 0.5 or 2 a year) pull
3 or 10 bands into one pool (the spring-tide reef, as in the festival toy). Two versions: run 1 has no flood noise (pure contact
comparison, with isolation shocks); coast_var has the same flood noise as the Nile but local (10% shared), moon cue.
The reef windfall and the flood windfall are booked at the same expected value, so food from the windfall is equal by
construction. **That means food cannot drive any difference. Contact and bad-year structure do.** Net food differs because
people who know more earn more.

**Timing cues** (`timing.txt`, typed-in errors **[A]**): window half-width 7 days. River rise: error 2 days, free. Sirius rising: inherits
the flood's onset jitter (10 days). Moon counting: same jitter plus counting drift. With the flood jittering by 10 days, only the
river itself tracks it. Capture efficiency: river 0.96, star 0.57, moon 0.56, none 0.14.
At the coast the spring-tide window is 2 days and the reef is 2 days' walk. Watching local tides gives 1 day of notice: efficiency 0.58.
Moon counting: 0.89. Counting pays on the coast (+0.97 days a person a year at a 4-day windfall, +2.1 at a 4-day walk) and loses on the Nile
(-1.8 days at the same windfall) at any flood jitter from 0 to 15 days, because the free river cue is better.
At zero jitter the Nile result still holds, since the river cue is set more accurate than the counted one. That is built in.

## Effect sizes: Nile (river cue) against coast with the same flood noise (20 seeds, all designs, paired)

| outcome | Nile | coast | coast minus Nile |
|---|---|---|---|
| longest chain kept | 3.05 (2.89 to 3.21) | 2.44 (2.28 to 2.60) | -0.61 (-0.69 to -0.54) |
| peak level | 9.11 (9.01 to 9.20) | 9.41 (9.33 to 9.48) | +0.30 (+0.27 to +0.34) |
| mean level held by half | 1.54 (1.45 to 1.64) | 0.69 (0.63 to 0.77) | -0.85 (-0.90 to -0.81) |
| SD of top level (flicker) | 0.59 (0.58 to 0.61) | 0.47 (0.44 to 0.49) | -0.13 (-0.14 to -0.11) |
| top-level drops per 1,000 y | 3.16 (3.00 to 3.32) | 1.79 (1.65 to 1.94) | -1.36 (-1.45 to -1.27) |
| new methods per 1,000 y | 25.0 (24.2 to 25.9) | 18.3 (17.8 to 18.8) | -6.8 (-7.1 to -6.4) |
| median method life (y) | 84.0 (81.0 to 87.0) | 60.6 (57.8 to 63.6) | -23.5 (-25.2 to -21.8) |
| recovery after 80% crash (y) | 76 (69 to 84) | 126 (114 to 140) | +50 (+36 to +65) |
| P(top level < 2 after crash) | 0.0010 (0.0000 to 0.0024) | 0.0075 (0.0038 to 0.0115) | +0.0064 (+0.0033 to +0.0101) |
| P(total loss before crash) | 0 | 0 | 0 |

The same signs hold at flood SD 0.3 and 0.5, at all three teaching boosts, and with and without marks (tables file).
Caution: Nile and coast also differ in cue (river against moon), so the contrast is "Nile as built against coast as built",
not a single-factor test. In run 1 (no flood noise, generic line, pure contact) the signs are the same: line against coast, mean level held
2.41 against 1.48, method life 84 against 60, recovery 61 against 116 years, SD of top level 0.58 against 0.46.

## The Nile on its own

- **Bad floods and cues.** Cue river, star, moon, none: net food 10.3, 8.3, 7.9, 3.8 days a person a year. Bad-flood years 4%, 11%, 12%, 54%.
  Mean level held 1.54, 1.09, 1.08, 0.44. After the crash, share of worlds with the top level below 2: 0.1%, 1.7%, 2.7%, 57%. Counting
  loses to the river itself, and a calendar without the river is much better than nothing. **[R]**
- **Flood variability** is the biggest Nile lever: level held falls from 2.17 (SD 0.3) to 0.92 (SD 0.5), recovery lengthens from 65 to 114 years.
- **Contact rate** is not monotonic: level held 1.77, 1.18, 1.67 at c_riv 0.1, 0.4, 0.9. I have no explanation I tested. Treat as noise in model behavior, not a finding. **[PH]**
- **Teaching boost** 1, 2, 3.3: level held 1.18, 1.52, 1.93, method life 94, 81, 77 years. Better teaching holds more and churns slightly faster.
- **Generic line against Nile** (flood series on or off): the flood costs about 0.8 levels held and 24 more years to recover. The flood is a drag, not a stabilizer.

## Coast sweeps

More meeting did **not** help. Level held (coast_var): ordinary contact 0.05 gives 0.81, 0.3 gives 0.57. Gatherings 0.1, 0.5, 2 a year: 0.99, 0.63, 0.45.
Gathering size 3 against 10: 0.81 against 0.57. In run 1 isolation shocks that cut all contact for 20 years **raised** level held (coast 1.23 to 1.73
at 0.03 a year). The likely reason is a model feature: learners aim at the highest level in their pool, so wider mixing brings more
bands' innovations into reach and more learners chase levels they cannot learn. Cutting contact removes the chase. **[PH]** This is the
opposite of E3c-style "contact keeps knowledge" (p19, where there is no chase). It is a model-specific result and needs a test with a different target rule.
The best coast cell (rare contact, rare small gatherings) has level held close to the river line (-0.04) but 17 fewer years of method life.

## Do the two regimes match the archaeology?

- **Nile pattern (stasis, high fidelity).** Fidelity yes: longer chains held, longer-lived methods, faster recovery, fewer collapses. Stasis no:
  the Nile turns over more methods than the coast, and its top level drops more often. Method lives of 80 years are nowhere near 70,000 years.
- **Coast pattern (higher peaks, more flicker).** Peaks yes, barely (+0.3 of 10). Flicker no. The coast has lower SD, fewer drops and fewer new methods.
  What the coast has is shorter-lived methods and slower recovery. That is "fragile", not "inventive".
- So contact structure alone gives a Nile that holds knowledge better and a coast that holds it worse. It does not give the observed *stasis*
  or the observed *flicker*. Something else (innovation rate, task type, population size, how much was dug) is needed.

## Pre-registered predictions

1. Coast higher peak: **yes**, +0.30 (+0.27 to +0.34). 2. Coast higher flicker: **no**, -0.13. 3. Coast higher turnover: **no**, -6.8 per 1,000 y.
4. Coast shorter method life: **yes**, -23 years. 5. River lower flicker and longer method life: **half**: longer life yes, flicker no (higher).
6. Isolation shocks matter more to the coast: **no**, they raised level held in both regimes. 7. Counting pays at the coast, not on the Nile: **yes**, under typed cue errors.
Thresholds are descriptive. No pass or fail line was set.

## Near-misses

- Total loss before the crash is 0 in every cell. The probability of losing the top level after the crash is under 3% except with no cue (57%).
- Peak: Nile 9.11, coast 9.41, with a cap of 10 that marks (s = 0.4) reach in nearly every world (9.93 against 9.97 on run 1).
- Contact rate on the Nile is non-monotonic (above).

## Assumptions that move results

- **Contact rates are parameters.** The flood pulse does not generate contact, except through c_pulse, which did nothing. **[A]**
- Learner target rule (top level in the pool) drives the "more contact is worse" result. **[A]**
- Innovation rate 0.0005 a holder a year. At 0.002 (my first pilot) every world hit level 10 and almost nobody held more than level 1. **[A]**
- Flood size and shape, the 0.5 famine line, mortality 0.6, the fish power 1.5, tuber power 0.3, cue errors, and 10 day onset jitter are all typed in. **[A]**
- Methods are tags copied from the best band in the pool, with no check at teaching. **[A]**
- Wadi Kubbaniya is a Late Palaeolithic site. The Middle Stone Age Nile economy is not shown here to match it.

## Post hoc

- The famine line moved from 0.8 to 0.5 and flood SD from {0.15, 0.30} to {0.30, 0.50} after a 6-seed pilot, before the run (in the amendment).
- The explanation of the "more contact is worse" result, and the non-monotonic contact note.
- A first background run of run 1 lost its workers after 2,327 worlds. It was restarted and resumed, with no change to settings.
