/* REV9 preregistered experiments (see PREREG_rev9.md). Usage: node rev8/exp9.js    (QUICK=1 dry run; REPS=n overrides seeds, default 12) */
const fs = require('fs'), path = require('path');
const { runPool } = require('../rev5/pool.js');
const { WORLD, RESULTS, QUICK } = require('../rev5/common.js');
const CAL = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'rev5', 'calibration7.json'), 'utf8')).params;
const SC = QUICK ? 0.1 : 1, Y = y => Math.round(y * SC), REPS = QUICK ? 2 : +(process.env.REPS || 12);
const OUT = path.join(RESULTS, 'rev9' + (QUICK ? '_quick' : ''));
const SEED = r => 700003 + r * 7919;
const SED = { mobCost: 0.2, sedThresh: +(1.3 * CAL.poorRichness).toFixed(3), sedStore: 2 };
const L3 = Object.assign({}, SED, { adultTime: 1.0, teenMul: 2.0 });
const base = extra => Object.assign({}, WORLD, CAL, L3, { lcTrack: 1, linN: 6, tide: 1, tideSeed: 3 }, extra);
const BURN = Y(1500);
const wfOn = [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: { wfLow: 1.6 } }];
const ctrl = [{ t: BURN, originStart: true }];
const ENC = { opacity: 0.7, codeCost: 1, markers: 1 };
const T2 = Object.assign({}, ENC, { hoard: 0.8 });
const T3 = Object.assign({}, T2, { tideTake: 0.3, debtLag: 8, moka: 0.3 });
const CELLS = {
  T0_public: {},
  T1_encoded: ENC,
  T2_hoard: T2,
  T3_debt: T3,
  T4_debtKeep: Object.assign({}, T3, { tideKeep: 0.3 }),
  T5_debtImmediate: Object.assign({}, T3, { debtLag: 1 }),
  T6_hoardReadable: Object.assign({}, T2, { opacity: 0 }),
  T7_cheapMarks: Object.assign({}, T2, { forge: 0.2, markDur: 0 }),
  T8_permanentMarks: Object.assign({}, T2, { forge: 0.2, markDur: 1 }),
  T9_markStorage: Object.assign({}, T2, { markRecall: 0.3 }),
  T10_noMarkers: Object.assign({}, T3, { markers: 0 }),
  T11_mobile: Object.assign({}, T3, { mig: 0.15, fission: 50 }),
  T12_hardFind: Object.assign({}, T3, { tideFindP: [0.05, 0.01, 0.002] }),
  T13_hardFindPublic: { tideFindP: [0.05, 0.01, 0.002] }
};
function specs() {
  const out = [];
  const add = (cell, p, wf, tideOn) => { for (let r = 0; r < REPS; r++) out.push({ id: `${cell}_r${r}`, cell, rep: r, seed: SEED(r), params: base(Object.assign({}, p, tideOn ? {} : { tide: 0 })), years: BURN + Y(3000),
    schedule: wf ? wfOn : ctrl, measure: [{ t: BURN, tag: 'pre' }, { t: BURN + Y(1500), tag: 'mid' }, { t: BURN + Y(3000), tag: 'end' }] }); };
  add('T_ctrl', {}, 0, 0);
  for (const [c, p] of Object.entries(CELLS)) add(c, p, 1, 1);
  return out;
}
(async () => { fs.mkdirSync(OUT, { recursive: true }); await runPool(path.join(OUT, 'rev9.jsonl'), specs()); console.log('=== EXP9 DONE', new Date().toISOString()); })();
