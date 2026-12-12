# P17 pre-registration: the question outlives the answer

Written 12 Dec 2026, before any outcome run. Code: `models/p17/p17.py` (model and concept tests), `models/p17/run_p17.py` (experiments), `models/p17/test_p17.py` (unit tests). Before this file was committed, only unit tests and two timing checks had been run. The timing checks covered one simulated year of 240 world-copies with no arm comparison, plus one round of concept tests. No arm was compared with another.

Labels: **[T]** measured from `tide.py` physics, **[A]** assumed with no source, **[D]** a design choice that fills a gap in the spec (my call).

## 1. Hypothesis
Tide knowledge has two parts. The *question* is which sign goes with which result (moon with shellfish). The *answer* is the exact rule (which moon days, which hour). The rule dies when it goes unused. A story that carries only the pair may survive a long break and point the next generation to the right place to look. If so, relearning after a break is much faster with the band's own stories than with no stories, or with stories of the same number, spread and lifespan but shuffled content.

## 2. World
| Item | Value | Label |
|---|---|---|
| Camp | 30 person-slots: adults 15+, youths 10-14; on average about 25 adults | [A] |
| Deaths | adults 0.035/yr, youths 0.01/yr; a dead slot is refilled by a 10-year-old with no knowledge and no stories | [A] |
| Walk to shore | 1 h | [A] (as P7) |
| Tide | half-hourly heights for 19 years (6,940 days; the moon nearly repeats) from tide.py's 8 constituents, amplitudes and arguments; spring low hour 9 h | [T] constituents; amplitudes [A] in tide.py |
| Exposure level | -0.75 m, daylight at 34.2 S | [A] as tide.py |
| Calm sea | tide.py's two-month calm probabilities (0.70, 0.60, 0.40, 0.35, 0.50, 0.65) | [A] as tide.py |
| Shore trip succeeds | sea calm AND tide below -0.75 m in daylight in the half-hour of arrival (departure + walk) | [D] |
| Signs (20) | moon phase (tide.py elongation); close decoy, 28.0-day cycle (drifts about 1.5 days per synodic month from the moon); season (sun longitude); 17 smooth decoy cycles of 7.3, 9.1, 11.0, 13.3, 16.0, 19.4, 23.0, 25.5, 32.5, 37.0, 44.0, 53.0, 64.0, 80.0, 110.0, 150.0, 220.0 days, random phase per world | [D] |
| Sign resolution | 16 phase bins (about 1.85 days for the moon) | [D] |
| Results (5) | 0 shellfish (tide); 1 night-hunting light; 2 fish run, p = 0.05 + 0.65 x bump(season); 3 honey, p = 0.25, depends on nothing; 4 rain, p = 0.05 + 0.65 x bump(44-day decoy); bump(x) = max(0, cos 2pi(x - c))^3 | [D]; numbers [A] |
| Pairs | 20 x 5 = 100 | spec |
| Night light | moon up at about 21 h if 45 <= elongation <= 225 deg; light = illuminated fraction; p = 0.05 + 0.75 x light | geometry rough [A] |
| Twin world (Test B) | night light follows the same curve on the 23-day decoy (sign 9) instead of the moon | spec |

## 3. People
| Item | Value | Label |
|---|---|---|
| Attention K (pairs tracked at once) | swept 1, 2, 4, 8, 16; **main K = 4** (the log-scale middle) | spec; values [D] |
| A tracked pair | success and failure counts in each of the 16 bins of its sign | [D] |
| Prior for a bin | Beta centred on the person's own pooled success rate for that result, strength n0 = 2 | [A] |
| Daily choice | for each needed result: Thompson draw from the current bin of every pair tracked for it, take the max; go if it beats cost 0.35, or with exploration probability eps = 0.01 per day per result | [A] |
| Learning | after a trip, every pair tracked for that result gets the outcome in that day's bin; pooled rate updated | [D] |
| Forgetting | all counts x 0.9 per year | [A] |
| Departure time | starts uniform 5-11 h. After a failed calm shore trip the person sees the water: still falling, leave 0.5 h later; rising, leave 0.5 h earlier. Range 3-14 h | [D] |
| Believed pair | some bin with >= 5 (decayed) observations and posterior mean > 0.35 | [A] |
| Dropping | monthly: a pair not believed is dropped after 2 years in attention, or at once if its result is not needed | [A] |
| Filling an empty slot | monthly, one per person, only among untracked pairs whose result is needed. Weight 1 + gamma x (1 if the person believes some pair with the same sign). gamma = 2 (learned predictiveness, general to every sign) | [A]; mechanism [D] |
| Stories in filling | in story arms, with probability q_story = 0.5 the new pair is taken uniformly from the person's held stories (mapped through the arm's permutation), if any point to a needed, untracked pair | [A] |
| Apprenticeship | at 15, with probability 0.5, copy one believed pair of a currently needed result from a random adult, counts x 0.5, plus departure time if it is a shore pair. Never during a break (result not needed) | [A] |

The moon-sea link is never given. Every pair starts equal, apart from the general salience term, which applies to every sign the same way.

## 4. Stories
| Item | Value | Label |
|---|---|---|
| Content | a pair label only (never counts, bins or hour) | spec |
| Meetings | monthly. Each adult tells one label drawn uniformly from its believed set: believed tracked pairs plus the stories it holds, true or false | spec; uniform [D] |
| Hearing | each person (adult or youth) hears 2 random tellers per month | [A] |
| Keeping, open | p_int = 0.5 if the story's result is currently needed, else p_low = 0.05 | [A] |
| Keeping, cult switch | youths keep every story they hear (p = 1); adults as open. Same meetings | spec; numbers [A] |
| Memory | at most M = 6 stories; a new one fills an empty place or replaces a random one; each held story is forgotten at 10% per year | [A] |
| Truth | no term anywhere depends on whether a pair is true | spec |

## 5. Arms (run side by side in the same worlds, with shared deaths, weather and sign phases)
- **Nothing**: no stories.
- **Own stories**: as above.
- **Scrambled stories (main null)**: each month every person's story memory is copied from the same person in the Own arm, so number, spread and lifespan are identical. Each label then points to a pair through a fixed random permutation of all 100 pairs (per world; the true moon-shellfish label never maps to itself).
- **Sign-scrambled (secondary null, not in the verdict rules)**: as Scrambled, but the permutation keeps each label's result and shuffles only its sign.
- **Full rule (upper limit only)**: no stories. At the break, the adult with the best Away score is remembered (pairs, counts, departure). When the need returns, that whole rule is put into one random living adult.

## 6. Schedule
- Burn-in: 150 years with the shellfish need on (night hunting need off, fish, honey and rain always needed). [D]
- Break: shellfish need off for L = 25, 50, 100 or 200 years. No shore trips, no shellfish pair adoption or teaching. The four breaks fork from the same burn-in state (same worlds). [D]
- Return: need back on; concept tests every 91 days from the day of return. Censored at 200 years. [D]
- Night hunting stays off throughout Test A. Otherwise the moon would stay watched for another reason and confound the break. [D]

## 7. Concept tests (behaviour only)
Each test runs a person's own decision rule on a copy and scores only the days or hours it picks. Picks: the 4 top-scoring days in each of 12 blocks of 30 days, using only signs visible at camp. Ties are broken by fixed noise. As a shortcut, people who track no pair for the result are not tested: their picks are random, so they cannot reach the thresholds.
- **Away**: share of the 48 picks that are good days. A good day means the tide is below -0.75 m in daylight at 8.5-9.5 h. Threshold = base + 0.6 x (oracle - base). Measured from tide.py: base 0.394, oracle (perfect moon table) 0.997, **threshold 0.756** [T].
- **Moved**: camp moves so the walk becomes 3 h instead of 1 h. The person makes 4 trips on its own first picks and corrects its departure with its own rule. Then it is scored on its next 8 picks: share arriving while the tide is exposed. Threshold = base + 0.5 x (oracle - base), base 0.325, oracle 0.987, **threshold 0.656** [T].
- **Swapped**: shift the perceived moon by 4 bins (about 7.4 days). Pass if the overlap of the new picks with the old (within 1 day) is <= 0.35. Shift the close decoy by 4 bins: pass if overlap >= 0.65. [D]
- **Storm**: one wind-spoilt trip on the first pick adds one failure to each shore pair in that day's bins. Pass if >= 0.75 of picks are unchanged. [D]
- Night version of Away (Test B): good night means light >= 0.5. Threshold = base + 0.6 x (oracle - base) = **0.750** [T].

**Test A (relighting)**: years from the need's return to the first test round where some adult passes both Away and Moved. Swapped and Storm are recorded for that person as secondary checks.

**Test B (self-feeding)**: fresh worlds, no break, arms Nothing and Own. "After" condition: shellfish need on and night need off; when the shore problem is first solved (Away and Moved), night need turns on. T_after = years from then to the first adult passing night Away. "Naive" condition: shellfish need off, night need on from the start; T_naive = years to the first pass. Speed-up = median T_naive / median T_after. The same is run in the twin world. Censored at 200 years.

## 8. Sample sizes and statistics
- Test A: 60 worlds per cell (2 batches of 30), cells K x cult x L. Each world runs all five arms.
- Test B: 40 worlds per cell; K = 4, 2, 8 with gamma = 2; K = 4 with gamma = 0 as a control; real and twin; after and naive.
- Medians. Censored worlds count as the cap (200 years). This biases medians downward if more than half of a cell is censored; any such cell is flagged and not used for a pass.
- Spread: interquartile range and 95% bootstrap intervals (2,000 resamples) of the median. Paired by world where arms share worlds.
- Saving = 1 - median(Own) / median(comparison).

## 9. Pass and fail rules (copied from the brief; main setting 100 pairs, middle attention value)
- Own stories relight in a third of the time or less, against BOTH Nothing and Scrambled: Pass A.
- Own stories save less than 25% against either: Fail A.
- Own stories slower than Nothing: serious fail (lore is a trap).
- Anything between: unresolved, say so.
- Second problem solved in half the time or less, and not in the twin world: Pass B. No faster than the twin world: Fail B.
- If it passes only when people can watch one or two pairs, report it as depending on that.

How I apply them (fixed now):
- "Main setting" = K = 4, 100 pairs. Verdict A is given separately for open telling and for the cult switch. The **primary break is L = 100 years**. Verdicts at L = 25, 50 and 200 are also reported, with the same rule.
- "In a third of the time or less": median(Own) <= median(Nothing)/3 and median(Own) <= median(Scrambled)/3. "Saves less than 25% against either": median(Own) > 0.75 x median of either comparison. If medians of both Own and a comparison are 0 (relit at the first test), the cell is "no break effect" and is unresolved, not a pass.
- Pass B: speed-up in the real world >= 2, and the twin-world speed-up < 2. Fail B: real speed-up <= twin speed-up. Otherwise unresolved. Primary B cell: Own arm, K = 4, gamma = 2. The Nothing arm is also reported.
- Dependence on attention: Pass A is checked at every K. If it holds at K = 1 or 2 but not at K >= 4, it is reported as depending on narrow attention.

## 10. Calibration allowed before main runs (outcome-blind)
On the Nothing arm only, K = 4, 24 worlds, no break: share of worlds where someone passes Away and Moved within the 150-year burn-in. If it is below 0.8, eps is doubled (up to 3 times) and the check repeated. No story arm is run in calibration. Result and the final eps are recorded below this line in a dated note before the main runs.

## 11. Sensitivity rows (K = 4, open, L = 100 only; reported, not used for verdicts)
p_low = 0.3; story forgetting 3% per year; q_story = 0.2.

## 12. Known limits stated in advance
- Whether stories survive a break depends mostly on p_low, M, forgetting and the cult switch, which are all assumed. The model can measure what follows from these values. It cannot say what the real values were.
- Test B's speed-up, if any, can come only from the general salience term (gamma). gamma = 0 is run as the control.
- The Full-rule arm puts the rule back into one person. It is an upper limit for "the answer survives", not a model of how it could survive.

## 13. Calibration result and one added extension (12 Dec 2026, after calibration, before any story arm or arm comparison was run)
- Calibration (section 10): with eps = 0.01, all 24 of 24 Nothing-arm worlds were solved within 150 years. Median first pass is about 1 year from scratch. eps stays at 0.01. Nothing else changed.
- What this shows: with 25 adults x K = 4 slots, the band's combined attention (100 slots) matches the number of pairs (100). The question is cheap to find from scratch. This is a property of the registered setting, and it is left unchanged.
- **Added extension (exploratory, not used for verdicts):** a larger space of 400 pairs (80 signs: the same 20, plus 60 smooth decoy cycles with periods log-spaced from 6 to 300 days, skipping 26-33 days). K = 1, 4, 16; open and cult; L = 100; 60 worlds per cell. All other values as registered. The same rules are applied and reported, labelled exploratory.
