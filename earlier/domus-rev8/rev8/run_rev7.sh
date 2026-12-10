#!/bin/bash
# rev7 exploratory chain: calibrate (postpartum infertility on) -> experiments A, B, C -> analysis. Resumable: rerun the same command.
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
echo "=== start $(date)"
[ -f rev5/calibration7.json ] || node rev5/calibrate7.js
node rev7/exp7.js all
node rev7/analyze7.js
echo "=== ALL DONE $(date)"
