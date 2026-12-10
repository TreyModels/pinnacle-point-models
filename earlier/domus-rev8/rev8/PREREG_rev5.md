# Preregistration, revision 5

Written 29 September 2026, before any test run. Nothing in this file may be changed after the tests start. The test scripts compute every verdict below automatically, using exactly these rules.

**General rule.** An effect is "supported" when its 95% confidence interval lies entirely on the predicted side of zero, or of 1 for ratios. Every difference is paired by seed: each run is compared with a control that has the same seed and the same settings. Extinct runs are kept and reported, never dropped. Replicates are fixed in the scripts (Test 1: 12, Test 2: 12 main + 6 sensitivity, Test 3: 10). If the timing check forces fewer replicates, the report says so.

**The world.**
- 10 × 10 band slots, with row 0 as the coast.
- A woman's first birth cannot come before the end of her childhood (`firstBirthLink` 1, `fbGap` 0).
- Only demographic parameters are calibrated, against: median band about 30, survival to 15 about 0.57, age at first birth about 19.5, completed fertility about 5.5, and growth near zero.

## Test 1: windfall (the release-and-capture account)

**Design.**
- The 10 coastal slots get extra food of size 1.6 for T = 250, 1,000 or 4,000 years, starting at year 1,500. Then it ends.
- Two windfall types: low-skill (shellfish-like, where skill doesn't raise the return) and skill-intensive.
- Crossed with:
  - share of surplus sent to children, `devShare`: 0.2, 0.6, 0.9;
  - capture: low, default;
  - dispersal: 0, 0.3.
- Extra cells use windfall sizes 1.3 and 2.0.

**Predictions.**
- **P1a:** a temporary windfall leaves a lasting gain: whole-world skill, whole-world complexity, or coastal skill is still above the paired control 3,000 years after the windfall ends, in at least one cell.
- **P1b:** the shortest windfall that leaves a lasting gain is shorter with `devShare` 0.9 than with 0.2, and shorter with default capture than with low capture.
- **P2:** the gain spreads inland: inland skill at +1,000 years, or inland complexity at +3,000, is above control. The spread is larger with dispersal 0.3 than with 0.
- **P3:** with `devShare` 0.2 the windfall mostly becomes population. Lasting gains are rarer than at 0.9, and the population gain at the end of the windfall is larger.
- **P4:** during the windfall, complex practices (the costliest quarter of those invented) are born on the coast more than its share of person-years would predict. The coast-origin ratio is above 1.

**Counts against the account:**
- no lasting gain in any cell;
- lasting gains that don't depend on `devShare`;
- no inland spread;
- a coast-origin ratio at or below 1.

## Test 2: climate struggle (Turchin, Potts) against windfall

**Part A (validation).**
- Childhood length and exploring share are inherited and evolve, with fertility link 0.2.
- Climate regimes switch on average every 10, 30, 100, 300, 1,000, 3,000 or 10,000 years.
- **Pass rule:** the evolved exploring share is higher at fast switching (10, 30) than at slow switching (1,000, 3,000, 10,000), paired by seed.
- If it fails, the model can't represent the forcing account. Part B still runs; its forcing-account verdicts are reported as NOT TESTABLE, and its windfall-account verdicts still count.

**Part B.**
- Four environments with the same average food per coastal slot:
  - constant;
  - variable: climate regimes switch every ~100 years everywhere;
  - struggle: the coast drops to half food for 50 of every 300 years;
  - windfall: the coast gets a low-skill windfall for 500 of every 2,000 years.
- Inland slots are identical in all four.
- Traits evolve. 12,000 years. Fertility link 0.2 is the main run; 0.05 and 0.5 are sensitivity runs.

**Predictions.** Each is compared with "constant," paired by seed.

| Account | Complexity above constant in | Evolved childhood longer in | Coast-origin ratio above 1 in |
|---|---|---|---|
| Forcing | variable or struggle | variable or struggle | struggle |
| Windfall | windfall | windfall | windfall |

Both accounts can be partly supported. The sizes are reported as well as the labels.

## Test 3: Tasmania, with rediscovery

**Part A (validation, rediscovery off).**
- At year 3,000, a block of 5, 10, 20 or 40 slots at the far end from the coast is cut off completely.
- Each isolated run is paired with a non-isolated control.
- **Pass rule:** the isolation loss of the costliest third of practices is larger at 5 slots than at 40, and at 5 slots it is larger for the costliest third than for the cheapest third (Henrich 2004).
- If it fails, Part B still runs. The Henrich and budget verdicts are reported as NOT TESTABLE; the rediscovery verdicts still count.

**Part B (rediscovery on).**
- Region size (5 / 10 / 20 / 40) × learning budget inside the region (low 0.2/0.2, medium 0.6/0.6, high 0.9/0.9 for `devShare`/`coop`) × correlation between discovery difficulty and learning cost (0, 0.9).
- Isolated runs against controls. Measured 6,000 years after isolation.

**Predictions:**
- **Henrich:** the isolation loss of the costliest third is larger at 5 slots than at 40 (medium budget, rho 0).
- **Budget:** at the same region size, the isolation loss of the costliest third is smaller with a high budget than a low one. Tested at each size.
- **Rediscovery:**
  - At 5 and 10 slots, practices that are hard to invent come back after vanishing from the region less often when isolated than in the control. That is the pattern of Tasmanian fishing, which never returned, and of the Polar Inuit, who regained kayaks and bows only through contact.
  - Losing is faster than regaining: median years to return are longer than median years to vanish, or most lost practices never return.

## What this round will not test

Klein, Heath's start-up problem, realistic genetics, hierarchy, and the full robustness sweep. New ideas go on a list and are not run in this round.
