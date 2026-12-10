/* Settings shared by every rev5 script. */
const fs = require('fs'), path = require('path');
const ROOT = path.join(__dirname, '..');
const QUICK = process.env.QUICK === '1'; // dry run: tiny durations, results go to results/quick/ and mean nothing
const RESULTS = path.join(ROOT, 'results', ...(QUICK ? ['quick'] : []));
// The rev5 world: 10 x 10 grid, coast on row 0, first birth tied to the end of childhood (fbGap 0 puts it at w, about 16).
const WORLD = { world: 1, gridW: 10, gridH: 10, maxP: 60000, firstBirthLink: 1, fbGap: 0 };
const CAL_FILE = path.join(__dirname, 'calibration.json');
function base() {
  if (!fs.existsSync(CAL_FILE)) { console.log('\nSTOP: rev5/calibration.json is missing. Run step 4 (node rev5/calibrate.js) first.\n'); process.exit(1); }
  const cal = JSON.parse(fs.readFileSync(CAL_FILE, 'utf8'));
  return Object.assign({}, WORLD, cal.params);
}
// Release and capture levels from rev4 (tests/exp_logic.js), reused here.
const CAPTURE = {
  low: { teach: 0, fidelity: 0.25, reach: 0, neighbor: 0.1, storage: 0, infraGain: 0 },
  default: {},
  high: { teach: 0.5, fidelity: 0.9, reach: 0.4, neighbor: 0.4, storage: 0.3, infraGain: 1 }
};
const seedOf = (cellIndex, rep) => 100003 + rep * 7919; // same seeds in every cell: paired comparisons (common random numbers)
module.exports = { QUICK, ROOT, RESULTS, WORLD, CAL_FILE, base, CAPTURE, seedOf };
