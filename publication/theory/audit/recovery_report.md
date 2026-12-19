# Right-censored recovery analysis

19 December 2026. Historical P21 and P21b archive reanalysis and 300 prospective follow-up worlds, with 50 distinct matched seeds per condition. Specification committed aec93a3 before execution. All new runs completed, no errors. The archived and fresh model implementation keeps one candidate cue per mark, tests imperfectly observable cues, and measures time until any held working practice appears after interruption. This is distinct from acquisition of an opaque production chain and uninterrupted skill retention.

Administrative censoring at 300 years is common to all worlds. Primary analysis uses the Kaplan–Meier survival curve and restricted mean time to recovery (RMST, restricted at 300), which equals the mean of min(T,300) in these complete common-followup cohorts. Event probability and number not recovered are separately reported. Median is first integer time S≤.5, undefined when unavailable. Paired percentile intervals resample 50 world seeds 10,000 times. Results are conditional on modeled parameters. Seed equality matches environmental histories, but divergent behavior consumes different random numbers, so no claim of identical demographic trajectory is justified.

The all-world primary outcome includes pre-break failures. This matches historical practice and avoids conditioning on a mark-dependent intermediate; a selective analysis restricted to pre-break successes would have a different estimand. Archived high-difficulty cells already show pre-break success varies between q=.1 (.76), q=.2 (.44) and q=.35 (.60), and marks created/surviving are endogenous. That explains how an apparent q dip may combine the effects of discovery and inheritance. It does not identify an isolated causal mechanism. The new experiment reproduces distributions qualitatively but the specific local dip is not confirmed by the prospective test.

| New arm | Recovery n/50 | KM median | RMST | RMST minus baseline (paired 95% interval) |
|---|---:|---:|---:|---|
| No marks baseline | 35 | 135 | 171.06 | reference |
| Place marks only q=0 | 39 | 102 | 141.20 | −29.86 (−69.04, +9.98) |
| q=.1 | 39 | 1 | 93.02 | −78.04 (−124.72, −30.96) |
| q=.2 | 38 | 2 | 106.22 | −64.84 (−115.66, −14.20) |
| q=.35 | 45 | 1 | 58.70 | −112.36 (−157.48, −67.80) |
| q=1 | 42 | 1 | 64.42 | −106.64 (−150.90, −62.12) |

Targeted comparison of q=.2 vs q=.1 yields +13.20 RMST years (−37.56, +63.70); q=.2 vs q=.35 yields +47.52 (−1.30, +95.56). Both intervals overlap zero. The original discrete median spike at q=.2 (=43 years; adjacent q=.1 and q=.35 both median=1) therefore cannot be considered a robust nonmonotonic discontinuity. Its new median is only 2 years. Event recovery differences versus baseline are imprecise except q=.35 (+0.20, interval +.06 to +.36). Strongly reduced restricted waiting time under named marks is more secure than an increase in eventual recovery probability over this horizon. All reported times are model units.

In archived high-difficulty P21 the baseline, trace, decoy and place arms had event recovery probabilities .68, .72, .52 and .80 and RMST 200.4, 97.88, 205.92 and 173.60 respectively (25 worlds per arm). The historical median 185 vs 2 obscured tail nonrecovery; 7 of 25 trace worlds had no observed event versus 8 baseline. Kaplan–Meier representation makes this visible. Marks can improve discovery while their benefit is variable across worlds and conditions. Because the underlying model differs from the opaque-sequence search and the outcome is first discovery, it is best reported as supporting supplementary evidence on information access and recovery, not proof of a shared quantitative retention scale. The independent P21 model uses other parameterization and censoring duration; keep its historical comparison separate.

Reproduce archived/fresh summary, full paired contrasts, step-function curve data and vector figure with python3 recovery_analysis.py. New run command python3 run_recovery.py 1 (resumable, no need to execute completed work). All archive analyses continue to preserve the old 301 convention in a labeled field solely for historical sensitivity comparison; 301 never enters the primary restricted mean or observed event analysis.
