#!/bin/bash
# rev9 Monte Carlo: 400 Latin-hypercube draws then analysis. Resumable. WORKERS=n limits cores.
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
node rev8/mc9.js ${1:-400}
node rev8/analyze_mc9.js
echo "=== MC DONE $(date)"
