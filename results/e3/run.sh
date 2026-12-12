#!/bin/zsh
# Start with 1 worker; when no other model job runs, restart with 4 (resumable).
cd /Users/treymenefee/pinnacle-point-models-e3/results/e3
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
busy() { ps -axo command | grep -E "^[^ ]*(Python|python).*(mc_p21b|mc_p22|e1)" | grep -v grep >/dev/null; }
nw=1
nice -n 10 python3 ../../models/opaque/mc_e3.py e3_worlds.jsonl 1 >> run.log 2>&1 &
pid=$!
while kill -0 $pid 2>/dev/null; do
  sleep 30
  if [ $nw = 1 ] && ! busy; then
    kill $pid; wait $pid 2>/dev/null; nw=4
    nice -n 10 python3 ../../models/opaque/mc_e3.py e3_worlds.jsonl 4 >> run.log 2>&1 &
    pid=$!
  fi
done
echo ALLDONE >> run.log
