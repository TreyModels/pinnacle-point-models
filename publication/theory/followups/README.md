# How groups keep complex technologies alive

Across three simulation studies, extra early practice helped groups replace specialists. The advantage of assigning people to a single craft depended on what other learners could do, especially whether they could target scarce skills. No single population size guaranteed security across technologies.

## Main findings

The latest study contains 47,920 simulated histories. Each group begins with all skills present. Availability measures the share of the final 500 model years in which the group could make the complete product. Continuity means no year in the entire 1,000-year run lacked a required skill. Model years and practice costs are hypothetical.

* **A crossover at 25 people.** With six four-step specialties, assigned specialists trailed sequential learners who could pool knowledge by 5.28 percentage points in availability. With ten years of supported practice paid for in teaching time, they led by 5.87 points. The change was 11.15 points (95% paired bootstrap interval 9.05 to 13.27). Restricting production to adults left a difference of −0.12 points with support (−1.37 to 1.12). Flexible learners targeting the scarcest skills matched or exceeded assigned specialists.
* **Continuity at 40 people.** Among assigned specialists, early practice raised uninterrupted capability from 15% to 87% of 200 runs per condition. The gain was 72 points (65 to 78.5). With only adults contributing, continuity reached 30%.
* **Complexity shifts the population requirement.** For six four-step specialties, 42 people reached 92.5% continuity with support and 33% without. At eight specialties and 56 people the corresponding rates were 92.5% and 22.5%. In the five-step stress test no run maintained continuous capability. A production gap can be temporary.
* **Backup skills help until upkeep overwhelms practice.** At 40 people with support, moving from one flexible skill to two raised continuity from 32% to 97% with 1% annual loss plus upkeep and switching costs. In an exploratory scenario where keeping two skills exceeded ordinary practice time, continuity fell from 91% to 75%. These are separate assumptions about forgetting. Neither rate is an archaeological estimate.
* **Output and reliability differ.** Giving single-skill workers an assumed 50% productivity premium reversed the output ranking of one- and two-skill workers at 25 people with support and no extra costs. This scoring assumption had no effect on learning.

### First tested population reaching 90% continuity

Four-step specialties, assigned roles, all skilled ages count. Each point has 200 runs. The coarse grid gives observed crossings, not exact cutoffs. For example, the earlier finer six-specialty study reached 90% without support at 58 people, between the latest grid points of 54 and 66.

| Specialties | No extra practice | Supported practice |
|---:|---:|---:|
|2|18|14|
|4|44|28|
|6|66|42|
|8|88|56|
|10|110|90|
|12|132|108|
|16|176|144|
|20|260|180|

## Data and reproduction

Source branch explore/ecology-acquisition-theory, reference commit d94e0b34a37e9e279aa2cf32815e380a40f663e0. The three studies share code. They test sensitivity to assumptions and do not constitute independent empirical evidence. All intervals are pointwise. The schedules also change survival by age while holding expected lifespan constant.

1. [Earlier controls](previous/README.txt) cover 33,750 runs and archaeological repertoire sensitivity. The archived Test 1 data are included as t1.csv.
2. [Band sizes](bands/README.txt) covers 22,200 runs. The directory includes Runs.csv and Percentages.csv. The scripts generate intermediate per-size files.
3. [Latest study](study/README.md) includes the [initial plan](study/PLAN.txt), [population sweep](study/grid.csv), [cost and replication summaries](study/cost_summary.csv), [paired estimates](study/paired.csv) and [cross-model assessment](study/synthesis.md). The 47,920 runs comprise 24,320 sweep, 12,000 cost, 3,600 fresh comparisons and 8,000 exploratory follow-ups. The four-step refinement and overload tests came after the initial runs.

Use a separate clean directory for each study and install its requirements with Python 3.12. In study, build.py and extra.py optionally regenerate the included costcore.py, extra_core.py and extra_run.py. The generators were checked against all three files. verify.py replays 24 original cases. For archive integrity run sha256sum -c SHA256SUMS from this directory before regenerating data.
