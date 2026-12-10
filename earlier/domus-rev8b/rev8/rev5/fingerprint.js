/* Step 2. Regression check. With every rev5 switch off, the rev5 model must give exactly the same output as the
   original rev4 model (kept unchanged in rev5/rev4_model_original.js). Both are run here, on this computer, and compared.
   Expected last line: REGRESSION PASS */
const crypto = require('crypto'), path = require('path');
const NEW = require(path.join(__dirname, '..', 'src', 'model.js'));
const OLD = require(path.join(__dirname, 'rev4_model_original.js'));
const REL = { lo: { coop: 0.05, devShare: 0.1, window: 10, explore: 0.05 }, hi: { coop: 0.8, devShare: 0.7, window: 16, explore: 0.3 } };
const CAP = { lo: { teach: 0, fidelity: 0.25, reach: 0, neighbor: 0.1, storage: 0, infraGain: 0 }, hi: { teach: 0.5, fidelity: 0.9, reach: 0.4, neighbor: 0.4, storage: 0.3, infraGain: 1 } };
const cfgs = { defaults: {}, lowlow: Object.assign({}, REL.lo, CAP.lo), hihi: Object.assign({}, REL.hi, CAP.hi), gsel: { gSelect: 1 }, lit: { cLit: 10 }, sig: { sigRet: 0.8 }, accom: { accom: 0.5 } };
function hash(Mod, k, p, seed) {
  const m = new Mod.ABM(Object.assign({}, p, { seed }));
  m.run(200); if (k === 'defaults') m.crash(0.5, true); m.run(200);
  return crypto.createHash('sha256').update(JSON.stringify([m.series, m.metrics(50)])).digest('hex').slice(0, 16);
}
let ok = true;
for (const [k, p] of Object.entries(cfgs)) for (const seed of [11, 29]) {
  const a = hash(OLD, k, p, seed), b = hash(NEW, k, p, seed);
  if (a !== b) ok = false;
  console.log(`${k} seed ${seed}: ${a === b ? 'OK' : 'DIFFERENT'}`);
}
console.log(ok ? 'REGRESSION PASS' : 'REGRESSION FAIL');
process.exit(ok ? 0 : 1);
