#!/bin/bash
# rev10a contact sweep. Resumable. WORKERS=n limits cores; REPS=n seeds (default 12).
set -e
cd "$(dirname "$0")"
export PATH=/opt/homebrew/bin:/usr/local/bin:$PATH
echo "=== start $(date)"
node rev8/exp10.js
node rev8/analyze10.js
echo "=== ALL DONE $(date)"
