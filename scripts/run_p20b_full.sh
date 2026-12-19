#!/bin/zsh
# Continue both disjoint phases of the original P20b preregistration with resumable JSONL files.
set -eu
root=${0:A:h:h}
source_tree=${1:-$HOME/pinnacle-point-models-p20b}
workers=${2:-3}
output="$root/results/robustness/p20b"
mkdir -p "$output"
cd "$source_tree"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 SEEDS=40 Y=5000
nice -n 10 python3 models/numeracy/mc_p20b.py "$output/raw.jsonl" "$workers" A > "$output/phase_a.log" 2>&1 &
pid_a=$!
nice -n 10 python3 models/numeracy/mc_p20b.py "$output/phase_b.jsonl" "$workers" B > "$output/phase_b.log" 2>&1 &
pid_b=$!
trap 'kill -INT "$pid_a" "$pid_b" 2>/dev/null || true' INT TERM
wait "$pid_a"
wait "$pid_b"
python3 models/numeracy/analyze_p20b.py "$output/raw.jsonl" "$output/phase_b.jsonl" > "$output/tables_complete.md"
python3 - "$output/raw.jsonl" "$output/phase_b.jsonl" <<'PY'
import json,sys
rows=[json.loads(line) for f in sys.argv[1:] for line in open(f)]
keys={json.dumps(r['task'],sort_keys=True) for r in rows if 'error' not in r}
assert len(keys)==560 and len(rows)==560, (len(keys),len(rows))
print('Validated all 560 unique P20b worlds; analysis generated.')
PY
