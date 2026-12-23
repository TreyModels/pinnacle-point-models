#!/usr/bin/env bash
# Run from a checkout. Earlier archives have their own versioned protocols.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
(cd followups && shasum -a 256 -c SHA256SUMS >/dev/null)
(cd followups/dec23 && shasum -a 256 -c SHA256SUMS >/dev/null)
for suite in empirical three_way_v3 hidalgo_three_way; do
  pattern='test_*.py'
  if [[ $suite == empirical ]]; then pattern='test_directed_chains.py'; fi
  python3 -m unittest discover -s "$suite" -p "$pattern"
done
(cd followups/study && python3 verify.py)
cp -R followups/dec23 "$work/"
(cd "$work/dec23/transfer" && python3 experiment.py)
cmp "$work/dec23/transfer/results.csv" followups/dec23/transfer/results.csv
(cd "$work/dec23/study" && python3 run.py && python3 analyze.py && python3 timing.py && python3 timing_summary.py)
python3 - "$work" <<'PY'
from pathlib import Path
import sys
import pandas as pd
for name in ('runs','timing','contrasts','means'):
    f=Path('dec23/study')/(name+'.csv')
    a,b=[pd.read_csv(root/f) for root in [Path(sys.argv[1]),Path('followups')]]
    pd.testing.assert_frame_equal(a,b,rtol=1e-9,atol=1e-10)
    print(name,len(a),'rows matched')
PY
if [[ ${1:-all} == all ]]; then bash followups/continuity/replicate.sh; fi
