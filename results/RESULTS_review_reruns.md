# Review reruns: P7 to P16 with the review's problems fixed (12 Dec 2026)

Branch `review-fixes` (local, not pushed). Runs on AutoDL 745, 9 CPU cores. Raw output: `results/review/reruns.jsonl`
(one line per world). All tables: `results/review/tables.md`, built by `models/prophet/review_tables.py`.
The site and the published results files were not changed.

## What was fixed

1. **Earned pay-off** (`models/prophet/earned.py`, flag `payoff=` in `prophet.run` and `res.Res`).
   The old code pays a holder of all four pieces 90% of an oracle that knows today's tide. Three pieces earn 50% of it.
   The new option pays what a rule actually earns on the same tides, one hour inland:
   - The rule is P16's five-number calendar rule: centre, half-width, leave time, daily shift, seasonal change.
   - It is scored with `medium_tide.gains` on the `tide.py`/`prov.py` pay-off table.
   - The holder reads the moon's day with an error of 1.0 day (sd), P16's error for the eye. This is "earned".
     A second version, "earned0", reads the moon perfectly. It is an upper bound.
   - The rule is fitted on the ten training years, with the reading error included, so it is the best rule a holder
     with that error can follow. It is scored on the nine test years (the same days and weather as `daily_gain.json`),
     averaged over 64 error draws.
   - A full holder gets the best rule. A holder of moon, shift and season gets the best rule with the half-width fixed
     at P16's default (3.7 days), because they lack "which lows go deep enough". Moon-only holders use the moon-day
     table. Shift-only holders repeat yesterday. Nobody is forced to use a losing method: each tier takes the best of
     the methods its pieces allow, by nine-year mean (the review's missing `max`).
   - The default stays `payoff='typed'`. 26 old worlds (P9, P13, P14) were rerun with the default on the server and
     match the stored JSON to the last digit. P7 also matches. P8's lore arms do not quite match the current code, so P8
     was rerun with the typed-in pay-off too (the "typed rerun" column in `tables.md`).
2. **Secret-rite bug** (`prophet.py` line 174 now uses `f`, not `f0`). This only changes worlds with both secret rite and
   open ritual, which means some P10 draws. `legacy_secret_f0=True` restores the old behaviour.
3. **Residence model, calendar expectation** (option `earnedcal`). In P13 to P15 a full holder chooses camp from the
   actual coming week's shore food, which is a second oracle. `earnedcal` makes them expect it from moon phase and
   season, as a moon-and-season holder does. It was run for P13 to P15.
4. **P16** (`medium.py`): forecaster shares at cut-offs from 30% to 80%, a count that also requires the calendar to be in
   use, `sd_rule='eye'` (counting no longer cuts the reading error), and `skill='herd2'`, an animal control described below.

## What a calendar earns (share of a day's food above staying inland, one hour inland)

| Return | Typed-in full holder | Earned full holder (1-day reading) | Earned, perfect reader | Repeat yesterday | Moon-day table |
|---|---|---|---|---|---|
| 1.5x | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| 3x | 0.034 | 0.008 (rule) | 0.014 (rule) | 0.001 | -0.001 |
| 4.5x | 0.091 | 0.042 (= repeat yesterday) | 0.060 (rule) | 0.042 | 0.028 |

At 3x the earned value is a quarter of the typed-in value. At 4.5x, with a 1-day reading error, the best rule earns
0.040, less than repeating yesterday. So a full holder does no better than someone who knows only the daily shift.
The holder of moon, shift and season earns the same as repeating yesterday at every ratio.

## Published claims

Typed-in = published figure (reproduced). Earned = 1-day reading error. Where the perfect reader or the calendar
expectation changes the picture, it is given in the row. Seeds as published (12, 10 or 8).

| # | Claim as published | Typed-in | Earned | Verdict |
|---|---|---|---|---|
| 1 | P7: with hard copying and no ritual, rare but true prophets (10-15 year tenure), 24-35% succeeded by student or child, 30-40% more births with tribute | 4.5x rare: forecast 2.8% of years, tenure 11.9, student succession 30%, births 0.088 vs 0.064 | forecast 0.1%, tenure 2.1, succession 4%, births 0.085 vs 0.064 (a handful of holders) | reverses at 4.5x; at 3x shrinks (forecast 1.4% to 0.4%, tenure 15 to 5). Perfect reader: 4.5x forecast 1.1%, tenure 12.9, so lone prophets survive only if the moon is read perfectly |
| 2 | P7: ritual gives the highest band food (4.5x: +7.8-8.1% vs +4.8-6.3%) | 4.5x: ritual 0.078-0.081, no ritual 0.048-0.063 | ritual 0.032, no ritual 0.042; ritual is now 0.01 worse everywhere (its cost, no benefit). Perfect reader: ritual +0.00 to +0.01 | reverses (shrinks to near zero with a perfect reader) |
| 3 | P7: easy copying (15%): 45-60% of adults know it all; no prophet | full holders 0.46-0.47 | 0.43-0.44 | holds (it is about copying, not pay-off) |
| 4 | P8 / README / site chart 8: lore makes rediscovery 2-5 times more frequent (3x: 0.37 to 1.66 per 1,000 band-years; prophet years 1.4% to 14% at 3x, 2.8% to 45% at 4.5x) | 3x 4.5 times, 4.5x 2.6 times | 3x 0.24 to 0.53 (2.2 times), prophet years 0.4% to 1.9%; 4.5x 0.23 to 0.26 (1.1 times), prophet years 0.1% to 0.2%. Perfect reader: 2.0 and 2.1 times, prophet years 0.6% to 2.3% (3x), 1.1% to 4.0% (4.5x) | shrinks at 3x, gone at 4.5x. Where it survives it is the typed-in boost `1+5L` coming back out: not testable as a finding |
| 5 | P8: secret rite did not make a lasting office (4.5x rare: tenure 11.9 to 6.8) | 11.9 to 6.8 | 2.1 to 2.2 | not testable: with earned pay-off there is no lasting prophet to shorten |
| 6 | P9: best setting (secret rite, weak lore, deference 0.02, 4.5x, easier discovery): forecast 76% of band-years, tenure 16 yrs, wrong leader 1.5%, band food +8.7% | 76%, 16.2 yrs, 1.5%, gain 0.087 (+0.05 over no calendar) | 2.7%, 16.8 yrs, 77% wrong leader, gain 0.041 (+0.00 over no calendar). Perfect reader: 24%, 20%, 0.047 (+0.01) | reverses |
| 7 | P9 / README: strong deference (0.05) entrenches: wrong leader 23-54% of years where knowledge is rare; mild deference gives a competent office | 3x rare (secret rite, weak lore): wrong leader 4% (d=0), 18% (0.02), 44% (0.05) | 46%, 80%, 80% | reverses: entrenchment no longer needs strong deference. At 3x the full holder's whole edge (0.007) is below 0.02, so any deference at or above 0.02 lets anyone keep office. The "competent office" half fails. Perfect reader: 13% (d=0), 71% (0.05) |
| 8 | Site chart 6 / text: best case about 13% of adults hold all four pieces (3x, fidelity 5%) | 12.6% (forecast 47%) | 1.3% (forecast 5%); perfect reader 2.3% (11%) | shrinks to a tenth. Holders are not selected for, so fewer are copied from |
| 9 | P10: regimes and "teaching fidelity is the master variable" | see P10 below | see P10 below | see P10 below |
| 10 | P12 / site chart 11 / README: about 10 years of youth learning is the threshold; forecasting rare at 6 years (6%), common at 10 (75%) (3x, fidelity 10%) | 6%, 75%, 85% (W=6, 10, 14); band size gain +0.21, +0.61, +0.44 | 2%, 61%, 77%; band size gain +0.09, +0.17, +0.07 | threshold holds for who leads; the band-size payoff shrinks to a quarter |
| 11 | P11 / P12 evolved window (the site shows only fixed windows) | no difference in any cell (all intervals span 0) | no difference in any cell | holds as a null: a learnable calendar does not select for a longer window |
| 12 | P13 / site chart 12: at about 10% camping cost, bands with a calendar move to the shore at spring tides (18% of spring weeks vs 3% of neap weeks) | 18% vs 3% (4.5x: 19% vs 6%) | 41% vs 22% (4.5x: 67% vs 44%); with calendar expectation 33% vs 22% | holds but weaker: spring beats neap by 11 to 19 points, not six-fold |
| 13 | P14 / README / site chart 2: at 3x the shore adds about one person per band, only with a calendar (cell I=1, sd=0) | +0.95 people [0.70, 1.19]; calendar over no calendar +0.82 | +0.49 [0.26, 0.71]; calendar over no calendar +0.35. Calendar expectation: +0.14 [-0.02, 0.31]; calendar over no calendar +0.01 [-0.25, 0.27] | shrinks by half on pay-off alone; with no oracle in camp choice it is gone in this cell |
| 14 | Site chart 2 (all six 3x cells, calendar vs inland only) | +0.44 to +0.95 | +0.19 to +0.49. Calendar expectation: +0.06 to +0.38 (five of six intervals include 0) | shrinks |
| 15 | P14: at 1.5x the shore adds nothing | -0.13 to +0.10 | same | holds (nothing to earn at 1.5x) |
| 16 | P15 / README: the coast is a partial refuge, a fifth to a quarter fewer band die-outs | e.g. long large shocks 45.6 to 35.4 (22%) | 45.6 to 37.6 (18%); calendar expectation 38.3 (16%). Rare long shocks: no clear effect in any version | holds as a shore effect; the calendar's share of it shrinks. Most cells have intervals that cross 0 in every version |
| 17 | Site chart 13: the calendar arm has fewer die-outs (rare-shock schedule left out) | rare shocks: calendar vs no calendar +0.38 and -0.50 | +0.88 and +0.50; calendar expectation +2.50 [+0.58, +4.42] and +0.38. Teaching 0.1, all schedules: -1.4 to +1.1, every interval includes 0 | not supported: with the rare schedule shown, the calendar arm is no better and once worse |
| 18 | Site chart 13 note: bands with a calendar never lost forecasting for more than 100 years after a shock | 0% | teaching 0.05 (the chart's setting): 19-31% of shocks; calendar expectation 15-50%. Teaching 0.1: 0% | reverses at teaching 0.05; holds at 0.1 |

Note on "wrong leader": it is the share of years when a full holder exists but does not lead. When a full holder earns
almost nothing more than others, this share rises for reasons that have nothing to do with deference. Read rows 6 and 7
that way: the office stops selecting forecasters because the forecast is not worth selecting.

## P10 (random worlds)

This uses the first 1,200 of the 3,000 published draws: the same draws, the same seeds, in all three columns.
Over these 1,200 draws the published regime shares are within 1 point of the full 3,000.

| Regime (share of draws) | Published (bug) | Typed-in, bug fixed | Earned, bug fixed |
|---|---|---|---|
| No forecasting | 24% | 20% | 36% |
| Lone prophet | 12% | 12% | 13% |
| Lasting office (median food gain) | 49% (0.049) | 51% (0.050) | 29% (0.006) |
| Common lore | 4% | 4% | 3% |
| Entrenched | 21% | 21% | 55% |
| Median food gain, all draws | 0.034 | 0.034 | 0.000 |

Spearman correlation of copy fidelity with: prophet years +0.74 / +0.73 / +0.81; food gain +0.71 / +0.69 / +0.28;
band size gain +0.57 / +0.54 / +0.08 (published / bug fixed / earned).

- The secret-rite bug matters little. It moves the correlations for secret rite (-0.07 to +0.01) and ritual
  (+0.17 to +0.26) a little. Regime shares change by 0 to 4 points.
- With the earned pay-off, fidelity still decides who holds the calendar and leads (+0.81). It no longer decides food
  or band size much, because the calendar is worth almost nothing.
- The "lasting office" regime shrinks from about half to under a third, and its food gain falls from 0.049 to 0.006.
  "Entrenched" more than doubles.

Verdicts: "teaching fidelity is the master variable" holds for forecasting, shrinks for food and band size.
"Lasting office with competent leaders in half the worlds" shrinks to under a third and pays almost nothing.
The P10 result "leaders' women have 1.23 times the births" was not recomputed.

## P16 sensitivity

Settings: one-hour walk, 6 seeds per cell (published: 12), 3,000 years. "Working forecaster" = share of leader-years
whose calendar earns at least the cut-off share of the best rule. Ranges across seeds are tiny (about 0.01), as the
review noted, so the result is arithmetic, not a social outcome.

**Eye error.** The headline is one point on a steep curve.

| Eye error (days) | Talk 3x | Counting 3x | Talk 4.5x | Counting 4.5x |
|---|---|---|---|---|
| 0.5 | 98% | 99% | 98% | 100% |
| 0.75 | 89% | 99% | 88% | 100% |
| 1.0 (published) | 42% | 98% | 66% | 100% |
| 1.5 | 0% | 96% | 0% | 99% |
| 2.0 | 0% | 90% | 0% | 98% |

**Cut-off** (eye 1.0). Talk is 87% at a 30% line, 42% at 50%, 10% at 60%. Counting is 98% at 50% and 56% at 80%.
The continuous share of the best rule: body 1%, talk 45%, counting 80%, marks 80%, proof 80% (3x).
At 4.5x only 4% of talk's leader-years are a working forecaster whose calendar is actually in use
(it is switched off because repeating yesterday pays as well). Counting: 97%.

**Food.** Band food gain at 3x: body 0.00, talk 0.01, counting 0.01, marks 0.00, proof 0.01. Band size 17.3 to 17.4
for every medium. At 4.5x: 0.04 to 0.05, sizes 18.1 to 18.5.

**Yearly own correction** (eye 1.0, 3x / 4.5x).

| Own correction | Talk | Counting | Proof |
|---|---|---|---|
| 0 | 0% / 0% | 8% / 1% | 21% / 14% |
| 0.03 | 11% / 14% | 100% / 100% | 100% / 100% |
| 0.1 (published) | 42% / 66% | 98% / 100% | 98% / 100% |
| 0.3 | 20% / 45% | 77% / 79% | 77% / 80% |

With no yearly correction towards the true value, no medium keeps a working calendar (proof reaches 21% at best).
The result needs holders to glimpse the true value every year.

**Counting without its reading-error cut** (`sd_rule='eye'`: every medium reads the moon with a 1.0-day error).
At 3x: talk 42%, counting 48%, marks 48%, proof 50%. At 4.5x: 66%, 87%, 87%, 89%.
So at 3x almost all of the talk-to-counting gap (42% to 98%) comes from the assumed formula in `use_sd`, not from how
well counting carries numbers in teaching.

**An animal control that can fail** (`skill='herd2'`). Same five slots, discovery rates, prerequisites, own-correction
noise, defaults and transmission grains as the tide task. No periodic number: the true values are fixed random numbers.
The pay-off is closeness to the truth. The first number is read each day with the medium's reading error, and a wrong
rule loses food (as with tides). Working-forecaster share at 3x: body 0%, talk 0%, counting 56%, marks 56%, proof 58%.
With the same 1.0-day reading error for every medium: 0% for every medium.
So counting "helps" with animals just as it helps with tides once the pay-off depends on reading error, and the help
goes away in both when the formula is removed. The control fails. The published PASS showed only that the old animal
pay-off ignored reading error.

**Does "talk 45%, counting 98%" survive?** The numbers reproduce (42% and 98% with 6 seeds). The claim that the medium
decides does not. Three typed-in numbers set the gap: the eye error (talk falls from 98% to 0% between 0.5 and
1.5 days), the 50% line (talk is 87% at 30% and 10% at 60%), and the yearly correction towards the true value (nothing
works without it). Take away counting's assumed cut in reading error and the gap at 3x is 42% against 48%. Band food
and band size do not differ between media.

## Not done

- The full queue finished (9,614 jobs; 9 duplicate rows from a queue restart are dropped, first row kept). The parent
  session restarted the queue at about 06:21 UTC with 14 workers, on Trey's allowance.
- P10 covers 1,200 of the 3,000 draws.
- The perfect-reader version was run for P7, P8, P9 and P14. The calendar-expectation version for P13 to P15 only.
- P11 was run at youth labour cost 0.3 only (the site setting). P16 used 6 seeds per cell, not 12.
- Not addressed here: weather draws, `demo`, `DEFAULT`, `q_shore` in P14 and P15, the Hidalgo and adolescence
  wording, and the kcal source (review findings 4, 6, 7, 8, 12 and housekeeping).
