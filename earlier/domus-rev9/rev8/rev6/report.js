/* Builds RESULTS_rev6.md from the three test summaries. Usage: node rev6/report.js <engine> <minutes> */
const fs = require('fs'), path = require('path');
const CFG = require('./config.js');
const ROOT = path.join(__dirname, '..');
const [engine = 'unknown', minutes = '?'] = process.argv.slice(2);
const read = f => { const p = path.join(CFG.RESULTS, f); return fs.existsSync(p) ? fs.readFileSync(p, 'utf8') : `(missing: ${f})`; };
const os = require('os');
const L = [
  '# Revision 6 results', '',
  CFG.QUICK ? '**DRY RUN. These numbers are meaningless.**\n' : '',
  `Machine: ${os.cpus()[0] && os.cpus()[0].model} (${os.cpus().length} cores). Engine: ${engine}. Total time: ${minutes} minutes. Finished ${new Date().toISOString()}.`, '',
  'Verdict words: SUPPORTED (boundary crossed and the effect reaches its smallest effect of interest), NOT SUPPORTED (boundary crossed in the opposite direction), FUTILE (the effect is confidently smaller than the smallest effect of interest), INCONCLUSIVE (not decided after 16 paired replicates), NOT TESTABLE (validation failed). Rules: PREREG_rev6.md.', '',
  '---', '', read('test1_summary.md'), '', '---', '', read('test2_summary.md'), '', '---', '', read('test3_summary.md'), ''
];
const out = path.join(ROOT, CFG.QUICK ? 'RESULTS_rev6_quick.md' : 'RESULTS_rev6.md');
fs.writeFileSync(out, L.join('\n'));
console.log('Written: ' + path.basename(out));
