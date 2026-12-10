#!/bin/bash
# rev9: preregistered tide-ladder experiments, then analysis. Resumable. WORKERS=n limits cores; REPS=n sets seeds (default 12).
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
echo "=== start $(date)"
node rev8/exp9.js
node rev8/analyze9.js
echo "=== ALL DONE $(date)"
