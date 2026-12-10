/* REV9 Monte Carlo over uncertain parameters (Latin hypercube). Each draw = one run with the windfall and the full tide ladder.
   Usage: node rev8/mc9.js [N=400]  (QUICK=1 dry run). Analysis: node rev8/analyze_mc9.js */
const fs = require('fs'), path = require('path');
const { runPool } = require('../rev5/pool.js');
const { WORLD, RESULTS, QUICK } = require('../rev5/common.js');
const CAL = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'rev5', 'calibration7.json'), 'utf8')).params;
const SC = QUICK ? 0.1 : 1, Y = y => Math.round(y * SC), N = QUICK ? 24 : +(process.argv[2] || 400);
const OUT = path.join(RESULTS, 'rev9' + (QUICK ? '_quick' : ''));
const SED = { mobCost: 0.2, sedThresh: +(1.3 * CAL.poorRichness).toFixed(3), sedStore: 2 };
const L3 = Object.assign({}, SED, { adultTime: 1.0, teenMul: 2.0 });
const BURN = Y(1500);
// [name, lo, hi, kind]  kind: 'f' float, 'i' integer, 'b' binary (hi ignored: 0/1 by half), 'findx' multiplier on tideFindP
const RANGES = [['opacity', 0, 1, 'f'], ['hoard', 0, 1, 'f'], ['emulate', 0, 0.3, 'f'], ['tideTake', 0, 0.5, 'f'], ['debtLag', 1, 15, 'i'], ['moka', 0, 0.6, 'f'], ['tideKeep', 0, 0.6, 'f'],
  ['forge', 0, 0.4, 'f'], ['markDur', 0, 1, 'f'], ['markRecall', 0, 0.5, 'f'], ['codeCost', 0, 2, 'f'], ['findx', 0.2, 2, 'findx'], ['tideBlind', 0.1, 0.5, 'f'], ['mig', 0.01, 0.2, 'f'],
  ['fission', 40, 90, 'i'], ['wfLow', 1.3, 2.0, 'w'], ['dunbar', 100, 200, 'i'], ['markerCost', 0, 0.08, 'f'], ['linN', 3, 10, 'i'], ['markers', 0, 1, 'b']];
let seed = 20261207; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const perm = n => { const a = [...Array(n).keys()]; for (let i = n - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
const U = RANGES.map(() => perm(N).map(k => (k + rnd()) / N));
const draws = [];
for (let n = 0; n < N; n++) {
  const d = {}; RANGES.forEach(([nm, lo, hi, kind], j) => { const u = U[j][n]; d[nm] = kind === 'i' ? Math.round(lo + u * (hi - lo)) : kind === 'b' ? (u < 0.5 ? 0 : 1) : lo + u * (hi - lo); });
  draws.push(d);
}
function specs() {
  return draws.map((d, n) => {
    const p = Object.assign({}, WORLD, CAL, L3, { lcTrack: 1, tide: 1, tideSeed: 3 }, d);
    p.tideFindP = [0.3, 0.1, 0.025].map(x => Math.min(0.9, x * d.findx)); delete p.findx; delete p.wfLow;
    return { id: `MC_${n}`, cell: 'MC', rep: n, seed: 810001 + n * 104729, params: p, years: BURN + Y(3000),
      schedule: [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: { wfLow: d.wfLow } }], measure: [{ t: BURN + Y(3000), tag: 'end' }] };
  });
}
(async () => { fs.mkdirSync(OUT, { recursive: true }); fs.writeFileSync(path.join(OUT, 'mc_draws.json'), JSON.stringify(draws)); await runPool(path.join(OUT, 'mc9.jsonl'), specs()); console.log('=== MC9 DONE', new Date().toISOString()); })();
