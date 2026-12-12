# Rev P19: a cult between bands, and tide knowledge in a network

Pre-registration: `docs/prereg/p19_cult_network.md` (committed before any run). Code: `models/cult_network/`.
Full tables: `results/p19_tables.md`. Raw runs: `results/p19_main.jsonl` (3,780 worlds), `p19_thresh.jsonl` (1,440),
`p19_robust.jsonl` (320), `p19_calib.json`, `p19_explore.jsonl` (exploratory, partial, 122 worlds).

Every number below is a model result unless marked. Model years are not calibrated to real dates.

## Verdicts against the pre-set rules (primary cell: open, must-learn, surplus 0.3, 40 bands)

Main measure M1: share of worlds in which some adult holds a working forecast in at least 90% of the final 1,000 years.
Co-primary M2: share of band-years with a forecaster in the band.

1. **Content: FAIL.** M1 is 1.00 in every arm (60 of 60 worlds each). The tide cult cannot beat contact-only or the empty cult by 1.5 times on M1. On M2 the tide arm is ahead (1.000 against 0.746 contact-only and 0.743 empty), a ratio of 1.34 [1.33, 1.35]. That is still below 1.5.
2. **Kill rule: TRIGGERED. Report the cult as decoration** on the main measure. Contact-only equals the tide cult on M1.
3. **Marks: FAIL. Marks do not matter.** Without marks, M1 is 1.00 and M2 is 1.000, the same as with marks.
4. **Secrecy: secret never beats open.** M1 difference is 0.00 at every surplus level, because M1 sits at the ceiling. On M2 secret is worse than open (about 0.74 against 1.00 at every surplus) and no better than no cult. Secret does not start working at high surplus. Initiation needs band food of at least 1.05, which needs a forecast first, and the seeded initiates die before that happens.
5. **Threshold: yes, and the cult arm moves it a little.** With no cult, knowledge stops leaking (M1 at least 0.8) from 20 bands at a quarter of the default contact, or from 10 bands at default contact. With the tide cult arm, it holds from 10 bands even at a quarter of the default contact (M1 0.97, against 0.65 with no cult and 0.72 contact-only). Above 20 bands every arm is at the ceiling.
6. **Cost: wrong rules rarely lock in under the pre-registered cult.** Lock-in (25% or more of a band's adults holding a false rule for 200 years or more) happened in 2 of 360 open tide-cult worlds, against 0 of 180 no-cult worlds. False-rule band-years were lower with the tide cult (0.005 against 0.009). But see the exploratory result below: a rite that cannot die locks in wrong rules in most worlds.

The same verdicts hold in all 12 cells (3 surplus levels x open or secret x must-learn or interest-only).

## Why: the rite dies, the story lives

In almost every pre-registered world the rite was gone early: within 25 to 270 years in the diagnostic runs (seeds 1 and 2, surplus 0.3 and 0.6). That was before any story held a true pair. A rite costs food. Early on nobody holds a rule, so it earns nothing. Bands copy better-fed neighbours, so they drop it. Cult bands in the final 1,000 years: under 0.4 of 40 on average in every cell. The rite was still alive at year 3,000 in about 1% of open tide-cult worlds.

The story outlives the rite. It travels without trust, carriers write their rules into it, and it spreads to nearly everyone. In the open tide arm, 37% of all story slots name a working pair by the end. A story carrier tests the story's pair first, and learns it from a teacher five times faster. So every band refills its forecaster from the story. In the secret arm the story is locked inside initiates and dies with them.

So the pre-registered comparison turned out to test "a story seeded in 3 bands" against nothing, not a living cult.

## Tables

### Rules 1 to 3, primary cell (60 worlds per arm)

| arm | M1 [Wilson 95%] | M2 [95%] | coastal band-years with forecaster |
|---|---|---|---|
| no cult | 1.00 [0.94, 1.00] | 0.736 [0.727, 0.744] | 0.95 |
| contact-only (replay) | 1.00 [0.94, 1.00] | 0.746 [0.739, 0.753] | 0.95 |
| empty cult (replay) | 1.00 [0.94, 1.00] | 0.743 [0.735, 0.751] | 0.95 |
| tide cult | 1.00 [0.94, 1.00] | 1.000 [1.000, 1.000] | 1.00 |
| tide cult, no marks | 1.00 [0.94, 1.00] | 1.000 | 1.00 |

### Threshold grid (open, must-learn, surplus 0.3; 40 worlds per cell; M1)

| bands | contact x0.25 none / contact / tide | x1 none / contact / tide | x4 none / contact / tide |
|---|---|---|---|
| 10 | 0.65 / 0.72 / 0.97 | 0.80 / 0.88 / 1.00 | 0.97 / 1.00 / 1.00 |
| 20 | 0.93 / 0.93 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| 40 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |
| 80 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 | 1.00 / 1.00 / 1.00 |

M2 (band-years with a forecaster) rises with contact for no cult: about 0.45, 0.74, 0.98 at 40 bands. The tide arm is at 0.99 to 1.00 everywhere.

### Robustness to the number of distractor signs (40 worlds)

N_D x0.25 and x4 give the same picture: M1 0.97 to 1.00 in every arm; M2 0.70 to 0.78 without the story, 1.000 with it.

### Exploratory, not pre-registered (designed after seeing results; stopped early, partial)

Band practices fixed so the cult cannot die. Default world, open, must-learn, surplus 0.3.

| arm | worlds | M1 | M2 | wrong-rule lock-in | false-rule band-years |
|---|---|---|---|---|---|
| no cult | 40 | 1.00 | 0.741 | 0.00 | 0.009 |
| story only (no rite, no marks) | 40 | 1.00 | 1.000 | 0.00 | 0.005 |
| tide cult that cannot die | 40 | 1.00 | 1.000 | 0.65 | 0.011 |

The story alone gives the whole M2 gain. A rite that persists adds nothing on M1 or M2, and freezes a wrong rule in 65% of worlds. Conformity is the cause: in rite bands a failing rule is dropped with probability 0.3 instead of 1. The contact, empty, no-marks, secret and hard-world exploratory arms were not run (only 2 contact worlds finished). Treat this table as a lead, not a finding.

## What is built in by assumption

- **The story's two powers.** A carrier tests story pairs first (prob 0.8), and a rule is learned at 0.50 a year instead of 0.10 when the learner's story names it. This 5x unlock is the single most important assumption: it alone produces the whole M2 gain. It is an assumed mechanism, not derived from evidence.
- Story travels without trust and is copied whole with prob 0.5 per encounter. This is why it escapes the cult.
- Rite cost 0.03 food per year, against zero early benefit. This is why the rite dies. A cheaper or prestige-driven rite would last longer.
- Marks raise cross-band trust from 0.4 to 1.0 (Hill et al. 2014 found about 2x more contact, as a correlation). Marks never mattered because the rite died first.
- Fixed population: knowledge raises food, but not numbers.
- All rates in the pre-registration are assumed. N_D = 200 was calibrated so that an isolated band holds a forecast in 24% of years (premise check).

Measured from tide.py: only new moon and full moon with the 8 to 10 h low work (success 0.41 against a 0.25 fallback). Distractor pairs at that hour succeed 0.23 of the time, close enough to fool a short test.

No food value comes from `models/prophet/prophet.py`. Its typed-in pay-off (tier_gain) and its secret-path f0 bug are not used anywhere in P19. Food comes only from tide.py pair probabilities.

## What is fragile

- The main measure is saturated above 10 to 20 bands. The verdicts on rules 1 to 3 are therefore ceiling results. They say a 40-band network with ordinary marriage and visits keeps the forecast somewhere without help. They say little about where the cult might matter.
- The discovery rate decides the ceiling. Pool size moved M2 only a little, but curiosity (0.15 a year) and test length were not swept.
- The rite's early death depends on cost, copy rate and the seed of 3 bands. These were not swept in the pre-registered runs.
- The exploratory runs are partial and post hoc.
- Each run is 3,000 years from a fresh start. A cult seeded after the story already holds true pairs was not tested.
