#!/bin/zsh
cd ./results/e1
while pgrep -f "^/.*Python.app.*models/(niche/mc_p21b|returncycle/mc_p22)" >/dev/null; do sleep 30; done
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
nice -n 10 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 ../../models/carrier/mc_e1.py e1_cells.jsonl 4 400 >> run.log 2>&1
echo FINISHED >> run.log
