# Rev P16, stage 1: does the medium of teaching decide who can say when to come back?

852 worlds (12 seeds per setting, 3,000 years, 10 bands), plus 192 follow-up worlds (6 seeds) chosen after seeing the
first results. Data: `p16_stage1.json`, `p16_checks.json`. Settings and pass rules were fixed first, in
`docs/superpowers/plans/2026-12-11-p16-medium.md`. All human settings are assumed; the tides are reconstructed.

## Where a calendar is needed at all

Only at a one-hour walk. Nearer, watching the water (which the model lets camps do for free) beats the best calendar.
At a return of 1.5x no calendar is worth having at any distance.

## Share of years led by a working forecaster, one-hour walk

| Medium | Return 3x | Return 4.5x | Animals (3x, all tolerances) |
|---|---|---|---|
| Body only | 0% | 4% | 100% |
| Talk | 45% | 66% | 100% |
| Talk plus small numbers | 48% | 82% | not run |
| Counting, for teaching only | 51% | 87% | not run |
| Counting, also used to track the moon | 98% | 100% | 100% |
| Marks | 98% | 100% | 100% |
| Proof | 99% | 100% | 100% |

## Question 1: a tiny step with a massive effect? MIXED

Information per item as a share of the proof ceiling: talk 15%, counting 40%, marks 45%, proof 100%.
Pass rule: a step's share of forecasting is at least twice its share of information, at counting or marks.

| Step to counting | Return 3x | Return 4.5x |
|---|---|---|
| Years led by a working forecaster (the stated measure) | 2.2 times, pass | 1.4 times, fail |
| Leader's earnings against the target rule (second measure) | 1.7 times, fail | 1.9 times, fail |

Marks fail everywhere (0 times). Talk does better than counting on this rule (3.0 and 4.2 times), but see check 1.
Counting reaches the proof ceiling with 40% of its information.

## Question 2: is a new medium needed, or will the eye do? IT DEPENDS ON ONE UNKNOWN NUMBER

| Error in judging the moon's day by eye | Talk, 3x / 4.5x | Counting, 3x / 4.5x |
|---|---|---|
| Half a day | 98% / 98% | 99% / 100% |
| 1 day (assumed) | 45% / 66% | 98% / 100% |
| 2 days | 0% / 0% | 91% / 98% |

## Question 4: control. PASS for counting and marks

Neither helps with animals. The animal settings are invented.

## Checks made after seeing the results

1. **The gap between body and talk is mostly our assumption.** Two tide facts were set to be rare discoveries (0.2% a
   year, kept from P7). Made as easy as animal signs (3%), the body alone reaches 39% and 60%, against 45% and 66% for
   talk. Made as rare as 0.2%, animal signs also fail by body alone (0%) and are rescued by talk (100%). The jump from talk
   to counting survives: 45% to 98% and 66% to 100% for tides, none for animals.
2. **Marks had nothing to rescue.** Bands almost never lost a fact. With lessons 20 times rarer:

| Medium, rare lessons | Return 3x | Return 4.5x |
|---|---|---|
| Talk | 5% | 20% |
| Counting | 17% | 53% |
| Marks, inherited | 18% | 44% |
| Marks, lost with their maker | 9% | 37% |
| Proof | 90% | 92% |

   Inherited marks beat buried ones, but do not beat counting, partly because reading them costs a lesson. Proof pulls
   far ahead here because it passes the whole rule in one lesson. With lessons 100 times rarer, every medium is low.

## Limits

- Most of counting's gain at 3x comes from keeping track of the moon's day between looks, not from telling others. That
  gain uses a formula we assumed (combining earlier looks, with a 5% slip per day counted).
- Marks were given the same slip rate as counting in the head, as the design required. They were therefore never tested as
  a running day count, which is the use that "marks added over time" suggests.
- Leaders are the best-regarded adults, with no deference to office. Questions 3, 5 and 6 belong to stage 2.
