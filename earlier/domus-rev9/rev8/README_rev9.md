# rev9 handoff (run order)
1. `node rev8regress.js` must print REGRESSION PASS.
2. `WORKERS=n ./run_rev9.sh` (14 cells x 12 seeds, resumable) -> `results/rev9/RESULTS_rev9.md`.
3. `WORKERS=n ./run_mc9.sh 400` (Monte Carlo, resumable) -> `results/rev9/RESULTS_mc9.md`.
Read `DESIGN_rev9.md` and `PREREG_rev9.md` first; do not edit them. Rev8 results (first run and lifetime-contacts rerun) are separate.
Quick check: `QUICK=1 WORKERS=2 node rev8/exp9.js && QUICK=1 node rev8/analyze9.js`.
