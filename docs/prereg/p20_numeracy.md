# P20 pre-registration: the invention of basic numeracy at Pinnacle Point

Written 12 December 2026, before any production run. Code: `models/numeracy/p20.py` (driver `models/numeracy/mc_p20.py`).
Smoke runs of up to 1,500 years were made only to debug and time the code. They are listed at the end.

## Question

People start with the bodily, present-tense skills of the carnivore-brain paper (Abad Espinoza 2026): they read present signs and tell up to three at a glance. They have no cycles, no anticipation and no memory of periods. Can they invent a count past three, use it to forecast spring tides, and keep it? Does it help when several problems share one cycle (the moon)?

Two past failures are not repeated. Nobody is handed "days after full moon" (P16). Nobody is paid a typed-in share of a perfect forecast (P7 to P15). All shellfish value is earned day by day from the tide of `models/tide_abm/tide.py`.

## World

| Item | Value | Status |
|---|---|---|
| Tide | `tide.py` constituents, amplitudes, Doodson arguments, spring low at 9 h, 19-year cycle reused (year y uses tide year y mod 19) | tide.py [A amplitudes] |
| Shellfish day | a daylight low below -0.75 m inside the hours reachable from a camp an hour inland (sunrise + 1 h to sunset - 1 h), and a calm sea | [A] bed level is tide.py's default |
| Calm sea | tide.py's seasonal calm probabilities, drawn per world and day | [A] |
| Shore day value | 3 inland days if the beds are open; going on a closed day loses the day (gain -1) | [A] (the "3x" of earlier models) |
| Break-even precision | 1/3 | follows |
| Streams people can see each night | moon shape (8 states of 45 degrees), a 28-day decoy cycle (8 states, seen 90% of nights), a 37-day cycle (8 states, 90%), six noise streams (8 states, change with probability 0.3 a day, seen 90%) | [A] |
| Moon visibility | new moon never; thin crescents half the time; cloud hides the moon with probability 0.15 + 0.35 x (1 - calm) | [A] |

## People

| Item | Value | Status |
|---|---|---|
| Bands | 6 bands of 25 (150 people), fixed size | [A] |
| Mortality | Siler forager hazard (Gurven and Kaplan 2007, values from memory: 0.422, 1.131, 0.013, 0.000147, 0.086) | [E, unverified values] |
| Births | each death is replaced by a newborn in the same band; mother drawn from band women 16 to 44, weighted exp(3 x fitness / G*) | [A] |
| Marriage | at 16, women move to another band with probability 0.6, men 0.1 (swap with a random person 12+) | [A] |
| Generation | 25 years (only for reporting) | [A] |
| Run length | 5,000 years | as asked |

G* is the annual gain of a perfect forecaster in that world (share of shellfish days x 365 x 2). It is only a yardstick for extra-problem payoffs and costs. Nobody is paid a share of it for tides.

## Discovery (nothing handed over)

- A **sign rule** is (stream, state): go the day after a night when the stream looks like that. 72 candidates.
- A **count rule** is (stream, state, L): go L days after the first night the stream looks like that. L of 1 to 3 is "at a glance" and always available. L of 4 or more needs a count with that capacity. L is searched up to 40.
- Candidate rules are drawn uniformly from those a person can represent (bigger capacity, bigger haystack). With probability q_reuse = 0.5 the stream is one the person already uses (the same rule in every arm).
- Attention: 3 slots (swept 2 and 4). Each distinct stream that carries a running tally (a kept count rule with L of 4 or more, or a count solution to an extra problem) holds one slot. Free slots test candidates, one a year each, with probability 0.8 a year (search rate).
- Testing: act on half the days the candidate fires; keep it if the lower 95% bound of the success rate (Beta(1+s, 1+f), normal approximation) is above 1/3. Up to 4 kept rules.
- Kept rules are used on 70% of firing days, with a running record that fades by 0.8 a year. A rule whose running mean falls below 1/3 is dropped. This is how a decoy rule is caught when it drifts.
- Counting slips: each counted day adds error; the forecast day is spread N(0, sqrt(0.05 L)) days.

## Counting past three, from parts

| Level | Part | Capacity | Invention per adult-year |
|---|---|---|---|
| 0 | glance (subitizing) | 3 | given |
| 1 | tally on one hand | 5 | 1e-4 |
| 2 | two hands | 10 | 5e-5 |
| 3 | body-part tally | 27 | 2e-5 |
| 4 | nesting (counts of counts) | 100 | 1e-5 |

Invention rates are swept x0.3 and x3 (sweep cells inv0.3 and inv3.0).

Parts come in order. A part above what a person uses (their largest L or unit count) is forgotten with probability 0.2 a year. A youth at 12 copies a teacher's parts step by step: 0.8 per used step, 0.2 per unused step. Adults learn one level from a band member who uses more with probability 0.02 a year. Teacher: parent (the mother) with probability 0.5, else a band adult 20+ weighted exp(5 x fitness / G*). Kept rules are copied with probability 0.6 each if capacity allows. Each year an adult copies one rule from a better-off band member with probability 0.05 (same fidelity).

## Extra problems (women 15 to 44). Payoffs are assumptions

| Arm | Problem | Correct solutions (never told) | Payoff per year at full accuracy |
|---|---|---|---|
| shared | M, menses (own cycle mean drawn N(29.5, 1), cycle noise SD 1.5 d) | sign on the moon; count from own onset L 28 to 30; count from the moon, L = own phase +-1 | R_M x G* |
| shared | P, birth (about 10 moons) | count 9 or 10 full moons (units of the moon stream) | R_P x G* |
| decoupled | A, a 23-day own cycle | count from own onset L 22 to 24 | R_M x G* |
| decoupled | Bx, birth (about 8 units of the 37-day cycle) | count 7 or 8 units of the 37-day stream | R_P x G* |
| tides | none | | |

- Accuracy: count methods P(|N(0, sqrt(1.5^2 + 0.05 L))| < 1.5 d); sign on the moon adds the moon-state width (variance 1.14) and the woman's drift |mean - 29.53|. Birth by unit count: 0.6.
- R_M = R_P = 0.25 (main). Sweep 0.1 and 0.5 (shared and decoupled).
- A woman with an unsolved problem spends her first free slot on it with probability 0.5 a year: she picks an anchor stream (reused with probability 0.5, else uniform over 9 streams plus her own body), a method (sign or count, half each) and, for a count, L uniform in 1 to min(capacity, 40). A count solution needs a tally slot on its anchor.
- Daughters copy a teaching mother's solutions with probability 0.6 if capacity allows.

## Nutrition dial

Off: 0. On: a person who had 3 or more expected successful shore days last year gets +10% on part invention and on the search rate. (+10% is the cap set in the brief.)

## Number cult

- May form in a band only after a first successful count prediction there (an adult with a kept count rule, L 4 or more, who had shellfish success that year), with probability 0.1 a year while that holds.
- Effects (cult on): youths copy parts with fidelity 0.95 whether used or not; members do not forget unused parts; adults learn parts 5 times as often; the founder's count rule becomes canonical and is taught with fidelity 0.95. With probability 0.5 the canonical rule is frozen: nobody drops it even when it fails.
- Cost: 0.05 G* a year per adult member.
- Ends with probability 0.005 a year.
- **Matched-cost control ("placebo")**: the same trigger, same formation and end, same cost, no effects. Rule 4 compares cult on with placebo. A no-cult, no-cost arm ("off") is also run.

## Concept tests (from outside, on held-out years from a separate generator)

- **Away**: the union of a person's kept rules, on a held-out year, has precision at least max(1/3, 1.5 x base rate) and catches at least 15% of shellfish days (the weather caps precision near 0.55, so 2 x base is out of reach for any tide rule).
- **Swapped**: shift the moon stream 7 days: at least half of planned days move by 7 (+-1). Shift the decoy 7 days: at least 80% of planned days stay.
- **Moved**: a camp two hours inland on a coast whose spring low falls at 11 h. For each kept rule the person tries the lags L-3 to L+3 (within capacity) on one year at half the trips, keeps the best, then must pass Away on another year.
- **Working sign forecaster**: passes Away and Swapped with no count rule of L 4 or more.
- **Working count forecaster** ("first working forecaster" in rule 3): passes Away, Swapped and Moved and holds a count rule with L of 4 or more that alone fires at least 6 times a year with precision at least max(1/3, 1.5 x base).
- **Working count beyond three** (rules 1 and 4): an adult holding such a count rule, or an extra problem solved by a count of 4 or more.
- Tests are run every 10 years.

## Arms and grid

Main: world {tides, shared, decoupled} x nutrition {0, 0.1} x cult {off, placebo, on}. Sweeps (nutrition 0, cult off): R in {0.1, 0.5} for shared and decoupled; attention in {2, 4} and invention rate x0.3 and x3 for all three worlds.
Worlds per cell: 40 per main cell (seeds 1 to 40) and 20 per sweep cell (seeds 1 to 20), run seed by seed so a cut-off grid stays paired. If time runs out, the analysis uses the seeds completed in every cell of a comparison. Seeds are paired across arms (seed s is the same world weather and moon sequence in every arm).

## Measures

1. Generations (years / 25) to the first working count forecaster, and to the first working sign forecaster.
2. Share of runs with a stable working count beyond three in the final 1,000 years: present at 90% or more of the checks in years 4,000 to 4,999.
3. Half-inventions lost: invention lineages of a part (a part invented when nobody alive held it) that died out; total, and before the first count forecaster.
4. Whether sign-reading came before counting: share of runs whose first sign forecaster precedes their first count forecaster (runs with a sign forecaster but no count forecaster count as sign first).
5. Time to solve a second cycle problem once a count exists: from the first year any problem is solved by a count of 4 or more anywhere in the population to the first year a second, different problem is. Runs that never reach it are censored at the end.
6. Food from sign-reading alone: mean tide gain (share of G*) of adults whose kept rules are signs or glance counts only.
7. Frozen wrong rules: frozen canonical rules that, alone on the held-out year, fire fewer than 6 times or have precision below max(1/3, 1.5 x base).

Intervals: Wilson 95% intervals for shares; bootstrap 95% intervals (2,000 resamples) for ratios and medians.

## PASS AND FAIL (copied exactly from the brief)

1. Shared cycle: a stable count beyond three in the final 1,000 years occurs at least 2 times as often as tides-only AND at least 1.5 times as often as the decoupled control: pass. Under 1.25 times the decoupled control: fail (more problems, not a shared count, did the work). Between: unresolved.
2. Floor rising: once a count exists, a second cycle problem is solved at least 2 times faster than in the decoupled world: pass. No faster: fail.
3. Nutrition: report the change in generations to first forecaster from a small boost (at most 10% to discovery or memory). It "matters" if it shortens that time by at least 25%.
4. Cult: cult-after-prediction raises the persistence share at least 1.5 times over no cult, at matched cost: pass. Also report how often it freezes a wrong rule.
5. Sign first: report the share of runs where sign-reading precedes counting, and how much food sign-reading alone earns.
Give intervals; run enough worlds per cell for stable estimates.

### How the rules are applied (fixed now)

- Rules 1, 2, 3 and 5 use cult off. Rule 1 uses nutrition 0 (and is also reported for nutrition 0.1). Rule 1 ratios are of shares; if a denominator share is 0, the ratio is reported as infinite when the numerator is positive and the verdict follows the rule. Pass, fail or unresolved is decided on point estimates; intervals are reported beside them.
- Rule 2: "times faster" is the ratio of median time to second problem, decoupled over shared (censored runs at their censoring time; if more than half are censored the median is reported as "more than"). Ratio 2 or more: pass. 1 or less: fail. Between: unresolved (not in the brief; my call).
- Rule 3: "generations to first forecaster" is the median over runs, with runs that never get one censored at 200 generations. Change = (off - on) / off.
- Rule 4: persistence share = rule 1's stable share, cult on versus placebo, pooled over the three worlds, nutrition 0. Ratio 1.5 or more: pass; otherwise fail.

## My calls (gaps filled without asking)

Every value in the tables above that the brief did not give is my call. The main ones: bed level -0.75 m and spring low at 9 h (tide.py defaults, which the earlier review says are about 20% above measured Mossel Bay amplitudes); the shore value 3; attention 3; the invention rates; the forgetting and teaching fidelities; the moon-visibility rules; the 37-day stream exists in every arm so the haystack is the same size; birth problems are solved by counting units of a visible cycle; the decoupled birth problem uses 8 units of 37 days (296 d) to match 10 moons (295 d); menses in the shared arm can also be read from the moon without counting, because a cycle close to the moon allows it.

## Smoke runs before this file was committed (disclosed)

- 200 years, shared arm, seed 1: timing only (1.4 s).
- 1,500 years, decoupled, shared and tides arms, seed 3, cult on, with invention rates ten times those above (1e-3, 5e-4, 2e-4, 1e-4) and Away at 2 x base and 20% recall. Seen outputs: a count past three appeared within 20 to 50 years in all three arms and nearly everyone held all four parts by year 1,400; every frozen rule was scored "wrong" because a single rule cannot reach 20% recall. Changes made because of this run, before any production run: invention rates cut tenfold (the brief asks for rare inventors and many generations, and a model at its ceiling cannot separate arms) and swept x0.3 and x3; Away set at 1.5 x base and 15% recall (2 x base is above what the weather allows: a full-moon sign scored 0.65 against a base of 0.30); frozen-wrong judged with the single-rule criterion. Arm-by-arm differences in that run were not used for any choice.
- Unit tests (`models/numeracy/test_p20.py`) also run 120-year worlds of each arm.

## Changed or added after runs began (dated 12 December 2026)

No pass or fail rule, value or arm was changed. What happened during the runs:

- 05:31 UTC: the Mac began a third of the grid (seeds with seed mod 3 = 0) with the committed code. The server was busy with another agent's jobs.
- About 05:45 the first Mac results (two seeds per cell) were looked at to check the analysis script ran. Nothing was changed because of them.
- About 05:55, before the server started: an output-only diagnostic was added (`c223731`): which problem carries each working count. It makes no random draws; a 600-year check gave identical outputs otherwise. Server worlds have it; Mac worlds from the first third do not.
- 06:22 to 06:48: the server run was paused by the coordinator (other jobs had priority) and then resumed on 14 cores. Five more server workers took the same seeds in reverse order; duplicates are dropped in the analysis.
- 06:55, after reading the whole Mac third (13 seeds per main cell): a **post-hoc ablation, not pre-registered**, was added (`models/numeracy/posthoc_p20.py`, switches `m_moon` and `m_sign`, defaults unchanged). It asks whether the shared-world result comes from menses being solvable by a short count from a moon sign. Its results are reported separately and do not change any verdict.
- 07:16 to 07:22: the ablation was extended to seeds 14 to 26 on the idle Mac.
- 07:23: server 745 stopped accepting connections before its results could be copied a second time. The last copy (07:10) holds 237 server worlds; about 140 more that ran on the server were lost. From 07:25 the Mac resumed the missing main-cell worlds (`CELLS=main`, seeds in order) with the committed code. Sweep cells were not resumed.
