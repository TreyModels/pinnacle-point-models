#!/bin/bash
# rev8: preregistered experiments then analysis. Resumable: rerun the same command. WORKERS=n limits cores.
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
echo "=== start $(date)"
node rev8/exp8.js
node rev8/analyze8.js
echo "=== ALL DONE $(date)"
