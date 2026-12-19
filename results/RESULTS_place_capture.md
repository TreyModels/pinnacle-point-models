# Place-based cultural capture: does staying or returning to the same place matter?

Pre-registered before outcomes in [place_capture.md](../docs/prereg/place_capture.md) (commit 801ee74); driver and analysis committed in cf6015d. Code builds on E3c; all six tests passed, including exact replication of the default E3 behavior and the mobility controls. 640 synthetic worlds, 32 cells, 20 seeds each. Raw worlds and paired bootstrap intervals in [place_capture/tables.md](place_capture/tables.md). Model years are uncalibrated.

## Question

A place can retain physical traces of previous work. Repeated use of a workshop may therefore reduce the recurring costs of acquiring complicated competencies. This could be relevant to the release-and-capture theory if reliable food promotes prolonged residence and material environments can capture know-how. The experiment holds food, population, teaching and learning time equal, varies the location and maintenance of traces, and estimates whether that mechanism makes a substantial difference to learners.

A band of 25 people follows E3c's opaque-chain learning, innovation and mortality rules. The band occupies one site, rotates among four or twelve sites each model year, or stays ten model years at each of twelve sites. Place-specific traces decay when unattended and are recreated by skilled holders when needed. A portable trace arm allows full access everywhere. Travel costs zero, and itinerary is assigned. All new parameters are assumptions.

## Results

Late population-wide skill level (mean level held by at least half the population in final 200 of 1,200 model years):

| Trace strength | Production probability | Annual decay | Fixed | 4 sites × 1 y | 12 sites × 1 y | 12 sites × 10 y | Portable |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 | 0.50 | 0.05 | 4.69 | 4.23 | 2.68 | 4.67 | 4.69 |
| 0.5 | 0.50 | 0.25 | 5.10 | 2.64 | 2.09 | 4.66 | 5.10 |
| 0.5 | 0.05 | 0.05 | 5.16 | 2.41 | 2.33 | 2.28 | 5.16 |
| 0.5 | 0.05 | 0.25 | 5.34 | 2.10 | 2.13 | 2.20 | 5.34 |
| 0.4 | 0.50 | 0.05 | 3.51 | 3.02 | 2.84 | 3.54 | 3.51 |
| 0.65 | 0.50 | 0.05 | 10.00 | 6.92 | 3.18 | 9.62 | 10.00 |
| 0 | 0.50 | 0.05 | 1.80 | — | 1.80 | — | — |

- With the standard E3c remaking and decay rates, the 12-site annual cycle loses 2.01 late levels (paired bootstrap 95% interval −2.75 to −1.28) at trace strength 0.5. All six 12-site annual comparisons with informative traces have negative differences and intervals below zero. Controls reproduce exactly when traces are portable or absent.
- Ten-year stays almost restore the level at the standard remaking rate, including with much faster decay. At trace strength 0.5 and standard decay, late difference −0.02 [−0.53, +0.47]. With strength 0.65, one place reaches the artificial cap of 10, 12-site annual reaches 3.18, and the long-stay arm reaches 9.62. The cap makes the strong-trace contrast partly ceiling-dependent.
- With slow replacement (p=0.05), the longer stay has little benefit: 10-year stays leave late levels around 2.2–2.3, similar to annual rotation. Each long return interval deprives the group of old traces and rebuilding takes time.
- Under standard E3c strength 0.5 and decay/remaking, the fixed group makes 21 traces in 1,200 years, the 12-site annual group makes about 2,477, and the 12-site longer-stay group about 1,052. This bookkeeping cost and differences in retained skill yield corresponding differences in net days. The model does not use those costs to reduce learner time or change site choice.

## Interpretation

Physical continuity can preserve cultural knowledge in the opaque-task model even when mobility itself is free and demographic conditions are equal. Occasional prolonged residence can be sufficient under rapid material renewal. Where traces are slow to replace, the length of the return interval matters heavily. This suggests treating the recurrence of productive sites and the portability of cultural storage as variables in a model of coastal foraging, alongside the mean caloric return.

The causal pathway depends on local traces that directly lower search difficulty, their maintenance parameters, and the absence of staged learning in the E3c opaque task. There is no archaeological calibration for these parameters. A mobile population could carry tools, communicate methods orally, or learn at regularly revisited seasonal aggregation sites. Actual mobility, cooperative provisioning and material construction could change the outcome in either direction. The experiment addresses only the capture part of the larger theory; direct ecological and developmental links remain hypotheses.

A second experiment should let foraging yields and their spatial/temporal covariance determine choices to stay or move, with the same mean returns in comparison arms. Add costs of transport, local investments and care/learning time, and compare seafood, inland and mixed resources across empirically defensible ranges. The present experiment supplies a narrowly tested material memory mechanism for that work.

## Source note (added after results, 19 December 2026)

The author pointed me to a locally archived copy of d’Errico, Meneganzin and Colagè (2026), [*Scaffolding minds: human collective intelligence through space, body and material symbols*](https://doi.org/10.1098/rstb.2024.0448). Their epistemic niche construction criteria include modification of informational environments, sufficient persistence, retrievability by multiple agents, evolutionary feedback and coordination. Section 3 addresses spatial organization, and the conclusion emphasizes the potential dissociation between geographic expansion and intensive material scaffolding. The place experiment operationalizes the persistence and retrievability of a site-bound trace and its inheritance across people, conditional on the assumed learning process. It does not test all five criteria or their proposed archaeological sequence. The preregistration and production results preceded this reading.

The same archive contains Abad Espinoza (2026), [*The behavioural and socio-cognitive implications of the evolution of the primate predatory pattern*](https://doi.org/10.1016/j.biosystems.2026.105891). Its comparative synthesis of tool use, hunting, sharing and scavenging in primates offers a way to motivate experimentally distinguishable pre-symbolic baseline decision rules. Its proposed sequence toward more complex carnivory and rituals is a theoretical account. A future model can compare individual action based on learned cues, coordination through observation of other agents, and persistent shared environmental signals while holding other capacities equal. These are distinct testable mechanisms before assigning explicit symbolic planning or teaching.

## Reproduce

```bash
python models/opaque/test_e3c.py
python models/opaque/mc_place_capture.py results/place_capture/raw.jsonl 4
python models/opaque/analyze_place_capture.py results/place_capture/raw.jsonl results/place_capture/tables.md
```
