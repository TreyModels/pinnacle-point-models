# P21 results: a carnivore-baseline null against a constructed niche

Pre-registration: `docs/prereg/p21_niche.md` (commit 46c6df5, pushed before any production run). The analysis script `models/niche/analyze_p21.py` was committed before any outcome was read (7d3ef55). Model: `models/niche/p21.py`. Full tables: `results/p21/tables.md`. Raw runs: `results/p21/p21_runs.jsonl.gz`. Model years are not calibrated to real dates.

Labels used below: **[R]** a result under the pre-registered rules; **[A]** an assumption built into the model; **[PH]** a post-hoc reading, not pre-registered.

## Verdicts against the pre-set rules

| Rule (from the review, section 8.2) | Verdict | Key numbers |
|---|---|---|
| Niche beats lore: external trace relights after a 100-year break in half the baseline time or less, and decoy does not | **[R] PASS in 14 of 21 judged realistic cells** (holds in some realistic cells, not all) | With no meeting gain: base median relight 8 to 20 years at n_noise 8 and 34 to 58 years at n_noise 32; trace 2 to 3 years in every one of those cells (ratio to base 0.05 to 0.24); decoy 10 to 74 years (ratio 1.0 to 1.3). It fails only where base already relights in 1 to 4 years (easy search, or meeting gain 0.5), so there is nothing to halve |
| Traces are stimulus enhancement only if no faster than decoy | **[R] No.** Trace was no faster than decoy in 14 of 33 judged cells, not in all | Where search takes more than a few years, trace / decoy relight is 0.04 to 0.27 with 95% intervals well below 1. The 14 "no faster" cells are floor cells (base and decoy at 1 to 4 years) |
| Coordination: moon convention gives 2x the shared-presence days of baseline and the scrambled moon does not | **[R] FAIL, holds nowhere** (0 of 64 cells) | Moon / base shared days 1.02 to 1.23. The scrambled convention gave more: 1.12 to 1.54. Spring tides and blind trips already put bands together on 70 to 190 days a year |
| Baseline within 25% of the best arm everywhere realistic: drop the tide trigger | **[R] Not met.** Base is within 25% in 16 of 24 realistic cells | The 8 failing cells are all meeting gain 0 with n_noise 8 or 32. There the trace arm earns 1.8 to 4.5 times base tide income over the 150 years after the return (base / trace 0.22 to 0.56) |
| Gains only at high meeting gain or search difficulty: report as parameter-dependent | **[R] Not "only high".** The gains appear at meeting gain 0 and moderate search (n_noise 8). They do depend on search difficulty: at n_noise 0 (P17's easy search, 1 to 6 years from scratch) base is within 25% of the best arm in every realistic cell | So the result is parameter-dependent in the sense the review warned about: it needs a search that takes more than about 5 years |
| Reverse check: in-head lore beats external traces once slots are priced and search is hard | **[R] No.** Priced lore beat trace in 0 of 32 hard-search cells | At meeting gain 0, priced lore relit in 40 to 102 years at n_noise 32 (more than 150 at n_noise 128) where trace took 3 to 84. P17's crowding is not an artefact of fixed slots: pricing halves it but does not remove it |
| Dig filter: could a digger tell the arms apart? | **[R] Mostly no.** 12 of 128 comparisons distinguishable, all of them in-head lore with fixed slots at hard search | Trace, decoy, moon and scrambled are indistinguishable from base (AUC 0.50 at every layer count). Fixed lore at n_noise 128 shows only as fewer shell layers (positive-layer AUC 0.28 to 0.37), not as more gaps. At 10 layers per site 95% of sites in every arm show 2 or more false gaps of 5,000+ years; at 100 layers about half do |

"Judged" cells are those where at least half the base worlds had a working rule before the break (the pre-registered filter). Realistic = meeting gain 0 or 0.5 and n_noise 0, 8 or 32, all lead times. 100 paired worlds per cell, 57,600 runs.

## What this means, in plain words

1. **[R]** A shared external store beats a wordless sign-reader after a break, by a large margin, whenever finding the sign alone takes more than a few years. Traces placed at random do nothing. So inside this model the d'Errico view (knowledge in the world) beats the lore view.
2. **[R]** Stories in heads lose to traces everywhere and lose to nothing at all in most cells. Fixed-slot lore relit 2.4 to 12 times slower than base at easy and moderate search, which is P17's result again. Pricing slots helps lore but never enough to beat base or traces.
3. **[R]** A moon convention adds almost no shared days. Tides already gather people. The calendar's value is not coordination in this model.
4. **[R]** The tide problem is not "nothing new" on these rules, but only because search can be slow. If people find "the shore is good when the moon looks like that" within a few years, as P17 found and as Meriam ethnography suggests, then the baseline is within 25% of every arm and the tide trigger should be dropped.
5. **[R]** None of this shows in a dig. The arms differ by years to decades. Layers span centuries.

## The most important built-in assumption

**[A] A trace points to the pair of the rule that sent the band** (the moon shape on the night they left). So a trace carries what a story would carry, at no cost. A real midden says "people ate shellfish here" and holds no moon date. The niche result is therefore an upper bound: it says what a perfect external pointer could do. Whether any MSA trace could carry the timing (a camp mark tied to the moon, a tide line) is the empirical question it leaves.

Other assumptions that move results:

- **[A] Search difficulty** (n_noise, the number of irrelevant streams). It decides every verdict. There is no measured value. The people experiment (`docs/prereg/break_experiment_people.md`) is designed to measure it.
- **[A] Meeting gain.** At 1 or 2 inland days, a closed-shore trip still pays when others are there.
- **[A] Slot price** (half the value of the best tide rule) and lore load (arrivals 0.3 a year).
- **[A] Shore pay-off** +2 / -1 (the "3x" of earlier models, unsourced).
- **[A] The 100-year break** with rules lost at 5% a year. Traces survive it (mean life 1,000 years).

## Post-hoc observations [PH]

- **Meeting gain replaces tide knowledge.** At g of 1 or more, any rule that sends a band to the shore when others are there pays, so slots fill with rules that do not track the tide. The share of bands holding a working tide rule before the break falls from 0.84 to 1.00 at g 0 to 0.00 to 0.74 at g 2 (lowest when search is hard). Most of those cells were not judged. This is a feature of the pay-off, not a finding about people.
- **The scrambled convention beats the moon on shared days** because the decoy cycle is visible 90% of nights and the moon is hidden for part of every month. Any shared rule that is easy to see coordinates. Nothing about the moon's link to the tide is needed for meeting.
- **trace + lore** relit faster than lore alone (priced, meeting gain 0: 4 to 8 years against 7 to 102 at n_noise 0 to 32), but slower than trace alone. Traces still help when heads are full, but full heads leave fewer free slots to act on them.
- **At n_noise 128** many worlds did not relight in 150 years in any arm; trace relit fastest at g = 0 (medians 6 to 84 years, wide intervals) against base 86 to more than 150.

## How the runs went

- 1,600 worlds (seeds 1 to 100 x 4 lead times x 4 search levels), each running all arms, meeting gains and pricings: 57,600 runs, 72 minutes on 7 cores of a shared machine. No run failed.
- Seeds are paired: same weather, moon, decoy and noise streams, and the same arm-level random stream, in every arm.
- One change after the pre-registration commit and before the outcome runs were read: the dig filter's per-unit loop was vectorised for speed (same arithmetic; unit tests rerun and passed).

## Left undone

- Sensitivity to slots (2 and 4), trace lifespan, and a "presence-only" trace that holds no timing. The last is the most important next run: it replaces the upper bound with a realistic midden.
- The paleoscape lead times for 164 ka. Lead time made little difference here, so this matters less than search difficulty.
