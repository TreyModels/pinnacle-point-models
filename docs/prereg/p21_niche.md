# P21 pre-registration: a carnivore-baseline null against a constructed niche

Written 12 December 2026, before any production run. This is the model test in section 8.2 of `docs/brainstorm/2026-12-12-mechanism-review.md`. Where the review is more detailed than this file, the review is binding.

Code: `models/niche/p21.py` (model), `models/niche/mc_p21.py` (driver), `models/niche/dig_p21.py` (dig filter), `models/niche/test_p21.py` (unit tests). Analysis: `models/niche/analyze_p21.py`, written after this file and before looking at outcomes; it applies the rules below as written.

## Question

Is there any realistic setting where shared, external scaffolds beat what a wordless, sign-reading forager already does?

## What agents are given (the full list)

Agents are bands. Six bands share one shore. Each band has:

1. **Sign learning.** A rule is (stream, state): "when this stream looks like that tonight, be at the shore L days later". It can hold kept rules and test new ones.
2. **Following.** With probability 0.3 a year a band watches another band. If that band ate better last year, the band tests one of its kept rules next. This is copying by watching. It passes no words.
3. **Blind trips.** 6 shore days a year chosen at random.
4. **Attention.** 3 slots. A kept rule, a candidate under test, a lore item and a story each hold one slot. Traces and conventions hold none.
5. **The streams it can see each night.** The moon's shape (8 states; new moon never seen; thin crescents half the time; cloud hides it with probability 0.15 + 0.35 x (1 - calm)); a decoy 28-day cycle that drifts against the moon (8 states, seen 90%); n_noise noise streams (8 states, change with probability 0.3 a day, seen 90%); and its own last trip ("I went today and the beds were open"), seen only by a band that went.

Agents are not given words, counts, teaching, a season cue, the tide, the value of any rule, or yesterday's tide unless they went.

## World

| Item | Value | Status |
|---|---|---|
| Tide | `models/tide_abm/tide.py` constituents, amplitudes and Doodson arguments; spring low at 9 h; 19-year cycle reused from a random start per world | tide.py [A amplitudes] |
| Shellfish day | a daylight low below -0.75 m between sunrise + 1 h and sunset - 1 h, and a calm sea (tide.py's seasonal calm probabilities, drawn per day) | [A] |
| Shore day pay-off | +2 inland days if the beds are open, -1 if closed (going on a closed day loses the day). Inland days are the zero | [A], the "3x" of earlier models |
| Meeting gain | +g inland days to each band at the shore on a day when 2 or more bands are there. g swept 0, 0.5, 1, 2 | [A] |
| Decision lead time | L swept 1, 3, 7, 14 days: the decision for day d is made on night d - L with what is visible that night | review fix 2 |
| Yesterday's tide | known only to bands that went (the own-trip stream) | review fix 1 |
| Search difficulty | n_noise swept 0, 8, 32, 128: the pool of candidate rules is 8 x (2 + n_noise) + 1, that is 17, 81, 273 or 1,041 | [A] |

Nothing in `models/prophet/prophet.py` is used. There is no typed-in pay-off for a forecast (no `tier_gain`). All shellfish value is earned day by day.

## Learning (same in every arm)

- Each free slot starts a test with probability 0.8 a year. A test lasts one year. The candidate is acted on for half the nights it fires.
- Keep rule: at least 5 trips and the lower 95% bound of the mean pay-off per trip above 0 (normal approximation).
- A kept rule is used on every night it fires. Its running record fades by 0.8 a year; it is dropped when the record falls below 0.
- Which candidate is tested: a story the band holds, then a pointer (from following), then (trace arms, if the band went to the shore last year) a trace drawn at random from those that exist, else a uniform draw from the pool.
- **No arm gets a learning multiplier.** Every arm has the same test rate, trial share, keep rule and slots. A story, a trace or a followed band changes only which candidate is tested. A unit test checks that the trace and decoy arms are the same code and draws when no trace is laid.

## Arms

| Arm | What is added |
|---|---|
| base | Nothing |
| lore | In-head lore, as in P17. Lore about other problems arrives with probability 0.3 a year, value drawn exponential with mean 0.5 V0 (V0 = net yearly value of the best stream rule in that world), lost with probability 0.05 a year. A rule that has worked 5 years is put into a story naming its pair, if a slot allows. A story's remembered value decays by 0.95 a year once the rule is gone, and the story is lost with probability 0.05 a year. Stories and lore take slots and give no learning bonus. A story only makes its pair the next candidate tested |
| trace | External trace. Each successful trip sent by a kept rule lays a trace with probability 0.05 (middens, camp marks). A trace persists (survival exp(-1/1000) a year), is seen by any band that went to the shore last year, and takes no slot. It points to the pair of the rule that sent the band |
| decoy | Same number of traces, laid at the same times, same lifespan, but each points to a pair drawn at random from the whole pool. The main null for the niche arm |
| trace_lore | Secondary arm: trace plus lore. Shows whether traces still help when attention is full |
| moon | Moon convention: "meet at the shore on a named moon day" (a moon state). Costs no slot. Invented with probability 0.1 a year by a band without one; each year with probability 0.3 a band looks at another band and takes its convention if it has none or the other's convention days paid more |
| scrambled | The same convention keyed to the decoy 28-day cycle |

**Slot pricing** (lore arms): fixed (price 0, as in P17) and priced. Priced: a lore item or story worth less than the price of a slot (0.5 V0 a year) is dropped, and a new item worth more replaces the lowest-value lore item when slots are full.

## Schedule of a world

300 years burn-in, a 100-year break, 150 years after the return. During the break nobody can reach the shore (the coast is far): no trips, no tests; each kept rule and convention is lost with probability 0.05 a year; lore goes on; stories decay; traces age.

## Grid and size

Worlds: seed x L {1, 3, 7, 14} x n_noise {0, 8, 32, 128}. Each world runs every arm at every g {0, 0.5, 1, 2}, and the lore arms at both pricings. Seeds are paired: the same seed is the same weather, moon, decoy, noise and arm-level random stream in every arm. Seeds 1 to 100 (1,600 worlds, 57,600 runs), run seed by seed. If time runs out, the analysis uses the seeds complete in every cell.

## Measures

1. **Relight time**: years after the return until half the bands hold a working kept rule. Working = the rule's true precision in that world (share of its firing nights followed by open beds L days later) is 0.40 or more. Censored at 150. The cell statistic is the median over worlds; if more than half are censored it is reported as "more than 150".
2. **Shared-presence days**: days a year with 2 or more bands at the shore, mean over the last 50 burn-in years.
3. **Tide income**: food plus meeting gain per band-year, mean over the 150 years after the return (includes relighting). Lore's own value is outside the tide and is not counted.
4. Pre-break working share, free slots, traces at the return (diagnostics).

Intervals: bootstrap 95% intervals (2,000 resamples over paired worlds) for medians and ratios; Wilson intervals for shares.

## Realistic and high settings (fixed now)

- **Realistic**: all lead times; g in {0, 0.5}; n_noise in {0, 8, 32}; both pricings.
- **High**: g in {1, 2} or n_noise = 128.
- I found no ethnographic number for either. They are my call. The table is reported in full so a reader can redraw the line.

## PASS AND FAIL (copied exactly from the review, section 8.2)

| Result | Verdict |
|---|---|
| External trace relights after a 100-year break in half the time of baseline or less, and decoy trace does not | Niche beats lore. The d'Errico view is supported inside our model |
| External trace no faster than decoy | Traces are stimulus enhancement only. No support |
| Moon convention gives twice the shared-presence days of baseline or more, and the scrambled moon does not | Coordination is the calendar's value |
| Baseline within 25% of the best arm everywhere realistic | **The tide problem needed nothing new.** Drop it as the trigger |
| Gains appear only when the meeting gain or search difficulty is set high | Report as depending on that number. Go and find it in ethnography |

**Reverse check (review, "what would change my mind").** If in-head lore beats external traces once slots are priced and search is hard, then P17's crowding was an artefact and the starting theory's lore ratchet is back in play.

### How the rules are applied (fixed now)

All rules are judged cell by cell (L x g x n_noise, and pricing where it applies), on point estimates, with intervals beside them. Each rule's overall verdict is one of: holds in every realistic cell; holds in some realistic cells; holds only in high cells; holds nowhere.

- **Niche rule.** A cell passes if median relight(trace) <= 0.5 x median relight(base) and median relight(decoy) > 0.5 x median relight(base). Censored medians count as 150. Cells where fewer than half the base worlds had a working rule before the break are reported but not judged (nothing to relight).
- **Stimulus rule.** A cell shows "no faster" if the 95% interval of the ratio median relight(trace) / median relight(decoy) reaches 1 or more. Overall "stimulus only" if this holds in every judged cell.
- **Coordination rule.** A cell passes if shared days(moon) >= 2 x shared days(base) and shared days(scrambled) < 2 x shared days(base).
- **Whole-theory rule.** In every realistic cell, tide income(base) >= 0.75 x the highest tide income of any arm (any pricing). If base income is at or below 0 the cell is judged on the difference: best minus base <= 0.25 x |best|.
- **Parameter rule.** If the niche, coordination or "best arm beats base by more than 25%" results hold only in high cells, report them as depending on g or n_noise.
- **Reverse check.** In priced cells with n_noise in {32, 128}: lore beats trace if median relight(lore) < median relight(trace) and the 95% interval of the ratio lies below 1. "Back in play" if that holds in most (more than half) of these cells.
- **Dig filter.** Each arm's mean trips per band-year in the 60 years after the return and its steady level (g = 0, fixed pricing, pooled over L, per n_noise) feed `dig_p21.py`: a 60,000-year site in 50-year units; coast near and far in alternating episodes (exponential, means 4,000 and 2,000 years); a sampled layer holds shell with probability 1 - exp(-trips / 10); layers per site 10, 20, 50, 100; a gap is 5,000+ years with no positive sampled layer; 400 sites per arm, same episodes and layer draws in every arm. A digger "could tell" an arm from base if the AUC of its gap count or positive-layer share against base is above 0.6 or below 0.4.

## My calls (gaps filled without asking)

Every number above that the review did not give: six bands on one shore; 3 slots; the test rate, trial share and keep rule; following probability; 6 blind trips; the stream set (copied from P20); the trace laying rate and lifespan; lore arrival, value and loss; story timing; the convention's invention and copying rates; the slot price; the working-rule cut-off 0.40; the realistic line; the dig filter's episode lengths and detection curve.

**The most generous assumption** is that a trace points to the pair of the rule that sent the band, so a trace carries the same content as a story. A real midden says "people ate shellfish here" and holds no moon date. If the generous trace fails, a real one fails too. If it passes, the result is an upper bound.

## Smoke runs before this file was committed (disclosed)

- World properties for seed 1 (L = 3, n_noise = 8), printed to check the tide: base rate of open beds 0.28; best moon state precision 0.51; own-trip sign 0.36; V0 16.3. No arm outputs were printed.
- One base-arm run of 550 years for timing (0.27 s). Outputs not printed.
- Two full world tasks (36 runs each) for timing: 10.6 s and 9.8 s. Only run counts and times were printed.
- Unit tests, which run each arm for 70 years and compare trace with decoy and moon with scrambled when nothing is laid or invented.
