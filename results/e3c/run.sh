#!/bin/zsh
# Resumable. Run from the repository root: nohup zsh results/e3c/run.sh &
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
nice -n 10 python3 models/opaque/mc_e3c.py results/e3c/e3c_worlds.jsonl 6 >> results/e3c/run.log 2>&1
echo ALLDONE >> results/e3c/run.log
