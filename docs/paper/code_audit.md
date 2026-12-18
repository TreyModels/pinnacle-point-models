# Code audit: seven outside-review findings on the Pinnacle Point models

Branch `ledger`. Read-only audit of `models/prophet/prophet.py` (P7 to P15) and, where it shares code,
`models/prophet/medium.py` (P16). No sweeps were run. One short single-seed check was run for finding 5 (see there).
Row IDs refer to `docs/paper/ledger.md`. "Reruns" means `results/RESULTS_review_reruns.md`
(earned pay-offs, P7 to P16).

## Summary

| # | Finding | Verdict | Ledger action |
|---|---|---|---|
| 1 | Every reproductive-age agent gives birth, no sex or pairing | CONFIRMED | Flag (wording); no rerun |
| 2 | Discovery not tied to actual shore visits | CONFIRMED | Rerun a small set; flag the rest |
| 3 | Adult learning rate uses the band's window norm | CONFIRMED, narrow | Flag RR-10, RR-11 only |
| 4 | Standing is the annual tier gain plus small noise | CONFIRMED, with a twist | Rerun a noise sweep; flag |
| 5 | Extinct bands are refilled from the largest band | CONFIRMED | Rerun P15 without it; flag RR-16 to RR-18 |
| 6a | P15 shocks cut inland food only | CONFIRMED | Rerun with a coastal shock; flag RR-16 to RR-18 |
| 6b | P10 sampled only 3x and 4.5x | CONFIRMED; the reruns did not test 1.5x | Flag RR-09, RR-P10a to c; rerun at 1.5x |
| 7 | Provenance of 1,492 kcal/h | README right, P6 note wrong | Fix text; no ledger row depends on it |

## 1. All reproductive-age agents give birth; no sex, pairing or households

**CONFIRMED.** `prophet.py:124` sets `wom` to everyone aged 16 to 45 (or past the learning window). `prophet.py:125`
gives each of them a birth chance `pb`. `prophet.py:127` draws births for every agent. No agent has a sex. There is no
pairing, no household and no father. The stats names `proph_kids` and `lead_kids` (lines 133 to 137) and the label
"women" in the P10 result are loose: any adult in the age range can give birth. `medium.py:118 to 121` copies this
("as in prophet.py").

Depends on it:
- Every birth-based number: RR-01 (births 0.085 vs 0.064), the P10 line "leaders' women have 1.23 times the births"
  (not recomputed in the reruns, and not a ledger row), and the tribute channel (fertility bonus `tribute*gb*nb`,
  line 117) that feeds P7 to P10 and P16.
- Population size in every band-size row (RR-10, RR-13, RR-14, RR-15, RR-P16c).

Effect: this is a simplification, not an error. Population is held by the carrying-capacity term in line 125, so band
size does not depend on who gives birth. The risk is in the tribute claim: it implies a leader's fertility rises, but
with no sexes or partners the model cannot say whose fertility.

Action: flag. Reword "women" to "adults of reproductive age" wherever the ledger or paper uses it. No rerun.

## 2. Annual discovery is not conditioned on shore visits

**CONFIRMED.** `prophet.py:144` defines adults as age 15 or more. `prophet.py:147` draws discovery for every adult
for every piece each year, with the fixed rates `rr` (and a lore boost). Nothing in that line looks at how many days
the person was on the shore. In the residence runs (P13 to P15), `res.py` tracks weeks on shore per band, but that
count never feeds back into discovery. In the non-residence runs (P7 to P12) bands are fixed one hour inland and
nobody has a visit count at all. The docstring says "Discovery needs beach experience", but the code only checks age.
`medium.py:129 to 131` does the same: "own experience at the shore" is `age >= 15`, with a boost when someone in the
band already knows.

So a band that never goes to the shore (for example the inland-only arm in P14 and P15) can still discover moon
counts and tide knowledge at full rate. Knowledge can arise with no exposure.

Depends on it:
- Anything where discovery rate matters: RR-01, RR-04, RR-05, RR-06, RR-07, RR-08, RR-P10a to c (`rr` is a P10
  parameter), RR-10, RR-11, RR-17, RR-18, and all of P16 (P16-01 to P16-07, RR-P16a to RR-P16g). RR-P16d is already
  about the yearly glimpse of the true value.
- RR-12 to RR-14 compare camping on the shore against inland only. The calendar there is "free" to learn inland, which
  biases against the shore arm having an extra reason to learn. Direction unclear.

Rows already reversed or shrunk by the earned pay-off (RR-01, 02, 04 to 08) are not made worse by this: the
calendar earns almost nothing, so exposure-gated discovery would only lower rare discovery further. Rows that "hold"
(RR-03 easy copying, RR-10 threshold, RR-11 null, RR-12, RR-16) could move.

Action: rerun a small set (one seed block for RR-03, RR-10, RR-12) with discovery multiplied by the share of the
year's weeks or days the person spent on the shore. Flag the rest.

## 3. Adult learning rate depends on the band's current window norm

**CONFIRMED, but narrow.** `prophet.py:161 to 163`: `Wn=Wb[band]` is the band's window length. The adult rate is
`a0*min(1, Wn/W_ref)` with `W_ref=15`. It uses the band's current value, not the person's own childhood window. In
the evolving-window runs (`evolve=True`, line 196 to 200) `Wb` changes every 25 years, so a person raised in a
short-window band and now living in a long-window band gets the long-window adult rate.

Limits on the damage:
- The branch runs only with `zpd=True` (line 160). P7 to P11 and P13 to P15 use `zpd=False` (see
  `review_reruns.py`: `RES` and `WBASE` set no `zpd`), so adults there do not learn at all. Not affected.
- With `window=None` the code uses a fixed 17, so the rate is just `a0`.
- The rate has no effect once the band window is 15 or more. It matters only for W below 15.
- `medium.py:45` and `:137` use a constant `adult_rate=0.5`. P16 is not affected.

Depends on it: P12 with `zpd=True` (RR-10 forecasting at W = 6 and 10; the W = 14 cell is barely touched) and the
`mc_window2.py` run. RR-11 (evolved window null) includes `zpd=True` runs.

Action: flag RR-10 and RR-11. A fix needs a per-person window field. Rerun only if the window result stays in the
paper.

## 4. Standing uses the annual tier gain plus noise

**CONFIRMED, with a twist.** `prophet.py:73 to 74`: each person's standing is `0.8*st + 0.2*(tg + noise)` where `tg`
is the average food from the tier of pieces they hold in the sampled year (`tier_gain`, line 46). `tg` is a
nine-year-table value that every holder of the same tier shares. The noise is `N(0, 0.01)`. So the model never
checks a person's own forecasts against their own errors. Anyone with the same pieces has the same expected
standing. `medium.py:88` does the same.

The review says this makes rival forecasts easy to judge. That is true for the typed-in pay-off. There the tiers
differ by 0.03 to 0.09 (RR-E1, RR-E2) and noise is 0.01. With the earned pay-off at 3x the full holder's edge is 0.007
(RR-07), so the same noise swamps it. The reruns show this: "wrong leader" rises to 80%. So the easy judging is a
property of the typed-in version, and it is part of what the earned pay-off already undid. It is still unrealistic in
the other direction: real rivals would judge each other from a sequence of actual calls, not from a smoothed
yearly average.

Depends on it: every row about who leads (RR-01, 02, 06, 07, 10, RR-P10a, RR-P10b) and P16 (P16-01 to P16-07,
RR-P16a to g). The `noise` parameter exists, so a sweep is cheap.

Action: rerun a noise sweep (0.003, 0.01, 0.03, 0.1) on one P9 setting and one P16 cell, earned and typed-in. Flag
the listed rows meanwhile.

## 5. Extinct bands are refounded from the largest surviving band

**CONFIRMED.** `prophet.py:202 to 206`: any band with fewer than 3 people takes a random 50% of the largest band
(`mv` holds random members, including any full holders). `medium.py:157 to 160` does the same and leaves marks
behind. A refounded band therefore starts with the largest band's knowledge. Cultural recovery after a loss is
partly assured by construction.

Single-seed check (one core, 800 years, P15-style settings: 3x, shocks every ~300 years lasting 100 years, 50% cut,
shore cost 0.10, seed 1): 7 refounds, recovery of forecasting about 7 years, no lost-after-100-years case. The
number alone proves little, but it shows refounds are routine in a shock world. Also, in `RESULTS_p15.md` the column
"band die-offs" is this refound count. It is 1.25 per world even in the no-shock arm and 17 to 18 in a 50% shock.

Depends on it:
- RR-16 (fewer die-outs on the coast), RR-17 (calendar arm has fewer die-outs), RR-18 (never lost forecasting for 100
  years). Recovery after a shock is measured on the global forecaster count, so a refounded band that copies from
  a surviving holder counts as recovery.
- P13 and P14 population minima (RR-12 to RR-15) are lightly touched. Refounds there are rare.
- P16: refounds are counted but small at one hour inland; no ledger row cites them.

Action: flag RR-16 to RR-18 (they are already marked out of outline scope). Rerun P15 with the refound step off
(an extinct band stays empty or restarts from migrants with no knowledge) to see what is left.

## 6a. P15 shocks cut inland food and leave coastal returns alone

**CONFIRMED.** `res.py:27 to 31` (comment: "coast unaffected"): the shock multiplies only `s.shock`, which enters
through `sin` (line 45: `sin=s.sin[w]*s.I*max(0.2,s.shock[s.t])`). Shore food `W0` (line 57) is never scaled.
Partly offsetting: a band camped on the shore still pays `(1-q)*sin`, so its inland share is cut as well. Only the
shellfish term is protected. There is also no marine shock (red tide, storm years, sea-level shift), and one shock
series is shared by all bands.

So some of the "coast as a partial refuge" result is built in. It holds whenever the shell term is nonzero.

Depends on it: RR-16, RR-17, RR-18 (and the README and site chart 13 claims they check). Not P13 or P14 (no
shocks there, except the `sd` inland noise in P14, which is also inland only: RR-13, RR-14, RR-15 inherit the same
asymmetry, with `sd` 0.2 on inland food only).

Action: rerun P15 with an independent coastal shock (for example, a cut to `W0` in a separate random series).
Flag RR-16 to RR-18 until then.

## 6b. P10 sampled shellfish returns only at 3x and 4.5x

**CONFIRMED, and the reruns did not test 1.5x for it.** `mc_prophet.py:8`: `('s','cat',('3.0','4.5'))`. The reruns
used the first 1,200 of those 3,000 draws (RESULTS_review_reruns, "P10 (random worlds)"), so 1.5x is also missing.
`review_reruns.py` lines 25 to 34 and 54 sweep P7 to P12 and P16 at 3.0 and 4.5 only. 1.5x appears in the reruns
in two places only: the pay-off table (RR-E3: earned calendar pays 0.000 at every tier) and P14 (RR-15, shore adds
nothing). `daily_gain.json` has a '1.5' series, so the runs were possible.

This matters because the README calls 1.5x the measured average (finding 7). The measured average case was never run
through P7 to P12 or P16. At earned 1.5x the calendar pays nothing, so P10 there would give "no forecasting" by
construction. P10 regime shares and the Spearman correlations (RR-P10a to c) describe only the two richer worlds.

Depends on it: RR-09, RR-P10a, RR-P10b, RR-P10c, and the P7 to P12 rows RR-01 to RR-11 (all 3x and 4.5x). RR-E3 and
RR-15 cover 1.5x for the pay-off and the residence model.

Action: flag. Rerun P10 with `s` in (1.5, 3.0, 4.5) on the same seeds. Expected result is a larger no-forecasting
share. Add an explicit statement of the ratio range to the paper.

## 7. Provenance of the 1,492 kcal/h figure

**README is right. The P6 correction is wrong.** Files that disagree:
- Says De Vynck et al. 2016 (Cape mean): `README.md` lines 16 and 50, `models/provisioning/prov.py:5-6`,
  `research/residence_research.md` lines 10 and 27.
- Says Meriam reef flat (Torres Strait): `results/RESULTS_p6.md:15` ("1,492 kcal/h was Meriam reef flat (Bliege Bird
  2002), not De Vynck ... no mean") and `research/beach_menu_research.md:10` ("1,492 +/- 173").

I checked the abstract of De Vynck et al. 2016 (J. Hum. Evol. 92:101 to 115) through a search result. It reports an
overall return of 1,492 kcal per hour over 41 days of foraging with Khoe-San descendants. It also says high returns
are possible only about 10 days a month and 2 to 3 hours a day. I could not open the full text, so check the number
there before citing. The "about 3,400 men / 1,900 women" best cases and the "peak about 4,500" figure are not in the
abstract I saw. `research/residence_research.md` says the 4,500 figure comes from a work in press and its source was
not found.

Which results use it: none numerically. The runs sweep the ratio `s` (1.5, 3.0, 4.5 times an inland hour) and never
use kcal. The figure only anchors the label "1.5x = measured average" in the README and site text. `RESULTS_p6.md`
line 15 and the "+/- 173" Meriam entry should be corrected. Site lines 31, 101 and 206 say only a peak was measured.
That is wrong if the abstract holds. No ledger row cites the figure, so nothing in `ledger.md` needs a number change.
The ratio labels used in RR-E1 to RR-E3, RR-12 to RR-15 and P16 rows would need the text "3x is measured best case"
rechecked.

Action: fix the P6 note, the Meriam entry and the site text. Confirm the figure in the full paper.

## Rows by action

Rerun: RR-09 and RR-P10a to c (1.5x, finding 6b); RR-16 to RR-18 (findings 5 and 6a); RR-03, RR-10, RR-12
(finding 2); one P9 and one P16 cell with a noise sweep (finding 4).

Flag only: RR-01, 02, 04 to 08, RR-10, RR-11, RR-13 to RR-15, P16-01 to P16-07 and RR-P16a to g. Add a caveat on
birth modeling, discovery without visits, band-level standing and refounding.

Unaffected: RR-E1 to RR-E3 (they come from `earned.py` and tide scoring, not the agent loop), RR-15 for finding 6a
(no shock there), and every row from P17 on (different models).

The P7 to P15 reruns with earned payoffs do not cover any of these seven findings. They fix the pay-off and the
`f0` bug only. They did show that findings 4 and 2 mostly act on rows the earned pay-off already reversed.
