# Historical audit and recovery

Run from this directory (Python with NumPy, Matplotlib installed, repository result files retained):

- python3 reproduce_figures.py (five prior charts in PNG/PDF/SVG and numeric plotting CSV)
- python3 claim_audit.py (129 claim rows; independent mean/bootstrapped checks)
- python3 verify_replays.py (six selected source-driver replays; six identical against stored outcomes, excluding runtime metadata)
- python3 recovery_analysis.py (archival and new right-censored survival analysis)
- python3 run_recovery.py 1 (prospectively specified optional new worlds; skips completed task keys)

The original figure and code references are at a78cb7f. No original manuscript, archived data or preregistration changed. The legacy comparisons are conditional on original experiment rules. Model audit expands the previous publication-robustness audit at 19d8c62. Primary results for the new censored recovery test are in recovery_report.md and machine-readable files under recovery/. The principal numerical means, proportions, interpolated thresholds and original figures reproduce. Bootstraps recomputed independently may have slightly different endpoints, as indicated in the ledger. The independent P21 claim of 14/21 refers to the realistic judged subset (interaction payoff <=.5 and n_noise<=32); across the broader 33 judged cells, 17 pass. This subset count is reproduced from the archived independent table, not a new execution of all 57,600 arm-runs.
