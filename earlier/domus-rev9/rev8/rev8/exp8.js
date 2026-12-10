/* REV8 experiments (preregistered in PREREG_rev8.md). Usage: node rev8/exp8.js   (QUICK=1 for a dry run) */
const fs = require('fs'), path = require('path');
const { runPool } = require('../rev5/pool.js');
const { WORLD, RESULTS, QUICK } = require('../rev5/common.js');
const CAL = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'rev5', 'calibration7.json'), 'utf8')).params;
const SC = QUICK ? 0.1 : 1, Y = y => Math.round(y * SC), REPS = QUICK ? 2 : 8;
const OUT = path.join(RESULTS, 'rev8' + (QUICK ? '_quick' : ''));
const SEED = r => 700003 + r * 7919;
const SED = { mobCost: 0.2, sedThresh: +(1.3 * CAL.poorRichness).toFixed(3), sedStore: 2 };
const L3 = Object.assign({}, SED, { adultTime: 1.0, teenMul: 2.0 });
const base = extra => Object.assign({}, WORLD, CAL, L3, { lcTrack: 1 }, extra);
const BURN = Y(1500);
const wfOn = [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: { wfLow: 1.6 } }];
const ctrl = [{ t: BURN, originStart: true }];
const LIN = { linN: 6 };
const CELLS = {
  D_base: {}, D_lin: LIN, D_earned: { linN: 6, tilt: 1.5, kinRank: 0 }, D_inherited: { linN: 6, tilt: 1.5, kinRank: 1 },
  D_inheritedElite: { linN: 6, tilt: 1.5, kinRank: 1, eliteTake: 0.2 }, D_inheritedClosed: { linN: 6, tilt: 1.5, kinRank: 1, closure: 0.5 },
  M_noMarkers: { linN: 6, strangerPen: 0.5, markers: 0 }, M_markers: { linN: 6, strangerPen: 0.5, markers: 1 }
};
const WFONLY = { E_duty05: { wfDuty: 0.5 }, E_duty05_nostore: { wfDuty: 0.5, wfNoStore: 0.8 }, E_nostore: { wfNoStore: 0.8 } };
function specs() {
  const out = [];
  const add = (cell, p, wf) => { for (let r = 0; r < REPS; r++) out.push({ id: `${cell}_${wf ? 'wf' : 'ctrl'}_r${r}`, cell: `${cell}_${wf ? 'wf' : 'ctrl'}`, rep: r, seed: SEED(r), params: base(p), years: BURN + Y(3000),
    schedule: wf ? wfOn : ctrl, measure: [{ t: BURN, tag: 'pre' }, { t: BURN + Y(1500), tag: 'mid' }, { t: BURN + Y(3000), tag: 'end' }] }); };
  for (const [c, p] of Object.entries(CELLS)) { add(c, p, 1); add(c, p, 0); }
  for (const [c, p] of Object.entries(WFONLY)) add(c, p, 1);
  return out;
}
(async () => { fs.mkdirSync(OUT, { recursive: true }); await runPool(path.join(OUT, 'rev8.jsonl'), specs()); console.log('=== EXP8 DONE', new Date().toISOString()); })();
