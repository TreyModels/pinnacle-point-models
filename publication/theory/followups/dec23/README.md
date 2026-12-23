# How long can a band keep making a tool?

Exploratory experiments for The Ecology of Cumulative Technological Knowledge, 23 December 2026

## What changes when practice comes earlier?

Consider a band of 40 in which each member has one of six specialties. Suppose we offer each new member twelve additional attempts a year for ten years. Does it matter whether we start as soon as she joins the band or wait ten years?

| Model ages offered extra practice | Availability in final 500 years | Uninterrupted for 1,000 years | Uninterrupted with producers aged 10 or older |
|---|---:|---:|---:|
| None | 97.67% | 4% | 0% |
| 0–9 | 99.97% | 89% | 34.5% |
| 10–19 | 98.93% | 20% | 1.5% |

Each row uses the same 200 fresh seeds. The early offer improves continuity over the later offer by 69 percentage points (paired 95% bootstrap interval 61.5 to 76.5). Restricting production to those aged at least ten reduces the difference to 33 points (26 to 39.5). An earlier start therefore matters even if the learner has to wait until ten to contribute.

This additional experiment followed inspection of the main results. It holds mortality, teacher and retry eligibility, and the nominal annual bonus fixed. Provisioning consumes no mentor slots in either arm. Someone may die, master the skill or exhaust an acquisition budget before becoming eligible for the later offer. Founders start at ten already skilled. There is no age advantage in the learning rate. The comparison concerns when extra attempts become available in this particular system. It cannot establish that children learn faster, or that the two groups used equal resources.

## What produced the original difference?

The following experiments use a separate set of 200 seeds and the same six four-step specialties. The baseline has no juvenile stage. The changes accumulate down the table. Each row scores the same simulated histories twice, once counting every holder and again counting only holders aged at least ten.

| Arrangement at 40 people | All-age continuity | Age 10+ continuity |
|---|---:|---:|
| A. Original baseline | 18% | 2.5% |
| B. Introduce juvenile survival and adjust later mortality to preserve expected lifetime | 6.5% | 0.5% |
| C. Also require age ten to teach or retry after abandonment | 5.5% | 0.5% |
| D. Also offer the early bonus without charging a teaching slot | 86.5% | 26% |
| E. Require an available teaching slot for support | 88.5% | 29.5% |

The change from C to D is 81 points (75 to 86.5) when all ages count. Charging teaching slots then changes continuity by 2 points (−4 to 8). At this setting the large improvement comes when extra attempts become available. These increments depend on the order in which I introduce the rules. The contrast between A and E with a fixed age-ten cutoff is 27 points (20.5 to 33.5). In the original paper the baseline counted everyone, so its comparison with supported adult production also changed eligibility. Keep the original results and label these as a fresh sensitivity study.

## Who knows what at the outset?

At 40, reducing one specialty to a single founding holder leaves all six present. Continuity for assigned specialists changes from 18% to 13.5% without support and from 88.5% to 83.5% with support. The advantage survives this imbalance. These runs say little about a group having to invent a missing craft.

At 25, start each person with one skill, distributed as evenly as possible in every group. Average availability in the last 500 years is as follows.

| Learning rule | Baseline | Supported with slot cost |
|---|---:|---:|
| Assigned a scarce skill at birth | 82.94% | 97.08% |
| Fixed sequence, can accumulate six | 88.95% | 92.15% |
| Can retarget, can hold one | 93.57% | 98.35% |
| Can retarget, can hold six | 99.99% | 100% |

The assigned advantage over the fixed sequence changes by 10.94 points (9.21 to 12.76). The reversal survives equal initial holdings. Allowing a learner to reconsider which scarce skill to pursue still helps even with a one-skill cap. None of the 200 supported assigned bands in this balanced condition achieved full continuity. Winning on availability is a different claim.

## How much has to transfer between crafts?

In the reconstructed 19-phase bow repertoire, the median largest remaining learning step was 19, 10, 6, 4 and 3 phases when each phase of each intermediate craft transferred with probability 0, .25, .50, .75 and 1 respectively. At .50 the range was 3–11. Across 1,000 paired draws the particular product prerequisites tested gave identical results to unrestricted ordering. The test leaves the order of operations within a craft open. The transfer rates are illustrative. Report three phases as the full-transfer endpoint. Adding possible paths cannot worsen an optimum if old paths remain available.

## Reporting and replication

Append these findings to §§5.1 and 6.2 with the new eligibility rules in Appendix B. Preserve the distinction between availability, annual coverage and transmission. A skill can be rediscovered between annual observations. None of the intervals quantifies prehistoric uncertainty.

From the extracted archive run python3 run.py, python3 analyze.py, python3 timing.py and python3 timing_summary.py in study, then python3 experiment.py in transfer. The main script uses three forked workers on macOS. Tested with Python 3.10, Numba 0.57.0, NumPy 1.24.3 and pandas 2.3.3. The source model comes from publication/theory/followups/study in TreyModels/pinnacle-point-models at 327d778. Scripts check baseline agreement, matched observations and outcome bounds. See PLAN.md and transfer/README.md for design details.

In runs.csv, cap −1, 0, 1 and 6 follow the four learning rules in table order. Founders 0 uses the archive defaults, 1 gives one balanced skill per person and 2 gives the first skill a single holder. Profiles 0 and 1 coincide for assigned and one-skill flexible bands. The 24,000 main rows include these duplicate controls. They are paired conditions, never 24,000 independent histories. Timing uses 600 rows with start −10 indicating no bonus. Both analyses resample whole seed pairs 10,000 times for pointwise percentile intervals. Random streams can diverge after decisions change. The 10,000 transfer evaluations share 1,000 random masks across conditions. These exploratory studies use no new archaeological observations.
