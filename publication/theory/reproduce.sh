#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
MODE=${1:-figures}
if [[ "$MODE" == full ]]; then
  (cd acquisition; python3 run.py design; python3 analyze.py isolated; python3 run.py screen; python3 analyze.py train; python3 run.py holdout; python3 run.py focal; python3 run.py policies; python3 run.py reuse; python3 extend.py refine; python3 extend.py feedback; python3 extend.py archive)
  (cd components; python3 run.py 2; python3 cues.py; python3 archived_budget_check.py; python3 cue_extension.py; python3 run_extension.py)
  (cd residence; python3 run.py occupancy; python3 run.py focal rotate controls ceilings screen nested_residence diagnostic --slice 0 --slices 2 & p0=$!; python3 run.py focal rotate controls ceilings screen nested_residence diagnostic --slice 1 --slices 2 & p1=$!; wait "$p0"; wait "$p1"; python3 connectivity.py hysteresis; python3 connectivity.py social --slice 0 --slices 2 & p0=$!; python3 connectivity.py social --slice 1 --slices 2 & p1=$!; wait "$p0"; wait "$p1"; python3 source_cap.py; python3 target_check.py; python3 replay_growth_metrics.py 0; python3 replay_growth_metrics.py 1)
  (cd audit; python3 run_recovery.py 1)
fi
(cd acquisition; python3 analyze.py score; python3 analyze.py plot; python3 extend.py summary; python3 final_analysis.py; python3 reviewer_baselines.py)
(cd components; python3 analyze.py; python3 dependency_figure.py)
(cd audit; python3 reproduce_figures.py; python3 claim_audit.py; python3 recovery_analysis.py; python3 verify_replays.py)
(cd residence; python3 analyze.py; python3 transfer.py; python3 social_analysis.py; python3 contrasts.py; python3 target_analysis.py; python3 concept.py; python3 confirm.py)
for fig in component_figure cue_figure dependency_paths; do for ext in png pdf svg; do cp "results/components/$fig.$ext" "figures/$fig.$ext"; done; done
python3 registry.py
if [[ "$MODE" == docs ]]; then python3 manuscript/build_docx.py; fi
