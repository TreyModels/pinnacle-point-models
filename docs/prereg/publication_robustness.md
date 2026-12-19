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
