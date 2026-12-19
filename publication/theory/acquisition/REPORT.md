# Experiment A: finite acquisition and demographic persistence

## Main result

A theoretically derived finite-acquisition probability predicts competence and approximately locates the persistence transition of the independent E3 implementation. Its success is restricted to a search-and-transmission architecture with geometric mortality, fixed opaque tasks and annual investment. Separate response distributions are needed for distinct search policies. An analytical approximation incorporating teacher congestion explains late competence much better than an always-taught learner, but a simple log-search ratio is slightly better for predicting the strict binary persistence criterion within the tested held-out sample. That sample is heavily polarized. These outcomes support the finite-acquisition framework inside this model family, without establishing any universal cross-family scaling law.

## Evidence and provenance

Prospective experiment A specification committed as `36189a3`. Predictions for 80 independent held-out configurations were generated from the training grid and committed as `a740d01` **before** held-out worlds were executed; SHA256 of prediction CSV `ac6c059d4c6583dd1412b4c2b3b62ca92da55d1d10e1c53b3297b4c1423b50b7`. Refined boundary and partial-feedback analyses, informed by initial findings and therefore a distinct prospective extension, committed as `a35fae7` before new worlds. Code commit `3eb98ec` implements all phases. `registry.json` identifies phases, version, seeds and status; raw rows contain exact parameters, seed, execution seconds and outcomes. `results/acquisition/manifest.json` records file hashes and row counts. The original archives and source were not edited.

All eight simulation phases completed (31,360 recorded worlds; some easy focal arms with identical m=1 repeat the same shared seeds, so this is not a total of independent observations). An additional 21 isolated cells, each with 100,000 iid rank and lifetime draws, directly validate the acquisition formula. The parameter-space designs are Latinized random draws and targeted grids rather than full factorials, covering the planned values of k, V, A, f, W, N, cap and lifetime. All 8 unit tests pass. No code uses external compute resources. Results use Python 3.10, NumPy, pandas, Numba and matplotlib on the local Mac.

## 1. Exact individual probability

Let S=V^k and B_t=floor(A*m*t). Under uniform search without replacement Pr(R≤B_t)=min(1,B_t/S); under replacement it is 1−(1−1/S)^B_t. With geometric survival q=exp(−1/L), end-of-year mortality and strict spending threshold, teaching changes search progress alone. The budget permits H=floor(W*20/(A*k*.1*(1+f)))+1 years. Probability of acquisition is Σ(t=1..H)q^(t−1)(F(B_t)−F(B_(t−1))). Conditional acquisition time and the stationary expected competence under exogenous teaching follow from the same distribution (see `derivation.md`). The maximum absolute standardized discrepancy in independent 100,000-trial simulations of 21 cells testing unique success without replacement, replacement and up to three randomly positioned distinct successes was 2.75 Monte Carlo standard errors. No cell exceeded the prospective four-SE threshold.

For finite information the meaningful general quantity is the probability distribution of objective search rank, including risk of confidently mistaken cues. Shannon entropy yields S exactly only for uniform support, unique success and exhaustive testing under the specified constraints. Intersect support sets before counting; arbitrary redundant information cannot be summed. Guesswork is established mathematics, so novelty lies in the demographic and cultural implementation, not rank or information theory alone.

## 2. Stationary teacher-congestion approximation and held-out predictions

An independently specified mean-field model uses age distribution geometric with q and random assignment among active novices. If a is assignment probability, number of taught years in t opportunities is Binomial(t,a), and F_t(a)=E[min(1,floor(A*(t+(m−1)K_t))/S)]. Stationary post-learning prevalence p(a) is the acquisition probability weighted by q^(t−1), while the active novice share l(a) is (1−q) Σ(t=0..H−1)q^t*(1−F_t(a)). The closure is a=min(1,C*q*p/l). It is fitted to **no outcome data** and solved by damped iteration from high and low assignment starts.

On the 80 held-out cells, with 24 worlds each, direct mean-field predictions of late competence have RMSE 0.01660, compared with 0.04384 under all-taught acquisition and 0.32021 for solo acquisition. Mean-field average predicted competence is .45537 versus observed .45523. Three of 80 closures did not converge from both starts within the specified iterations, and one cell produced different predictions from high/low starts. This is numerical evidence of an approximation dependence, not evidence of alternative stable cultural states. The largest discrepancy was N=10, k=6,V=8,m=1000,W=2,A=48,L=45, cap=12: predicted .1831 versus .0801 observed; small populations and stochastic teacher loss can depress results. Another N=10 cell predicted .0837 but observed .0073. Many difficult, long-lived configurations retain small initially competent fractions at the end of the finite 500-year follow-up even where stationary predictions are near zero. The exact finite-horizon contribution of initial skilled holders is described in `derivation.md`.

World-level Brier score across the same held-out 1,920 runs (equally weighted cells and worlds) for strict persistence, with logistic calibration trained on 160 separate cells only:

| Predictor | Brier | Cell-level RMSE | Mean predicted − observed |
|---|---:|---:|---:|
| log burden/opportunity D | .012852 | .098076 | +.0142 |
| All-taught individual acquisition | .014207 | .104752 | +.0106 |
| Teacher-congestion mean-field | .015141 | .109122 | +.0084 |
| Mean-field + population size | .015278 | .109749 | +.0064 |
| Conventional raw-parameter additive logistic model | .074270 | .266526 | +.0456 |
| Hidden operation count alone | .125974 | .350344 | +.0629 |
| Teaching multiplier alone | .229210 | .475370 | +.0492 |
| Population size alone | .251012 | .497774 | +.0609 |

The low scores partly reflect the outcome distribution. In the held-out D calibration, 42 cells have predictions below .2 and observed retention zero, 32 above .8 and observed retention one. Four cells predicted between .2 and .4 averaged .308 predicted versus .0625 observed; two predicted .6–.8 averaged .608 versus .979 observed. No predictions fell between .4 and .6. The held-out evidence therefore supports broad discrimination; calibration near transition is weakly resolved and imperfect. Direct late competence is a different dependent variable from strict retention; mean-field's late-prevalence accuracy does not imply its fitted binary retention predictions are superior to D. Figure `acquisition_boundary` shows analytical versus held-out observations and all competing predictors. The primary held-out assessment is within-model parameter holdout only. Cross-model universal scaling remains untested by this experiment; the component and trace experiments are separate tests.

## 3. Independent threshold refinement

Original focused conditions run 100 worlds each with 1,000 years, V=3 or 5, k=3..7, and half, equal or twice exact all-taught individual probability .5 boundary in m. The 7 nontrivial settings retained in 43–46 of 100 worlds at the predicted boundary and in 100/100 at twice it. Their mean late competence averaged .494–.496 exactly near .5; half boundary yielded 0/100 persistence in each. Easy settings retained at baseline m=1.

A separate, finer grid used 200 new worlds per cell over seven ratios from .95 to 1.5, totaling 9,800 results. All seven 50% and 90% strict retention boundaries were bracketed. Simple log-linear interpolation of crossing points gives:

| V | k | Exact individual 50% m | Strict population 50% m | Strict population 90% m |
|---:|---:|---:|---:|---:|
|3|5|1.231|1.244|1.361|
|3|6|4.643|4.670|5.153|
|3|7|16.056|16.158|17.849|
|5|4|2.644|2.670|2.917|
|5|5|15.792|15.942|17.487|
|5|6|99.321|99.903|110.586|
|5|7|573.125|576.798|638.127|

The fitted population 50% crossings lie 1.0059–1.0105 times the exact single-learner 50% boundary; population 90% crossings lie 1.1033–1.1134 times that same individual boundary. These strikingly close curves support the analytic burden/opportunity framework under **this one fixed demographic and capacity configuration** (25 people, cap=3, annual horizon 1,000, A=12, W=5, f=1, mean life parameter 45). The matching seed streams across cells are deliberate and do not constitute seven independent demographic replications. Because the retention criterion itself incorporates mean late competence ≥.5, the closeness of the 50% boundaries is partly structurally expected when stochastic teacher supply is ample. The 90% margin is a finite-population, finite-horizon empirical quantity, not a mathematical constant. `thresholds.csv` gives tested grid brackets (not statistical confidence intervals) and `refinement_summary.csv` gives each binomial Wilson interval, n=200. `acquisition_refinement` visualizes the response curves and grid brackets. No nonmonotonicity observed in the seven refined curves.

Eight retrospectively selected original E3 cells were independently rerun with new 100-world samples. Largest absolute difference in observed persistence was .06; in mean late competence .01021. Original coarse break-even interpolation can differ from refined boundaries, e.g. archive k=5,V=5 threshold 19 versus refined 15.942. The new threshold is our more finely resolved estimate in the same parameter family, not an exact historical estimate.

## 4. Alternative learning policies and finite opportunity equivalence

Across 24 fixed sampled alternative-policy scenarios and 50 worlds per policy per scenario, stage-wise full feedback retained all 1,200 worlds while opaque speed arm retained .7508. Mean late competence rose from .7598 to .9873. Replacement search reduced competence .0331 on average; multiple successful configurations raised it by .0218. Structural instruction identifying floor(log_V m) operations and elimination shrinking joint support by at most the nominal instructional information yielded mean differences −.0067 and −.0079 vs speed, respectively; the quantized structural assistance, one-time teaching, and progress remapping assumptions are distinct. These policies cannot be construed as empirically effort-matched. Separate partial feedback at new paired seeds increases mean competence .7592→.8517 and retention .7508→.8333 (24x50). That policy reveals correctness for half the operations, locks individually solved settings in parallel, and subsequently searches the remaining opaque block. Its feedback effect is between the full opaque and staged outcomes in this sampled design. It is a model of a particular kind of feedback rather than all possible partial information.

| Policy | Mean late competence | Mean strict persistence |
|---|---:|---:|
| Opaque speed | .7598 | .7508 |
| Search with replacement | .7266 | .7492 |
| Correct-setting identification | .7531 | .7508 |
| Alternative elimination | .7519 | .7500 |
| Sequentially teachable stages | .9873 | 1.0000 |
| Three successful settings | .7816 | .7917 |
| Partial feedback (separate matched comparison) | .8517 | .8333 |
| Partial feedback comparison speed | .7592 | .7508 |

`paired_policy_contrasts.csv` gives paired world-level descriptive differences and conditional bootstrap intervals resampling the common seed index, holding the designed 24 scenarios fixed. Full-stage vs speed difference .22756 [.22657,.22848]; replacement −.03313 [−.03466,−.03164]; multiple solutions +.02183 [.02107,.02262]; partial feedback +.09244 [.09121,.09372]. These very narrow intervals quantify conditional stochastic variability, not structural or anthropological uncertainty. A scenario average is not a probability over ancient environments. Across 24 matched opaque-versus-reuse scenarios (r=1..3, V=5, k=r+3 and r+4, W=2 and 5, cap=1 or 12), mean strict persistence was .265 for both; mean late competence .3324 with reused steps vs .3067 via equivalent 5^r speedup, paired difference .02575 [.02310,.02847]. In high competence regimes the two often yield exactly equal late competence. In low-residence-of-teacher regimes, reuse produces more solo competence because it is available on entry. Here reuse removes operations from the search space, while production cost still depends on all k operations. The intervention does not quantify how reusable knowledge was acquired or accumulated; B handles eligibility, payoff and dependencies explicitly. This establishes a controlled failure of unrestricted speed/reuse equivalence when teacher access varies.

## 5. Limits and implications

1. Teaching progress is an assigned multiplier, not an empirical estimate of hominin instruction. Costs in E3 and A charge actual attempts independent of the multiplier; each annual attempt costs the full k-step production cost. Stage and feedback costs are held equal for matched contrasts as a control, which may not reflect material reality. Independent reproduction supports implementation consistency rather than real-world validity.
2. Strict retention and expected competence are distinct; low Brier score does not establish a general cultural extinction threshold or open-ended cumulative growth. Population state and social correlations matter. The all-taught boundary is very predictive in the focal settings where teacher scarcity is weak near p=.5, and much less precise in finite small populations suffering loss of the last teacher.
3. No true acquisition/retention universal scaling across component networks, explicit inference and residence was tested here. The general search-rank CDF representation can accommodate such models in principle, but their state-dependent opportunities require a compatible measurable policy and true information distribution. Correlated cues, unreliable information, shared component rewards and teacher assignment are not scalar Shannon-entropy reductions.
4. Cases of structural instruction approximate mapping previous rank/progress percentile onto the remaining support. They demonstrate an idealized narrowing mechanism, not explicit learning inference. Explicit cue processing is developed separately in C. Partial and full feedback are rank-based subchain models.
5. No exhaustive factorial coverage. Space-filling 160+80 cells, fixed boundary and policy grids are targeted to scientific contrasts, not a uniform probability distribution over all parameters. The rank distribution proof is exact within the assumed model. Broad predictions are independently held out; refined boundaries are a separate adaptive extension. An unfounded statement of universal scaling or exact equivalence would exceed these results.

## Reproduce

Working directory `publication/theory/acquisition` within the research branch. `python3 tests.py` is the quick check. For a clean reproduction, choose a separate copy/location, keep all archived results intact, and run:

```bash
python3 tests.py
python3 run.py design
python3 analyze.py isolated
python3 run.py screen
python3 analyze.py train  # must precede generating held-out outcomes
python3 run.py holdout
python3 analyze.py score
python3 run.py focal
python3 run.py policies
python3 run.py reuse
python3 analyze.py plot
python3 extend.py refine
python3 extend.py feedback
python3 extend.py archive
python3 extend.py summary
python3 final_analysis.py
```

Drivers resume missing `(cell,seed)` pairs based on JSONL checkpoints. `analyze.py` and `final_analysis.py` produce PNG/PDF/SVG figures and machine-readable summaries; the raw files are all in `../results/acquisition`. Archive check reads the versioned original `results/e3/e3_worlds.jsonl` without modifying it. Numeric outputs are deterministic conditional on software environment and process-level floating-point behavior; execution-time fields and hashes containing them can differ. The installed dependency environment is recorded in `requirements.txt`.
