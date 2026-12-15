#!/bin/zsh
# Run from the repository root: nohup zsh results/e3b/run.sh &   (resumable; 6 workers, low priority)
cd "$(dirname "$0")"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 python3 ../../models/parts/mc_e3b.py e3b_worlds.jsonl 6 >> run.log 2>&1
echo ALLDONE >> run.log
