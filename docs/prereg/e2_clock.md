# E2 pre-registration: a broadcast clock for bands that forage apart

Written 13 Dec 2026, before any outcome run. Only unit tests and timing runs (a few worlds, outcomes not used for any
choice below except that the error grid was set after seeing that errors this large break a local convention at short
separations) were run before this file was committed. Code: `models/clock/clock.py` (meeting clock), `models/clock/cult_clock.py`
(P19 world, copy of `models/cult_network/cult.py` with the meeting schedule and a mortality buffer added; with no schedule it
reproduces P19 exactly, tested), `run_e2.py`, `analyze_e2.py`.

Labels: **[M]** measured from `tide.py`; **[A]** assumed; **[P]** inherited from P19.

## Question

Bands forage apart for T days. Two or more bands who are at the same place on the same day meet. A meeting lets knowledge pass
(P19 visits) and buffers adult mortality. Which rule for deciding when to return keeps meetings going? At what T does a local
convention fail, and does the moon pull ahead?

## Regimes

| Regime | Rule | Label |
|---|---|---|
| none | No rendezvous. Only chance meetings of neighbouring bands, 0.05 per neighbour pair per year (P19 visit 0.2 x contact 0.25) | [P] |
| local | Each band counts days. Next return = T x (1 + delta_i) + count noise. delta_i fixed per band, sd d. Count noise sd sqrt(T q) days (q = miscount probability per day counted). Bands that meet adopt a common phase (rendezvous: restart from that day; chance meeting: average the planned dates). Nothing else re-synchronises | [A] |
| moon | Each band counts half-lunations (new or full moon, 14.765 d), round(T / 14.765) of them. Each unit counted is miscounted with probability q (+-1 unit). No drift. The moon is read at arrival, so the day error (sd 0.5 d) does not accumulate. Bands that meet adopt the rounded mean count | [A] |
| perfect | Error-free convention, everyone returns every T days. A ceiling, not a rival | [A] |

All regimes have the same chance meetings (they are what re-synchronises a local convention). Start: all bands in phase.
Two bands meet if they arrive within 1 day of each other (a 2-day stay). One regional gathering place. T is swept:
15, 30, 60, 120, 240, 480, 960, 1920 days. Counting error and drift: q in {0.0005, 0.002, 0.008} per unit; d in
{0.0002, 0.001, 0.004}. Main case: q = 0.002, d = 0.001 (about 0.7 days of count noise and 1 day of drift at T = 480). The same q
is applied to moon units and to days. This favours the local clock on the number of units counted only if moon units are
longer, which they are not: a moon miscount costs a whole unit. That is the moon's weakness and it is kept.

## Downstream world (P19, `cult_clock.py`)

P19 world: 10 bands of 25, 4 coastal, contact multiplier 0.25 for chance meetings and marriage, N_D = 200 [P], sigma = 0.3,
3,000 years, last 1,000 scored [P]. Food comes only from tide.py pair probabilities through P19 rules [M]. No learning
multiplier is added. Knowledge passes at meetings by P19 visit rules (5 encounters each way per meeting, at most 4 meetings
per pair per year count) [A cap].

Mortality buffer [A]: adult hazard of band b in year t is md x (1 - s_buf x min(1, meeting days / 2)), s_buf = 0.3.
Sensitivity: s_buf = 0.

Arms: P19 `none` (contact is the only knowledge route) and `tide` (the story). Main case is the small, low-contact cell
(10 bands, contact x0.25), where P19 found tide stories at 0.97 and no cult at 0.65 on M1.

## Measures

Encounters (clock layer, scored in years 500 to 1,000 of 1,000 in the clock-only grid, last 1,000 of 3,000 in the world runs):
- E: rendezvous meeting days per band per year.
- hit: share of band arrivals at the gathering place that found at least one other band.
- cover: share of band-years with at least one meeting of any kind.

Downstream (P19 summary, last 1,000 years):
- primary: M2 = share of band-years in which the band holds a forecaster ("bandfc").
- band survival: S40 = mean over band-years of (1 - adult hazard)^40, the chance an adult survives 40 adult years.
- secondary: M1 (some adult holds a working forecast in 90% or more of the final 1,000 years), held share.

## Runs and seeds

- Stage A, clock only: all regimes x T x d x q (local, moon), plus none and perfect per T. 600 years, 20 seeds.
- Stage B, main case worlds, 24 seeds per cell: arm none: none, local, moon, perfect x 8 T. Arm tide: none, local, moon x 8 T.
- Stage C, sensitivity worlds, arm none, 12 seeds: T in {60, 240, 960}, local and moon, four corners of (q, d); and s_buf = 0 at the main
  error level, 24 seeds.
Seeds are paired: the same seed gives the same P19 world seed and clock seed in every regime.

## Pre-set descriptive rules (graded effects with 95% intervals come first; these are verdict labels)

Intervals: bootstrap over seeds, 2,000 resamples, 95% percentile; paired differences within seed.

1. **Local fails** at the smallest T where local E is 0.75 or less of the perfect E (Stage A, main error level). Also reported: where local E falls below
   none (should not).
2. **Moon pulls ahead on encounters** at the smallest T where moon E / local E >= 1.25 and the paired difference interval excludes 0.
3. **Moon pulls ahead downstream** at the smallest T where, in Stage B arm none, the paired moon minus local difference interval excludes 0 and
   is at least 0.05 on M2 (bandfc) or at least 0.02 on S40.
4. **Verdict**: SUPPORTED if rules 2 and 3 are both met, and both at T no larger than 1,920. PARTIAL if rule 2 only (encounters, no downstream gain).
   NOT SUPPORTED if neither. Arm tide is reported with the same rules; a ceiling there (M2 at 1.0 in all regimes) is a finding, not a failure of the rule.
5. Near-misses are listed: cells where only the interval or only the size threshold is met, and cells within 20% of a threshold.
6. Reverse: any T where moon is below local by the same margins is reported.

## What is built in by assumption

Gathering place and its location are known to all bands. Miscount rates, drift rates, 1-day tolerance, 0.5-day moon reading
noise, buffer size and its form are assumed. A rendezvous costs no food or time. Pairs outside P19 neighbour range can meet at
the rendezvous (more connected than P19). Model years are not calibrated to real dates.
