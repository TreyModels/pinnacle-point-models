# Shellfish festival toy (exploratory, 13 Dec 2026)

Status: a toy. Not pre-registered. Every number in it is an assumption. Code: `models/festival/toy.py`. Raw: `results/festival_toy/sweep.jsonl` (144 cells, 20 seeds each).

## Question
Can the two deepest daylight spring-tide windows each year pay for a gathering of 10 bands at one big reef? Does the gathering keep knowledge that scattered bands lose?

## Set-up
- Food comes from tide harmonics (as in `models/tide_abm/tide.py`). Exposed reef is shared among the people on it. Nothing pays for meeting as such.
- Arms: stay home; festival (bands go only if it fed them better than home last time); inland gathering at the same dates with no windfall (forced, to price the meeting).
- Knowledge: 20 skills per band, each lost with a set chance per year. Bands that meet pass skills on. Chance contact between pairs: 0.02 a year in all arms.

## Results (forgetting 0.03 a year; other rates in the raw file)
| Home shore | Big reef size | Walk (days each way) | Food home / festival / inland | Skills kept home / festival / inland | Attendance |
|---|---|---|---|---|---|
| none or poor | 12x | 0.5 | 1.5 / 5.5 / 1.0 | 0.62 / 0.99 / 0.99 | 1.0 |
| none or poor | 12x | 4 | 1.5 / 2.0 / -2.5 | 0.62 / 0.99 / 0.99 | 1.0 |
| none or poor | 3x | 2 | 1.5 / 1.8 / -0.5 | 0.62 / 0.94 / 0.99 | 0.37 |
| good | any | any | 6.0 / 5.3 to 5.9 / below 1 | 0.62 / 0.89 / 0.99 | 0.17 |

- Bands with no good home reef always go. They eat more than at home, and they keep nearly all skills. The windfall pays for the meeting.
- A small big reef gets crowded, and attendance falls with walking distance.
- Bands with a good home reef rarely go. They lose a little food when they do. They would need a non-food reason to come.
- Meeting with no windfall keeps knowledge just as well but costs food every time.

## Limits
- All bands are the same in each run. A mixed coast (hosts with reefs, inland guests) is the obvious next case.
- Bands find the window perfectly. No counting or moon reading is modelled; that is the next version.
- The home reef sizes 0.05 and 0.15 feed fewer than the inland return, so they behave like no reef.
- Food per person is capped, so food values step.
