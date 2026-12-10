/* REV7 EXPLORATORY EXPERIMENTS (not preregistered; written after reading rev5/rev6 results and a critique of the model).
   A  ladder:  does the coastal spark survive when mechanisms the story needs are added one at a time?
               L0 recalibrated rev6 (postpartum infertility on) | L1 +sedentism | L2 +adult time | L3 +adolescent innovators
               persistent coastal windfall from year 1500 vs paired no-windfall control. 8 paired seeds.
   B  split:   window {16,18} x devShare {.4,.7} x firstBirthLink {0,1}, at L3 with the windfall on. Deep practices per person.
   C  shock:   abrupt cold-dry shock (all bands, richness x0.6 for 1200 y, from year 3500), L0 vs L3, windfall on.
   Usage: node rev7/exp7.js A|B|C|all   (QUICK=1 for a dry run) */
const fs = require('fs'), path = require('path');
const { runPool } = require('../rev5/pool.js');
const { WORLD, RESULTS, QUICK } = require('../rev5/common.js');
const CALF = path.join(__dirname, '..', 'rev5', 'calibration7.json');
if (!fs.existsSync(CALF)) { console.log('STOP: rev5/calibration7.json missing. Run: node rev5/calibrate7.js'); process.exit(1); }
const CAL = JSON.parse(fs.readFileSync(CALF, 'utf8')).params;
const SC = QUICK ? 0.1 : 1, Y = y => Math.round(y * SC), REPS = QUICK ? 2 : 8;
const OUT = path.join(RESULTS, 'rev7' + (QUICK ? '_quick' : ''));
const SEED = r => 700003 + r * 7919;
const SED = { mobCost: 0.2, sedThresh: +(1.3 * CAL.poorRichness).toFixed(3), sedStore: 2 };
const LEVELS = {
  L0: {},
  L1: Object.assign({}, SED),
  L2: Object.assign({}, SED, { adultTime: 1.0 }),
  L3: Object.assign({}, SED, { adultTime: 1.0, teenMul: 2.0 })
};
const base = extra => Object.assign({}, WORLD, CAL, extra);
const BURN = Y(1500);
const wfOn = [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: { wfLow: 1.6 } }];
function specA() {
  const specs = [];
  for (const L of Object.keys(LEVELS)) for (const wf of [0, 1]) for (let r = 0; r < REPS; r++) {
    const cell = `A_${L}_${wf ? 'wf' : 'ctrl'}`;
    specs.push({ id: `${cell}_r${r}`, cell, rep: r, seed: SEED(r), params: base(LEVELS[L]), years: BURN + Y(3000),
      schedule: wf ? wfOn : [{ t: BURN, originStart: true }],
      measure: [{ t: BURN, tag: 'pre' }, { t: BURN + Y(1500), tag: 'mid' }, { t: BURN + Y(3000), tag: 'end' }] });
  }
  return specs;
}
function specB() {
  const specs = [];
  for (const w of [16, 18]) for (const d of [0.4, 0.7]) for (const fb of [0, 1]) for (let r = 0; r < REPS; r++) {
    const cell = `B_w${w}_d${d}_fb${fb}`;
    specs.push({ id: `${cell}_r${r}`, cell, rep: r, seed: SEED(r), params: base(Object.assign({}, LEVELS.L3, { window: w, devShare: d, firstBirthLink: fb })),
      years: BURN + Y(3000), schedule: wfOn, measure: [{ t: BURN, tag: 'pre' }, { t: BURN + Y(3000), tag: 'end' }] });
  }
  return specs;
}
function specC() {
  const specs = [], T0 = BURN + Y(2000), D = Y(1200);
  for (const L of ['L0', 'L3']) for (const shock of [0, 1]) for (let r = 0; r < REPS; r++) {
    const cell = `C_${L}_${shock ? 'shock' : 'calm'}`;
    const sch = wfOn.concat(shock ? [{ t: T0, bands: 'all', bandSet: { richMul: 0.6 } }, { t: T0 + D, bands: 'all', bandSet: { richMul: 1 } }] : []);
    specs.push({ id: `${cell}_r${r}`, cell, rep: r, seed: SEED(r), params: base(LEVELS[L]), years: T0 + D + Y(2000), schedule: sch,
      measure: [{ t: T0, tag: 'pre' }, { t: T0 + D, tag: 'during' }, { t: T0 + D + Y(2000), tag: 'end' }] });
  }
  return specs;
}
(async () => {
  const which = (process.argv[2] || 'all').toUpperCase();
  fs.mkdirSync(OUT, { recursive: true });
  if (which === 'A' || which === 'ALL') await runPool(path.join(OUT, 'A_ladder.jsonl'), specA());
  if (which === 'B' || which === 'ALL') await runPool(path.join(OUT, 'B_split.jsonl'), specB());
  if (which === 'C' || which === 'ALL') await runPool(path.join(OUT, 'C_shock.jsonl'), specC());
  console.log('=== EXP7 DONE', which, new Date().toISOString());
})();
