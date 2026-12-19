# Publication robustness audit, 19 December 2026

Planned after review of the existing results, before any new outcomes of this audit. This is a post hoc robustness study of an exploratory programme, not a reclassification of its original tests. The source archive is `explore/place-capture` at 4aa55b3, containing exploratory through 695ce84. Related Out of Africa branch is 068389e; independent P21 and shell extraction are at 9af855a and 4d42582. The incomplete P20b experiment lives at 262609a.

The audit will (1) verify tracked raw files and existing automated tests; (2) reproduce selected saved worlds and published analysis where possible, using exact upstream code or a separate working copy; (3) report small, deterministic new paired-seed stress tests of the principal mechanisms across the inventory; (4) recompute empirical lithic metrics and route results with alternative definitions and parameter subsets; (5) complete the original P20b drift grid on the Mac when feasible and report any interruption transparently. Earlier revisions with known superseding defects remain in the inventory and receive source-data and structural audit rather than a claim of validity from rerunning defective logic. Conclusions are retained/conditional/reversed/unresolved relative to their stated model and tested scope. No new claims about actual MSA populations are inferred directly from simulation.

## First checks

- Run every Python unit test file in the active Pinnacle Point model tree in its normal working directory, capture exit codes, and inspect failures. Validate row counts, keys, and error records of raw JSON/JSONL/GZIP/CSV data. Read partial/reused-baseline cases explicitly.
- Audit the earliest Domus packages, including actual tests and saved outputs, separately from later Python mechanisms. Run bounded representative worlds or archived-result recomputations without mistaking raw world counts for independent experiments.
- For each retained quantitative claim, report the archived full-sample estimate and seed-block or parameter-stratum sensitivity where raw outputs permit. Where a test exposes a model error, preserve baseline, amend transparently, then rerun relevant cells. Use a small fresh-seed paired grid with intervals for high-priority conclusions. Seeds, contrasts and cell counts are fixed by the driver committed before its outcomes. Report effect sizes and thresholds separately.
- P20b: use the original branch code and driver at 262609a with the 41 recovered archived records; run phases A and B up to all 560 worlds, with the original 40 seeds per cell. Write into this independent results directory. No change to the original P20b model because the original preregistration controls its analysis. Distinguish the original planned result from any new diagnostics of weak biological locking.

## Scope and priorities

1. Archaeological observation model: alternative effort/date/patchiness assumptions, sampling unit and censor/metric sensitivity; both shell and effort extraction versions with uncertainty in the underlying counts and volumes. Field data gaps stay explicit.
2. Cultural capture: E3/E3b/E3c, place capture, P17/P21/P21b; alternative staged feedback, trace strength/renewal, unused return interval and cue reliance; fresh seeds and broad archived sweeps. Validate both independent P21 versions.
3. Institutional timing/culture: P7–P16 earned-payoff, open audit items (exposure-gated discovery/noise, coastal shocks/refounding/1.5x return, adult window), P19, P20 and P20b, E1, E2, P22 and festivals. Report exact structural choices that move the original conclusions.
4. Ecology and movement: river-coast contact versus food-correlation confound, no-innovation stasis control, extinction/absorption and convergence sensitivity; OOA chronology/strategy strata, alternative lithic summary (site weighting/volume proxy/yield/task value). Original OOA route runs can additionally be checked against the independent data snapshots already present on Mac, but earliest-wave ancestry is outside this first-arrival engine.

Use four CPU workers at most concurrently for production until load permits more; all datasets/output paths are version-specific. Periodically persist finished rows so work can resume after interruption.

### Fixed fresh-world supplement

`fresh_robustness.py` enumerates independent seeds 201–208, a deliberately small stress grid rather than a power calculation. It crosses opacity with teaching, component carry-over with reward, trace renewal/decay with mobility and transparency, river contact with independent flood correlation, zero innovation with transparency, and P21 search-space size/trace life. The sampling study uses 480 records per design with independent train/test seed blocks; P22/E1 use 160 common-event repeats per cell. These are exploratory robustness checks alongside the original larger archived ensembles. Models and parameters are maintained at their archived versions for direct checks.

### P7–P16 targeted pilots

Six fresh seeds 220–225, 1,500 years, compare four standing-noise levels in P9 and P16, 1.5/3/4.5x ratios with discovery at 10%/100%, and three residence arms crossed with four shock/refounding variants. For the exposure gate use the fraction of band-weeks spent on shore with positive available shell return or inland with positive realized coastal trip return; this is an upper bound on individual exposure, as the model has no individual trip records. Coastal shocks cut the coastal term by 50% during the same inland shock. Test refounding with and without the fission rule. These shorter pilots test direction and structural dependence. They do not replace the longer original estimates. Default settings preserve existing random draws and behavior (the extra empty-band statistic is new).

### OOA and lithic data robustness

For the same archived route worlds, bootstrap the paired outcomes within chronology and quartiles of exit date, coastal advantage, and inland fraction, and sweep the Nefud cutoff across 65/70/75 ka and omission. For the empirical size proxy, bootstrap sites independently within each industry, drop each reference site in turn, compare pooled and site-balanced metrics, and include the three separately dated sites as a sensitivity to reference selection. Recompute the choice grid using pooled volumes and cubed median length instead of site median volumes with a new random seed. Route worlds and site bootstrap draws are conditional on the archive and assumed site selection.

The first fresh river pilot saved only untracked summaries; a second fixed grid turns on `track=True` and restores the archived flood, contact, cue and 6,000-year stasis parameter contexts. It crosses flood correlation across contact geometries and two culture regimes for severe drying, and zero versus 0.02 innovation for transparent and opaque methods in both environments. Eight paired seeds per cell. The first shorter pilot remains available.

### Shock and exposure follow-up (post hoc)

The first exposure gate caused both shoreline arms to stop visiting entirely from the initial inland camp. This is an endogenous exploration lockout, so the coastal shock did not actually expose the models to a coastal food loss. To distinguish fission, shock asymmetry and a lack of exploration, add separate no-refounding comparisons with equal coast/inland shocks versus inland-only shocks under the old discovery rule, and under a small exogenous exposure floor (0.02 or 0.10 effective band-weeks fraction). No-shore remains explicitly unable to receive the floor. The floor represents an assumed opportunity for discovering rules on exploratory trips, not actual booked trip food. Same six seeds as the first pilot. This extension was specified after the first pilot and before the extension outcomes.

### Earlier provisioning pilot

Six-year direct food simulations use two new weather seeds (201, 202), shore exposure thresholds −0.9 and −0.6 m, a one-hour walk and 1.5x modeled shellfish return. Compare the original shell, fish (F=4), trap (F=4) and net (N=1.5) models. All production/catch rates are scenario assumptions, and this small descriptive stress check is an addition to the archived P1–P4 evidence.
