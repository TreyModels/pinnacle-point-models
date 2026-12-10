/* Step 5. Time two sample runs on this computer and estimate how long each test will take. */
const os = require('os'), path = require('path');
const { ABM } = require(path.join(__dirname, '..', 'src', 'model.js'));
const { base } = require('./common.js');
const nW = Math.max(1, +(process.env.WORKERS || Math.max(1, os.cpus().length - 1)));
function secPer1000(extra) {
  const m = new ABM(Object.assign({}, base(), extra, { seed: 99 }));
  m.run(500); const t0 = Date.now(); m.run(1500); return (Date.now() - t0) / 1.5 / 1000;
}
console.log('Timing two sample runs (about 1-3 minutes)...');
const plain = secPer1000({}), redisc = secPer1000({ redisc: 1 });
console.log(`One core: ${plain.toFixed(1)} s per 1,000 model years (rediscovery on: ${redisc.toFixed(1)} s). Workers: ${nW}.`);
const tests = [['Test 1 (windfall)', require('./test1_windfall.js').buildSpecs(), plain],
  ['Test 2 (struggle vs windfall)', require('./test2_forcing.js').buildSpecs(), plain],
  ['Test 3 (Tasmania)', require('./test3_tasmania.js').buildSpecs(), null]];
let total = 0;
for (const [name, specs, rate] of tests) {
  const secs = specs.reduce((s, x) => s + x.years / 1000 * (rate != null ? rate : (x.params.redisc ? redisc : plain)), 0) * 1.3 / nW;
  total += secs;
  console.log(`${name}: ${specs.length} runs, roughly ${(secs / 3600).toFixed(1)} hours`);
}
console.log(`All three: roughly ${(total / 3600).toFixed(1)} hours. These are rough; populations grow in some settings and runs slow down.`);
