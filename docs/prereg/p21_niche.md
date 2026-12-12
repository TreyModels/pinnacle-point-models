# P21 pre-registration: a carnivore-baseline null against a constructed niche

Written 12 December 2026, before any production run. This is the model test of section 8.2 of
`docs/brainstorm/2026-12-12-mechanism-review.md`. Code: `models/niche/p21.py` (model), `models/niche/mc_p21.py`
(driver), `models/niche/test_p21.py` (unit tests), `models/niche/analyze_p21.py` (analysis, written after this file
and before any outcome is read). Smoke runs made before this file are listed at the end.

## Question

Is there any realistic setting where shared, external scaffolds beat what a wordless, sign-reading forager already does?

## What agents are given (the complete list)

| Given | Detail |
|---|---|
| Sign learning (the carnivore baseline) | Each adult can test one candidate cue per free attention slot per year: "when sign s looks like k tonight, the shore pays L days from now". A test acts on the cue's firing days for a year and keeps the cue if the lower 95% bound of its success rate (Beta(1+s, 1+f), normal approximation) is above 1/3, the break-even rate. The same rule is used to learn the three other problems |
| Following others | A band goes to the shore on any day a member's kept rule says go; everyone present eats. Each year an adult copies, with probability 0.05 x 0.6, one rule a better-off band mate is using. A newcomer (age 15, replacing a death) copies each rule its payoff-chosen band teacher is using with probability 0.6. Only rules in use can be seen: during a break nobody can copy a tide rule |
| Persistence habit | A band that was at the shore on a good day goes back L days later, if this habit's own record pays. Only bands that went know (world fix 1) |
| Opportunistic visits | Each band visits the shore on a random 2% of days when the shore is in reach |
| Memory of other problems | Three other problems (rain and fish, vultures and carcass, and the like) always pay 8 inland days a year to an adult holding the right cue. Each has 256 candidate cues, one right. The right cue changes with probability 0.02 a year (the world moves) |
| Attention | 4 slots. A kept rule takes a slot. A test takes a slot for a year |
| Knowing the question | The tide is an open problem for an adult only if their band saw a good shore within the last 5 years, or (arms below) they hold a tide story, or they saw marks at the shore this year |
| Nothing else | No words, counts, teaching, calendars or learning bonuses in the baseline. Nobody is paid a typed-in share of a forecast (`prophet.py`'s `tier_gain` is not used) |

## World

| Item | Value | Status |
|---|---|---|
| Tide | `models/numeracy/p20.daily_tide`, which uses `models/tide_abm/tide.py`'s constituents, amplitudes and Doodson arguments; spring low at 9 h; a good tide day has a daylight low below -0.75 m between sunrise + 1 h and sunset - 1 h (a camp an hour inland); 19-year table reused | tide.py [A amplitudes] |
| Good shore day | good tide and a calm sea; calm drawn per day from tide.py's seasonal table | [A] |
| Pay-off | a shore day is worth 3 inland days if good, so going gains +2 on a good day and -1 on a bad one | [A] (the "3x" of earlier models) |
| Signs | the moon's shape (8 shapes of 45 degrees; new moon never seen; thin crescents half the time; cloud 0.15 + 0.35 x (1 - calm)); a 28-day decoy cycle (8 shapes, seen 90% of nights, drifts off the moon); M - 16 noise signs (each in a given state on 1 night in 8, independent of the tide) | as P20 |
| Lead time L | decisions made L days ahead; swept 1, 3, 7, 14 | world fix 2 |
| Meeting gain | each person present on a day when 2 or more bands are at the shore gains G_meet inland days; swept 0, 1, 3 | world fix 3 |
| Search difficulty | number of candidate tide cues M: 64, 1,024, 16,384. Two to four moon shapes work at each lead, so a random tide test finds a working cue with probability about 3/M | swept |
| Which cues "work" | checked on a held-out 19-year draw: fires at least 6 times a year and precision at least max(1/3, 1.5 x base rate). No decoy-cycle or noise cue works | |
| People | 6 bands of 12 adults (72). Death 0.025 a year and at age 70; replaced by a newcomer aged 15 in the same band. 2% of adults a year swap bands | [A] |
| Time | 400 years with the shore in reach, a 100-year break with the shore out of reach (no visits, no tide pay), then 300 years in reach (relighting censored at 300) | |

## Arms

| Arm | What is added |
|---|---|
| baseline | nothing |
| lore | stories in heads. Every kept rule becomes a story (memory of 6). A story about something in use is told free. A dormant story (not backed by a rule in use, e.g. the tide during a break) takes an attention slot to be told. Told stories pass to one band mate each with probability 0.3 a year and to newcomers with probability 0.6; untold dormant stories are forgotten with probability 0.2 a year. A story is a pointer only: a search for its problem tests the story's cue with probability q_point = 0.5; it gets no learning bonus. A story that fails its test is dropped |
| trace | marks at the shore. On a good day when a band's trip was led by a kept rule (or convention), a mark is left with probability 0.05. It names the cue that led the trip. Marks last (mean life 1,000 years), cost no slot and are seen by any band that visits the shore that year. A tide search by a visitor tests a mark's cue with probability q_point = 0.5, drawn in proportion to marks, unless that person rejected it recently. Seeing marks also puts the tide on the agenda |
| decoy | the same marks, same trigger, number and life, naming a random cue. The main null for trace |
| place | the same marks with no cue: they say only "people ate here" (agenda effect only). Secondary arm |
| moon | band convention "go to the shore L days after the moon looks like k" (k from the 7 visible shapes). Costs no slot. Invented with probability 0.05 a year by a band without one; adopted from a band met at the shore with probability 0.3 (if none, or if that band ate better); dropped when its own record (food plus meeting gain) is negative; lost with probability 0.02 a year during a break |
| scrambled | the same convention keyed to the drifting 28-day decoy cycle (8 shapes) |

Attention modes (all arms): **fixed**: rules first, then dormant stories are told, search gets what is left; a told
story about an open problem is tested in its own slot (P17's set-up). **priced**: when an adult has an open problem,
search takes every slot not used by a working rule; dormant stories are told and idle tide rules kept only with spare
room. Working rules are dropped when their record falls below break-even. So crowding is priced: keeping lore costs the
search it displaces.

## Grid

Main: 7 arms x L {1, 3, 7, 14} x M {64, 1024, 16384} x G_meet {0, 1, 3} x slots {priced, fixed} = 504 cells, 25 worlds
each (seeds 1 to 25; seed s has the same tide, weather and moon in every cell and the same random stream in every arm).
Run seed by seed, so a cut-off grid stays paired; the analysis then uses the seeds complete in every cell compared.

Sensitivity (pre-registered, `qpoint1`): q_point = 1 (every search follows a story or mark when one exists), arms
baseline, lore, trace, decoy, place, L = 3, G_meet = 1, all M, both slot modes, seeds 1 to 10.

Dig runs (`long`): 20,000 years. Shore in reach for the first 400 years, then alternating out of reach U(100, 3,000)
years and in reach U(200, 2,000) years (same sea-level history for every arm of a seed). All 7 arms, both slot
modes, L = 3, M = 1024, G_meet = 1, seeds 1 to 10.

Expected cost: about 2.4 s per main world, 60 s per dig run: about 2.7 hours on 4 cores.

## Measures (per world)

1. **Relighting time**: years from the shore's return until someone holds a working tide rule, or a band holds a working
   convention (first need year = 1). Not relit within 300 years: censored, set to 301 for medians.
2. **Shared-presence days**: days a year with 2 or more bands at the shore, mean over years 200 to 399.
3. **Food**: band net food per person per year in inland days (shore gains and losses plus meeting gains), years 200 to 399.
4. Diagnostics: first discovery from scratch; free attention slots per adult before, during and after the break; tide
   stories and marks alive at the return; working conventions.

Statistics: medians for relighting, means for days and food. Ratios arm/baseline with paired bootstrap 95% intervals
(2,000 resamples of seeds). Wilson intervals for shares.

**Realistic cells**: M in {64, 1024} and G_meet in {0, 1}, all L, both slot modes (32 cells). **High**: M = 16384 or
G_meet = 3. How hard real search was is unknown; that is why it is swept.

## Pass and fail (copied verbatim from the review, section 8.2)

| Result | Verdict |
|---|---|
| External trace relights after a 100-year break in half the time of baseline or less, and decoy trace does not | Niche beats lore. The d'Errico view is supported inside our model |
| External trace no faster than decoy | Traces are stimulus enhancement only. No support |
| Moon convention gives twice the shared-presence days of baseline or more, and the scrambled moon does not | Coordination is the calendar's value |
| Baseline within 25% of the best arm everywhere realistic | **The tide problem needed nothing new.** Drop it as the trigger |
| Gains appear only when the meeting gain or search difficulty is set high | Report as depending on that number. Go and find it in ethnography |

Reverse check (verbatim): "If in-head lore beats external traces once slots are priced and search is hard, then P17's
crowding was an artefact and the starting theory's lore ratchet is back in play."

### How each row is scored

Every row is scored in every cell. The headline is the main cell (L = 3, M = 1024, G_meet = 1, priced), plus the
number of realistic and high cells where the row holds.

1. Niche: median relight(trace) / median relight(baseline) <= 0.5, and the same ratio for decoy > 0.5.
2. Stimulus enhancement only: trace is no faster than decoy, meaning the 95% interval of median relight(trace) /
   median relight(decoy) includes 1 or lies above it.
3. Coordination: mean shared days(moon) / baseline >= 2 and scrambled / baseline < 2.
4. Drop the trigger: in every realistic cell, baseline is within 25% of the best of the seven arms on all three
   outcomes: median relight <= 1.25 x best; shared days >= best / 1.25; food >= best / 1.25.
5. Parameter-dependent: row 1 or row 3 passes in some high cells and in no realistic cell.
6. Reverse check: in priced cells with M = 16384, median relight(lore) < median relight(trace) with the 95% interval of
   the ratio below 1. Also reported against place marks.

### Dig filter (P18 style)

Shell layers form only in years the shore is in reach. A digger dates n random layers from those years (n = 10, 30,
100); a layer covers 50 years and holds the practice if any of its years had someone holding a working tide rule or
convention. A record shows a gap if two consecutive practice-holding layers are 5,000 or more years apart. For each
long run, 500 digs at each n: share of digs with at least one 5,000+ year gap, and mean share of layers holding the
practice. **Can a digger tell an arm from baseline?** A digger with 10 sites (one history per seed, one dig each) per
arm compares the per-site share of practice-holding layers with a Welch t-test at 0.05; power from 1,000 simulated
digs. "Can tell apart" means power >= 0.8. Also reported for the gap count.

## Known built-in assumptions (to be repeated in the results)

- A mark names the cue that led the trip. This is generous to the niche arm: a real midden says "people ate here".
  The place arm is the version without it.
- Conventions search only 7 or 8 named shapes, not M cues. "Named moon days" are given to that arm.
- Other problems are worth 8 inland days a year each, about what a working tide rule earns. This sets the price of
  attention.
- Model years are not calibrated to real dates.

## Smoke runs before this file (calibration, disclosed)

All under 50 worlds per setting, 800 years, seeds 1 to 5; none in the production file.
1. First version: tests acted on half the firing days. Changed to all firing days (u_test = 1) so a working moon cue
   passes a year's test most of the time (unit test: above 0.5) and a noise cue rarely (below 0.1).
2. Conventions could be keyed to the new moon, which is never seen; such a convention never fired, was never dropped
   and spread. Fixed: conventions use visible shapes only.
3. With every search following a mark whenever one existed, false marks (left by trips led by noise cues that passed a
   test by chance) absorbed all search, and at M = 16384 the trace and decoy arms often never found the tide at all.
   Changed to q_point = 0.5 for marks and stories alike; q_point = 1 is kept as the pre-registered sensitivity run.
4. A tried-and-rejected memory (last 6 tide cues per person) was added so a person does not retest the same mark.
5. Smoke results seen (3 seeds, L = 3 or 7): at M = 1024 baseline relit in about 4 to 40 years, trace in 1, fixed-slot
   lore in 1, priced-slot lore like baseline; moon conventions often locked on non-working shapes at G_meet = 3. These
   were seen before the grid and the rules were not changed after seeing them; the rules are the review's.
