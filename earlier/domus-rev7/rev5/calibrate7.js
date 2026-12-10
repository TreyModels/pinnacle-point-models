/* Step 4. Tune demographic parameters only, so the grid world looks like living foragers.
   Targets: median band about 30 (Marlowe 2005), survival to 15 about 0.57 (Gurven & Kaplan 2007),
   age at first birth about 19.5 (Kaplan et al. 2000), completed fertility about 5.5 (Marlowe 2005), growth near zero.
   Writes rev5/calibration7.json. Takes roughly 20-40 minutes. */
const fs = require('fs'), path = require('path');
const { runPool } = require('./pool.js');
const { WORLD, RESULTS, CAL_FILE, QUICK } = require('./common.js');
const { mean } = require('./stats.js');

const RANGES = { pfInfert: [0.5, 3], f0: [0.02, 0.12], fmax: [0.2, 0.4], cb: [3, 10], K0: [30, 100], hazChild: [1, 1.8], poorRichness: [0.9, 1.6] };
const TARGET = { medianBandSize: [30, 5], surv15: [0.57, 0.05], ageFirstBirth: [19.5, 1], completedFertility: [5.5, 1], interbirth: [3.3, 0.6], growthPerYear: [0, 0.0005] };
const YEARS = QUICK ? 300 : 2500, WINDOW = QUICK ? [100, 300] : [1500, 2500];
const N1 = QUICK ? 4 : 48, N2 = QUICK ? 2 : 12, SEEDS3 = QUICK ? [21] : [21, 22, 23, 24, 25, 26];

function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const R = rng(424242);
const keys = Object.keys(RANGES);
function lhs(n) {
  const cols = keys.map(() => { const a = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = Math.floor(R() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; });
  return [...Array(n).keys()].map(i => Object.fromEntries(keys.map((k, c) => [k, RANGES[k][0] + (cols[c][i] + R()) / n * (RANGES[k][1] - RANGES[k][0])])));
}
function score(rows) {
  let s = 0; const got = {};
  for (const k in TARGET) {
    const v = mean(rows.map(r => r.out.calibration && r.out.calibration[k]));
    got[k] = v;
    s += v == null ? 25 : ((v - TARGET[k][0]) / TARGET[k][1]) ** 2;
  }
  const ext = rows.filter(r => !r.out.calibration || r.out.calibration.N === 0).length;
  const occ = mean(rows.map(r => r.out.calibration && r.out.calibration.bandsOccupied));
  got.bandsOccupied = occ; got.N = mean(rows.map(r => r.out.calibration && r.out.calibration.N));
  if (ext) s += 100 * ext;
  if (occ != null && occ < 80) s += (80 - occ);
  return { s, got };
}
const specsFor = (stage, cands, seeds) => cands.flatMap((p, i) => seeds.map(seed => ({ id: `${stage}_${i}_${seed}`, cell: `${stage}_${i}`, rep: seed, seed,
  params: Object.assign({}, WORLD, p), years: YEARS, measure: [{ t: YEARS, tag: 'end' }], calWindow: WINDOW })));
function best(rows, cands, stage) {
  return cands.map((p, i) => ({ p, ...score(rows.filter(r => r.cell === `${stage}_${i}`)) })).sort((a, b) => a.s - b.s);
}
(async () => {
  const file = path.join(RESULTS, 'rev7', 'calibration7_runs.jsonl');
  const c1 = lhs(N1);
  const r1 = await runPool(file, specsFor('s1', c1, [11, 12]));
  const b1 = best(r1, c1, 's1');
  console.log('best after stage 1:', b1.slice(0, 3).map(x => ({ score: +x.s.toFixed(2), got: x.got })));
  const c2 = [];
  for (const top of b1.slice(0, 4)) for (let k = 0; k < N2; k++) c2.push(Object.fromEntries(keys.map(key => {
    const [lo, hi] = RANGES[key]; return [key, Math.min(hi, Math.max(lo, top.p[key] * (1 + 0.15 * (2 * R() - 1))))];
  })));
  const r2 = await runPool(file, specsFor('s2', c2, [11, 12]));
  const pool = best(r1, c1, 's1').concat(best(r2, c2, 's2')).sort((a, b) => a.s - b.s);
  const finalists = pool.slice(0, 3).map(x => x.p);
  const r3 = await runPool(file, specsFor('s3', finalists, SEEDS3));
  const b3 = best(r3, finalists, 's3');
  const win = b3[0];
  const outp = { params: Object.fromEntries(Object.entries(win.p).map(([k, v]) => [k, +v.toFixed(4)])), score: +win.s.toFixed(3), achieved: win.got, targets: TARGET,
    note: 'Only demographic parameters were tuned. Interbirth interval is not a target: the model has no postpartum infertility, so with forager-like completed fertility its interval comes out longer than the observed 3.3 years.' };
  const target = QUICK ? path.join(RESULTS, 'calibration_quick.json') : path.join(__dirname, 'calibration7.json'); // a dry run never writes the real file
  fs.mkdirSync(path.dirname(target), { recursive: true });
  fs.writeFileSync(target, JSON.stringify(outp, null, 2));
  console.log(QUICK ? '\nDRY RUN: calibration written to results/quick/calibration_quick.json (not used)' : '\nCALIBRATION WRITTEN to rev5/calibration7.json');
  console.log(JSON.stringify(outp, null, 2));
  if (win.s > 10) console.log('\nWARNING: calibration score above 10 means the targets were not all met. Continue anyway, and copy this warning into RESULTS_rev5.md.');
})();
