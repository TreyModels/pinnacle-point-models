# Release and Capture ABM

**Start with `START_HERE.md`** (run rev6 with one script, `run_rev6.sh`). Model changes are in `WHAT_CHANGED_rev5.md` (rev6 section at the end), predictions in `PREREG_rev6.md`, the previous round in `luna_rev5_results/`. Everything below describes revision 4.

An agent-based model of Trey Menefee's working paper "Release and Capture: Developmental Carrying Capacity and the Origins of Behavioral Modernity" (Sep 28, 2026). This source handoff contains the frozen revision 4 model and its preregistered A–H experiment results. Start with [`RESULTS_rev4.md`](RESULTS_rev4.md) for the report, methods, rebuild checks, and findings. `REPORT.md` and `HANDOFF.md` document earlier project history. The paper is in `paper/`.

## Layout

- `abm.html`: the finished single-file app. Open it in a browser. No server or install needed. Google Fonts load if online and fall back to system fonts otherwise.
- `RESULTS_rev4.md`: frozen revision 4 report, including all A–H experiments and deviations.
- `REPORT.md`: design, calibration history, results, and departures from the paper.
- `src/model.js`: the simulation core (plain JS, no DOM, runs in Node and in a Web Worker). Exports `ABM`, `DEFAULTS`, `makeJob`.
- `src/exp_logic.js`: experiment definitions, aggregation and verdict logic (no DOM, tested in Node).
- `src/ui/ui1..ui4.js`, `src/head.html`, `src/body.html`: the interface (charts, map, controls, experiment runner, notes).
- `build.py`: concatenates `src/` into `abm.html`. Run `python3 build.py`.
- `tests/`: Node scripts for headless runs, including the fixed revision 4 runner (`rev4_runner.js`), the H resume script, substitution and rebuild checks, and the complete run log (`RESULTS_rev4_runs.jsonl`). The H summary is in `RESULTS_rev4_H_summary.json`. Earlier exploratory scripts are retained for project history. `build.py` rebuilds the app from `src/`.
- `screenshots/`: desktop light and dark, phone, experiments and notes views.

## Quick orientation for another model

One tick is one year. Agents belong to bands on a map. Practices form a DAG of improvements. Release levers (cooperative provisioning, development share, dependency window, explore share, upkeep `maint`) set child slack and how much of it goes to exploring. Capture levers (teaching, fidelity, long-tie reach, neighbor contact, storage, decay, trace usability `traceUse`) set how well practices survive across generations. Everything in `DEFAULTS` at the top of `model.js` is a slider in the UI. The experiment engine uses common random numbers and replicate averaging, and its verdicts are computed from the runs. They do not assume the paper is right.
