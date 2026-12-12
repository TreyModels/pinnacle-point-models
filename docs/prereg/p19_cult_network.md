# P19 pre-registration: a cult between bands, and tide knowledge in a network

Written 12 Dec 2026, before any experimental run. Code: `models/cult_network/cult.py` (model), `test_cult.py` (tests),
`run_p19.py` (runner, written after this file but before any run). Only timing runs (300 model years, outcomes not
used) and unit tests were run before this file was committed.

Labels: **[M]** measured from `tide.py`; **[A]** assumed, no source; **[E]** evidence cited in the brief.

## Question

A band of about 25 is too small to keep rare knowledge. Can a cult that lives between bands keep a moon-tide forecast
alive across a network of about 40 bands? Or does plain contact do the work, with the cult as decoration?

## Design rule carried from P16

Nobody is given the concept "days after full moon". People search over many candidate sign-result pairs, most false,
with limited attention, and test them on their own shore trips. Nothing has a typed-in food value. Food comes only from
rules people hold, through the tide physics.

## Environment

| Item | Value | Label |
|---|---|---|
| Tide, daylight, calm sea | `tide.tide_table()` x `tide.CALM`, default exposure -0.75 m, spring low 9 h | [M] given the [A] inputs listed in ASSUMPTIONS_for_review.md section 3 |
| Signs | 4 moon quarters, 6 two-month seasons, N_D distractor signs (no link to the sea) | [A] |
| Results | 6 two-hour daylight slots from 6:00 | [A] |
| Pair value p(s,t) | mean success over days with that sign at that slot | [M] |
| Distractor value | equal to the all-days base rate at that slot; present 1 day in 4 | [M] base rate; [A] frequency |
| Inland fallback r_in | 0.25 per trip | [A] |
| Working pair | p(s,t) - r_in >= 0.10. From tide.py this is exactly new moon and full moon with the 8 to 10 h slot (p about 0.41) | [M] |
| N_D | set by calibration below; robustness at x0.25 and x4 | [A] |

## People and search

| Item | Value | Label |
|---|---|---|
| Bands | 40 x 25 = 1,000 people; 16 coastal bands in a row, 24 inland in two rows behind | [A] |
| Neighbour | band within distance 1.6 grid units | [A] |
| Shore access | coastal 1.0, inland 0.3 (scales trips and food value) | [A] |
| Demography | fixed population; adult death 0.03/yr, child 0.01/yr, max age 70; replaced by a birth in the same band | [A] |
| Adult | age 15+; learning window 10 to 19 | [A] |
| Attention | 3 rule slots; one test at a time, only with a free slot | [A] |
| Start a test | 0.15/yr per adult with free attention | [A] |
| Candidate choice | random pair from the pool; a story carrier picks an untested story pair with prob 0.8 | [A] |
| Test | 4 years; Poisson(6 x access) trials/yr; accept if posterior mean (Beta(1,1)) >= r_in + 0.10 | [A] |
| Checking held rules | Poisson(6 x access) uses/yr, tallies decay 0.9/yr; drop if posterior mean < r_in after >= 5 effective trials | [A] |
| Forgetting a rule | 0.02/yr coastal, 0.04/yr inland | [A] |
| Food per band | 1 + sigma x (mean over adults of access x rule gain / gain of both working pairs) - rite cost. False rules give negative gain | [M] gains; [A] form |
| Teaching youths | teacher chosen in band by observed payoff (weight exp(3 x gain + noise sd 0.1)) | [A] |
| Rule transfer | 0.10/yr per rule (plain); 0.50 if the learner's story names that pair (unlock); adults learn at 0.5 x | [A] |
| Marriage | adults swap to a neighbour band at 0.02/yr x contact multiplier | [A] |
| Visits | each neighbour pair meets with prob 0.2/yr x contact multiplier; 5 encounters each way | [A] |

## Cult parts

| Part | Mechanics | Label |
|---|---|---|
| Marks | band practice. Cross-band teaching at full rate only if both bands carry marks; else trust T0 = 0.4. Within band trust = 1. Basis: Hill et al. 2014, ritual ties raised contact about 2x or more [E]; 1/0.4 = 2.5x is [A] |
| Rite | band practice. Rite bands within 3.2 units of each other meet each year (connected groups); each adult has 2 encounters with people of other bands. Forgetting x0.5. Conformity: a failing rule is dropped with prob 0.3 instead of 1. Must-learn assignment (below). Cost 0.03 food/yr | [A] |
| Story | individual; 4 pair slots; copied whole with prob 0.5 per encounter, without trust; slot fidelity 0.95 (else a random pair); slot loss 0.005/yr. Tide cult: a carrier writes one of their held rules into a random slot at 0.10/yr (true or false). Empty cult: slots hold meaningless tokens that are never testable and never unlock | [A] |
| Lore | the held rules; needs a living teacher | [A] |
| Must-learn | in a rite band every youth is assigned to the band adult holding the most rules | [A] |
| Interest-only | as must-learn with prob 0.3/yr, else payoff-biased choice | [A] |
| Secret | lore and story pass from an initiate only to another initiate. Initiation at 15 in a rite band with prob 0.4, only if band food >= 1.05 (Hayden: surplus [E] as argument; numbers [A]). Initiate-to-initiate unlock 0.65 and forgetting x0.25 total (Whitehouse imagistic rites [E] as argument; numbers [A]). Marks trust needs both people initiated | [A] |
| Spread of band practices | each band at 0.1/yr compares with a random neighbour; if the neighbour's food (noise sd 0.02) is higher, copies each differing practice (rite, marks) with prob 0.5 (adopting or dropping). Loss 0.002/yr each; gain 0.0002/yr if a neighbour has it | [A] |
| Seed | rite + marks + story (random pairs) in 3 random coastal bands at year 0 | [A] |

## Arms

- **none**: no cult, no gatherings.
- **contact**: replays the band-by-band rite schedule of the paired tide-cult world (same seed, same switches). Same gatherings, same cost. No marks, no story, no conformity, no must-learn, no rite memory.
- **empty**: replays the same schedule. Same marks, gatherings, cost, conformity, must-learn, rite memory. Story is meaningless.
- **empty_endog**: empty cult with its own spread (secondary).
- **tide**: tide cult with its own spread.
- **tide_nomarks**: tide cult, marks never exist (rule 3).

Switches: open vs secret; must-learn vs interest-only. Surplus sigma in {0.1, 0.3, 0.6}.
Primary cell: open, must-learn, sigma = 0.3, 40 bands, contact multiplier 1.

The replay design gives the controls the tide cult's spread for free. This is conservative for the cult.

## Calibration of N_D (premise check, done once before the main runs)

Isolated single coastal band of 25, no cult, no contact, 3,000 years, 20 worlds per value. N_D is the smallest value in
{50, 100, 200, 400, 800, 1600, 3200} at which the band holds a working forecast in at most 30% of years (mean over
worlds). This makes the brief's premise ("a single band is too small") true in the model. Only the "none" arm is used.
If no value meets it, use 3200 and say so.

## Measures

All over the final 1,000 of 3,000 years.

- **Main measure (M1)**: share of worlds in which some living adult holds a working pair in at least 90% of the final 1,000 years. Also reported: held in any year, and mean share of years held.
- **Co-primary (M2)**: share of band-years with a forecaster (adult holding a working pair) in the band.
- Wrong rules: share of band-years in which at least 25% of adults hold a false rule (p < r_in); share of worlds with a band at that level for 200 or more consecutive years (lock-in).
- Hollow cult: share of cult band-years with rite and story but no forecaster.

## Runs

- Main grid: 3 sigma x 4 switch combinations x {tide, contact, empty, empty_endog, tide_nomarks}, plus none per sigma. 60 worlds per cell.
- Threshold grid (open, must-learn, sigma 0.3): bands {10, 20, 40, 80} x contact multiplier {0.25, 1, 4} for none, tide and contact. 40 worlds per cell.
- Robustness: N_D x0.25 and x4 for none, contact, empty, tide in the primary cell. 40 worlds per cell.
- Seeds 1..n for every cell; paired seeds across arms.
- Intervals: Wilson 95% for shares; bootstrap 95% (2,000 resamples of worlds) for ratios.

## Pass and fail rules (as given in the brief)

Main measure: share of 3,000-year runs in which a working forecast is held somewhere in the network in the final 1,000 years (M1 above), and the share of band-years with a forecaster available (M2).

1. **Content**: tide cult beats BOTH contact-only and empty cult by at least 1.5 times on the main measure, or the cult adds nothing beyond contact and conformity. Applied to M1 in the primary cell; M2 ratios reported beside it. If a control's M1 is 0 and the tide cult's is above 0, the ratio counts as passing. If both are 0, fail.
2. **Kill rule**: if contact-only comes within 20 percent of the tide cult (contact M1 >= 0.8 x tide M1), report the cult as decoration.
3. **Marks**: removing marks from the tide cult cuts the main measure by at least 25 percent (tide_nomarks M1 <= 0.75 x tide M1), or marks do not matter.
4. **Secrecy**: report whether secret beats open (M1 difference, 95% interval excluding 0), at each sigma, and whether secret only works when surplus is high (beats open at sigma 0.6 but not at 0.1).
5. **Threshold**: report whether there is a network size or contact rate above which knowledge stops leaking, and whether the cult moves it. Operational: the smallest swept band count (at each contact level) and the smallest contact level (at each band count) at which M1 >= 0.8. The cult "moves it" if the tide arm reaches that line at a smaller value than none and contact.
6. **Cost**: report how often cults lock in a wrong rule, versus no cult (lock-in share and false band-year share, tide and empty vs none).

Rules 1 to 3 are also reported for the other 11 sigma x switch cells as robustness, without changing the verdict.

## What would change after results

Nothing above. Any later analysis goes in a dated section headed "changed after seeing results".

## Changed after seeing results (12 Dec 2026)

The rules above are unchanged and the verdicts in RESULTS_p19.md use them as written. Added after seeing results:

1. A diagnostic run showed the rite dies in every world within about 25 to 270 years, before any story holds a true pair. The pre-registered arms therefore mostly compare "a story seeded in three bands" against nothing. A switch `seed_rite` (default on, so pre-registered runs are unaffected) was added to make a story-only arm.
2. Exploratory runs (`explore_p19.py`, results/p19_explore.jsonl) hold band practices fixed (no copying, no loss) so the cult cannot die, and compare it with contact-only and empty-cult replays, a story-only arm and no cult. Worlds: the default world, the default world with 8 seed bands, and a "hard" world (10 bands, contact x0.25, N_D x4) chosen after seeing the threshold grid because it is the only swept setting where plain contact does not saturate the main measure. These are not used for verdicts.
3. Analysis: Wilson interval bounds are clipped to [0, 1] (cosmetic).
4. A note arrived from a parent session warning against reusing `models/prophet/prophet.py`'s typed-in pay-off. P19 never used that code; food comes only from tide.py pair probabilities. No change made.
