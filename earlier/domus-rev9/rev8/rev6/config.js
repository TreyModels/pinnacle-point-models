/* Shared rev6 settings. QUICK=1 is a dry run: every duration divided by 10, at most 4 replicates,
   results written to results/rev6_quick/ (meaningless numbers, used only to check that everything runs). */
const path = require('path');
const QUICK = process.env.QUICK === '1';
const SCALE = QUICK ? 0.1 : 1;
const LOOKS = QUICK ? 1 : 4;               // batches of 4 paired replicates: 4 looks = up to 16 replicates
const RESULTS = path.join(__dirname, '..', 'results', QUICK ? 'rev6_quick' : 'rev6');
const yrs = y => Math.round(y * SCALE);
module.exports = { QUICK, SCALE, LOOKS, RESULTS, yrs };
