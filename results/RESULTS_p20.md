# P20 results: can people invent counting to forecast spring tides?

Pre-registration: `docs/prereg/p20_numeracy.md` (committed before any production run). Model: `models/numeracy/p20.py`. Tables: `results/p20/tables.md`, made by `models/numeracy/analyze_p20.py` from the raw worlds in `results/p20/*.jsonl`. Model years are not calibrated to real dates. A generation is 25 years.

## Verdicts against the pre-set rules

| Rule | Verdict | Key numbers |
|---|---|---|
| 1. Shared cycle | **PASS**, but it rests on one assumption (see below) | A stable count beyond three in the final 1,000 years: shared 22 of 22 runs (1.00, 95% CI 0.85-1.00), tides-only 1 of 22 (0.05, 0.01-0.22), decoupled 0 of 22 (0.00, 0.00-0.15). Ratios 22 (CI 5.5-22) and infinite. |
| 2. Floor rising | **PASS** | Second problem solved by a count: shared median 30 years after the first; decoupled never, in all 22 runs (censored at 4,000+ years). |
| 3. Nutrition | **Does not matter** (pooled) | Pooled median 8.2 generations without the boost, 11.6 with it (-41%, CI -129% to +27%). Only the shared world crosses 25% (-26%, 3.8 to 2.8 generations, CI 0% to 41%), and its interval reaches 0. The other worlds move the wrong way, which shows the noise. |
| 4. Cult | **PASS**, but the cult's effects are typed in | Persistence: cult 1.00, matched-cost placebo 0.35 (ratio 2.87, CI 2.13-4.40, n = 66 paired worlds). 21% (1,917 of 9,240) of frozen rules fail on a held-out year. |
| 5. Sign first | Sign first in every run | Sign-reading came before counting in all 66 (22 per world) runs. Signs alone earn 0.055 of a perfect forecaster's annual gain; count holders 0.07. |

### The most important finding: rule 1 passes only through menses read from the moon

A post-hoc check (not pre-registered, `models/numeracy/posthoc_p20.py`) removed one route: a woman counting a few days from a moon shape to her next bleeding. Everything else stayed. The shared world then kept a count in 1 of 26 runs (0.04, CI 0.01-0.19) of runs, the same as tides-only and decoupled. So the whole shared-cycle effect comes from this route.

Why it works in the model: each woman's cycle is set close to 29.5 days, so her bleeding falls a fixed number of days after some moon shape. A count of 4 to 10 days from that shape predicts it. That is a short count, used every month by many women. It keeps tally and finger counts alive in the population. People who keep those parts can then hold a tide count too. In the shared world a working tide count was present at 0.99 of final-millennium checks, against 0.29 in tides-only. In the decoupled world the 23-day cycle has no visible stream to count from, so it needs a 23-count from the woman's own last bleeding. That needs a body tally, which almost never survives. Nobody in the decoupled world solved either extra problem by counting in the final 1,000 years.

The route is generous in two ways that real biology may not allow. A woman's offset from the moon never drifts in the model once found, and the moon-count accuracy carries no drift term. Real cycles vary and are not known to lock to the moon (my memory of the literature, unverified). If the lock is weak, this result goes away.

## How the runs went

- Worlds: 567 in the pre-registered grid (330 Mac, 237 server) plus 52 post-hoc (main cells 22 or 23 worlds per cell at most; sweeps fewer). 5,000 years each, 6 bands of 25.
- The Mac ran a third of the grid (seeds 3, 6, ..., 39). The server ran the rest from 06:22 to 07:35 UTC, paused 06:28 to 06:48 for another agent's jobs. The server did not finish its share: see "Left undone".
- Seeds are paired across arms: the same seed has the same tide years, weather and moon. Ratios use paired bootstrap intervals.

## Tables


## Main cells

| world | nutrition | cult | n | stable count beyond three, final 1,000 y | median generations to first count forecaster (censored 200) | median gens to first sign forecaster | half-inventions lost (mean) | lost before first count forecaster | sign food (share of G*) | count food |
|---|---|---|---|---|---|---|---|---|---|---|
| tides | 0.0 | off | 22 | 0.05 (0.01-0.22), 1/22 | 14.0 | 0.4 | 37.9 | 4.8 | 0.055 | 0.070 |
| tides | 0.0 | placebo | 22 | 0.05 (0.01-0.22), 1/22 | 26.6 | 0.4 | 37.1 | 8.5 | 0.055 | 0.069 |
| tides | 0.0 | on | 22 | 1.00 (0.85-1.00), 22/22 | 14.6 | 0.4 | 5.3 | 3.9 | 0.022 | 0.062 |
| tides | 0.1 | off | 22 | 0.05 (0.01-0.22), 1/22 | 19.0 | 0.4 | 37.0 | 8.9 | 0.055 | 0.069 |
| tides | 0.1 | placebo | 22 | 0.09 (0.03-0.28), 2/22 | 14.8 | 0.4 | 38.5 | 6.4 | 0.055 | 0.071 |
| tides | 0.1 | on | 22 | 1.00 (0.85-1.00), 22/22 | 10.8 | 0.4 | 6.7 | 5.0 | 0.022 | 0.062 |
| shared | 0.0 | off | 22 | 1.00 (0.85-1.00), 22/22 | 3.8 | 0.4 | 2.7 | 0.6 | 0.054 | 0.069 |
| shared | 0.0 | placebo | 22 | 1.00 (0.85-1.00), 22/22 | 4.2 | 0.4 | 2.2 | 0.6 | 0.054 | 0.069 |
| shared | 0.0 | on | 22 | 1.00 (0.85-1.00), 22/22 | 3.4 | 0.4 | 0.5 | 0.5 | 0.017 | 0.059 |
| shared | 0.1 | off | 22 | 1.00 (0.85-1.00), 22/22 | 2.8 | 0.4 | 2.5 | 0.4 | 0.054 | 0.069 |
| shared | 0.1 | placebo | 22 | 1.00 (0.85-1.00), 22/22 | 3.4 | 0.4 | 2.5 | 0.4 | 0.054 | 0.070 |
| shared | 0.1 | on | 22 | 1.00 (0.85-1.00), 22/22 | 2.8 | 0.4 | 0.3 | 0.3 | 0.016 | 0.059 |
| decoupled | 0.0 | off | 22 | 0.00 (0.00-0.15), 0/22 | 11.0 | 0.4 | 39.2 | 7.4 | 0.055 | 0.071 |
| decoupled | 0.0 | placebo | 22 | 0.00 (0.00-0.15), 0/22 | 19.4 | 0.4 | 39.0 | 8.0 | 0.055 | 0.069 |
| decoupled | 0.0 | on | 22 | 1.00 (0.85-1.00), 22/22 | 17.8 | 0.4 | 7.7 | 6.2 | 0.025 | 0.062 |
| decoupled | 0.1 | off | 22 | 0.00 (0.00-0.15), 0/22 | 28.6 | 0.4 | 37.5 | 8.4 | 0.055 | 0.071 |
| decoupled | 0.1 | placebo | 23 | 0.04 (0.01-0.21), 1/23 | 24.0 | 0.4 | 40.6 | 9.0 | 0.055 | 0.070 |
| decoupled | 0.1 | on | 23 | 1.00 (0.86-1.00), 23/23 | 19.6 | 0.4 | 7.5 | 6.2 | 0.023 | 0.062 |

## Rule 1: shared cycle

- nutrition 0.0: shared/tides = 22.00 (95% CI 5.50-22.00, n=22); shared/decoupled = inf (nan-nan, n=22). Verdict: **PASS** (pre-registered test)
- nutrition 0.1: shared/tides = 22.00 (95% CI 5.50-22.00, n=22); shared/decoupled = inf (nan-nan, n=22). Verdict: **PASS** (also reported)

Mean share of final-1,000-year checks with a working count (continuous version):
- tides: 0.234
- shared: 0.994
- decoupled: 0.255

## Rule 2: floor rising (time from first count-solved problem to a second)

- nutrition 0.0: median shared 30, decoupled None (None = more than half censored); censored 0/22 and 22/22. Raw medians incl. censored: 35 and 4725.
  - order in which problems were first solved by a count: tide: 22; M > tide > P: 20; tide > M > P: 1; M > P > tide: 1
- nutrition 0.1: median shared 20, decoupled None (None = more than half censored); censored 0/22 and 21/22. Raw medians incl. censored: 20 and 4395.
  - order in which problems were first solved by a count: tide: 21; M > tide > P: 20; M > P > tide: 2; tide > Bx: 1

## Rule 3: nutrition (generations to first working count forecaster)

- tides: median off 14.0, on 19.0 generations; shortening -36% (95% CI -243% to 33%), n=22. Does not matter by the 25% rule
- shared: median off 3.8, on 2.8 generations; shortening 26% (95% CI 0% to 41%), n=22. **Matters** (>= 25%)
- decoupled: median off 11.0, on 28.6 generations; shortening -160% (95% CI -243% to 8%), n=22. Does not matter by the 25% rule
- pooled: median off 8.2, on 11.6 generations; shortening -41% (95% CI -129% to 27%), n=66. Does not matter by the 25% rule

## Rule 4: cult after first prediction (persistence share, cult on vs matched-cost placebo, nutrition 0)

- pooled: cult on 1.00, placebo 0.35, off 0.35. on/placebo = 2.87 (95% CI 2.13-4.40, n=66). Verdict: **PASS**. (on/off, no cost: 2.87, 2.20-4.12)
  - tides: on 1.00, placebo 0.05
  - shared: on 1.00, placebo 1.00
  - decoupled: on 1.00, placebo 0.00
- cult formations (cult on, all cells): 18108; frozen: 9240; frozen rules that fail on the held-out year: 1917 (21% of frozen); canonical rules already not working when the cult formed: 3720 of 18108.

## Rule 5: sign first

- tides: sign forecaster before count forecaster in 1.00 (0.85-1.00), 22/22 of runs with either; food from signs alone 0.055 of G* a year (count holders 0.070).
- shared: sign forecaster before count forecaster in 1.00 (0.85-1.00), 22/22 of runs with either; food from signs alone 0.054 of G* a year (count holders 0.069).
- decoupled: sign forecaster before count forecaster in 1.00 (0.85-1.00), 22/22 of runs with either; food from signs alone 0.055 of G* a year (count holders 0.071).

## Sweeps (nutrition 0, cult off)

| sweep | world | n | stable count share | median gens to count forecaster | lost (mean) |
|---|---|---|---|---|---|
| R0.1 | shared | 11 | 0.91 (0.62-0.98), 10/11 | 2.8 | 3.7 |
| R0.1 | decoupled | 11 | 0.00 (0.00-0.26), 0/11 | 9.6 | 40.1 |
| R0.5 | shared | 11 | 1.00 (0.74-1.00), 11/11 | 4.0 | 2.4 |
| R0.5 | decoupled | 11 | 0.00 (0.00-0.26), 0/11 | 9.6 | 40.1 |
| att2 | tides | 11 | 0.00 (0.00-0.26), 0/11 | 59.6 | 48.6 |
| att2 | shared | 11 | 0.91 (0.62-0.98), 10/11 | 5.2 | 5.7 |
| att2 | decoupled | 10 | 0.00 (0.00-0.28), 0/10 | 56.4 | 50.6 |
| att4 | tides | 11 | 0.27 (0.10-0.57), 3/11 | 9.6 | 28.1 |
| att4 | shared | 10 | 1.00 (0.72-1.00), 10/10 | 4.0 | 1.6 |
| att4 | decoupled | 10 | 0.40 (0.17-0.69), 4/10 | 21.2 | 28.6 |
| inv0.3 | tides | 11 | 0.00 (0.00-0.26), 0/11 | 46.8 | 13.6 |
| inv0.3 | shared | 10 | 0.90 (0.60-0.98), 9/10 | 3.6 | 0.5 |
| inv0.3 | decoupled | 10 | 0.00 (0.00-0.28), 0/10 | 105.8 | 16.3 |
| inv3.0 | tides | 11 | 0.45 (0.21-0.72), 5/11 | 9.2 | 50.3 |
| inv3.0 | shared | 10 | 0.90 (0.60-0.98), 9/10 | 3.6 | 8.2 |
| inv3.0 | decoupled | 10 | 0.10 (0.02-0.40), 1/10 | 7.2 | 76.4 |

Rule 1 ratios within sweeps (shared/tides, shared/decoupled):
- R0.1: inf, inf
- R0.5: inf, inf
- att2: inf, inf
- att4: 5.00, 2.50
- inv0.3: inf, inf
- inv3.0: 2.25, 9.00

## Which problem carries the working count in the final 1,000 years (worlds with the diagnostic)

| world | cult | n | tide count rule | menses-type (M or A) by count | birth-type (P or Bx) by count |
|---|---|---|---|---|---|
| tides | off | 9 | 0.29 | nan | nan |
| tides | placebo | 9 | 0.12 | nan | nan |
| tides | on | 9 | 1.00 | nan | nan |
| shared | off | 9 | 0.99 | 0.84 | 0.16 |
| shared | placebo | 9 | 0.95 | 0.81 | 0.06 |
| shared | on | 9 | 1.00 | 0.99 | 0.99 |
| decoupled | off | 9 | 0.19 | 0.00 | 0.00 |
| decoupled | placebo | 9 | 0.17 | 0.00 | 0.00 |
| decoupled | on | 9 | 1.00 | 0.39 | 0.39 |

(Share of the final-1,000-year checks at which at least one living adult held that kind of working count, mean over worlds.)

## Post-hoc ablation (not pre-registered): shared world, nutrition 0, cult off

- abl_nomoon: stable count 0.04 (0.01-0.19), 1/26; same seeds: shared main 1.00, decoupled 0.00, tides 0.00; median gens to count forecaster 28.8; mean final-1,000 share 0.18; diag {'tide_count': 0.18, 'M_count': 0.0, 'P_count': 0.0}
- abl_nomoon_nosign: stable count 0.04 (0.01-0.19), 1/26; same seeds: shared main 1.00, decoupled 0.00, tides 0.00; median gens to count forecaster 10.0; mean final-1,000 share 0.22; diag {'tide_count': 0.22, 'M_count': 0.0, 'P_count': 0.0}


## What is built in by assumption

1. **Menses read from the moon (the decisive one).** See above. I set each woman's mean cycle at N(29.5, 1) days and let her find a fixed offset from a moon shape. Remove that route and the shared advantage disappears.
2. **The decoupled control is harder in a second way.** Its 23-day problem needs a count of 22 to 24 from an invisible anchor (a body tally). The shared world's menses needs a count of 4 to 10 from a visible one. "Not sharing the count" and "needing a longer count" are tied together here. The brief's control (23 and 37 days) cannot separate them without a visible 23-day stream.
3. **Attention slots.** A running count on a stream takes one of three slots. The sweep shows this matters for tides-only and decoupled (4 slots lift their persistence to about a third) but not for the shared world.
4. **Count parts are generic.** A part built for one problem serves every problem in every arm.
5. **Reuse.** Half of all new guesses use a stream already in use. The moon is already in use for tide signs, which helps the shared world find moon-anchored menses rules. Floor rising (rule 2) depends on this.
6. **The clock is invented.** Invention rates (1 in 10,000 adult-years for a tally, down to 1 in 100,000 for nesting), forgetting of unused parts (0.2 a year) and teaching fidelities. They were cut tenfold after a smoke run, before production (see the pre-registration). The x0.3 and x3 sweeps keep the shared-world result.
7. **The cult's effects are typed in.** Members teach the count at fidelity 0.95, never forget unused parts and learn parts five times as often. Rule 4 shows these inputs outweigh a cost of 5% of a perfect forecaster's gain. It does not show a real cult would do this. Same kind of input as the old P8 lore multiplier.
8. **Tide value.** Shore days are worth 3 inland days. Bed level -0.75 m and tide.py amplitudes (about 20% above measured Mossel Bay values). The beds open on 52% of days by tide alone, mostly near new and full moon. So a full-moon sign is found in the first decade of every run.
9. **Extra-problem payoffs** (a quarter of a perfect forecaster's annual gain, swept 0.1 and 0.5) barely matter: the shared world keeps its count at 0.1, and the decoupled world never earns them.
10. **Decisions from an hour inland.** Nobody can watch the water.

## What is fragile

- Rule 1 and rule 2 both rest on item 1. The ablation used 26 seeds and is post-hoc. Removing only the moon-count route, or also the moon-sign route, gives the same result (1 of 26).
- Rule 2 passes because the decoupled world almost never solves a second problem at all. That is a pass by the letter of the rule. It is not a measured speed-up of a second solution.
- Food from counting is small. Count holders earn about 0.07 of a perfect forecaster's gain, sign readers 0.055. Counting adds roughly a quarter on top of signs, but both are a few percent of what an oracle would get. The tide alone gives a weak reason to count.
- In tides-only, counts are invented often (first working count forecaster after a median of about 14 generations) but are lost: about 38 half-inventions die out per run, and a count is present at only 0.23 of final-millennium checks.
- Nutrition: arms with and without the boost diverge after the first random difference, so the comparison is noisy. With these sample sizes a 25% effect cannot be detected reliably.
- Sign forecasters appear at the first check (year 0 to 10) in every run. "Sign first" is therefore close to built in by the broad tide window.

## Left undone

- The grid is incomplete. Planned: 1,040 worlds. Done: 567. The server stopped accepting connections at 07:23 UTC, about 140 worlds after my last copy at 07:10, so those were lost. Missing: 322 main-cell worlds (18 seeds: 8, 10, 11, 13, 14, 16, 17, 19, 20, 22, 23, 25, 26, 28, 29, 31, 32, 34) and 151 sweep worlds. Main cells have 22 or 23 seeds instead of 40; sweep cells have 10 or 11 instead of 20. A Mac resume was started and then stopped to deliver this report. To finish: `CELLS=main DONE_FILES=results/p20/p20_mac.jsonl,results/p20/p20_server.jsonl,results/p20/p20_server_b.jsonl python models/numeracy/mc_p20.py results/p20/p20_mac_resume.jsonl 4` from the worktree root (about 75 minutes on 4 Mac cores).
- No run tested a decoupled control with a visible 23-day stream. That would separate "sharing a cycle" from "needing a shorter count".
- No run let a woman's moon offset drift. That is the obvious next test of the main result.
- The diagnostic of which problem carries the count exists only for server worlds (9 per cell).

## Update, 12 Dec 2026: full grid

The Mac resume finished all 473 missing worlds (322 main-cell, 151 sweep). `results/p20/tables.md` now reads all 1,040 planned worlds plus the post-hoc ablation (1,092 rows). No verdict changed. Main cells now have 40 seeds each.

- Rule 1 (shared cycle): stable count beyond three in shared 40/40, tides-only 4/40, decoupled 0/40. Ratio shared/tides 10 (95% CI 5 to 40). PASS.
- Rule 2 (floor rising): shared world median 30 years to a second problem; decoupled censored in 40 of 40. PASS by the letter, as before.
- Rule 3 (nutrition): pooled shortening -42% (95% CI -89% to 18%). Does not matter. The shared-world-only figure that crossed 25% in the partial grid is now 22% and no longer does.
- Rule 4 (cult): PASS, as before; the cult's effects are still typed in.
- The post-hoc ablation (menses route removed) is unchanged and still undercuts rule 1.
