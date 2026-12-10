/* Step 10. Assemble RESULTS_rev5.md from the calibration file and the three test summaries. */
const fs = require('fs'), path = require('path');
const { ROOT, RESULTS, CAL_FILE } = require('./common.js');
const read = f => fs.existsSync(f) ? fs.readFileSync(f, 'utf8') : `(missing: ${path.basename(f)} - this test did not finish)`;
const cal = fs.existsSync(CAL_FILE) ? JSON.parse(fs.readFileSync(CAL_FILE, 'utf8')) : null;
const L = ['# Revision 5 results\n',
  '## Plain-language summary\n',
  'LUNA: REPLACE THIS PARAGRAPH. Write 5 to 8 short bullet points in plain English, one per preregistered prediction, saying what happened. Use only numbers that appear in the tables below. Do not add interpretation beyond the verdict lines. Say clearly when a validation FAILED.\n',
  '## Calibration (demographic parameters only)\n'];
if (cal) {
  L.push('| quantity | target | achieved |', '|---|---|---|');
  for (const k in cal.targets) L.push(`| ${k} | ${cal.targets[k][0]} | ${typeof cal.achieved[k] === 'number' ? cal.achieved[k].toFixed(3) : cal.achieved[k]} |`);
  L.push(`| bands occupied (of 100) | | ${cal.achieved.bandsOccupied != null ? cal.achieved.bandsOccupied.toFixed(1) : 'n/a'} |`, `| population | | ${cal.achieved.N != null ? cal.achieved.N.toFixed(0) : 'n/a'} |`);
  L.push('\nCalibrated parameters: `' + JSON.stringify(cal.params) + '`. Score ' + cal.score + ' (0 = perfect; above 10 = targets not all met).\n\n' + cal.note + '\n');
} else L.push('(calibration.json missing)\n');
for (const n of [1, 2, 3]) L.push(read(path.join(RESULTS, `test${n}_summary.md`)) + '\n');
L.push('## Files\n', '- `results/*.jsonl`: one line per model run (seed, settings, all measurements).', '- `results/test*_summary.md` and `.json`: the tables above.', '- `rev5/`: all scripts. `PREREG_rev5.md`: the predictions, fixed before any test ran.');
fs.writeFileSync(path.join(ROOT, 'RESULTS_rev5.md'), L.join('\n'));
console.log('Written: RESULTS_rev5.md');
