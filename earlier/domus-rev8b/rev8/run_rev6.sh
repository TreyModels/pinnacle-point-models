#!/bin/bash
# Runs the whole rev6 job from start to finish:
#   1. JavaScript engine only (no Rust, no build step)
#   2. smoke test
#   3. Test 1, Test 2, Test 3 (each resumes automatically if interrupted)
#   4. build RESULTS_rev6.md and rev6_results.zip
# Usage, from the project folder:   caffeinate -i bash run_rev6.sh
# Dry run (about 15 to 25 minutes, meaningless numbers):   QUICK=1 bash run_rev6.sh

cd "$(dirname "$0")"
mkdir -p results
LOG=results/run_rev6.log
if [ "$QUICK" = "1" ]; then LOG=results/run_rev6_quick.log; fi
exec > >(tee -a "$LOG") 2>&1

echo "=== rev6 run started $(date) ==="
START=$(date +%s)

# ---------- 0. checks ----------
if ! command -v node >/dev/null 2>&1; then echo "STOP: node is not installed. Install Node LTS from nodejs.org."; exit 1; fi
echo "Node $(node --version)"
if [ ! -f rev5/calibration.json ] || grep -q FIXTURE rev5/calibration.json; then echo "STOP: rev5/calibration.json is missing or fake."; exit 1; fi

# ---------- 1. engine: JavaScript only ----------
unset ENGINE
ENGINE_USED=javascript
echo "javascript" > results/engine_used.txt

# ---------- 2. smoke test ----------
if ! node rev5/smoke.js | tail -1 | grep -q "SMOKE TEST PASS"; then echo "STOP: smoke test failed."; node rev5/smoke.js; exit 1; fi
echo "Smoke test passed."

# ---------- 3. the three tests ----------
for T in test1_windfall test2_forcing test3_henrich; do
  echo ""
  echo "=== $T started $(date) ==="
  T0=$(date +%s)
  if ! node rev6/$T.js; then echo "STOP: $T exited with an error. Rerun the same command; finished runs are kept."; exit 1; fi
  echo "=== $T finished in $(( ($(date +%s) - T0) / 60 )) minutes ==="
done

# ---------- 4. report and zip ----------
MIN=$(( ($(date +%s) - START) / 60 ))
node rev6/report.js "$ENGINE_USED" "$MIN"
if [ "$QUICK" = "1" ]; then
  echo "=== DRY RUN COMPLETE in $MIN minutes. Results in results/rev6_quick/ are meaningless. Now run: caffeinate -i bash run_rev6.sh ==="
  exit 0
fi
rm -f rev6_results.zip
zip -qr rev6_results.zip RESULTS_rev6.md PREREG_rev6.md results/rev6 results/run_rev6.log results/engine_used.txt src/model.js rev6
ls -lh rev6_results.zip
echo "=== ALL DONE in $MIN minutes. Hand back rev6_results.zip ==="
