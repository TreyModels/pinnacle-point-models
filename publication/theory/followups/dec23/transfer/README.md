# Exploratory bow bottleneck sensitivity

Run `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 experiment.py` on this machine. The script reads (does not modify) `publication/theory/empirical/directed_chains.py` from the local copy bundled here. Source SHA-256: `6ff893f462b87e8cf5b84028cf1824e05c789177bdb4184cb38dee3915b534c7`. `followups/previous/arch.py` defines the same underlying craft/phase setup and enumerates organic-craft subsets; its top-level code writes a CSV, so it was inspected but not imported. Outputs: all replicates in results.csv and aggregates in summary.csv.

The target contains 19 unit-weight phases. With all 13 stepping stones, original fixed-point and independent Dijkstra solvers agree at b*=3, as does the new closure solver. The experiment retains each phase of each completed intermediate craft independently with probability p, fixed per replicate, even if previously known; already known phases remain known. Completed crafts can contribute outside-target phases. All achievable crafts can be completed once and retained skills pool perfectly thereafter; the target itself is completed when its missing phases fit the threshold. This models incomplete cross-craft transfer, not forgetting, transmission across generations, nor repeated practice. Values p are hypothetical, not empirical estimates. We use 1,000 independent replicates, seed 20261223, with common random numbers across p and ordering scenarios.

Ordering condition additionally requires prior completion: flake before unstrung bow; shaft before arrow shaft; cordage before bowstring; fire before adhesive; bladelet, adhesive, arrow shaft and bowstring before hafted arrow; and unstrung bow, bowstring, and hafted arrow before the final target. These are illustrative product-level prerequisites, not an inferred archaeological sequence or phase-level DAG. For each fixed realization, monotone threshold closure yields an exact minimax bottleneck under these assumptions. Forty independently implemented state-space Dijkstra comparisons (20 random realizations, each ordering condition) agree.

| transfer p | mean b* | median b* | range | proportion b* ≤ 3 |
|---:|---:|---:|---:|---:|
| 0 | 19 | 19 | 19–19 | 0 |
| .25 | 10.112 | 10 | 5–15 | 0 |
| .5 | 5.810 | 6 | 3–11 | .021 |
| .75 | 3.687 | 4 | 3–7 | .464 |
| 1 | 3 | 3 | 3–3 | 1 |

Results are identical with and without the specified ordering for every paired realization; this is a finding for this dependency choice and craft definitions, not a general claim about ordering. Because target and many prerequisite craft masks contain substantial overlap, the ordering restrictions need not be binding at the minimum threshold. At p=.5 the median rises from 3 to 6; scaffold reduction relative to 19 persists in all simulated realizations for p>0, but this is conditional on this finite sample and model, not a probabilistic guarantee. The large hafted-arrow craft nearly overlaps the target, and retained phases are independent across crafts with repeated exposure; both can amplify benefits. The experiment assumes unconstrained opportunity, no cost or time for multiple crafts, equal phase weights, and a fixed historical repertoire. It cannot establish real transfer rates, actual skill acquisition, chronology, cultural dynamics, or empirical robustness.
