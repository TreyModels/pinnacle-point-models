# E2 results: a broadcast clock for bands that forage apart

Pre-registration: `docs/prereg/e2_clock.md` (committed in ea3e7a4 before any outcome run). Code: `models/clock/`. Full tables:
`results/e2/tables.md`, `results/e2/summary.json`. Raw worlds: `results/e2/stage{A,B,C}.jsonl`. Model years are not calibrated to real dates.

## Short answer

Local conventions start to fail at a separation of about 120 days. The moon clock pulls ahead from 120 days and its lead is largest at 240 to 480 days. Past about 960 days both clocks meet so rarely that the lead shrinks again. The first effect is on meetings. The second, on the forecast in the no-story world, is large. Where the story is present, the forecast is at the ceiling in every regime, so the clock adds almost nothing there.

Main error level: miscount probability 0.002 per unit counted, drift 0.001 per day. Cell: 10 bands, contact x0.25, P19 rules.

## Meetings (Stage A, 20 seeds; clock only)

Rendezvous meeting days per band per year, main error level.

| T (days) | perfect | local | moon | local / perfect | moon / local [95%] |
|---|---|---|---|---|---|
| 15 | 24.3 | 24.0 | 24.2 | 0.99 | 1.01 [1.00, 1.01] |
| 60 | 6.08 | 4.60 | 5.42 | 0.76 | 1.18 [1.16, 1.20] |
| 120 | 3.04 | 1.89 | 2.39 | 0.62 | 1.26 [1.23, 1.30] |
| 240 | 1.52 | 0.77 | 1.06 | 0.51 | 1.38 [1.32, 1.43] |
| 480 | 0.76 | 0.35 | 0.48 | 0.46 | 1.37 [1.27, 1.47] |
| 960 | 0.38 | 0.20 | 0.23 | 0.52 | 1.17 [1.07, 1.29] |
| 1920 | 0.19 | 0.12 | 0.13 | 0.61 | 1.14 [0.99, 1.31] |

Chance meetings alone give 0.16 meeting days per band per year. A local convention with the main errors finds a partner on 99% of arrivals at 15 days and on 54% at 240 days. The moon finds one on 70%.

Threshold by error level (rules 1 and 2): the larger the counting error or drift, the shorter the separation at which local fails. Local fails at 60 days with q = 0.008 or d = 0.004, at 120 days at the main level, and at 240 days when both errors are small (q = 0.0005, d = 0.0002). With the smallest errors the moon never reaches a 1.25 ratio within 1,920 days (ratio 1.11 [1.06, 1.16] at 240 days). Full grid in `tables.md`.

## Downstream, no story (Stage B, arm none, 24 seeds, paired)

M2 is the share of band-years with a forecaster. S40 is the chance an adult survives 40 adult years (this includes the assumed mortality buffer).

| T | none | local | moon | moon minus local, M2 [95%] | moon minus local, S40 [95%] |
|---|---|---|---|---|---|
| 15 | 0.38 | 1.00 | 1.00 | 0.000 | 0.001 [0.001, 0.002] |
| 60 | 0.38 | 0.98 | 1.00 | 0.021 [0.018, 0.024] | 0.018 [0.017, 0.018] |
| 120 | 0.38 | 0.80 | 0.98 | 0.184 [0.144, 0.241] | 0.021 [0.020, 0.022] |
| 240 | 0.38 | 0.62 | 0.76 | 0.141 [0.099, 0.181] | 0.017 [0.015, 0.019] |
| 480 | 0.38 | 0.46 | 0.61 | 0.153 [0.080, 0.220] | 0.008 [0.007, 0.009] |
| 960 | 0.38 | 0.41 | 0.49 | 0.079 [0.016, 0.144] | 0.003 [0.002, 0.004] |
| 1920 | 0.38 | 0.41 | 0.47 | 0.050 [-0.026, 0.122] | 0.001 [0.001, 0.001] |

Any clock beats no clock up to about 240 days. A local convention is no better than no clock from 960 days on (M2 gain 0.03 [-0.05, 0.10]). The moon keeps a small gain (0.10 [0.03, 0.18] at 960 days). The perfect clock reaches 1.00 to 480 days and 0.79 at 1,920 days, so most of the possible gain is still lost at long separations.

M1 (forecast held in 90% or more of the last 1,000 years) is at 0.83 with no clock and 1.00 with any clock up to 240 days. Moon minus local on M1 is at most 0.12, with intervals that include 0 above 120 days.

Survival effects are small because they come only from the assumed buffer: S40 goes from 0.305 (no clock) to 0.43 (perfect, frequent meetings). Moon minus local never exceeds 0.021.

## Downstream, with the story (Stage B, arm tide)

M2 is 1.00 in every regime at every separation, except one moon seed at 30 days. The story keeps the forecast alive even with sparse contact, so the clock has nothing to rescue. Survival differences match the no-story arm (the buffer is the same). This is a ceiling, as the pre-registration allowed.

## Verdict against the pre-set rules

- Rule 1, local fails (local at 0.75 of perfect or less): 120 days.
- Rule 2, moon ahead on meetings (ratio 1.25 or more, interval above 0): 120 days.
- Rule 3, moon ahead downstream (M2 diff 0.05 or more, or S40 diff 0.02 or more, interval above 0): 120 days in the no-story arm. It is met on M2 (0.184) and on S40 (0.021, just over). In the story arm rule 3 is met only through S40 at 120 days (0.021), which rests on the assumed buffer. The honest reading there is that M2 shows no gain.
- Verdict: **SUPPORTED** in the no-story world; in the story world the downstream gain is only the survival buffer.
- Near-misses: S40 differences of 0.017 to 0.018 at 60 and 240 days (just under 0.02, interval above 0). M2 at 1,920 days 0.050 with an interval that includes 0. M2 at 60 days is 0.021 (interval above 0, below 0.05).
- Reverse: none in Stage B. In Stage C, with the smallest errors at T = 60, moon has fewer meetings than local (-0.48 days per band-year [-0.57, -0.36]) and a lower S40 (-0.007). The moon's whole-unit miscount can cost more than local's small day errors.

## Sensitivity (Stage C)

- Error size: the moon lead on M2 at 240 days stays positive at all four error corners (0.14 to 0.27). At 960 days it is positive only with large drift and small counting error (0.154 [0.025, 0.273]); the other corners include 0.
- No mortality buffer (s_buf = 0, 24 seeds): M2 gains hold (moon minus local 0.194 [0.140, 0.253] at 240 days). So the M2 result comes from knowledge passing at meetings, not from the buffer.

## Assumptions that matter

- The moon counts whole half-lunations; the same miscount rate q is applied per unit to moon units and to days. A different rate for moon units would move the thresholds.
- Local bands start in phase and are re-synchronised by chance meetings of neighbours (0.05 per pair per year) in every regime. Without that floor local would fail sooner.
- One regional gathering place that every band knows. A rendezvous costs no food. Pairs outside P19 neighbour range can meet there, which makes the network more connected than P19.
- The mortality buffer (30% off adult hazard at 2 or more meeting days a year) is assumed. Food comes only from tide.py pair probabilities through P19 rules. No learning multiplier was added.

## What went differently from the plan

Stage B ran all 24 seeds per cell. Stages A and C ran as pre-registered. The run was restarted once with 4 workers after the other model jobs finished (it is resumable and no results were discarded).
