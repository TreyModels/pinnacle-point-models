# PREREG_rev6.md

## Amendments, 1 October 2026, before any valid rev6 run

The first attempt to run Test 1 produced 1,280 rows, every one of them an error (a script bug passed numbers as text), so no rev6 result existed when these amendments were made. Tests 2 and 3 had never run. The amendments fix bugs and one design flaw. The original text below is unchanged; where it conflicts with this section, this section governs.

1. **Test 3 measure (design flaw).** The predictions now use the *share* of region complexity lost to isolation, `(control - isolated) / control`, paired by seed, in place of the absolute loss. A 40-slot region holds about 8 times the complexity of a 5-slot region, so absolute losses would make the larger region look worse for reasons of scale alone. The smallest effect of interest for H1, H2 and H3 becomes **0.05** (5 percentage points). Absolute skill and complexity effects are still reported per cell.
2. **Sequential rule.** If the boundary is crossed on the predicted side but the estimate is below the smallest effect of interest, that look is not a final decision: the futility rule and the 16-replicate cap still apply. (The first script stopped such predictions early as INCONCLUSIVE.)
3. **Test 1 stopping.** A P1, P2 or P3 prediction counts as decided, and stops adding replicates, as soon as any one of its three metrics is SUPPORTED, or when all three are decided. This is what "a cell stops getting new batches once all its predictions are decided" means.
4. **Test 2.** The validation verdict is taken after its last batch has finished (the first script decided before reading the final batch). Part B always runs, as this file already says. If the validation is not SUPPORTED, the four forcing-account verdicts are reported as NOT TESTABLE and the two windfall-account verdicts stand. Part B runs all 16 replicates and is judged at the final look.
5. **Engine.** Every run uses the JavaScript model (`src/model.js`) through `rev5/pool.js`. The Rust engine is not used. This replaces the sentence below saying every run is executed with `ENGINE=rust`.
6. **Test 2 validation periods.** Only the regime periods the fast-minus-slow contrast uses are run: 10, 30, 1,000, 3,000 and 10,000 years. Periods 100 and 300 fed no verdict and are dropped to save time.
7. **Test 3 stopping.** Test 3 stops adding batches once H1, H2 and H3 are all decided (SUPPORTED, NOT SUPPORTED or FUTILE), in line with the general rule that decided predictions stop getting batches.

---

Preregistration for the rev6 experiment runs, written before any rev6 run. Governs
`rev6/test1_windfall.js`, `rev6/test2_forcing.js`, `rev6/test3_henrich.js` and their
outputs in `results/rev6/`. Do not edit after the first rev6 run.

The two rev6 model switches (`novelRegimes`, `xBand`) are specified in WHAT_CHANGED_rev5.md
(rev6 section). All runs below set them explicitly. The Rust engine (`engine/`) passed
validation against the JavaScript reference (trace-exact for 3,000 years on all 8
configurations, statistical check passed); every run is executed with `ENGINE=rust`
through `rev5/pool.js`.

## General rules (all tests)

- World: 10 x 10 grid, `WORLD` from `rev5/common.js`, real `rev5/calibration.json`.
- Paired seeds: each treatment run has a control with the same seed and the same settings.
  Seeds: rep r uses `500003 + r * 7919` for every cell (common random numbers, as in rev5).
- Sequential design: batches of 4 paired replicates, up to 16 (4 looks).
  At look k (k = 1..4), z = mean / SE over the accumulated paired differences,
  SE = SD / sqrt(n), n = 4k.
- **SUPPORTED** (one-sided positive): z above the O'Brien-Fleming boundary at look k
  (3.920, 2.772, 2.263, 1.960) **and** mean >= SEI.
- **FUTILE** (one-sided positive): mean + 1.282 x SE < SEI (the 80% upper bound rules out
  the SEI). For two-sided or negative-direction tests, mirror on the predicted side.
- If not decided after look 4 (16 replicates): **INCONCLUSIVE**. Inconclusive is never
  reported as support.
- A cell stops getting new batches once all its predictions are decided.
- Extinct runs are kept and counted, never dropped.
- Smallest effects of interest (SEIs): half the standard deviation of the matching paired
  difference in Luna's rev5 data (`luna_rev5_results/results/*.jsonl`) for the closest cell,
  computed per seed. Where no cell matches, the fallback is 0.05 skill, 100 complexity, or
  0.05 for shares, and this is stated.

## TEST 1: windfall durability

Cells: windfall type {`wfLow`, `wfSkill`} x size 1.6 x T {1000, 4000} x devShare {0.2, 0.9}
x capture {low, default} (`CAPTURE` from `rev5/common.js`) x dispersal 0 = 16 cells.
The windfall starts on the coast at year 1500 and ends at 1500 + T.
Durable gain is measured at +3000 years after the windfall ends (t = 1500 + T + 3000).
Each windfall run is paired with a no-windfall control, same seed, same settings, same
length; controls are shared between the two windfall types at the same devShare/capture.
Measure points: 1500 (pre), 1500 + T (end), 1500 + T + 3000 (follow-up).

Gain metrics (windfall minus control at follow-up):
- `all.skill` (whole-world skill)
- `all.complexity` (whole-world summed complexity)
- `coast.skill` (coastal skill)

### Predictions and SEIs

**P1, durable gain (one per cell, one-sided positive).** SEI = 0.5 x SD of the same cell's
paired gain in Luna's rev5 test1 (dispersal 0, size 1.6, same type/T/dev/capture, judged at
+3000). Values (skill / complexity / coast skill):

| cell | skill SEI | complexity SEI | coast skill SEI |
|---|---|---|---|
| low, T1000, dev0.2, low | 0.027 | 86 | 0.019 |
| low, T1000, dev0.2, default | 0.063 | 223 | 0.099 |
| low, T1000, dev0.9, low | 0.096 | 317 | 0.157 |
| low, T1000, dev0.9, default | 0.177 | 954 | 0.224 |
| low, T4000, dev0.2, low | 0.039 | 46 | 0.034 |
| low, T4000, dev0.2, default | 0.047 | 104 | 0.067 |
| low, T4000, dev0.9, low | 0.141 | 448 | 0.148 |
| low, T4000, dev0.9, default | 0.216 | 76 | 0.248 |
| skill, T1000, dev0.2, low | 0.034 | 68 | 0.035 |
| skill, T1000, dev0.2, default | 0.080 | 143 | 0.098 |
| skill, T1000, dev0.9, low | 0.097 | 208 | 0.166 |
| skill, T1000, dev0.9, default | 0.282 | 536 | 0.305 |
| skill, T4000, dev0.2, low | 0.031 | 53 | 0.036 |
| skill, T4000, dev0.2, default | 0.062 | 182 | 0.066 |
| skill, T4000, dev0.9, low | 0.155 | 266 | 0.180 |
| skill, T4000, dev0.9, default | 0.190 | 65 | 0.248 |

A cell's P1 is SUPPORTED if any of the three metrics crosses its boundary and reaches its
SEI; FUTILE only if all three are futile; otherwise INCONCLUSIVE at look 4.

**P2, development matters for durability (one per type x T x capture, one-sided positive).**
Paired difference per seed: durable gain at devShare 0.9 minus durable gain at devShare 0.2
(same seed, type, T, capture). SEI = 0.5 x SD of that per-seed difference in Luna's rev5
test1 (same type/T/capture). Values (skill / complexity / coast skill):

| type, T, capture | skill SEI | complexity SEI | coast skill SEI |
|---|---|---|---|
| low, T1000, low | 0.090 | 305 | 0.165 |
| low, T1000, default | 0.188 | 933 | 0.259 |
| low, T4000, low | 0.129 | 446 | 0.154 |
| low, T4000, default | 0.226 | 100 | 0.279 |
| skill, T1000, low | 0.094 | 197 | 0.166 |
| skill, T1000, default | 0.336 | 594 | 0.305 |
| skill, T4000, low | 0.146 | 305 | 0.180 |
| skill, T4000, default | 0.213 | 206 | 0.326 |

SUPPORTED if any of the three metrics crosses and reaches its SEI; FUTILE if all three
futile; else INCONCLUSIVE.

**P3, capture matters for durability (one per type x T x devShare, one-sided positive).**
Paired difference per seed: durable gain at default capture minus durable gain at low
capture. SEI = 0.5 x SD of that per-seed difference in Luna's rev5 test1 (same type/T/dev):

| type, T, dev | skill SEI | complexity SEI | coast skill SEI |
|---|---|---|---|
| low, T1000, dev0.2 | 0.085 | 261 | 0.098 |
| low, T1000, dev0.9 | 0.211 | 1078 | 0.302 |
| low, T4000, dev0.2 | 0.078 | 136 | 0.079 |
| low, T4000, dev0.9 | 0.272 | 453 | 0.302 |
| skill, T1000, dev0.2 | 0.097 | 191 | 0.120 |
| skill, T1000, dev0.9 | 0.283 | 588 | 0.227 |
| skill, T4000, dev0.2 | 0.079 | 184 | 0.075 |
| skill, T4000, dev0.9 | 0.242 | 267 | 0.375 |

Same verdict rule as P2.

**P4, overshoot (one per type x capture, two-sided, predicted negative).** At T = 4000 and
devShare 0.9, whole-world skill at +3000 below control. SUPPORTED if the boundary is crossed
on the negative side (mean < 0, |z| above boundary, |mean| >= SEI); NOT SUPPORTED if crossed
on the positive side; FUTILE mirrored on the negative side; else INCONCLUSIVE.
SEI = 0.5 x SD of the cell's paired skill gain in Luna's rev5 test1 (T4000, dev0.9):
low/low 0.141, low/default 0.215, skill/low 0.155, skill/default 0.190.

## TEST 2: climate forcing, now testable

**Validation first.** `herit: 1`, `fertBeta: 0.2`, `novelRegimes: 1`, `climateVar: 0`,
`regimePeriod` in {10, 30, 100, 300, 1000, 3000, 10000}, 10,000 years.
Prediction: the evolved exploring share (`traits.meanExplore` at 10,000 years) at fast
switching (10, 30) is higher than at slow switching (1000, 3000, 10000), paired by seed.
Per-seed difference: mean of the fast pair minus mean of the slow pair (as in rev5).
One-sided positive. SEI = 0.036 (0.5 x SD of this per-seed difference in Luna's rev5
test2a validation data).
Pass rule: SUPPORTED by the sequential rule above. If the validation is not SUPPORTED,
Test 2 Part B still runs but every forcing-account verdict is reported as
VALIDATION FAILED / NOT TESTABLE; the windfall-account verdicts stand.

**Part B.** The four environments from `rev5/test2_forcing.js` (constant, variable,
struggle, windfall), each with `novelRegimes: 1`, `herit: 1`, `fertBeta: 0.2`,
`climateVar: 0.5`, 12,000 years, measured at 12,000. Each environment against constant,
paired by seed. Six sequential tests, one-sided positive:
- forcing complexity: variable minus constant, and struggle minus constant, on `all.complexity`
- forcing childhood: variable minus constant, and struggle minus constant, on `traits.meanWindow`
- windfall complexity: windfall minus constant on `all.complexity`
- windfall childhood: windfall minus constant on `traits.meanWindow`

SEIs = 0.5 x SD of the matching paired difference in Luna's rev5 test2b (beta 0.2):
variable complexity 44, struggle complexity 30, windfall complexity 68,
variable childhood 0.294, struggle childhood 0.377, windfall childhood 0.203.

Account verdicts: the forcing account is SUPPORTED if at least one of its four tests is
SUPPORTED, NOT SUPPORTED if all four are decided with none supported (FUTILE or
INCONCLUSIVE or NOT SUPPORTED), pending otherwise. The windfall account follows its two
tests the same way. Sizes (means with SEs) are reported for all six tests either way;
both accounts can be partly true.

## TEST 3: Henrich's collective brain, fair version

Isolate a region at the far end from the coast (row 9 of the 10 x 10 grid) at year 3000:
5 slots = [90, 91, 92, 93, 94]; 40 slots = [60, ..., 99]. Follow-up at +3000 years
(run to 6000, measured at 3000 pre-isolation and 6000 post). Medium budget
(`ov: {devShare: 0.6, coop: 0.6}`), rediscovery off. Cross `xBand` {0.25, 1, 3}.
Cells: size {5, 40} x xBand {0.25, 1, 3} = 6 cells, each isolated run paired with a
control (same seed, same settings, no isolation), plus two budget cells at 5 slots and
xBand 1: low budget (`ov: {devShare: 0.2, coop: 0.2}`) and high budget
(`ov: {devShare: 0.9, coop: 0.9}`), each paired with its own control.

Phase 2 measurement: region skill and region complexity = `out.iso.skill` and
`out.iso.complexity`, where `iso` is the groupStats of exactly the region slots, recorded
in both the isolated run and the paired control (same slots, same seed). The old snapshot
measure (`regions.region.*`) is still recorded and reported separately, labelled as turnover.

Predictions (isolation effect = control region metric minus isolated region metric,
paired by seed):
1. **Henrich:** the isolation effect on region complexity is larger at 5 slots than at 40
   (at xBand 1). Per-seed difference: effect@5 minus effect@40. One-sided positive.
   No matching cell in Luna's rev5 data (region complexity was not recorded), so the
   fallback SEI applies: 100 complexity. Stated.
2. **Network dependence:** that size effect is larger at xBand 3 than at xBand 0.25.
   Per-seed difference: (effect@5 - effect@40)@xBand3 minus (effect@5 - effect@40)@xBand0.25.
   One-sided positive. Fallback SEI: 100 complexity. Stated.
3. **Budget (Trey's account):** at 5 slots and xBand 1, the high-budget region loses less
   region complexity than the low-budget region. Per-seed difference: effect@low minus
   effect@high. One-sided positive. Fallback SEI: 100 complexity. Stated.

Region band size (`out.iso.N`, isolated against control) is reported in every cell,
not a verdict driver.
