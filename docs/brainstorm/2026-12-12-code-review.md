# Review of the Pinnacle Point models (12 December 2026)

Scope: `main` and the local branch `p16-medium`, the two notes in `docs/brainstorm/`, and the site in `site/`.
Read-only. Nothing was edited except this file.

## What I did

- Read `tide.py`, `prov.py`, `prophet.py`, `res.py`, all P7 to P16 drivers, `medium.py`, `medium_tide.py`, the tests, `build_data.py`, the results files, the assumptions file and the English site. I only spot-checked the Chinese site, the tech-tree models (`tree*.py`) and `earlier/`.
- Ran the 17 unit tests. All pass.
- Reran seven single worlds and compared them with the stored JSON: three P9 worlds, three P16 worlds, one P10 draw. All seven match to the last digit.
- Recomputed every table in `RESULTS_p16.md` from `p16_stage1.json` and `p16_checks.json`. The printed numbers match.
- Scored the P16 target rule directly under different moon-reading errors (a two-minute check, described in finding 2).
- Searched every commit on every branch, and the three tracked archives, for private paths, hosts, addresses and tokens.

So the code reproduces its own numbers. The problems below are about what the numbers mean.

---

## Findings, most serious first

### 1. In P7 to P15 the prophet's food value is typed in, and P16's own tide scoring says it is two to four times too high

**Where.** `models/prophet/prophet.py` lines 37 to 45 (`tier_gain`). `models/prophet/res.py` lines 17 to 19. Data in `models/prophet/daily_gain.json`.

**What is wrong.** A person who holds all four pieces is paid 90% of the `perfect` strategy. Three pieces pay 50% of it. `perfect` is an oracle that knows today's tide exactly. No rule that a person could hold is ever scored. The one calendar the code does build from moon days (`learned` in `prov.py`) is worth this, one hour inland, as a share of a day's food:

| Return | watch the water | repeat yesterday | moon-day table | oracle |
|---|---|---|---|---|
| 3x | 0.000 | 0.001 | **-0.001** | 0.038 |
| 4.5x | 0.027 | 0.042 | **0.028** | 0.099 |

The moon-day table loses food at 3x. At 4.5x it is worse than repeating yesterday. Line 42 also has no `max`: a person who learns the moon count is switched from `yesterday` to `learned`, so at 4.5x the first piece of the calendar lowers their forecast.

P16 then fitted the best five-number rule on the same tides. It earns 0.014 at 3x and 0.060 at 4.5x. The P7 to P15 prophet earns 0.034 and 0.091. With a one-day error in reading the moon, the best rule earns 0.008 and 0.040. At 4.5x that is below repeating yesterday (0.042).

**Why it matters.** Every food and band-size gain in P7 to P15 is an oracle gain. That covers "band food +8.7%" in P9, "about one person per band" in P14, the refuge effect in P15, and site charts 2 and 7 to 13. Scaled to what P16 says a real rule can earn, the 3x gains shrink to between a quarter and two fifths. The story "a forecaster is proved right by events" (site line 146) is not what the code does. Standing is assigned from the pieces held.

**Fix.** Replace `tier_gain` with scored rules, as P16 began to do. Until then, say on the site and in the README that P7 to P15 pay the forecaster as a near-oracle, and show the P16 figure beside it. Add `max(learned, yesterday, live)` at line 42 or explain why not.

### 2. The P16 headline (talk 45%, counting 98%) is one typed-in formula meeting one threshold

**Where.** `models/prophet/medium.py` lines 30 to 33 (`use_sd`), 87 to 91 (the one-half line), 118 to 121 (own correction).

**What is wrong.**

- Counting cuts the moon-reading error from 1.0 day to 0.54 day through an assumed formula. Nothing else about counting matters much. The rival arm "counting for teaching only" scores 51%, against 45% for talk.
- I scored the exact target rule, with no teaching at all. At one hour and 3x it earns 58% of the target with a 1.0 day error and 90% with 0.54. A "working forecaster" is anyone at or above 50%. So talk sits on the line and counting sits well above it. The spread across 12 seeds is 0.44 to 0.45, which shows the result is arithmetic and not a social outcome.
- The medium barely affects what people know. Each year every holder moves 10% towards a fresh noisy reading of the **true** value (line 121). The mean error in the centre is 0.36 day for talk, 0.29 for counting and 0.27 for proof. The last figure is exactly the noise floor of the own-correction rule. Lessons only fill empty slots, so a coarse lesson is overwritten within a few years.
- The food at stake is tiny. Band gain at 3x: body 0.001, talk 0.007, counting 0.012, proof 0.012. Band size: 17.2 to 17.5 for every medium. At 4.5x the gain is 0.042 for body and for talk, which is the pay of repeating yesterday. So at 4.5x "66% of years led by a working forecaster" (talk) describes leaders whose calendar is switched off. Lines 87 to 91 do not check that the calendar is in use.
- The spec rejected "type in an accuracy per medium" as "the free-windfall mistake again". `use_sd` is an accuracy per medium.

**Why it matters.** "A tiny step with a massive effect" is not shown. What is shown is that halving the error in reading the moon moves a rule across a line we drew. `RESULTS_p16.md` says part of this under Limits, but the tables lead with the forecaster share.

**Fix.** Report band food and the continuous share first. Drop or sweep the one-half line (0.3 to 0.8). Make counting earn its accuracy inside the model: agents take nightly looks, keep a running count, and slip. Make own correction depend on trips actually made and on pay-offs, not on a direct view of the true number.

### 3. The P16 control ("counting and marks do not help with animals: PASS") cannot fail

**Where.** `models/prophet/medium.py` lines 62 to 65 and 53 to 54. `results/RESULTS_p16.md` line 45.

**What is wrong.** The animal pay-off ignores `sd`. The only route by which counting helped with tides is not connected to the animal skill. The animal worlds are also at the ceiling: body alone scores 100% at every tolerance. The animal skill differs from the tide skill in three more ways that are not about content: no prerequisites, no defaults, and part-knowledge pays in proportion.

**Why it matters.** Question 4 was the check against "we built the answer in". It passes by construction. The follow-up `herd_hard` shows talk rescuing animals from 0% to 100%, so a medium can matter for animals when discovery is rare.

**Fix.** Mark question 4 as not tested. Build a control with the same structure as the tide task (same discovery rates, same prerequisites, a use-time error that counting could reduce) but with no periodic number in it.

### 4. P16 gives agents the concept, the true value, a social multiplier and a decisive default

**Where.** `models/prophet/medium.py` lines 13, 15, 45 (`demo=5.0`), 117 to 121.

- Discovery is `Q = truth + noise` (line 118). The five slots already exist. Agents never search. This is the known "blur, not discovery" problem, and it is deeper than the "days after full moon" framing: the right value arrives in one draw.
- `demo=5.0` multiplies discovery beside a holder, at every rung including the body. It is a typed-in social-learning multiplier of the same kind as P8's lore. It was never swept.
- `DEFAULT = [0, 3.7, 12, 0, 0]` (line 15) is not in the plan, although the file header says every `[A]` number was fixed there. It decides what part-knowledge is worth. A person who knows only the centre leaves at noon with a 3.7 day window and loses 17% of a day's food, so the calendar is dropped. With a default of "leave at 8, window 2 days" the same person earns 0.032 at 4.5x, more than watching the water. The body-only result (0% and 4%) depends on this number.
- Discovery rates of 0.002 for half-width and season were carried over from P7. `RESULTS_p16.md` check 1 already admits the body-to-talk gap is mostly this assumption. Good. The same care is needed for `DEFAULT` and `demo`.

**Fix.** List `DEFAULT`, `demo`, the 0.5 floor on half-width (line 122) and the age limits in the plan table. Sweep `demo` (1, 2, 5, 10) and two other defaults.

### 5. "Strong deference entrenches bad leaders" is partly arithmetic

**Where.** `models/prophet/prophet.py` line 72. Sweep in `mc_prophet.py` line 9 (`delta` 0 to 0.08). Site line 75.

**What is wrong.** `delta` is in absolute food units. At 3x the largest possible gap between a full forecaster and a know-nothing is 0.034. So `delta = 0.05` means no rival can ever win at 3x, whatever they know. `delta = 0.02` is 60% of the whole gap. The site calls 0.02 "a slightly better rival wins".

**Why it matters.** The P9 "trap" at 3x and the "entrenched" regime in P10 are set by the ratio of `delta` to the calendar's value, which finding 1 says is overstated.

**Fix.** Express `delta` as a share of the gain of a full forecaster. Rerun the 3x arms.

### 6. The adolescence link in the chain is stronger than the runs support

**Where.** `results/RESULTS_p11.md` and `RESULTS_p12.md`, first table in each. Site lines 174 and the closing chain. README lines 35 to 36.

**What is wrong.**

- The direct test was the evolving window. In all 16 cells the evolved window is the same with and without a learnable calendar (every interval spans zero). It settles near 7 years, below the claimed 10-year threshold. The site shows only the fixed-window comparison and never mentions this null.
- The "10-year threshold" appears only at copy fidelity 10%. At 5% forecasting stays at or below 5% of years for every window. The threshold is the product of an assumed copy rate and the number of years, not a property of the calendar.
- The evolve design is also weak: 10 bands, a mutation of 1.5 years every 25 years, copying with probability one half (`prophet.py` lines 184 to 188). Drift may swamp selection. So the null is underpowered as well as unreported.
- "A cooperative nest is the predicted missing piece" is the author's inference. No run predicts it.

**Fix.** Put the evolved-window table on the site. State the fidelity condition in the short answer. Call the nest a conjecture.

### 7. Site charts pick favourable cells, and P14 and P15 sit on a chosen break-even value

**Where.** `scripts/build_data.py` lines 124, 279 and 284. `models/prophet/mc_inland.py` line 10. `mc_shock.py` line 11.

- Chart 2 uses the cell `I = 1.00, sd = 0.0`. Its gain (+0.95 people) is the largest of the six 3x cells. The others are +0.44 to +0.65. README line 18 says "about one person".
- "Only if the band has a tide calendar" depends on `q_shore = 0.10`, hard-coded in both drivers. Camping on the shore earns 0.085 a day by just watching the water. A 10% camping cost cancels it almost exactly. P13 showed that at 5% bands without a calendar camp on the shore 73% of the time. So the P14 conclusion is a statement about one unmeasured number set at its break-even point.
- Chart 13 drops the rare-shock schedule. There, the calendar arm has 9% fewer die-outs in one cell and 19% more in another. Die-out counts are means of 8 seeds, some under 4, with no intervals. The no-shock rows (1.25, 1.12, 1.25) show the size of the noise.

**Fix.** Show all six cells, or the median cell. Add `q_shore` 0.05 and 0.15 to P14 and P15. Add intervals to P15 and show all schedules.

### 8. "Hidalgo: knowledge split across people" is not what the prophet model does

**Where.** README lines 26 to 27. Site lines 130 to 137. `prophet.py` lines 37 to 45 and 82.

A band gains only when one head holds the pieces. Pieces held by different people never combine. That is rare knowledge, not distributed knowledge. The low share of full holders (the site's evidence) follows from the assumed discovery and copy rates. The verdict "both" rests on the nets result for Henrich and on a label for Hidalgo.

**Fix.** Either let pieces combine across people at a cost, and test it, or drop the Hidalgo claim for the tide calendar.

### 9. Lore and ritual: the site reports an input as a finding

**Where.** `prophet.py` lines 28 and 133 to 135. Site line 153. README lines 31 to 32.

Lore multiplies every discovery rate by `1 + 5L`. The site says bands with lore "rediscover the calendar 2 to 5 times more often". That is the multiplier coming back out. The note under the chart says how lore fades but not that the boost was typed in. Open ritual doubles copy fidelity by assumption (`rit_mult = 2.0`); `RESULTS_p7.md` says so, the README's layer list does not. README line 7 says "nothing that we report as a finding was written into the model as a starting advantage". Findings 1, 5 and this one are counter-examples.

**Fix.** Label both as assumptions on the site. Soften README line 7.

### 10. Bug: in P8 to P10 a secret rite cancels the open ritual's benefit but keeps its cost

**Where.** `prophet.py` line 174 uses `f0`. Lines 163 and 179 use `f`.

When `secret` and `ritual` are both on (about a quarter of P10 draws), non-initiates learn at the base rate, yet the band still pays `c_rit`. The lifelong-learning branch (line 163) does it the other way. This biases the P10 correlations for `ritual` and `secret`.

**Fix.** Use `f` at line 174, or state the rule, then rerun P10.

### 11. P10 "master variable" is weaker than it sounds

**Where.** `mc_prophet.py` lines 8 to 11 and 62 to 64. Site line 165.

- A rank correlation depends on the range sampled. Fidelity spans a factor of 10.
- `lam`, `lore_decay` and `mix` do nothing when `lore` is off. `n_init` does nothing when `secret` is off. Their correlations are computed over all draws, so they are diluted by about half.
- Fidelity is the chance that a lesson works. "Lessons that work better spread knowledge" is close to a tautology. P16 was started for this reason, and P16 has no result yet that replaces it.

**Fix.** Report conditional correlations. Add a variance-based measure. Say plainly that fidelity is an input.

### 12. Every world shares one sea, one run of weather and one fitted target

**Where.** `medium_tide.py` lines 49 to 50 (weather seeds 1 and 99) and 37 (`_fit` seed 0). `medium.py` line 53 (animal truth, seed 7). `prov.py` weather seed 1 feeds `daily_gain.json` for all of P7 to P15.

Seeds vary the people only. Nine tide years and one weather draw stand for the environment. "12 seeds" therefore understates uncertainty. The P16 target at 3x also sits on the edge of the search box (half-width 0.64 against a floor of 0.5, season 1.87 against a cap of 2), so the box helps define "the best rule".

**Fix.** Draw weather per world, or run at least five weather draws and report the spread. Widen the box and confirm the fit with a second seed.

### 13. Other P16 issues

- `bits()` (lines 35 to 43): the proof ceiling is set by an arbitrary grain (0.1 day, 0.01 hour). "Counting reaches the ceiling with 40% of its information" and the question 1 ratios change if that grain changes.
- Mark upkeep is 1% of food (line 84). The whole calendar is worth 1.4% at 3x. Bands with marks end with a gain of 0.002, the same as bands with no calendar. With rare lessons their gain is negative. The results file does not say this.
- A record is never updated by its own maker (line 103, `maker[b] != ids[l]`), and never corrected.
- The `own` sensitivity runs (3% and 30%) were made and are not reported. They matter: talk falls from 45% to 13% at 3%, and proof falls from 99% to 78% at 30%. So "proof" is not a ceiling in this model. Its exact value is degraded by the holder's own noisy correction.
- "Watching the water" at a half-hour walk is a free, instant report (`prov.py` lines 9 and 86 to 89). That assumption is why the calendar is "needed only at one hour". The brainstorm note builds on this result (section 1, "leaving the sea").
- The plan promised ranges across seeds. The results file has none. No script turns the JSON into the tables. `mc_medium_check.py` line 12 writes to a path relative to the working directory.
- The spec's "repetition in a rite catches some slips" for counting is not implemented. The promised "perfect tide tables" line is not shown.

### 14. `tide.py` (the early T-series)

- Line 181: the recorded share holding a map includes people in the middle of a trial. The share correlates 0.75 with the trial rate. "Rarely held by more than 1% of adults" partly measures random trying. The mid-trial fix was applied to the origin counters only.
- Line 136: a failed trial decays memory at `lam` for everyone, ignoring the slower forgetting that ritual is supposed to give.
- Lines 180 to 185: the efficiency figure uses adult and band masks from before that year's migration and deaths.
- Line 21: amplitudes are assumed (M2 0.72, S2 0.38). The values used later in `prov.py` are 0.588 and 0.298, about 20% smaller. With the same -0.75 m bed level the early model exposes the beds far more often. Claim S3 and section 10 of the assumptions file ("single cues worthless; moon plus hour pay 0.45 to 0.53") rest on the early amplitudes.
- `mc.py` line 38 prints the frame values of the first draw under the heading "default world".
- "Ritual adds about 2 points": better in 51 draws and worse in 41 of 100, with the mean driven by a few draws. That is weak.
- The astronomy itself looks right. The arguments for all eight constituents are consistent, the local-time and Greenwich handling in `prov.py` is correct, daylight has the right sign for the southern hemisphere, and the moon phase used for scoring matches the one driving the tide. Nodal corrections are left out, which is acceptable here.

### 15. Smaller code points

- `prov.py` line 82: `perfect` searches leave times on a 15-minute grid. At the shore it earns less than `live` (0.082 against 0.085), so it is not an upper bound. P16 patches this (`medium_tide.py` line 59). P7 to P15 use the unpatched value.
- `prov.py` lines 3 and 24: the Mossel Bay constants are cited as "Rautenbach et al. station table" with no year or title, and as received via an outside review. The site labels them Measured. I could not confirm the source in a quick search.
- No script in the repository writes `daily_gain.json` or `daily_res.json`. The README says they are "exported from prov.py".
- `prophet.py` line 135: discovery does not depend on whether the band ever goes to the shore.

---

## Claims against evidence

**Site**

- Line 31 (English) and line 31 (Chinese): "Only the peak has been measured." A mean has been measured, see housekeeping item 1. The real unknown is the inland rate it is divided by. `research/residence_research.md` line 28 says no kcal/h figure for geophytes was found. So "1.5x", "3x" and "4.5x" all rest on an unsourced inland rate of about 1,000 kcal/h.
- Line 101: "3x matches the measured peak return." The best-case figures (about 3,400 for men) are the authors' projections. Line 206 gives a different peak (4,500).
- Line 40: signs of modern behaviour "keep disappearing". The brainstorm note cites the excavators' own view that small samples best explain the flicker. The site states the flicker as fact.
- Line 212 links camping cost and shock size to `ASSUMPTIONS_for_review.md`. That file contains neither.

**`results/ASSUMPTIONS_for_review.md`**

- The file stops at the B-series. It lists none of the P7 to P16 assumptions: the oracle shares, copy fidelity, lore, deference, tribute, camping cost, shocks. Line 171 still says "No shocks". The README and site present it as the list of all assumptions.
- S2: marked [E] for "using them well needs a moon-plus-hour calendar". The project's own P1, P2 and P16 results say the calendar is worth about 1% to 2% of food and that watching or repeating yesterday often beats it. This should be [H].
- S3: "no single cue pays on its own" is a result of the early amplitudes. On the measured constants, repeating yesterday is a single cue and it pays.
- S9 and S10: marked [E]. Hidalgo is a concept, and Henrich's model is disputed (the literature note lists Vaesen and others). Mark both as contested.
- S12, S16, S18: the figures (hit rates doubled to tripled, 40 years at Mandrin, 0.175 °C) carry [E] with short citations. I could not check them. Each needs a page reference.
- Section 10 repeats "ritual adds about 2 points" without the sign-test result.

**Brainstorm notes.** Where they touch the code they are right: the P8 multiplier, marks costing a lesson, P16 handing over the rule, proof pulling ahead when lessons are rare. One caution: "a calendar is worth having only an hour from the shore" depends on the free report in finding 13.

---

## Missing pieces

**Tests that should exist**

- Any test at all for `prophet.py`, `prov.py`, `tide.py`, `res.py` and `build_data.py`.
- Tide checks: spring lows fall one to two days after new and full moon; daylight is longest in December; predicted levels match a published tide table for a few dates.
- `prov.py`: `perfect` is never below any other strategy.
- `transmit`: slip size and rate, the `1s` rule, behaviour with missing values.
- Marks: a record is written, read, lost and (for `3b`) destroyed with its maker.
- Three current tests cannot fail. `refound_marks_blank` sets the record blank and then checks that it is blank (`medium.py` line 149). `test_nothing_beats_perfect` compares against a `perfect` that is defined as the maximum (`medium_tide.py` line 59). `test_floor_passes_no_numbers` checks two counters, while the body rung does pass knowledge through `demo`.

**Sensitivity never run**

- P7 to P15: the oracle shares 0.9 and 0.5; the bed level and stay length in the food tables; weather seed; tribute against the size of the gain.
- P16: `demo`, `DEFAULT`, the one-half line, slip rate, mark cost and loss, `k_teach`, band number and size, the proof grain, the leave-time grid.
- P13 to P15: camping cost in P14 and P15.
- P10: no check that results are stable to the sampled ranges.

**Nulls never tried**

- A scrambled moon or a decoy 28-day cycle, to show agents use the moon and not a count.
- A world where the calendar pays nothing, to measure how much "forecaster share" appears by chance.
- Lore that attaches to a false belief.
- Marks with meaningless content but the same cost and reading rules.
- Equal meetings without ritual content, for the ritual arms.

**Other gaps**

- No model lets a learner find which cue matters. All of them hand over the cue list.
- No walking distance for the shore at 164,000 years ago, although P16 turns on it.
- No analysis script or seed ranges for P16.
- No check that the losses in the record are real after allowing for how much has been dug.

---

## Housekeeping

**1. Where 1,492 kcal/h comes from: the files disagree in five places.**

| Says De Vynck et al. 2016 (Cape mean) | Says Meriam reef flat, Torres Strait |
|---|---|
| `README.md` lines 16 and 50 | `results/RESULTS_p6.md` line 15 ("was Meriam reef flat ... not De Vynck ... no mean") |
| `models/provisioning/prov.py` lines 5 to 6 | `research/beach_menu_research.md` line 10 ("1,492 +/- 173") |
| `research/residence_research.md` lines 10 and 27 | |
| `docs/STORYBOARD.md` line 16 | |

The site sits on the fence: `site/index.html` line 209 says the notes disagree, line 217 calls it a wrong turn, and lines 31 and 206 follow the Meriam side by saying only a peak was measured. The Chinese page has the same text at the same lines.

A search summary of the De Vynck et al. 2016 abstract (J. Hum. Evol. 92: 101 to 115) gives an overall mean of 1,492 kcal/h over 41 days, with projected best cases of about 3,400 (men) and 1,900 (women). I did not read the abstract itself, so check it before citing. If it holds, the README is right, `RESULTS_p6.md` line 15 and the "+/- 173" Meriam entry are wrong, and site lines 31, 101 and 206 need rewriting.

**2. Informal references.** Internal names and paths in earlier public files were listed here; they were removed from `main` in commit 4304fb5.

**3. Paths, hosts, addresses and tokens.**

- No `/Users/` path in any tracked file on any commit of `main`, `origin/main`, `origin/gh-pages` or `p16-medium`. The only hit is the README's own note at line 97 describing the clean-up.
- No IP addresses, hostnames, keys or tokens in any commit or in the three archives.
- Commit author and committer are GitHub no-reply addresses on all 28 commits. Archive entries are owned by `root`.
- `main` and `origin/main` are the same commit. `p16-medium` adds 11 files, none with private content.
- `docs/brainstorm/` is untracked. It contains nothing private that I saw, but it names working papers and files "on disk".
