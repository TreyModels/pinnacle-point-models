/* REV10a: contact sweep (parameter changes only, no model code changes). See PREREG_rev10a.md. Usage: node rev8/exp10.js (QUICK=1 dry run; REPS=n seeds, default 12) */
const fs = require('fs'), path = require('path');
const { runPool } = require('../rev5/pool.js');
const { WORLD, RESULTS, QUICK } = require('../rev5/common.js');
const CAL = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'rev5', 'calibration7.json'), 'utf8')).params;
const SC = QUICK ? 0.1 : 1, Y = y => Math.round(y * SC), REPS = QUICK ? 2 : +(process.env.REPS || 12);
const OUT = path.join(RESULTS, 'rev10a' + (QUICK ? '_quick' : ''));
const SEED = r => 910007 + r * 7919;
const SED = { mobCost: 0.2, sedThresh: +(1.3 * CAL.poorRichness).toFixed(3), sedStore: 2 };
const L3 = Object.assign({}, SED, { adultTime: 1.0, teenMul: 2.0 });
const base = extra => Object.assign({}, WORLD, CAL, L3, { lcTrack: 1, linN: 6, tide: 1, tideSeed: 3 }, extra);
const BURN = Y(1500);
const wfOn = [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: { wfLow: 1.6 } }];
const ctrl = [{ t: BURN, originStart: true }];
const S0 = {}; // public ladder
const S1 = { opacity: 0.7, codeCost: 1, markers: 1, hoard: 0.8, tideTake: 0.3, debtLag: 8, moka: 0.3 }; // encoded + hoarding + debt + marks
const MIGS = [0.03, 0.10, 0.20], FIS = [40, 70];
function specs() {
  const out = [];
  const add = (cell, p, wf) => { for (let r = 0; r < REPS; r++) out.push({ id: `${cell}_r${r}`, cell, rep: r, seed: SEED(r), params: base(p), years: BURN + Y(3000), schedule: wf ? wfOn : ctrl,
    measure: [{ t: BURN, tag: 'pre' }, { t: BURN + Y(300), tag: 'early' }, { t: BURN + Y(750), tag: 'q' }, { t: BURN + Y(1500), tag: 'mid' }, { t: BURN + Y(3000), tag: 'end' }] }); };
  for (const m of MIGS) for (const f of FIS) {
    const tag = `m${m}_f${f}`;
    add(`C_${tag}_ctrl`, { mig: m, fission: f, tide: 0 }, 0);
    add(`C_${tag}_S0`, Object.assign({ mig: m, fission: f }, S0), 1);
    add(`C_${tag}_S1`, Object.assign({ mig: m, fission: f }, S1), 1);
  }
  return out;
}
(async () => { fs.mkdirSync(OUT, { recursive: true }); await runPool(path.join(OUT, 'rev10a.jsonl'), specs()); console.log('=== EXP10A DONE', new Date().toISOString()); })();
