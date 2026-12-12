# P17: does the question outlive the answer?

Branch `p17-question-outlives-answer` (not pushed). Pre-registration: `docs/prereg/p17_question_outlives_answer.md`, committed before any outcome run. Code: `models/p17/`. Full tables: `results/p17/tables.md`. Raw output: `results/p17/raw/`.

Labels: **[T]** measured from tide.py physics; **[A]** assumed; **[R]** model result. All years are model years.

## 1. Verdicts against the pre-set rules

**Test A, relighting (main setting: 100 pairs, attention K = 4, primary break 100 years): SERIOUS FAIL. Lore is a trap.** [R]
- Open telling: Own stories took a median of 5.0 years to relight. Nothing took 2.5 and Scrambled 3.2. Own was 2.0 times slower than Nothing (95% interval 1.6 to 3.3).
- Cult switch: Own 6.9 years, Nothing 3.0, Scrambled 2.9. Own was 2.3 times slower than Nothing (1.8 to 3.3).
- Breaks of 50 and 200 years give the same serious fail in both telling modes.
- A 25-year break is unresolved: every arm relit at the first test, because some old rule holders were still alive.
- No pass at any attention value. Serious fail at K = 1, 2, 4 and 8. At K = 16, open telling is Fail A (no difference) and cult telling is a mild serious fail. So there is no "passes only with narrow attention" result.
- The exploratory 400-pair world (not used for verdicts) gives a serious fail at every K, and a larger one: at K = 4, Own took 17.3 years against 4.0 for Nothing.

**Test B, self-feeding: FAIL B in the primary cell (Own, K = 4, gamma = 2).** [R]
- Night hunting was solved *more slowly* after the shore problem was solved than from scratch, in every cell. Speed-up (naive time / after time) was 0.06 in the real world and 0.12 in the twin world. A pass needed at least 2.
- Other cells: Fail B or unresolved. No cell is anywhere near a speed-up of 2. The real world was never clearly faster than the twin world.

## 2. Main tables

### Test A, main setting (K = 4, break 100 years, 60 worlds per cell) [R]
Years from the need's return to the first adult passing Away and Moved. Median [95% bootstrap interval], interquartile range. No world was censored.

| Telling | Arm | Median [95% CI] | IQR |
|---|---|---|---|
| open | Nothing | 2.5 [2.0, 2.7] | 1.5-3.5 |
| open | Own stories | 5.0 [3.9, 7.2] | 3.2-9.0 |
| open | Scrambled (main null) | 3.2 [2.4, 4.0] | 1.8-5.1 |
| open | Sign-scrambled | 3.6 [3.2, 5.4] | 2.7-5.8 |
| open | Full rule (upper limit) | 0.25 [0.0, 0.25] | 0.0-0.5 |
| cult | Nothing | 3.0 [2.5, 3.5] | 1.9-5.0 |
| cult | Own stories | 6.9 [5.5, 9.7] | 3.2-12.6 |
| cult | Scrambled | 2.9 [2.2, 4.4] | 1.5-6.6 |
| cult | Sign-scrambled | 3.4 [2.2, 4.5] | 1.7-5.2 |
| cult | Full rule | 0.0 [0.0, 0.25] | 0.0-0.25 |

### Test A, Own / Nothing ratio of medians, all attention values (open / cult) [R]
| K | break 50 | break 100 | break 200 | verdict at 100 |
|---|---|---|---|---|
| 1 | 5.1 / 3.9 | 4.2 / 3.3 | 4.5 / 3.8 | serious fail |
| 2 | 1.8 / 2.5 | 3.5 / 2.4 | 3.8 / 3.1 | serious fail |
| 4 | 2.3 / 1.7 | 2.0 / 2.3 | 2.7 / 2.6 | serious fail |
| 8 | 1.1 / 1.7 | 1.2 / 1.7 | 1.5 / 1.3 | serious fail |
| 16 | 1.0 / 1.2 | 1.0 / 1.5 | 1.0 / 1.3 | fail A (open) / serious fail (cult) |

The rule calls any Own median above Nothing a serious fail. At K = 8 (open, break 50 and 100) and K = 16 (cult) the 95% intervals of the ratio touch or include 1, so those cells are better read as "no help". At K = 1, 2 and 4 the intervals exclude 1. At K = 1 the medians are large. With open telling and a 100-year break: Own 37 years, Nothing 9, Scrambled 10.

### Did any shore story survive the break? (Own arm, at the moment of return) [R]
| Break | Worlds with at least one true (moon, shore) story, K = 4 open / cult | Share of people holding it |
|---|---|---|
| 25 years | 0.42 / 0.82 | 0.02 / 0.06 |
| 50, 100, 200 years | 0.00 / 0.00 | 0.00 |

False shore stories died too: no one held one at the return after 50 years or more.

### Why Own stories are slower (exploratory diagnostic, added after seeing results, K = 4 open, break 100, 20 worlds) [R]
Per adult, out of 4 attention slots:

| Moment | Arm | Believed pairs | Slots on shore pairs | Tracks the true moon-shore pair |
|---|---|---|---|---|
| end of burn-in | Nothing | 2.8 | 0.86 | 0.31 |
| end of burn-in | Own | 3.6 | 0.79 | 0.62 |
| 1 year after return | Nothing | 3.0 | 0.28 | 0.02 |
| 1 year after return | Own | 3.5 | 0.08 | 0.00 |
| 5 years after return | Nothing | 2.8 | 0.61 | 0.06 |
| 5 years after return | Own | 3.5 | 0.20 | 0.01 |

During the burn-in, stories did their job: twice as many adults tracked the true pair. Across the break, the stories that survive are about the problems still in use (rain and fish). Those are true pairs. They keep people's attention full, so a returning problem finds few free slots. The trap is not false pairs. It is crowded attention.

### Test B (40 worlds per cell; years to first adult passing night Away) [R]
| K | gamma | World | Arm | Naive | After shore solved | Speed-up |
|---|---|---|---|---|---|---|
| 4 | 2 | real | Own | 0.25 | 3.9 | 0.06 |
| 4 | 2 | twin | Own | 0.62 | 5.1 | 0.12 |
| 4 | 2 | real | Nothing | 0.50 | 2.0 | 0.25 |
| 4 | 2 | twin | Nothing | 0.50 | 2.1 | 0.24 |
| 4 | 0 | real | Nothing | 0.25 | 2.0 | 0.12 |
| 2 | 2 | real | Nothing | 0.50 | 3.5 | 0.14 |
| 8 | 2 | real | Nothing | 0.50 | 1.5 | 0.33 |

Night light is easy to find from scratch: it pays on many nights, and the night need gets the whole attention budget. After the shore problem is solved, shore pairs hold the slots. The salience term (gamma = 2) pushes people toward moon pairs for night hunting, but not enough to beat the crowding: with gamma = 0, the real-world speed-up is lower still at 0.12.

### Secondary concept checks on the first person to pass, pooled over the main grid [R]
| Arm | Swapped pass | Storm pass |
|---|---|---|
| Nothing | 0.73 | 0.83 |
| Own | 0.70 | 0.83 |
| Scrambled | 0.71 | 0.82 |
| Full rule | 0.97 | 0.89 |

About 30% of first solvers pass Away and Moved but fail Swapped. Their plan also shifts with the close decoy, or does not follow the moon cleanly. In the 400-pair world, only 25% of first solvers pass Swapped. So "first person who can do it" often has a mixed, partly decoy-based rule.

### Sensitivity rows (K = 4, open, break 100; not used for verdicts) [R]
| Change | Own | Nothing | Scrambled | Own / Nothing [95% CI] | True story alive at return | Rule outcome |
|---|---|---|---|---|---|---|
| none (main) | 5.0 | 2.5 | 3.2 | 2.0 [1.6, 3.3] | 0 of 60 worlds | serious fail |
| unneeded stories kept at 0.3 instead of 0.05 | 7.9 | 2.9 | 2.4 | 2.7 [2.1, 3.8] | 0 of 60 | serious fail |
| story forgetting 3% instead of 10% per year | 6.6 | 2.6 | 3.0 | 2.5 [1.6, 3.9] | 0 of 60 | serious fail |
| follow a story 0.2 instead of 0.5 | 4.9 | 2.7 | 3.2 | 1.8 [1.0, 2.4] | 0 of 60 | serious fail (interval touches 1) |

Making stories easier to keep made Own *slower*, not faster. More lore about other problems survives, and it fills more attention. Following stories less often shrinks the trap.

### Physics used for the tests [T]
- Good day: tide below -0.75 m in daylight at 8.5-9.5 h. Base rate 0.394. A perfect moon table picks good days 0.997 of the time. Away threshold 0.756.
- Moved: base 0.325, oracle 0.987, threshold 0.656.
- The exposure window on a good day is about plus or minus 1.5 h around 9 h. That is why Moved needed a move from a 1 h to a 3 h walk to test anything.
- Spring lows fall about 1.5 days after new and full moon (from tide.py's assumed S2 phase lag).

## 3. What was built in by assumption
1. **Stories are kept by interest.** A story is kept with probability 0.5 if its result is needed now, 0.05 if not. Under the cult switch, youths keep every story they hear. Memory holds 6 stories, forgetting is 10% per year, and a new story evicts a random old one. [A] These values decide whether shore stories survive a break. In this setting they did not survive 50 years. This is the single most important assumption.
2. **Following stories.** When a slot is free, a person with stories follows one with probability 0.5. [A] This is what lets stories crowd attention.
3. **Attention is a hard cap of K pairs**, and believed pairs are never dropped while believed. [A] Crowding follows from this.
4. **Salience (gamma)**: a sign you already believe in is 3 times as likely to be tried with a new result. This is the only route for Test B to pass. [A]
5. Every pair starts equal. The moon-sea link was never given. Truth gave no advantage in telling or memory. The pay-off comes straight from tide.py heights at the arrival hour. Nothing reuses prophet.py's typed-in forecast pay-off.
6. Weather, starting phases and deaths are shared across arms, so arms differ only in stories.

## 4. What is fragile
- **The search problem is easy in the registered setting.** 25 adults x 4 slots = 100 slots for 100 pairs, so a band finds the question from scratch in about 1 to 3 years. Any ratchet has little to save. Stories still lost in the 400-pair world, and lost by more there, so the verdict does not hinge on this. But a setting where search is truly hard was not reached.
- **Story survival depends on assumed memory values.** Even with much gentler memory (sensitivity rows), no true shore story survived a 100-year break, because shore stories still compete with stories about live problems for 6 memory places. A world with a story store that does not compete (a fixed ritual canon, or a bigger memory) was not tested and might give a different answer. The 25-year rows hint at this: at K = 1 with open telling, Own (0.25 years) beat Scrambled (1.75 years) when some true stories were still alive. Own did not beat Nothing, though, because old holders were also alive.
- **Test resolution.** Tests run every 91 days. Medians near 0 to 3 years are coarse.
- **The day step uses Thompson sampling with a max over pairs.** This inflates hopes for people with many pairs. A different learning rule might change crowding.
- **The concept tests are lenient on Swapped.** Away and Moved alone let through partly decoy-based rules (about 30%, and 75% in the 400-pair world).

## 5. Novelty check (see `docs/prereg/p17_novelty.md`)
In about 15 minutes of searching, and reading abstracts and summaries only, I found no formal model where a story carries only the *pairing* of two things, outlives the rule, and is tested against a shuffled-story null. The closest work: Derex et al. 2019 (Nature Human Behaviour) showed that transmitted wrong theories narrow later learners' exploration. Barber and Barber (2004) describe a "memory crunch" in myth. Norris and Hamacher describe the Yolngu moon-tide story. Stimulus enhancement in animal social learning carries attention, not behaviour. Nunn and Reid 2016 treat stories as carriers of the answer and are disputed. "New" here means "not found in a quick search". The cultural attraction and associative-learning literatures were not searched.

## 6. Plain summary
Stories helped while the shore was in use: twice as many people watched the right pair. But a story about the sea needs someone who cares about the sea. When the need stopped, the sea stories faded within decades, even when every youth had to learn them. The stories that lasted were about the problems people still had. Those stories kept attention busy, so when the shore mattered again, the band with stories was slower than the band without. In this model the question does not outlive the answer. Lore about other things gets in the way.
