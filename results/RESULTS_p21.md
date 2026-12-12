# P21 results: a carnivore-baseline null against a constructed niche

Pre-registration: `docs/prereg/p21_niche.md` (committed in 1a24f8a before any production run). Model:
`models/niche/p21.py`. Driver: `models/niche/mc_p21.py`. Tables: `results/p21/tables.md` and `results/p21/summary.json`,
made by `models/niche/analyze_p21.py` from the raw worlds in `results/p21/p21_worlds.jsonl` (one line per world).
Model years are not calibrated to real dates. Food is in inland days per person per year; a whole year is 365.

Labels used below: **[R]** result scored as pre-registered; **[A]** an assumption built into the model; **[PH]** post hoc
(looked at after seeing results, or not in the pre-registration).

## How the runs went

- 12,600 main worlds (504 cells x 25 seeds), 300 sensitivity worlds (q_point = 1), 140 dig runs of 20,000 years.
  No errors. Run on this Mac, 4 workers, 19:39 to 20:28 on 12 December (49 minutes, faster than the 2.7 hours
  forecast, because the smoke timing was taken while another job held 4 cores).
- Seeds are paired: seed s has the same tide, weather, moon and random stream in every arm and cell.
- Relighting is censored at 300 years and counted as 301 in medians.

## Verdicts against the pre-set rules

Main cell: priced slots, lead time L = 3 days, M = 1,024 candidate cues, meeting gain 1 inland day.
"Realistic" cells: M of 64 or 1,024 and meeting gain 0 or 1 (32 cells). "High": M = 16,384 or meeting gain 3 (40 cells).

| Rule (review 8.2) | Verdict | Key numbers |
|---|---|---|
| 1. External trace relights in half the baseline time or less, and decoy does not: niche beats lore | **PASS [R]**, in every cell with M = 1,024 (24 of 24) and 18 of 32 realistic cells in all. It fails where search is easy (M = 64: everything relights in 1 to 2 years). It rests on the marks naming the cue (see the assumption below) | Main cell: median relight trace 1 year, baseline 9, decoy 9. Trace/baseline 0.11 (95% CI 0.07-0.20); decoy/baseline 1.00 (0.71-2.40) |
| 2. External trace no faster than decoy: stimulus enhancement only | **Not met where search is moderately hard [R]**: trace is faster than decoy in all 24 cells with M = 1,024. It "holds" in all 24 cells with M = 64, but only because every arm relights in 1 to 2 years there | Main cell trace/decoy 0.11 (0.07-0.12) |
| 3. Moon convention gives 2x the shared-presence days of baseline, and scrambled does not: coordination is the calendar's value | **FAIL [R]** in all 72 cells | Largest moon/baseline ratio in any cell 1.65 (1.50-1.82). Main cell moon 1.24 (1.07-1.43), scrambled 1.72 (1.56-1.92). The scrambled clock gives more meetings than the moon in 26 of 32 realistic cells |
| 4. Baseline within 25% of the best arm everywhere realistic: drop the tide as the trigger | **Not met [R]** (baseline within 25% in 6 of 32 realistic cells, all at M = 64) | Baseline loses on relighting in 20 realistic cells (to marks, conventions and fixed-slot lore), on shared days in 17 and on food in 17. Food is won mostly by the scrambled convention (16 cells), through meeting gains, not tides |
| 5. Gains only at high meeting gain or search difficulty: parameter-dependent | **Not triggered as worded [R]**, but see below | Rule 1 passes at M = 1,024, which the pre-registration counted as realistic. It does not pass at M = 64, the ease P17 found. So the niche result depends on search being at least moderately hard. Rule 3 never passes |
| Reverse check: in-head lore beats external traces once slots are priced and search is hard | **Not met [R]** | Priced slots, M = 16,384: lore faster than trace in 0 of 12 cells (and faster than "place" marks in 0 of 12) |
| Dig filter: could a digger tell the arms apart? | **No [R]** | Power to tell any arm from baseline with 10 sites: 0.00 to 0.05 at 10, 30 or 100 layers. The practice is present in 98.0% to 99.8% of shore years in every arm. With 10 layers, 62% to 64% of digs show a false 5,000+ year gap in every arm; with 30 layers 11% to 12%; with 100 layers none |

## What the main numbers say, in plain words

1. **A wordless sign-reader relights the tide fast unless search is hard.** With 64 candidate cues the baseline
   relights in 1 to 2 years at every lead time. With 1,024 cues it takes 6 to 30 years; with 16,384 cues 86 to 274
   years. Nothing can save much of one or two years. **[R]**
2. **Marks that name the cue relight in about a year whenever search is hard enough to matter.** Decoy marks (same
   number and life, random cue) do no better than nothing. Marks that say only "people ate here" (place) also do no
   better than nothing: main cell 8 years against baseline 9, ratio 0.89 (0.50-2.60). So the whole niche effect is the
   cue written into the mark. Knowing the question (the shore pays sometimes) is cheap: opportunistic visits supply it
   within a year or two. **[R]**
3. **Lore in heads depends entirely on how attention is priced.**
   - Priced slots: when a problem is open, search takes the room. Dormant tide stories are then not told and die out
     during the break (0 tide stories alive at the return in every cell). Lore then equals baseline (main cell 9 and 9
     years, ratio 1.00, 0.52-2.20). **[R]**
   - Fixed slots (P17's set-up): dormant stories are told whatever the cost. About 258 to 284 tide stories survive the
     break; free slots fall to 0.2 to 0.3 per adult (baseline 3.0). Yet lore relights in 1 year in most cells, as fast
     as marks. A told story about an open problem is tested in its own slot, so crowding does not block the one search
     that matters. **[R] for the numbers; the reading is [PH]**
   - So P17's sign (lore slows relighting: 5.0 against 2.5 years) did not come back in either mode. In this model the
     cost of lore is paid during the break, in other problems left unsolved, not after it. **[PH]**
4. **Coordination comes from any shared clock, not from the moon's link to the tide.** A convention keyed to a drifting
   28-day cycle that has nothing to do with tides gives more shared days (main cell 90 against 52 for baseline and 65
   for the moon) and more food when meetings pay (89.6 against 59.5 and 74.5). Spring tides already pull bands to the
   shore on the same days: baseline bands share 52 to 87 days a year with no convention at all. With no meeting gain the
   scrambled clock loses food (14.9 against 16.8 at L = 3). **[R]**
5. **The moon convention relights in 1 to 2 years at most settings** because a band custom survives a 100-year break
   with probability 0.13 per band (loss 0.02 a year), and one surviving band is enough. That is the custom's persistence
   rate coming back out, not a finding. **[A]**
6. **The food at stake is small.** Without meeting gains, a band's shore surplus is 17 to 26 inland days a person a
   year at M = 1,024 (5% to 7% of a year's food). The best arm adds 1 to 9 days to that. Meeting gains, when set at 1
   or 3 inland days, dwarf the tide: food rises to 60 to 340 days. **[R]**
7. **Lead time.** Longer leads do not make the baseline fail. At L = 14 persistence works again (the next spring comes
   about 15 days after the last), and moon shapes still work at every lead (1 to 4 of them pass the held-out test, depending on lead and seed).
   **[R]**

## Sensitivity: blind following of marks (q_point = 1, pre-registered)

When every search follows a mark or story whenever one exists, marks become a trap at hard search. At M = 16,384, only
3 of 10 trace worlds and 2 of 10 decoy worlds (priced) were lit before the break, and median relighting was 226 years
for trace and 301 (censored) for decoy, against 160 for baseline. False marks (left after trips led by noise cues that
passed a test by chance) soak up search. At M = 1,024 marks still relight in 1 year. Fixed-slot lore relights in 1 year
at every M. So marks help only if people do not follow them blindly; how people weigh a mark against their own trial
is a number to measure. **[R]**

## The most important built-in assumption

**A mark names the cue that led the trip.** A real midden says "people ate here", which is the place arm, and the
place arm gives nothing over baseline. Rule 1 therefore passes because the model lets a shell heap store "the moon
looked like this L days before". That is the exact thing to doubt. If marks cannot carry the cue, the niche result
disappears and the baseline is as good as any external store tested here. **[A]**

Other assumptions that move results:

- Search difficulty M is typed in. Every pointer effect (marks, stories) grows with it. P17's 1 to 3 years corresponds
  to M = 64 here, where no arm helps. **[A]**
- The convention arms are given seven or eight named shapes to choose from, not M cues, and a custom lost at 0.02 a
  year during a break. Both make conventions fast. **[A]**
- Other problems are worth 8 inland days a year each, about what a tide rule earns. This sets the price of attention.
  **[A]**
- Bands meet only at one shore; meeting gain is per person per shared day and is not sourced. **[A]**
- Tide amplitudes, calm-sea rates and the 3x shore value are those of tide.py and P20. **[A]**

## What is post hoc

- The scoring of rule 2 in the analysis script first tested the lower confidence bound. The pre-registered wording
  ("the interval includes 1 or lies above it") needs the upper bound. This was fixed after seeing partial results
  (seeds 1 to 12); with the wrong bound the rule "held" in every cell. **[PH]**
- The reading of why lore did not slow relighting (a told story is tested in its own slot; failed stories are let go). **[PH]**
- The same reverse check with fixed slots: lore faster than trace (interval below 1) in 0 of 12 cells, because both
  are usually at 1 year. **[PH]**
- The "best arm" counts and the split of rule counts by M. **[PH]**
- Before the pre-registration, smoke runs changed four things (listed in the pre-registration): tests act on all
  firing days; conventions use visible shapes only; pointer use is q_point = 0.5, not 1; a memory of rejected cues.
  The third change matters most: with q_point = 1 marks trap search, as the sensitivity run confirms.

## What would change this

- Evidence that middens or camp marks encoded timing (for example shells sorted by tide level at known moon phases)
  would make the trace arm real. Evidence that they did not leaves the baseline standing.
- A measured search difficulty. If people find a hidden, delayed sign-to-good link within a few seasons, no pointer
  matters and the tide needed nothing new. The people experiment in `docs/prereg/break_experiment_people.md` is
  designed to measure it.

## Files

- `models/niche/p21.py` (model), `test_p21.py` (10 unit tests, all pass), `mc_p21.py` (driver, resumable),
  `analyze_p21.py` (analysis).
- `results/p21/p21_worlds.jsonl` (raw worlds), `results/p21/tables.md`, `results/p21/summary.json`, `results/p21/run.log`.
