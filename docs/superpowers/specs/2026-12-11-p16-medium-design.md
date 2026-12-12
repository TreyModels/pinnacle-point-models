# P16: the medium. Design

Status: approved by the author 2026-12-11. Stage 1 to be reported before stage 2 starts.

## Why

P10 found that teaching accuracy ("copy fidelity") drives almost everything, but it is a number we typed in. P16 asks
where accuracy comes from: the medium the knowledge travels in. The author's hypothesis is that a step that looks tiny
on an information scale, from talk to counting and marks, was massive in its effect.

## The scale (floor and ceiling set by the author)

| Rung | Medium | What gets from one person to another | Status |
|---|---|---|---|
| 0. Floor | The body | Nothing as a message. You learn by going to the shore with someone who knows, and from your own trips. Only works there and then; dies with the holder. | Follows the picture in Abad Espinoza 2026 (knowledge from bodily contact); numbers assumed |
| 1 | Talk without numbers | Can be told anywhere, any time. Quantities are rounded to rough categories ("around full moon"). | Assumed |
| 2 | Counting words, chant | Exact counts, with occasional slips. Repetition in a rite catches some slips. | Assumed; number words as a memory aid: Frank et al. 2008 |
| 3 | Marks | Exact counts stored outside the head. They outlive the maker and can be checked against the sea. They cost time, and someone must teach you to read them. | Assumed. No evidence of tallies at Pinnacle Point |
| 4. Ceiling | Proof | The whole rule, exactly, in one lesson, and the learner can check it. Nobody had this. It is a yardstick. | Deliberately unreal |

The ceiling is perfect *teaching*, not perfect *knowledge*: someone must still discover the rule, live long enough to
teach it, and choose whom to teach. A separate line shows perfect tide tables. The distance between the two is what no
medium can fix.

## The core task: when do I come back?

Anyone can stumble on shellfish. What P16 tests is whether a person, and then a band, can form a working model of the
spring tides and say which day, and what time, to return. Finding shellfish by luck is in the model from the start and
needs no knowledge. Old shells alone are therefore not evidence of a calendar.

Two skills run side by side:

| | Following animals (the floor, Abad Espinoza 2026) | Predicting spring tides |
|---|---|---|
| Signs | On the spot: tracks, dung, sounds | The moon, far from the shore, seen on other days |
| Feedback | Quick and graded | Weeks later; a wrong day is a wasted walk |
| What it takes | Many fuzzy cues, learned by doing | One short rule, with exact quantities |

Tides are not assumed to be harder. They are assumed to be a different kind of problem: a short exact rule, where animals
are many loose cues. Whether that makes talk, counting or marks pay for one and not the other is the result. The
animal skill replaces the "no numbers" control in question 4. Its settings are invented and will be varied widely.

Throwaway check on 19 years of real tides: you had a good day at the shore; you return n days later at the same hour.
Gain as a share of a good day, range over three walk and return settings, weather left out:

| Return after | Gain |
|---|---|
| 1 day | 27% to 60% |
| 2 days | 76% loss to 2% gain |
| 1 week | loss of 1.0 to 2.5 good days |
| 15 days (next spring tide) | 17% loss to 33% gain |
| 29 days (same moon again) | 54% to 68% |

Returning every 15 days by count alone drifts off the tide: by the sixth return it loses in all three settings. Counting
has to be reset by looking at the moon.

## What changes in the model

- People hold quantities, not yes/no pieces: days from new or full moon to the good days, how many good days, when to
  leave, the daily shift of about 50 minutes, the seasonal correction. Each can be wrong by some amount.
- There is no copy-fidelity setting. Error comes from the medium's rounding and slips, and from the learner's own
  correction at the shore. The slip rate per item is the same for every medium.
- Forecasts are scored against the real Mossel Bay tides, as now. Standing, leadership, the rite, births and deaths
  carry over from P9 to P12.
- **Everyone can see the moon.** Its phase is a free gauge in the sky, read by eye with some error. Leaving this out
  would hand counting a win it has not earned.
- New file, `models/prophet/medium.py`. Existing versions are not edited.

## First check on the real tides (throwaway script, to be redone properly in the build)

Share of a perfect forecaster's extra food, by how finely a person can place the day in the moon's cycle:

| Precision | 1 h walk, 3× | 0.5 h walk, 3× | no walk, 3× | 1 h walk, 4.5× |
|---|---|---|---|---|
| Quarters of the moon (about a week) | 0% | 0% | 0% | 0% |
| About 4 days | 0% | 8% | 41% | 29% |
| About 2 days | 13% | 37% | 50% | 45% |
| 1 day | 23% | 42% | 56% | 53% |

Rough talk is worth nothing in all four cases, and the value then arrives within a narrow range of precision. A count
that is off by two days loses all the gain, or nearly all. So the rungs can differ for a physical reason. This shows
what precision is worth, not that people lacked it.

## Questions and what would prove us wrong

1. **Tiny step, massive effect?** For each rung, compare two shares of the floor-to-ceiling distance: information kept
   per lesson, and years led by a working forecaster. The claim needs the second to be at least twice the first at
   rung 2 or 3. It fails if they rise together, or if plain talk already does the job.
2. **Is a new medium needed at all?** It fails if reading the moon by eye does as well as counting.
3. **Do tides select for marks?** Marks start as a rare invention. They should spread with real tides, and not with no
   tides or scrambled tides.
4. **Control.** Marks should not help a skill that contains no numbers. If they do, we built the answer in.
5. **Contact or detachment?** Vary time at the shore separately from the medium. The paper implies contact does the
   work; the hypothesis says the medium does.
6. **Who can read them?** Marks only the office holder can read, against marks anyone can check. Does the first
   entrench bad leaders, and the second expose them?

Thresholds are fixed here, before any run. Failures get published like the other wrong turns.

## Marks as a built environment (added after the author's second paper)

d'Errico, Meneganzin & Colagè 2026 call this epistemic niche construction: people change the information in their
surroundings, the change lasts, others can use it, and it feeds back on how later people learn and think. For P16:

- Marks belong to the place and the band, not to a person. A newcomer can learn from them after every expert has died.
- Feedback: the more people can read marks, the easier it is to learn to read them.
- **New test.** Run marks twice: once inherited by the band, once destroyed when their maker dies. If both do equally
  well, exactness matters and the inherited environment does not.

### What the archaeology can date

| Rung | Evidence | Date |
|---|---|---|
| 1, shown while doing | Explaining alongside action becomes a key way of teaching | from about 300,000 to 200,000 years ago |
| 1, told away from the shore | Explaining with no action to watch | after about 75,000, growing after 50,000 |
| 3, separate marks | Hyena femur, Les Pradelles: each mark seems to have its own meaning (Neanderthal) | date to confirm |
| 3, marks added over time | Baboon fibula, Border Cave, 29 notches | 44,000 to 42,000 |
| 3, several variables at once | Marks coded by shape, position and number | 40,000 to 38,000 |
| Beyond 3, number symbols | Clay tokens, then proto-cuneiform | about 9,000, then 5,500 |

Rung 1 therefore splits in two: shown at the shore, and told away from it.

Rules for using these dates:

- They are the latest a practice can have begun. Wood, cord and speech do not survive.
- They are never an input. The model predicts which rung pays under which conditions; the dates check it afterwards.
- A regular row of notches is not proof of counting. Courtenay et al. 2025 do not claim exact counts.
- The teaching dates are expert scores of what each trait would need, not direct evidence, and the paper's own dates vary.

**Pinnacle Point's age.** The shellfish are about 164,000 years old, some 120,000 years before the Border Cave fibula.
This is no contradiction, because shellfish can be found by luck. The model asks what a calendar would have taken and
what it would have been worth. It cannot say when one began.

## Approaches considered

1. Type in an accuracy per medium. Quick, but the answer is an input: the free-windfall mistake again.
2. **Let accuracy emerge from what each medium can carry (chosen).** More work; testable.
3. Let symbols evolve from nothing. Too many invented settings to learn from yet.

## Runs

- Stage 1: each world fixed at one rung; 5 rungs × 3 walks × 2 returns (1.5×, 3×) × 12 seeds, 3,000 years.
- Stage 2: marks invented and lost freely, with the tide controls.
- Stage 3: all assumed numbers drawn at random, as in P10, to see whether the result survives.
- numpy, at most 4 cores, `nice -n 10`. Stop and report after stage 1 before going on.

## Not in scope

Coinage and the Axial Age (a separate project on historical data), claims about AI, and any claim that people at
Pinnacle Point made tallies. The public page changes only after the author has seen the results.

## Sources

- Abad Espinoza 2026, BioSystems 267, 105891. A review; it reports no data of its own.
- Frank, Everett, Fedorenko & Gibson 2008, Cognition, "Number as a cognitive technology". Full text still to be read.
- d'Errico, Meneganzin & Colagè 2026, Phil. Trans. R. Soc. B 381, 20240448. Memory-system sections read in full.
- d'Errico, Colagè, Straffon & Bender 2026, J. Royal Anthropological Institute, 10.1111/1467-9655.70189. Engravings and discussion read.
- Colagè & d'Errico 2025, PLOS One 20(6), e0325059. Read through a page summary; check dates against the paper before citing.
- Courtenay, d'Errico, Núñez & Blasi 2025, Archaeol. Anthropol. Sci. 17, 171. Read through a page summary; same caution.
