const { ABM } = require('../src/model.js');
const { REL, CAP } = require('../src/exp_logic.js');

const TICKS = 1500;
const REPS = 8;
const SEEDS = Array.from({ length: REPS }, (_, i) => 1001 + i * 7);
const CELLS = [
  ['neither', Object.assign({}, REL.lo, CAP.lo)],
  ['capture only', Object.assign({}, REL.lo, CAP.hi)],
  ['release only', Object.assign({}, REL.hi, CAP.lo)],
  ['both', Object.assign({}, REL.hi, CAP.hi)],
  ['capture with adult substitution', Object.assign({}, REL.lo, CAP.hi, {
    window: 6, devShare: 0.05, coop: 0.05, explore: 0.05,
    adultLearn: 0.25, adultExplore: 0.1, storage: 0.6, traceUse: 1.0
  })]
];

function mean(values) {
  const xs = values.filter(Number.isFinite);
  return xs.length ? xs.reduce((a, b) => a + b, 0) / xs.length : null;
}
function se(values) {
  const xs = values.filter(Number.isFinite);
  if (xs.length < 2) return 0;
  const m = mean(xs);
  return Math.sqrt(xs.reduce((s, x) => s + (x - m) ** 2, 0) / (xs.length - 1) / xs.length);
}

for (const cLit of [0]) {
  for (const [name, params] of CELLS) {
    const rows = [];
    for (const seed of SEEDS) {
      // Seed is deliberately top-level so paired conditions use common random numbers.
      const spec = { seed, params: Object.assign({}, params, { cLit }) };
      const m = new ABM(Object.assign({}, spec.params, { seed: spec.seed }));
      m.run(TICKS);
      rows.push({ seed, skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300), extinct: m.bands.every(b => b.agents.length === 0) });
    }
    for (const key of ['skill', 'depth', 'N']) {
      console.log(JSON.stringify({ cLit, cell: name, metric: key, mean: mean(rows.map(r => r[key])), se: se(rows.map(r => r[key])), n: rows.length, extinctions: rows.filter(r => r.extinct).length, runs: rows }));
    }
  }
}
