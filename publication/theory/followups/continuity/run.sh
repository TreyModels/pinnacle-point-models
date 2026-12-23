#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1
case "${1:-all}" in
all) for d in main lineages engines stress controls grid; do bash run.sh "$d"; done ;;
main)
(cd main && python3 make.py && python3 run.py timing && python3 run.py scarcity && python3 analyze.py && python3 matched.py >matched.txt)
;;
lineages) (cd lineages && python3 instrument.py && python3 run.py && python3 analyze.py && python3 persistence.py >persistence.txt)
;;
engines) for d in engines engines/process engines/process/cost40; do
 (cd "$d" && python3 run.py && python3 summarize.py)
done
;;
stress) (cd stress && python3 run.py && python3 analyze.py)
;;
controls) (cd controls && python3 execute.py && python3 report.py && python3 exception.py >exception.txt)
;;
grid) cd grid
for b in 50 75 100 150 200; do python3 run.py "$b"; python3 match.py "$b"; done
python3 analyze.py
python3 verify.py ;;
*) exit 2 ;;
esac
