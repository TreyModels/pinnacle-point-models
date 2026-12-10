# Revision 4 experiments: rival accounts and model freeze

**Date:** 2026-09-29  
**Status:** Experiments A–H complete; model frozen for this paper round.

In this agent model, people learn practices from other people while balancing learning against food production and reproduction. Across the preregistered runs, raising cognitive ability or imitation alone did not approach the outcome produced by combining release of learning time with capture of practices. A heritable cognitive advantage could nevertheless spread from rare founders before much culture existed, so the start-up objection was not supported in its strongest form. Developmental-budget parameters explained more variation in accumulated skill than population size and connectivity in the sampled model. Climate variability did not raise skill when release was low. The history-dependent threshold appeared only under the nominally isolated setting with sigmoid feedback, but that setting still developed many social links. None of the three headline effects passed the global 80% robustness rule.

## Scope of the test

The model tests **structural** versions of the accounts. For cognitive-first claims (Klein 2000; Harari 2014), it tests whether a change in individual learning capacity, without changing developmental budgets or capture, can start and sustain accumulation, and whether a rare cognitive variant can spread before culture rewards it. For culture-first and collective-brain claims (Henrich 2016; Muthukrishna & Henrich 2016), it tests whether better imitation alone starts accumulation and how variation attributable to population size and connectivity compares with developmental budgets. For climate-pressure accounts (Turchin 2026; Potts 1998), it tests only whether variability can produce accumulation without developmental capacity. There is no genetic-tracking alternative in the model, so it cannot test Turchin’s positive claim that culture was favored because genetic evolution was too slow.

The model cannot test shared fictions, myth, language as such, or any dated archaeological claim, including a proposed revolution around 70,000 years ago. Its mechanisms are deliberately narrower than those historical and cognitive theories.

The paper’s `p(C)` means the probability that a new variant survives its first transmissions; it is not population survival. The sigmoid mechanism used here is a repertoire-dependent feedback on effective teaching, storage, and tie reach. It is a structural retention-feedback proxy, not a direct implementation of `p(C)` and not a sigmoid on population survival.

## Provenance, run accounting, and deviations

The revision 3 code archive was unavailable. This work started from the revision 2 archive and rebuilt the four revision 3 pieces required for these tests: sigmoid retention feedback (`sigRet`, default 0), practice cost multiplier (`costScale`, default 1), carrier snapshots for marked crashes, and `tests/substitute.js`. The new cognitive, heritable-trait, fertility, and literacy mechanisms are neutral/off at their default values. `abm.html` was rebuilt from the edited sources.

All experiment seeds are defined at the top level of each run specification. Conditions that are compared use common random numbers wherever specified. Results below are means ± standard errors (SE), with the number of valid runs shown; extinctions are counted separately and remain in the means as zero-valued outcomes where the metric is defined. No simulation crashed with a software error. The raw log records each model run’s seed, parameters, metrics, and extinction flag; `H_effects` lines are set-level summaries, not extra model runs.

| Block | Model runs | Extinctions |
|---|---:|---:|
| A | 88 | 0 |
| B active and neutral variants | 1,000 | 0 |
| B all-`g=1` fertility control | 100 | 0 |
| C main cells | 32 | 0 |
| C fidelity sweep | 96 | 0 |
| D1 LHS | 250 | 3 |
| D2 isolation | 32 | 0 |
| E climate sweep | 64 | 2 |
| F threshold | 288 | 11 |
| G literacy cost | 120 | 0 |
| H sensitivity | 3,200 | 953 |
| **Total** | **5,270** | **969** |

Two implementation deviations affect run accounting and interpretation:

1. **B repeated active cells.** A loop repeated each of the eight active founder conditions with the same 50 seeds. The repeated trajectories are identical. All 1,000 B executions are preserved in the raw log, but the reported active-condition estimates use the 50 unique seed records per condition. The original console summary also paired the single-founder active cells with the five-percent neutral control. The table below recomputes all comparisons from the raw log, matching each active introduction to its correct dose-matched neutral control. This corrects the pairing without changing the preregistered criterion.
2. **H run count and interruption.** H was implemented as separate cells for the three requested contrasts: 8 runs per set for the four release-by-capture cells, 4 for the two developmental-share settings, and 4 for the two storage settings. That is 16 runs per parameter set, or 3,200 runs, twice the approximate 1,600-run estimate. The original process stopped partway through set 39; a resume script skipped every recorded cell and completed only missing cells. No completed H run was repeated, and all 200 parameter sets were completed.

The fertility control also misses its stated one-SE population-size tolerance: with all women at `g=1`, enabling the specified individual-fertility weighting changed population size by −40.24 ± 18.71 (paired n=50), while skill changed by +0.0245 ± 0.0466. Skill is within one SE; population size is not. The weighting uses each woman’s model productivity multiplier relative to the band mean, so it affects fertility even when all `g` values are 1. B’s selection results are therefore reported with this control failure visible.

## Rebuild and regression checks

With the new mechanisms neutral/off, `grid` and `capture` reproduce the revision 2 baseline exactly. The rounded grid skill cells are 0.07, 0.43, 0.34, and 1.99, with log interaction −0.11; capture skills are 0.45, 0.56, 0.62, 0.75, 0.81, and 0.83, with Spearman ρ=1.00.

| Revision 3 rebuild check | Result | Benchmark in supplied revision 3 report | Check |
|---|---:|---:|---|
| Substitute: capture with adult substitution, skill | 1.559 ± 0.043, n=8 | about 1.49 | +0.069, about 1.6 of this run’s SE |
| Substitute: both, skill | 2.178 ± 0.088, n=8 | about 2.08 | +0.098, about 1.1 of this run’s SE |
| 70% crash, storage gain for carrierless material practices | 0.447 ± 0.028, n=16 | about +0.43 | within one SE |
| 70% crash, storage gain for carrierless non-material practices | 0.350 ± 0.034, n=16 | about +0.32 | within one SE |
| Threshold, sigmoid on, small / constant / large starts | 1.935 ± 0.070 / 1.919 ± 0.064 / 1.936 ± 0.037, n=16 each | about 1.73 / 1.89 / 2.02 | small and large differ by more than about 2 of this run’s SE; reported without retuning |

The threshold mismatch is retained as a rebuild deviation. The within-run comparison in F is still reported under the preregistered criteria. The other rebuild pieces match the supplied benchmarks reasonably closely.

## A. Cognitive-first: sudden cognitive upgrade

Starting from low release and low capture, each run changed one registered setting at year 750. The high-release baseline and the default-settings case are included as specified. A 70% population crash was applied after year 1,250; post-crash skill and depth are measured at year 1,500.

| Condition | Skill at 1,250 | Depth at 1,250 | Skill at 1,500 | Depth at 1,500 | Half-gain years | Recovery / pre-crash skill | Runs; extinctions |
|---|---:|---:|---:|---:|---:|---:|---:|
| Low baseline, `cog=1` | 0.0638 ± 0.0048 | 1.25 ± 0.16 | 0.0692 ± 0.0076 | 1.25 ± 0.16 | 101.0 ± 37.7 (n=4) | 1.095 ± 0.100 | 8; 0 |
| Low, `cog=1.5` | 0.1836 ± 0.0144 | 3.13 ± 0.30 | 0.1848 ± 0.0140 | 3.25 ± 0.41 | 19.1 ± 2.8 | 1.051 ± 0.114 | 8; 0 |
| Low, `cog=2` | 0.2982 ± 0.0106 | 4.63 ± 0.26 | 0.3035 ± 0.0136 | 5.38 ± 0.26 | 20.0 ± 3.8 | 1.020 ± 0.038 | 8; 0 |
| Low, `cog=3` | 0.5494 ± 0.0329 | 7.13 ± 0.30 | 0.5956 ± 0.0225 | 7.75 ± 0.65 | 22.0 ± 3.5 | 1.107 ± 0.067 | 8; 0 |
| Release only | 0.4409 ± 0.0319 | 4.25 ± 0.16 | 0.4735 ± 0.0279 | 5.25 ± 0.45 | 42.4 ± 3.2 | 1.109 ± 0.097 | 8; 0 |
| Capture only | 0.4220 ± 0.0215 | 4.50 ± 0.33 | 0.4562 ± 0.0239 | 4.50 ± 0.19 | 22.9 ± 1.9 | 1.086 ± 0.040 | 8; 0 |
| `cog=2` plus high release | 2.0980 ± 0.1251 | 10.13 ± 0.44 | 2.2557 ± 0.1740 | 11.88 ± 0.40 | 58.0 ± 6.7 | 1.074 ± 0.043 | 8; 0 |
| High release and high capture | 2.0327 ± 0.1164 | 11.38 ± 0.63 | 2.0717 ± 0.0815 | 12.50 ± 0.46 | 39.5 ± 6.5 | 1.042 ± 0.067 | 8; 0 |
| High-release baseline, `cog=1` | 0.4405 ± 0.0266 | 6.13 ± 0.44 | 0.4813 ± 0.0257 | 5.75 ± 0.62 | 50.2 ± 28.5 (n=5) | 1.112 ± 0.072 | 8; 0 |
| High release, `cog=2` | 2.1267 ± 0.0880 | 12.50 ± 0.71 | 2.2929 ± 0.1287 | 13.75 ± 0.73 | 25.1 ± 1.0 | 1.084 ± 0.058 | 8; 0 |
| Default settings, `cog=2` | 2.5274 ± 0.0827 | 13.88 ± 0.40 | 2.7133 ± 0.1200 | 15.25 ± 0.59 | 22.6 ± 2.0 | 1.078 ± 0.051 | 8; 0 |

The cognitive sufficiency ratio is **0.147**: low-release/low-capture `cog=2` reaches 14.7% of the high-release/high-capture benchmark, below the preregistered 50%. The paired `cog=2` skill gain is 0.2344 ± 0.0105 at low release and 1.6863 ± 0.1012 at high release; the low-release gain is **13.9%** of the high-release gain. The log-scale cog-by-release interaction is +0.0105 ± 0.1235 (n=8). Thus the preregistered release-dependence prediction is supported; the cog-alone sufficiency criterion is not. Better cognition alone did little compared with releasing learning time.

Half-gain time is measured from the switch to the first crossing of half the realized skill gain by year 1,250. Negative or zero gains have no half-gain time; those cells report the valid n in parentheses. Post-crash recovery ratios above 1 indicate skill at year 1,500 exceeded the pre-crash value.

## B. Cognitive start-up problem

The variant was introduced at year 100 under low capture or year 1,000 under defaults, then tracked for 1,000 years. Each cell below is 50 unique founder runs paired by seed to the matching neutral variant. Frequency is mean ± SE; the outcomes are counts out of 50.

| Culture at introduction | Introduction | `g` | End frequency | Lost: variant / neutral | Spread beyond founding band: variant / neutral | Above 50%: variant / neutral | Paired spread-rate difference ± SE |
|---|---|---:|---:|---:|---:|---:|---:|
| Little culture, low capture | One woman | 1.5 | 0.111 ± 0.034 | 40 / 47 | 9 / 3 | 5 / 0 | +0.120 ± 0.068 |
| Little culture, low capture | One woman | 2 | 0.220 ± 0.057 | 38 / 47 | 12 / 3 | 12 / 0 | +0.180 ± 0.068 |
| Little culture, low capture | 5% of women in one band | 1.5 | 0.045 ± 0.027 | 47 / 49 | 3 / 1 | 2 / 0 | +0.040 ± 0.028 |
| Little culture, low capture | 5% of women in one band | 2 | 0.130 ± 0.043 | 42 / 49 | 8 / 1 | 8 / 0 | +0.140 ± 0.050 |
| Rich culture, defaults | One woman | 1.5 | 0.065 ± 0.031 | 45 / 49 | 5 / 1 | 3 / 0 | +0.080 ± 0.048 |
| Rich culture, defaults | One woman | 2 | 0.233 ± 0.059 | 38 / 49 | 12 / 1 | 12 / 0 | +0.220 ± 0.059 |
| Rich culture, defaults | 5% of women in one band | 1.5 | 0.054 ± 0.031 | 47 / 50 | 3 / 0 | 3 / 0 | +0.060 ± 0.034 |
| Rich culture, defaults | 5% of women in one band | 2 | 0.059 ± 0.032 | 46 / 50 | 4 / 0 | 3 / 0 | +0.080 ± 0.039 |

Using a two-sided 1.96-SE check on the paired spread-rate differences, `g=2` spreads significantly more often than neutral in both little-culture introduction designs and in both rich-culture designs. The `g=1.5` differences do not pass that check. Under the preregistered criteria, the cognitive-first account is supported because the `g=2` variant can spread under little culture. Heath’s start-up problem is **not supported as a general result**: the stronger cognitive variant spreads before culture exists to reward it. The smaller upgrade is often lost and does not show a reliable rich-culture advantage over neutral.

The all-`g=1` fertility control fails the one-SE population-size check described above. This caveat matters because fertility weighting changes demography even in the absence of a cognitive variant.

## C. Imitation-first

Starting from low release and low capture, high imitation means fidelity 0.95 and teaching 0.6. The sweep holds teaching at 0.6 and varies fidelity at low and high release.

| Cell | Skill | Depth | Runs; extinctions |
|---|---:|---:|---:|
| Neither raised | 0.0711 ± 0.0037 | 0.98 ± 0.11 | 8; 0 |
| Imitation only | 0.4978 ± 0.0123 | 6.00 ± 0.45 | 8; 0 |
| Release only | 0.4045 ± 0.0232 | 5.22 ± 0.23 | 8; 0 |
| Release and imitation | 3.1818 ± 0.1183 | 16.80 ± 0.55 | 8; 0 |

| Fidelity | Low release skill | Low release depth | High release skill | High release depth |
|---:|---:|---:|---:|---:|
| 0.25 | 0.2379 ± 0.0100 | 3.86 ± 0.39 | 1.5759 ± 0.0841 | 13.00 ± 0.42 |
| 0.39 | 0.2841 ± 0.0105 | 4.54 ± 0.36 | 1.8395 ± 0.0844 | 13.29 ± 0.41 |
| 0.53 | 0.3170 ± 0.0126 | 4.66 ± 0.41 | 2.1838 ± 0.0734 | 15.56 ± 0.67 |
| 0.67 | 0.3491 ± 0.0136 | 5.74 ± 0.59 | 2.5649 ± 0.1081 | 14.22 ± 0.64 |
| 0.81 | 0.4097 ± 0.0108 | 5.98 ± 0.17 | 2.8288 ± 0.1407 | 15.30 ± 0.35 |
| 0.95 | 0.4978 ± 0.0123 | 6.00 ± 0.45 | 3.1818 ± 0.1183 | 16.80 ± 0.55 |

Each sweep cell has n=8 and zero extinctions. Imitation alone reaches **15.6%** of the release-plus-imitation skill, below 50%. The fidelity gain is 0.2599 ± 0.0187 at low release and 1.6059 ± 0.1266 at high release; the low-release gain is **16.2%** of the high-release gain. The log-scale fidelity-by-release interaction is −0.0342 ± 0.0663 (n=8). The preregistered conclusion is that imitation alone is insufficient as a starter in this model; the small-modification cascade depends strongly on learning opportunity.

## D. Collective brain and developmental budget

### D1. Variance decomposition

The 250 Latin-hypercube parameter sets were each run once for 1,500 years. Log skill and log depth were regressed on standardized parameters and all pairwise products. Block contributions are Shapley R² shares; there is no replicate-based SE for this single fitted decomposition. Three runs became extinct; their zero skill/depth values were represented by the preregistered `log(max(1e-6, outcome))` floor.

| Outcome | Full-model R² | Population size | Connectivity | Developmental budget | Imitation |
|---|---:|---:|---:|---:|---:|
| Log skill | 0.302 | 10.7% | 4.6% | 63.2% | 21.4% |
| Log depth | 0.203 | 24.5% | 4.7% | 46.4% | 24.4% |

Size plus connectivity explain 15.4% of explained skill variance and 29.2% of explained depth variance. The budget block explains more than those two blocks combined for both outcomes. This does not support the collective-brain account as the dominant factor in this variance decomposition; it supports the developmental-budget comparison.

### D2. Isolating to two bands

The entries are the share lost, `(pre-isolation − post-isolation) / pre-isolation`; negative values mean the outcome increased after isolation.

| Release setting | Skill share lost | Depth share lost | Population before → after | Runs; extinctions |
|---|---:|---:|---:|---:|
| Low release | −24.6% ± 8.9% | −16.8% ± 13.4% | 229.1 ± 19.9 → 73.3 ± 4.2 | 16; 0 |
| Defaults | −36.8% ± 10.7% | −21.9% ± 3.6% | 317.0 ± 19.6 → 105.0 ± 7.1 | 16; 0 |

Isolation did not produce the preregistered loss; skill and depth increased on average in both settings. The default-minus-low paired difference in the share lost was −12.1 ± 14.3 percentage points for skill and −5.1 ± 12.0 points for depth (n=16), so there is no evidence that higher release reduces a positive isolation loss. D therefore partly supports the budget block, but the compound release-and-capture criterion for D2 is not met. The Tasmania analogy needs qualification in this model.

## E. Climate pressure without capacity

| Release | Climate variability | Skill | Depth | Runs; extinctions |
|---|---:|---:|---:|---:|
| Low | 0 | 0.3247 ± 0.0062 | 4.16 ± 0.28 | 8; 0 |
| Low | 0.25 | 0.2880 ± 0.0102 | 4.66 ± 0.25 | 8; 0 |
| Low | 0.5 | 0.3013 ± 0.0163 | 4.36 ± 0.32 | 8; 0 |
| Low | 1 | 0.2479 ± 0.0564 | 3.28 ± 0.74 | 8; 2 |
| High | 0 | 1.9020 ± 0.0631 | 13.52 ± 0.40 | 8; 0 |
| High | 0.25 | 1.8480 ± 0.0438 | 13.47 ± 0.43 | 8; 0 |
| High | 0.5 | 1.7890 ± 0.0553 | 13.54 ± 0.37 | 8; 0 |
| High | 1 | 2.0028 ± 0.0767 | 13.94 ± 0.54 | 8; 0 |

The paired low-release skill slope across climate variability is −0.0691 ± 0.0611 (n=8), with no significant positive rise. The preregistered pressure-versus-capacity criterion is met: variability did not raise skill under low release. This is only a result about variability without developmental capacity. The model has no genetic-tracking alternative and cannot test Turchin’s positive mechanism.

## F. Connectivity and the threshold

All runs lasted 4,000 years. Small, constant, and large starts used initial `K0` values 14, 19, and 35, then shared `K0=19` for the final 2,000 years. Each condition has n=16. Histograms show counts in skill bins `[0,.5), [.5,1), [1,1.5), [1.5,2), [2,2.5), [2.5,3), [3,∞)`; the full per-run values are in the raw log.

| Connectivity setting | `sigRet` | Start | Skill | Depth | Extinctions / 16 | Skill-bin counts in order above |
|---|---:|---|---:|---:|---:|---|
| Zero reach / neighbor / migration | 0 | Small | 1.567 ± 0.249 | 11.43 ± 1.85 | 4 | 4, 0, 1, 4, 6, 1, 0 |
| Zero reach / neighbor / migration | 0 | Constant | 2.045 ± 0.113 | 15.14 ± 0.75 | 0 | 0, 0, 1, 9, 4, 1, 1 |
| Zero reach / neighbor / migration | 0 | Large | 2.168 ± 0.084 | 13.98 ± 0.51 | 0 | 0, 0, 0, 5, 9, 2, 0 |
| Zero reach / neighbor / migration | 0.8 | Small | 1.608 ± 0.211 | 13.52 ± 1.59 | 2 | 2, 2, 1, 5, 5, 1, 0 |
| Zero reach / neighbor / migration | 0.8 | Constant | 2.049 ± 0.063 | 13.99 ± 0.72 | 0 | 0, 0, 0, 8, 7, 1, 0 |
| Zero reach / neighbor / migration | 0.8 | Large | 2.340 ± 0.073 | 14.20 ± 0.61 | 0 | 0, 0, 0, 2, 10, 4, 0 |
| Low connectivity | 0 | Small | 1.820 ± 0.193 | 13.05 ± 1.34 | 2 | 2, 0, 0, 5, 8, 1, 0 |
| Low connectivity | 0 | Constant | 2.008 ± 0.070 | 14.96 ± 0.48 | 0 | 0, 0, 0, 10, 5, 1, 0 |
| Low connectivity | 0 | Large | 2.109 ± 0.066 | 14.47 ± 0.56 | 0 | 0, 0, 0, 7, 8, 1, 0 |
| Low connectivity | 0.8 | Small | 2.050 ± 0.048 | 16.56 ± 0.55 | 0 | 0, 0, 0, 8, 8, 0, 0 |
| Low connectivity | 0.8 | Constant | 1.946 ± 0.063 | 14.34 ± 0.48 | 0 | 0, 0, 0, 11, 4, 1, 0 |
| Low connectivity | 0.8 | Large | 2.036 ± 0.052 | 15.04 ± 0.57 | 0 | 0, 0, 0, 6, 10, 0, 0 |
| Revision 3 threshold connectivity | 0 | Small | 1.473 ± 0.190 | 13.39 ± 1.76 | 3 | 3, 0, 2, 8, 3, 0, 0 |
| Revision 3 threshold connectivity | 0 | Constant | 1.895 ± 0.075 | 15.12 ± 0.53 | 0 | 0, 0, 2, 9, 5, 0, 0 |
| Revision 3 threshold connectivity | 0 | Large | 2.002 ± 0.056 | 14.86 ± 0.46 | 0 | 0, 0, 1, 6, 9, 0, 0 |
| Revision 3 threshold connectivity | 0.8 | Small | 1.935 ± 0.070 | 14.57 ± 0.62 | 0 | 0, 0, 0, 10, 5, 1, 0 |
| Revision 3 threshold connectivity | 0.8 | Constant | 1.919 ± 0.064 | 14.88 ± 0.54 | 0 | 0, 0, 1, 11, 4, 0, 0 |
| Revision 3 threshold connectivity | 0.8 | Large | 1.936 ± 0.037 | 15.24 ± 0.41 | 0 | 0, 0, 0, 11, 5, 0, 0 |

At `sigRet=0.8`, the nominally isolated small-start mean is 0.441 below the constant-start mean (2-SE threshold 0.440), and the large-start mean is 0.291 above it (2-SE threshold 0.193). Both inequalities pass the preregistered history-dependence rule, narrowly for the small start. The revision 3 connectivity setting shows no history dependence; neither does low connectivity. The histogram shows one broad positive-skill cluster in surviving runs, not two distinct positive resting states. The apparent low mode in some small-start histograms consists of extinctions, which are reported separately and are not a second cultural equilibrium.

For nominal isolation, the median band repertoire at the 2,000-year switch was 69, more than 25% from 32; `sigMid` was therefore moved once from 32 to 69, as permitted. A crucial limitation is that these settings were **not effectively disconnected**: despite `reach=0`, `neighbor=0`, and `mig=0`, the model still produced mean effective `rho` of 0.575–0.948 without the sigmoid and 0.633–0.976 with it, with roughly 4.45–7.72 links. The experiment satisfies the literal parameter settings and the history rule, but the result is not clean evidence for bistability in fully isolated bands. It is consistent with the corrected explanation that connectivity can affect starting-history differences; it does not support the revision 3 explanation that repertoire memory is too short. Fast convergence to the same state indicates one resting point, whereas the on-sigmoid nominal-isolation condition retained different end states.

## G. Is reading stored records an installed capacity?

The table repeats the five substitution cells at literacy costs `cLit=0, 10, 30`. Each cell has n=8; there were no extinctions. Entries are skill ± SE / depth ± SE.

| `cLit` | Neither | Capture only | Release only | Both | Capture with adult substitution |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0639 ± 0.0018 / 1.28 ± 0.15 | 0.3778 ± 0.0179 / 5.84 ± 0.47 | 0.4587 ± 0.0205 / 6.25 ± 0.45 | 1.9606 ± 0.0850 / 15.14 ± 0.54 | 1.4578 ± 0.0388 / 15.72 ± 0.51 |
| 10 | 0.0147 ± 0.0009 / 0.13 ± 0.05 | 0.0977 ± 0.0040 / 2.09 ± 0.21 | 0.3790 ± 0.0194 / 6.32 ± 0.31 | 1.7900 ± 0.0465 / 13.82 ± 0.31 | 1.1719 ± 0.0288 / 13.83 ± 0.56 |
| 30 | 0.0029 ± 0.0001 / 0.00 ± 0.00 | 0.0026 ± 0.0001 / 0.00 ± 0.00 | 0.2453 ± 0.0173 / 3.84 ± 0.39 | 1.2737 ± 0.0582 / 12.15 ± 0.31 | 0.7586 ± 0.0199 / 12.23 ± 0.29 |

Capture-with-adult-substitution skill as a share of “both” is **74.4%** at `cLit=0`, **65.5%** at 10, and **59.6%** at 30. Costly literacy lowers the substitution share, but it neither falls below the preregistered 50% installation threshold nor remains above the revision 3 prediction of 70% at `cLit=30`. Neither reading is supported at its stated cutoff; the result is intermediate.

## H. Global sensitivity of headline results

Two hundred Latin-hypercube parameter sets varied 47 parameters within ±50% of default, with probabilities and shares kept in [0,1], `window` restricted to 8–24, integer `nBands`, and zero-default mechanisms held at zero. Each contrast used two paired replicates per cell. Extinctions remain in the run log. Positive effects are the preregistered direction.

| Headline effect | Valid sets | Positive direction | Mean ± SE across sets | Median [IQR] | Strongest rank correlations with effect |
|---|---:|---:|---:|---:|---|
| Log release × capture interaction | 200 | 71/200 = 35.5% | 1.012 ± 0.306 | 0.000 [−0.388, 0.822] | `cog` −0.450; `explore` −0.201; `refugiaRichness` −0.168 |
| Budget interaction: costly minus cheap capture gain | 142 | 91/142 = 64.1% | 0.0281 ± 0.0101 | 0.0203 [−0.0218, 0.0689] | `costScale` −0.399; `decay` +0.200; `fidelity` −0.185 |
| Carrier-loss materiality advantage | 139 | 55/139 = 39.6% | −0.0119 ± 0.0155 | −0.0216 [−0.0807, 0.0449] | `B0` +0.211; `neighbor` +0.165; `infraGain` +0.156; `window` −0.138 |

The budget and carrier effects were unavailable in some sets because the necessary captured practices or carrierless materiality subgroups were absent; valid-set denominators are shown. Negative rank correlations mean larger values of that parameter are associated with a smaller predicted-direction effect. The strongest reversal associations are higher `cog` for the release–capture interaction, higher `costScale` for the budget interaction, and longer `window` (with weaker `teach` and `innov` associations) for the materiality advantage. These are rank correlations across this sampled parameter space, not causal estimates. All three headlines fail the preregistered 80% robustness threshold and should be described as parameter-dependent.

## Consequences for the paper

| Result | Paper treatment |
|---|---|
| A: cognition alone is insufficient; its gain depends strongly on release | Cite as a model result that better cognition does little when learning time is scarce. |
| B: `g=2` can spread from little culture | Do not present Heath’s start-up objection as established by this model; retain the fertility-control caveat. |
| C: imitation alone is insufficient | State that high-fidelity imitation needs a learning budget to start the cascade in this model. |
| D: budget block exceeds size plus connectivity | Narrow the collective-brain claim; developmental budget explains more sampled variation here. D2 does not reproduce cultural loss under isolation. |
| E: no positive low-release climate effect | Cite as support for pressure-versus-capacity only in the limited structural sense tested here. |
| F: history dependence only at nominal zero direct connectivity with sigmoid feedback | Say the threshold is more plausible in weakly connected settings, but disclose indirect ties and avoid treating this as a clean isolated-population result. |
| G: costly literacy leaves a 59.6% substitution share | Do not claim either cutoff result; describe the intermediate response. |
| H: all headline effects below 80% | Report the findings as parameter-dependent and identify the associated reversal predictors. |

## Open questions for a later round

- Would setting infrastructure-derived and sigmoid-derived tie reach to zero produce the same F result under fully disconnected bands?
- Should the fertility multiplier in B represent only the heritable cognitive trait, or the model’s broader individual productivity multiplier? The all-`g=1` control shows this distinction matters.
- How sensitive are H’s budget and carrier effects to the practice-count requirements that make some set-level metrics unavailable?
- Why does two-band isolation raise skill and depth on average in D2, and does that depend on how the model allocates population across the remaining bands?

These are open questions only. No follow-up experiments were run in revision 4.

## Files and reproducibility

- `tests/RESULTS_rev4_runs.jsonl` contains every model run, seed, parameter set, outcome, and extinction flag, plus H set-level effect rows.
- `tests/RESULTS_rev4_H_summary.json` contains the 200-set H effects, valid-set counts, medians/IQRs, and rank correlations.
- `tests/RESULTS_rev4_rebuild_checks.json` contains every run in the carrier-loss rebuild check.
- `tests/rev4_runner.js` is the fixed A–H runner; `tests/resume_rev4_H.js` resumes only missing H cells; `tests/substitute.js` is the substitution check.
- `src/model.js`, `src/exp_logic.js`, and rebuilt `abm.html` are included in the source handoff.
