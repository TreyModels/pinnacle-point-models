# E2 baseline check: why 0.83 and not 0.65 for no clock

Run 13 Dec 2026. Code: `models/clock/run_e2_baseline.py`, `models/clock/analyze_e2_baseline.py`. Data: `results/e2_baseline/runs.jsonl` (2,500 worlds). Table output: `results/e2_baseline/summary.txt`.

Cell: 10 bands, contact x0.25, no story (arm none), N_D = 200, sigma 0.3, 3,000 years, last 1,000 scored. M1 is the share of seeds in which some adult holds a working tide forecast in 90% or more of the last 1,000 years.

## Cause

There is no rule that differs. It is sampling noise, plus a small side effect from the mortality buffer.

I compared the two codes line by line (`diff models/cult_network/cult.py models/clock/cult_clock.py`) and the clock layer (`models/clock/clock.py`). With no clock, the rules are the same.

| Item | P19 | E2 no-clock arm | Same? |
|---|---|---|---|
| Meeting rule | each neighbour pair meets with probability 0.2 x 0.25 = 0.05 per year | each pair meets with probability 0.05 per year (`bg`) | yes |
| Neighbour pairs | distance 1.6 or less on the same layout | same layout and cut-off | yes |
| Encounters per meeting | 5 each way | 5 each way, at most 4 meetings per pair per year count; two meetings in one pair-year cannot happen, so the cap never binds | yes |
| Run length, burn-in, scoring | 3,000 years, last 1,000 | same | yes |
| Metric (M1, M2) | same function | same function | yes |
| Food from tide.py | same pair table, N_D = 200 | same | yes |
| Seeds | world seed s | same world seed s, but the meetings are drawn in the clock layer from a different random stream | no, stream differs |
| Mortality buffer | none | adult hazard cut by up to 0.3 x (meeting days / 2); about 0.16 meeting days a year with no clock, so about 2.4% off the hazard | no, small |

Two things follow. First, the world is chaotic. A different random stream gives a different draw for the same seed. Second, M1 is 0 or 1 per seed and the true rate in this cell sits near 0.7. With 24 seeds the standard error is about 0.09. So 0.83 and 0.65 are both ordinary draws around 0.7.

The pre-registration's 0.65 was copied from P19's 40 seeds. It was not an independent expectation.

## Proof

1. Smallest change: run E2's world with no schedule (`sched=None`). That is the P19 code path. Nothing else is touched.
2. It reproduces P19 exactly. On seeds 1 to 40 the M1 flag is identical to `results/p19_thresh.jsonl` on 40 of 40 seeds. M1 = 0.650.
3. Same cell, E2's clock-layer no-clock arm, buffer off, same seeds: seeds 1 to 24 give 0.875 (the stored E2 buffer-off check also gave 0.875). Seeds 1 to 24 on the P19 path give 0.708. Same seeds, different random stream, 0.17 apart.
4. With 100 seeds the gap goes away:

| Arm | Seeds | M1 | 95% interval |
|---|---|---|---|
| P19 code path (no clock) | 1 to 40 | 0.650 | |
| P19 code path (no clock) | 1 to 100 | 0.720 | [0.630, 0.800] |
| E2 no-clock arm, buffer off | 1 to 24 | 0.875 | |
| E2 no-clock arm, buffer off | 1 to 100 | 0.670 | [0.580, 0.760] |

The two arms agree within their intervals. The buffer is not the cause: buffer off still gave 0.875 on 24 seeds.

## Main E2 comparison under the P19-matched setting

Setting: no buffer (P19 has none), 100 paired seeds (1 to 100), main error level (q = 0.002, d = 0.001), arm none. Intervals: bootstrap over seeds, 2,000 resamples, 95% percentile; differences paired within seed. Encounters are rendezvous meeting days per band per year in the last 1,000 years.

| T (days) | moon / local encounters | M1 local | M1 moon | M1 moon - local | M2 local | M2 moon | M2 moon - local |
|---|---|---|---|---|---|---|---|
| 60 | 1.19 [1.18, 1.19] | 1.00 | 1.00 | 0.00 [0.00, 0.00] | 0.98 | 1.00 | 0.02 [0.02, 0.02] |
| 120 | 1.27 [1.26, 1.28] | 1.00 | 1.00 | 0.00 [0.00, 0.00] | 0.84 | 0.98 | 0.14 [0.14, 0.15] |
| 240 | 1.38 [1.37, 1.40] | 0.95 | 1.00 | 0.05 [0.01, 0.10] | 0.59 | 0.78 | 0.18 [0.16, 0.21] |
| 480 | 1.40 [1.36, 1.43] | 0.80 | 0.96 | 0.16 [0.08, 0.24] | 0.46 | 0.59 | 0.13 [0.09, 0.16] |

No clock for reference: M1 0.67, M2 0.36 at every T. The full grid (15 to 1,920 days) is in `results/e2_baseline/summary.txt`. At 960 days: ratio 1.25 [1.21, 1.28], M1 difference 0.05 [-0.05, 0.15], M2 difference 0.03 [-0.01, 0.07]. At 1,920 days: ratio 1.17, M1 difference 0.00 [-0.10, 0.10].

## Do E2's conclusions change?

No. The moon's advantage holds.

- Encounters: the moon's ratio is 1.25 or more from 120 days, with intervals well above 1. Rule 2 is met at 120 days, as before.
- Downstream: the M2 gain is 0.14 at 120 days, 0.18 at 240 and 0.13 at 480, with intervals that exclude 0. E2 had 0.18, 0.14 and 0.15. Rule 3 is met at 120 days. Verdict: SUPPORTED, unchanged.
- M1 is now tighter and shows a gain. At 480 days the moon is 0.16 above local, with an interval that excludes 0. E2 said the M1 gap was at most 0.12 with intervals that include 0 above 120 days. With 100 seeds the 480-day gap is clear. This is a small strengthening.
- The moon's lead fades by 960 days and is gone at 1,920 days, as in E2.

What does change is the no-clock baseline. Any statement of the form "M1 0.83 with no clock" is a 24-seed draw. The no-clock M1 is about 0.7. The gain from any clock over no clock is larger than E2 reported on M1 (1.00 against about 0.7, not 0.83).

## Which number the paper should use

- For the no-clock, no-story cell, use the P19 code path with 100 seeds: M1 = 0.72 [0.63, 0.80]. The E2 clock-layer arm at 100 seeds gives 0.67 [0.58, 0.76]. Both are consistent. If one number is wanted for both papers, say "about 0.7".
- Do not use 0.83. Replace E2-06's M1 0.83 with 0.67 [0.58, 0.76] (E2 arm, 100 seeds, buffer off).
- P19's 0.65 (40 seeds) is inside the interval. It can stay as a P19 number if it is given with its n = 40, but it is better to give 0.72 with 100 seeds.
- Conflict C7 can be closed: not a code difference, a seed-noise difference. Pre-registered expectation of 0.65 was a copied number.

## Limits

- The buffer-off setting drops the assumed mortality buffer. E2's main results with the buffer (24 seeds) are in `results/RESULTS_e2.md` and agree in direction and size.
- The 100-seed runs use one set of seeds shared across arms, so no-clock M1 is the same at every T by design.
- M1 at 0 or 1 per seed needs many seeds. Report M2 and S40 beside it.
