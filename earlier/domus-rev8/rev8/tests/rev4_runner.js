/* Fixed revision-4 experiment run. Do not rerun after RESULTS_rev4.md is written. */
const fs = require('fs');
const path = require('path');
const { ABM, DEFAULTS } = require('../src/model.js');
const { REL, CAP } = require('../src/exp_logic.js');

const OUT = path.join(__dirname, 'RESULTS_rev4_runs.jsonl');
const SUM = path.join(__dirname, 'RESULTS_rev4_summary.json');
const fd = fs.openSync(OUT, 'w');
const allRuns = [];
let runCount = 0;

function clean(x) { return Number.isFinite(x) ? x : null; }
function mean(a) { const x = a.filter(Number.isFinite); return x.length ? x.reduce((s, v) => s + v, 0) / x.length : null; }
function se(a) { const x = a.filter(Number.isFinite); if (x.length < 2) return 0; const m = mean(x); return Math.sqrt(x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1) / x.length); }
function summarize(a) { const x = a.filter(Number.isFinite); return { mean: mean(x), se: se(x), n_valid: x.length, n_total: a.length }; }
function median(a) { const x = a.filter(Number.isFinite).slice().sort((u, v) => u - v); if (!x.length) return null; const m = x.length >> 1; return x.length % 2 ? x[m] : (x[m - 1] + x[m]) / 2; }
function quantile(a, q) { const x = a.filter(Number.isFinite).slice().sort((u, v) => u - v); if (!x.length) return null; return x[Math.min(x.length - 1, Math.floor(q * (x.length - 1)))]; }
function pop(m) { return m.bands.reduce((n, b) => n + b.agents.length, 0); }
function extinct(m) { return pop(m) === 0; }
function at(m, k) { return clean(m.tail(k, 1)); }
function valueOf(row, key) { return row && row.metrics && Object.prototype.hasOwnProperty.call(row.metrics, key) ? row.metrics[key] : row[key]; }
function statsBy(rows, key) { return summarize(rows.map(r => valueOf(r, key))); }
function pairedDiff(a, b, key) {
  const d = [];
  for (let i = 0; i < Math.min(a.length, b.length); i++) { const x = valueOf(a[i], key), y = valueOf(b[i], key); if (Number.isFinite(x) && Number.isFinite(y)) d.push(x - y); }
  return { ...summarize(d), values: d };
}
function writeRun(exp, condition, replicate, seed, params, metrics, extra = {}) {
  const row = { exp, condition, replicate, seed, params, metrics, extinct: extra.extinct === true, ...extra };
  const line = JSON.stringify(row);
  fs.writeSync(fd, line + '\n');
  allRuns.push(row);
  runCount++;
  if (runCount % 100 === 0) console.log(`progress runs=${runCount}`);
  return row;
}
function newModel(params, seed) { return new ABM(Object.assign({}, params, { seed })); }
function seedAt(base, i) { return base + i * 7; }
function printCell(exp, condition, rows, fields) {
  const s = {};
  for (const k of fields) s[k] = statsBy(rows, k);
  s.extinctions = rows.filter(r => r.extinct).length;
  s.runs = rows.length;
  console.log(JSON.stringify({ exp, condition, summary: s }));
  return s;
}
function override(m, params) { for (const [k, v] of Object.entries(params)) m.setParam(k, v); }

// A. Cognitive-first against release, capture, and the post-crash test.
function runA() {
  console.log('START A');
  const low = Object.assign({}, REL.lo, CAP.lo);
  const conditions = [
    { id: 'low_baseline_cog1', start: low, change: { cog: 1 } },
    { id: 'low_cog1_5', start: low, change: { cog: 1.5 } },
    { id: 'low_cog2', start: low, change: { cog: 2 } },
    { id: 'low_cog3', start: low, change: { cog: 3 } },
    { id: 'release_only', start: low, change: REL.hi },
    { id: 'capture_only', start: low, change: CAP.hi },
    { id: 'cog2_plus_release', start: low, change: Object.assign({ cog: 2 }, REL.hi) },
    { id: 'release_capture', start: low, change: Object.assign({}, REL.hi, CAP.hi) },
    { id: 'high_release_baseline_cog1', start: Object.assign({}, REL.hi, CAP.lo), change: { cog: 1 } },
    { id: 'high_release_cog2', start: Object.assign({}, REL.hi, CAP.lo), change: { cog: 2 } },
    { id: 'default_cog2', start: Object.assign({}, DEFAULTS), change: { cog: 2 } }
  ];
  const cellRows = {};
  for (const c of conditions) {
    cellRows[c.id] = [];
    for (let ri = 0; ri < 8; ri++) {
      const seed = seedAt(4001, ri), m = newModel(c.start, seed);
      m.run(750);
      const startSkill = at(m, 'skill');
      override(m, c.change);
      const end = 1250;
      for (let t = 751; t <= end; t++) m.step();
      const pre = { skill: at(m, 'skill'), depth: at(m, 'depth'), N: at(m, 'N') };
      // Half-gain time is the first crossing of half the realized gain by year 1250.
      const realized = pre.skill - startSkill;
      let half = null;
      if (realized > 0) {
        const threshold = startSkill + realized / 2;
        for (let j = 750; j < m.series.skill.length; j++) {
          if (m.series.t[j] >= 750 && m.series.t[j] <= 1250 && m.series.skill[j] >= threshold) { half = m.series.t[j] - 750; break; }
        }
      }
      m.crash(0.70, true);
      m.run(250);
      const metrics = {
        skill1250: pre.skill, depth1250: pre.depth, N1250: pre.N,
        skill1500: at(m, 'skill'), depth1500: at(m, 'depth'), N1500: at(m, 'N'),
        halfGainYears: half,
        recoveryShare: pre.skill > 0 ? at(m, 'skill') / pre.skill : null,
        survHiNC: m.metrics(1).survHiNC, survLoNC: m.metrics(1).survLoNC, nNoCar: m.metrics(1).nNoCar
      };
      const row = writeRun('A', c.id, ri, seed, c.start, metrics, { extinct: extinct(m), startSkill, realizedGain: realized });
      cellRows[c.id].push(row);
    }
    printCell('A', c.id, cellRows[c.id], ['skill1250', 'depth1250', 'skill1500', 'depth1500', 'halfGainYears', 'recoveryShare']);
  }
  const find = id => cellRows[id];
  const lowGain = pairedDiff(find('low_cog2'), find('low_baseline_cog1'), 'skill1250');
  const hiGain = pairedDiff(find('high_release_cog2'), find('high_release_baseline_cog1'), 'skill1250');
  const logBySeed = [];
  for (let i = 0; i < 8; i++) {
    const [n, c, r, b] = [find('low_baseline_cog1')[i], find('low_cog2')[i], find('release_only')[i], find('cog2_plus_release')[i]].map(x => x.metrics.skill1250);
    if ([n, c, r, b].every(x => x > 0)) logBySeed.push(Math.log(b) - Math.log(r) - Math.log(c) + Math.log(n));
  }
  const ref = mean(find('release_capture').map(x => x.metrics.skill1250));
  const suff = mean(find('low_cog2').map(x => x.metrics.skill1250));
  const result = { low_cog_gain: lowGain, high_release_cog_gain: hiGain, cog_gain_ratio: lowGain.mean / hiGain.mean, log_interaction: summarize(logBySeed), cognitive_sufficiency_ratio: suff / ref, cells: conditions.map(c => ({ id: c.id, ...printCell('A', c.id + '_repeat-summary', cellRows[c.id], ['skill1250', 'depth1250', 'skill1500', 'depth1500', 'halfGainYears', 'recoveryShare']) })) };
  console.log(JSON.stringify({ exp: 'A', preregistered: result }));
  return result;
}

// B. Heritable g, individual learning/fertility and neutral drift.
function stablePick(seed, id) { let x = (seed ^ Math.imul(id + 1, 0x9e3779b1)) >>> 0; x ^= x >>> 16; x = Math.imul(x, 0x7feb352d); x ^= x >>> 15; return x >>> 0; }
function injectG(m, seed, kind, gValue) {
  const options = m.bands.map(b => ({ b, women: b.agents.filter(a => a.sex === 0 && a.age >= 15 && a.age < 45) })).filter(x => x.women.length);
  if (!options.length) return { introduced: 0, foundingBand: null, introducedAge: null };
  options.sort((a, b) => stablePick(seed, a.b.idx) - stablePick(seed, b.b.idx));
  let selectedBand = options[0];
  if (kind === 'single') {
    const exact = options.flatMap(x => x.women.filter(a => a.age === 15).map(a => ({ ...x, target: a })));
    if (exact.length) {
      exact.sort((a, b) => stablePick(seed, a.target.id) - stablePick(seed, b.target.id));
      selectedBand = exact[0]; selectedBand.target.g = gValue;
      return { introduced: 1, foundingBand: selectedBand.b.idx, introducedAge: selectedBand.target.age };
    }
    const all = options.flatMap(x => x.women.map(a => ({ ...x, target: a })));
    all.sort((a, b) => Math.abs(a.target.age - 15) - Math.abs(b.target.age - 15) || stablePick(seed, a.target.id) - stablePick(seed, b.target.id));
    const target = all[0]; target.target.g = gValue;
    return { introduced: 1, foundingBand: target.b.idx, introducedAge: target.target.age, ageFallback: target.target.age !== 15 };
  }
  const targets = selectedBand.women.slice().sort((a, b) => stablePick(seed, a.id) - stablePick(seed, b.id));
  const n = Math.max(1, Math.round(0.05 * targets.length));
  targets.slice(0, n).forEach(a => { a.g = gValue; });
  return { introduced: n, foundingBand: selectedBand.b.idx, introducedAge: null };
}
function countG(m, foundingBand) {
  let n = 0, v = 0, outside = false;
  for (const b of m.bands) for (const a of b.agents) { n++; if (a.g > 1) { v++; if (b.idx !== foundingBand) outside = true; } }
  return { N: n, variantN: v, frequency: n ? v / n : 0, outside };
}
function runB() {
  console.log('START B');
  const contexts = [
    { id: 'little_culture_low_capture', intro: 100, params: Object.assign({}, CAP.lo) },
    { id: 'rich_culture_default', intro: 1000, params: {} }
  ];
  const designs = ['single', 'five_percent'];
  const byCell = {};
  const baseSeed = 51001;
  for (const ctx of contexts) for (const design of designs) {
    const neutralRows = [];
    for (let ri = 0; ri < 50; ri++) {
      const seed = seedAt(baseSeed + (ctx.intro === 1000 ? 100000 : 0) + (design === 'five_percent' ? 20000 : 0), ri);
      const m = newModel(Object.assign({}, ctx.params, { gEffect: 0, gSelect: 1 }), seed);
      m.run(ctx.intro);
      const inject = injectG(m, seed, design, 1.5);
      m.run(1000);
      const end = countG(m, inject.foundingBand);
      const row = writeRun('B', `${ctx.id}_${design}_neutral`, ri, seed, Object.assign({}, ctx.params, { gEffect: 0, gSelect: 1 }), end, { extinct: end.N === 0, introduced: inject.introduced, foundingBand: inject.foundingBand, ageFallback: inject.ageFallback || false, lost: end.variantN === 0, spread: end.outside, above50: end.frequency > 0.5 });
      neutralRows.push(row);
    }
    for (const g of [1.5, 2]) {
      for (const dose of designs) {
        const rows = [];
        for (let ri = 0; ri < 50; ri++) {
          const seed = seedAt(baseSeed + (ctx.intro === 1000 ? 100000 : 0) + (dose === 'five_percent' ? 20000 : 0), ri);
          const m = newModel(Object.assign({}, ctx.params, { gEffect: 1, gSelect: 1 }), seed);
          m.run(ctx.intro);
          const inject = injectG(m, seed, dose, g);
          m.run(1000);
          const end = countG(m, inject.foundingBand);
          const row = writeRun('B', `${ctx.id}_${dose}_g${g}`, ri, seed, Object.assign({}, ctx.params, { gEffect: 1, gSelect: 1 }), end, { extinct: end.N === 0, introduced: inject.introduced, foundingBand: inject.foundingBand, ageFallback: inject.ageFallback || false, lost: end.variantN === 0, spread: end.outside, above50: end.frequency > 0.5 });
          rows.push(row);
        }
        byCell[rowKey(ctx.id, dose, g)] = { rows, neutralRows };
        printCell('B', `${ctx.id}_${dose}_g${g}`, rows, ['frequency']);
      }
    }
    printCell('B', `${ctx.id}_${design}_neutral`, neutralRows, ['frequency']);
  }
  const comparisons = [];
  for (const ctx of contexts) for (const design of designs) for (const g of [1.5, 2]) {
    const x = byCell[rowKey(ctx.id, design, g)];
    const outcomes = {};
    for (const k of ['lost', 'spread', 'above50']) {
      const paired = x.rows.map((r, i) => ({ a: r[k] ? 1 : 0, b: x.neutralRows[i][k] ? 1 : 0 }));
      const d = paired.map(p => p.a - p.b);
      outcomes[k] = { active_rate: mean(x.rows.map(r => r[k] ? 1 : 0)), neutral_rate: mean(x.neutralRows.map(r => r[k] ? 1 : 0)), difference: mean(d), se: se(d), paired_values: d };
    }
    const q = { context: ctx.id, design, g, frequency: summarize(x.rows.map(r => r.metrics.frequency)), outcomes };
    comparisons.push(q);
  }
  const ctrlA = [], ctrlB = [];
  for (let ri = 0; ri < 50; ri++) {
    const seed = seedAt(771001, ri);
    for (const gSelect of [0, 1]) {
      const m = newModel({ gEffect: 1, gSelect }, seed); m.run(1500);
      const row = writeRun('B_control', `all_g1_gSelect${gSelect}`, ri, seed, { gEffect: 1, gSelect }, { skill: at(m, 'skill'), N: at(m, 'N') }, { extinct: extinct(m) });
      (gSelect ? ctrlB : ctrlA).push(row);
    }
  }
  const control = {};
  for (const k of ['skill', 'N']) control[k] = pairedDiff(ctrlB, ctrlA, k);
  const result = { comparisons, all_g1_fertility_control: control };
  console.log(JSON.stringify({ exp: 'B', preregistered: result }));
  return result;
}
function rowKey(ctx, design, g) { return `${ctx}_${design}_${g}`; }

// C. Imitation-first and fidelity-by-release interaction.
function runC() {
  console.log('START C');
  const low = Object.assign({}, REL.lo, CAP.lo), highRel = Object.assign({}, REL.hi, CAP.lo);
  const conditions = [
    ['neither', low],
    ['imitation_only_fidelity_teaching', Object.assign({}, low, { fidelity: 0.95, teach: 0.6 })],
    ['release_only', highRel],
    ['both_release_imitation', Object.assign({}, highRel, { fidelity: 0.95, teach: 0.6 })]
  ];
  const simple = {};
  for (const [name, params] of conditions) {
    simple[name] = [];
    for (let ri = 0; ri < 8; ri++) {
      const seed = seedAt(88001, ri), m = newModel(params, seed); m.run(1500);
      const row = writeRun('C', name, ri, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, { extinct: extinct(m) });
      simple[name].push(row); }
    printCell('C', name, simple[name], ['skill', 'depth', 'N']);
  }
  const fidelityLevels = Array.from({ length: 6 }, (_, i) => 0.25 + i * 0.14);
  const sweep = { low: [], high: [] };
  for (const level of fidelityLevels) for (const [rel, relSet] of [['low', REL.lo], ['high', REL.hi]]) {
    const condition = `${rel}_release_fidelity_${level.toFixed(2)}_teach0.6`;
    const rows = [];
    for (let ri = 0; ri < 8; ri++) {
      const params = Object.assign({}, relSet, CAP.lo, { fidelity: level, teach: 0.6 });
      const seed = seedAt(88001, ri), m = newModel(params, seed); m.run(1500);
      rows.push(writeRun('C_sweep', condition, ri, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, { extinct: extinct(m), fidelity: level, release: rel }));
    }
    sweep[rel].push({ fidelity: level, rows }); printCell('C_sweep', condition, rows, ['skill', 'depth']);
  }
  const byEnd = (rel, level) => sweep[rel].find(x => Math.abs(x.fidelity - level) < 1e-8).rows;
  const logInt = [];
  for (let i = 0; i < 8; i++) {
    const ll = byEnd('low', 0.25)[i].metrics.skill, lh = byEnd('low', 0.95)[i].metrics.skill;
    const hl = byEnd('high', 0.25)[i].metrics.skill, hh = byEnd('high', 0.95)[i].metrics.skill;
    if ([ll, lh, hl, hh].every(v => v > 0)) logInt.push(Math.log(hh) - Math.log(hl) - Math.log(lh) + Math.log(ll));
  }
  const result = {
    imitation_sufficiency_ratio: mean(simple.imitation_only_fidelity_teaching.map(r => r.metrics.skill)) / mean(simple.both_release_imitation.map(r => r.metrics.skill)),
    fidelity_gain_low: pairedDiff(byEnd('low', 0.95), byEnd('low', 0.25), 'skill'),
    fidelity_gain_high: pairedDiff(byEnd('high', 0.95), byEnd('high', 0.25), 'skill'),
    fidelity_gain_low_share_of_high: pairedDiff(byEnd('low', 0.95), byEnd('low', 0.25), 'skill').mean / pairedDiff(byEnd('high', 0.95), byEnd('high', 0.25), 'skill').mean,
    log_interaction: summarize(logInt), fidelity_levels: fidelityLevels
  };
  console.log(JSON.stringify({ exp: 'C', preregistered: result }));
  return result;
}

// D1. Latin-hypercube variance decomposition.
function rng32(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function shuffle(a, rng) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function lhs(n, dims, seed) {
  const rng = rng32(seed), matrix = Array.from({ length: n }, () => ({}));
  for (const d of dims) {
    const strata = shuffle(Array.from({ length: n }, (_, i) => i), rng);
    for (let i = 0; i < n; i++) {
      const u = (strata[i] + rng()) / n;
      matrix[i][d.k] = d.lo + u * (d.hi - d.lo);
    }
  }
  return matrix;
}
const DIMS = [
  { k: 'K0', block: 'size', lo: 15, hi: 70 },
  { k: 'reach', block: 'connectivity', lo: 0, hi: 0.6 },
  { k: 'neighbor', block: 'connectivity', lo: 0.05, hi: 0.6 },
  { k: 'devShare', block: 'budget', lo: 0.05, hi: 0.9 },
  { k: 'coop', block: 'budget', lo: 0.05, hi: 1 },
  { k: 'window', block: 'budget', lo: 8, hi: 22 },
  { k: 'fidelity', block: 'imitation', lo: 0.4, hi: 0.95 },
  { k: 'teach', block: 'imitation', lo: 0, hi: 0.6 }
];
function solve(A, b) {
  const n = b.length, M = A.map((r, i) => r.slice().concat([b[i]]));
  for (let c = 0; c < n; c++) {
    let p = c; for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
    if (Math.abs(M[p][c]) < 1e-10) return null;
    [M[c], M[p]] = [M[p], M[c]];
    const z = M[c][c]; for (let j = c; j <= n; j++) M[c][j] /= z;
    for (let r = 0; r < n; r++) if (r !== c) { const f = M[r][c]; for (let j = c; j <= n; j++) M[r][j] -= f * M[c][j]; }
  }
  return M.map(r => r[n]);
}
function makeFeatures(rows) {
  const means = {}, sds = {};
  for (const d of DIMS) { const x = rows.map(r => r.params[d.k]); means[d.k] = mean(x); sds[d.k] = Math.sqrt(mean(x.map(v => (v - means[d.k]) ** 2))) || 1; }
  return rows.map(r => {
    const z = {}; for (const d of DIMS) z[d.k] = (r.params[d.k] - means[d.k]) / sds[d.k];
    const f = [];
    for (const d of DIMS) f.push({ name: d.k, blocks: [d.block], value: z[d.k] });
    for (let i = 0; i < DIMS.length; i++) for (let j = i + 1; j < DIMS.length; j++) f.push({ name: `${DIMS[i].k}*${DIMS[j].k}`, blocks: [...new Set([DIMS[i].block, DIMS[j].block])], value: z[DIMS[i].k] * z[DIMS[j].k] });
    return f;
  });
}
function modelR2(y, features, selected) {
  const eligible = features[0].filter(f => f.blocks.every(b => selected.has(b)));
  const cols = [Array(y.length).fill(1), ...eligible.map((_, j) => features.map(row => row.find(f => f.name === eligible[j].name).value))];
  const p = cols.length, XtX = Array.from({ length: p }, () => Array(p).fill(0)), Xty = Array(p).fill(0);
  for (let i = 0; i < p; i++) { for (let j = 0; j < p; j++) for (let r = 0; r < y.length; r++) XtX[i][j] += cols[i][r] * cols[j][r]; for (let r = 0; r < y.length; r++) Xty[i] += cols[i][r] * y[r]; }
  const beta = solve(XtX, Xty); if (!beta) return 0;
  const ym = mean(y); let sse = 0, sst = 0;
  for (let r = 0; r < y.length; r++) { let pred = 0; for (let c = 0; c < p; c++) pred += beta[c] * cols[c][r]; sse += (y[r] - pred) ** 2; sst += (y[r] - ym) ** 2; }
  return sst ? Math.max(0, Math.min(1, 1 - sse / sst)) : 0;
}
function shapleyR2(y, rows) {
  const features = makeFeatures(rows), blocks = ['size', 'connectivity', 'budget', 'imitation'], v = Array(1 << blocks.length).fill(0);
  for (let mask = 0; mask < v.length; mask++) v[mask] = modelR2(y, features, new Set(blocks.filter((_, i) => mask & (1 << i))));
  const fact = n => n < 2 ? 1 : n * fact(n - 1), phi = {};
  blocks.forEach((b, i) => {
    let sum = 0;
    for (let mask = 0; mask < v.length; mask++) if (!(mask & (1 << i))) {
      const s = blocks.filter((_, j) => mask & (1 << j)).length;
      sum += fact(s) * fact(blocks.length - s - 1) / fact(blocks.length) * (v[mask | (1 << i)] - v[mask]);
    }
    phi[b] = sum;
  });
  const full = v[v.length - 1];
  return { r2: full, contributions: phi, shares: Object.fromEntries(blocks.map(b => [b, full ? phi[b] / full : 0])) };
}
function runD() {
  console.log('START D');
  const rows = [], designs = lhs(250, DIMS, 99173);
  for (let i = 0; i < designs.length; i++) {
    const params = designs[i], seed = 1210001 + i * 11, m = newModel(params, seed); m.run(1500);
    const row = writeRun('D1', 'lhs', i, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, { extinct: extinct(m) }); rows.push(row);
  }
  const features = makeFeatures(rows);
  const skillFit = shapleyR2(rows.map(r => Math.log(Math.max(1e-6, r.metrics.skill))), rows);
  const depthFit = shapleyR2(rows.map(r => Math.log(Math.max(1e-6, r.metrics.depth))), rows);
  console.log(JSON.stringify({ exp: 'D1', skill: skillFit, depth: depthFit, n: rows.length, extinctions: rows.filter(r => r.extinct).length }));
  const d2 = [];
  for (const release of ['low', 'default']) {
    const releaseParams = release === 'low' ? REL.lo : {};
    for (let ri = 0; ri < 16; ri++) {
      const seed = seedAt(1330001, ri), m = newModel(releaseParams, seed); m.run(1000);
      const pre = { skill: at(m, 'skill'), depth: at(m, 'depth'), N: at(m, 'N') };
      m.isolate(2); m.run(1000);
      const post = { skill: at(m, 'skill'), depth: at(m, 'depth'), N: at(m, 'N') };
      const metrics = { preSkill: pre.skill, postSkill: post.skill, skillLost: pre.skill ? (pre.skill - post.skill) / pre.skill : null,
        preDepth: pre.depth, postDepth: post.depth, depthLost: pre.depth ? (pre.depth - post.depth) / pre.depth : null, preN: pre.N, postN: post.N };
      d2.push(writeRun('D2', `isolate2_${release}`, ri, seed, releaseParams, metrics, { extinct: extinct(m) }));
    }
  }
  for (const release of ['low', 'default']) printCell('D2', `isolate2_${release}`, d2.filter(r => r.condition === `isolate2_${release}`), ['skillLost', 'depthLost', 'preN', 'postN']);
  const result = { D1: { skill: skillFit, depth: depthFit, n: rows.length, extinctions: rows.filter(r => r.extinct).length }, D2: Object.fromEntries(['low', 'default'].map(c => [c, { skillLost: statsBy(d2.filter(r => r.condition === `isolate2_${c}`), 'skillLost'), depthLost: statsBy(d2.filter(r => r.condition === `isolate2_${c}`), 'depthLost') }])) };
  return result;
}

// E. Climate pressure crossed with low/high developmental capacity.
function runE() {
  console.log('START E');
  const levels = [0, 0.25, 0.5, 1], by = { low: [], high: [] };
  for (const climateVar of levels) for (const [release, rset] of [['low', REL.lo], ['high', REL.hi]]) {
    const rows = [];
    for (let ri = 0; ri < 8; ri++) {
      const seed = seedAt(1440001, ri), params = Object.assign({}, rset, { climateVar }), m = newModel(params, seed); m.run(1500);
      rows.push(writeRun('E', `${release}_climate_${climateVar}`, ri, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, { extinct: extinct(m), climateVar, release }));
    }
    by[release].push({ climateVar, rows }); printCell('E', `${release}_climate_${climateVar}`, rows, ['skill', 'depth', 'N']);
  }
  function slopeBySeed(arr) {
    const xs = levels, vals = [];
    for (let ri = 0; ri < 8; ri++) {
      const ys = arr.map(c => c.rows[ri].metrics.skill), xm = mean(xs), ym = mean(ys);
      let num = 0, den = 0; for (let i = 0; i < xs.length; i++) { num += (xs[i] - xm) * (ys[i] - ym); den += (xs[i] - xm) ** 2; }
      vals.push(den ? num / den : null);
    }
    return summarize(vals);
  }
  const result = { climate_levels: levels, low_release_skill_slope: slopeBySeed(by.low), high_release_skill_slope: slopeBySeed(by.high), low_release_means: by.low.map(c => ({ climateVar: c.climateVar, ...statsBy(c.rows, 'skill') })) };
  console.log(JSON.stringify({ exp: 'E', preregistered: result })); return result;
}

// F. Equal-time threshold test crossed with connectivity and the paper's p(C)-like retention sigmoid.
function runF() {
  console.log('START F');
  const settings = [
    { id: 'isolated_nominal', params: { reach: 0, neighbor: 0, mig: 0 } },
    { id: 'low_connectivity', params: { reach: 0.05, neighbor: 0.1, mig: 0.01 } },
    { id: 'revision3_threshold', params: { reach: 0.02, neighbor: 0.2, mig: 0.03 } }
  ];
  const starts = [{ id: 'small', K0: 14 }, { id: 'constant', K0: 19 }, { id: 'large', K0: 35 }];
  const offRows = {}, repMidValues = [];
  for (const conn of settings) for (const st of starts) {
    const key = `${conn.id}_${st.id}`; offRows[key] = [];
    for (let ri = 0; ri < 16; ri++) {
      const seed = seedAt(1550001, ri), params = Object.assign({ infraGain: 3, storage: 0, teach: 0, sigRet: 0, K0: st.K0 }, conn.params);
      const m = newModel(params, seed); m.run(2000);
      const nonempty = m.bands.filter(b => b.open && b.agents.length).map(b => b.repN);
      if (conn.id === 'isolated_nominal' && st.id === 'constant') repMidValues.push(...nonempty);
      m.setParam('K0', 19); m.run(2000);
      const metrics = { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300), rho: m.tail('rho', 300), links: m.tail('links', 300) };
      offRows[key].push(writeRun('F', `${conn.id}_sig0_${st.id}`, ri, seed, params, metrics, { extinct: extinct(m), startK0: st.K0, endSkill: metrics.skill, bandRepAtSwitch: nonempty }));
    }
  }
  const isolatedMedian = median(repMidValues), adjustMid = isolatedMedian != null && Math.abs(isolatedMedian - 32) / 32 > 0.25;
  const sigMidByConn = Object.fromEntries(settings.map(s => [s.id, s.id === 'isolated_nominal' && adjustMid ? isolatedMedian : 32]));
  console.log(JSON.stringify({ exp: 'F_calibration', isolated_band_median_at_switch: isolatedMedian, sigMid_adjusted: adjustMid, sigMid_by_setting: sigMidByConn }));
  const onRows = {};
  for (const conn of settings) for (const st of starts) {
    const key = `${conn.id}_${st.id}`; onRows[key] = [];
    for (let ri = 0; ri < 16; ri++) {
      const seed = seedAt(1550001, ri), params = Object.assign({ infraGain: 3, storage: 0, teach: 0, sigRet: 0.8, sigMid: sigMidByConn[conn.id], sigWidth: 1.5, K0: st.K0 }, conn.params);
      const m = newModel(params, seed); m.run(2000); m.setParam('K0', 19); m.run(2000);
      const metrics = { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300), rho: m.tail('rho', 300), links: m.tail('links', 300) };
      onRows[key].push(writeRun('F', `${conn.id}_sig0.8_${st.id}`, ri, seed, params, metrics, { extinct: extinct(m), startK0: st.K0 }));
    }
  }
  function compareSet(conn, sig) {
    const tab = sig ? onRows : offRows, groups = starts.map(st => tab[`${conn}_${st.id}`]);
    const result = {};
    for (let i = 0; i < starts.length; i++) result[starts[i].id] = {
      skill: statsBy(groups[i], 'skill'), depth: statsBy(groups[i], 'depth'), N: statsBy(groups[i], 'N'), rho: statsBy(groups[i], 'rho'), links: statsBy(groups[i], 'links'),
      extinctions: groups[i].filter(r => r.extinct).length,
      per_replicate_skill: groups[i].map(r => clean(r.metrics.skill)),
      histogramSkillBins: hist(groups[i].map(r => r.metrics.skill), [0, 0.5, 1, 1.5, 2, 2.5, 3, Infinity])
    };
    const [small, constant, large] = groups.map(g => statsBy(g, 'skill'));
    result.history = { small_below: small.mean != null && constant.mean - small.mean > 2 * Math.sqrt(small.se ** 2 + constant.se ** 2), large_above: large.mean != null && large.mean - constant.mean > 2 * Math.sqrt(large.se ** 2 + constant.se ** 2), both: small.mean != null && large.mean != null && constant.mean - small.mean > 2 * Math.sqrt(small.se ** 2 + constant.se ** 2) && large.mean - constant.mean > 2 * Math.sqrt(large.se ** 2 + constant.se ** 2) };
    return result;
  }
  const cells = {};
  for (const s of settings) for (const sig of [false, true]) { cells[`${s.id}_sig${sig ? '0.8' : '0'}`] = compareSet(s.id, sig); console.log(JSON.stringify({ exp: 'F_cell', id: `${s.id}_sig${sig ? '0.8' : '0'}`, summary: cells[`${s.id}_sig${sig ? '0.8' : '0'}`] })); }
  const result = { cells, isolated_band_median_at_switch: isolatedMedian, sigMid_adjusted: adjustMid, sigMid_by_setting: sigMidByConn, note: 'Nominal reach=0, neighbor=0, mig=0 does not force zero ties when infrastructure or sigmoid boosts rhoEff; realized rho and links are reported.' };
  return result;
}
function hist(values, bounds) {
  const counts = Array(bounds.length - 1).fill(0);
  for (const v of values) if (Number.isFinite(v)) { let i = bounds.findIndex((b, j) => j < bounds.length - 1 && v >= b && v < bounds[j + 1]); if (i >= 0) counts[i]++; }
  return counts;
}

// G. Trace-reading as an installed capacity.
function runG() {
  console.log('START G');
  const cells = [
    ['neither', Object.assign({}, REL.lo, CAP.lo)],
    ['capture_only', Object.assign({}, REL.lo, CAP.hi)],
    ['release_only', Object.assign({}, REL.hi, CAP.lo)],
    ['both', Object.assign({}, REL.hi, CAP.hi)],
    ['capture_adult_substitution', Object.assign({}, REL.lo, CAP.hi, { window: 6, devShare: 0.05, coop: 0.05, explore: 0.05, adultLearn: 0.25, adultExplore: 0.1, storage: 0.6, traceUse: 1.0 })]
  ];
  const data = {};
  for (const cLit of [0, 10, 30]) for (const [name, p] of cells) {
    const key = `${cLit}_${name}`, rows = []; data[key] = rows;
    for (let ri = 0; ri < 8; ri++) {
      const params = Object.assign({}, p, { cLit }), seed = seedAt(1660001, ri), m = newModel(params, seed); m.run(1500);
      rows.push(writeRun('G', key, ri, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300), literacy: mean(m.bands.flatMap(b => b.agents.map(a => a.lit))) }, { extinct: extinct(m), cLit }));
    }
    printCell('G', key, rows, ['skill', 'depth', 'N', 'literacy']);
  }
  const result = [0, 10, 30].map(cLit => {
    const both = statsBy(data[`${cLit}_both`], 'skill'), substitute = statsBy(data[`${cLit}_capture_adult_substitution`], 'skill');
    return { cLit, both, capture_with_adult_substitution: substitute, share_of_both: substitute.mean / both.mean };
  });
  console.log(JSON.stringify({ exp: 'G', preregistered: result })); return result;
}

// H. Global sensitivity. Each distinct contrast gets two paired replicates per cell.
const SENS_DIMS = Object.keys(DEFAULTS).filter(k => k !== 'seed').map(k => {
  const d = DEFAULTS[k]; let lo, hi;
  if (k === 'window') { lo = 8; hi = 24; }
  else if (k === 'nBands') { lo = Math.max(2, Math.round(d * 0.5)); hi = Math.round(d * 1.5); }
  else if (k === 'cLit' || d === 0) { lo = d; hi = d; }
  else if (['coop','devShare','explore','maint','adultExplore','adultLearn','teach','fidelity','reach','neighbor','storage','decay','traceUse','fireSocial','conform','f0','fmax','poolBase','jw'].includes(k)) { lo = Math.max(0, d * 0.5); hi = Math.min(1, d * 1.5); }
  else { lo = d * 0.5; hi = d * 1.5; }
  return { k, lo, hi };
});
function paramsSample(s) {
  const p = Object.assign({}, s);
  p.nBands = Math.max(2, Math.round(p.nBands)); p.window = Math.min(24, Math.max(8, p.window));
  p.f0 = Math.max(0, Math.min(p.f0, p.fmax));
  p.fmax = Math.max(p.fmax, p.f0);
  return p;
}
function spearman(x, y) {
  const n = x.length; if (n < 3) return null;
  function rank(a) {
    const ix = a.map((v, i) => [v, i]).sort((u, v) => u[0] - v[0]), out = Array(n);
    let i = 0;
    while (i < n) { let j = i + 1; while (j < n && ix[j][0] === ix[i][0]) j++; const r = (i + j - 1) / 2; for (let k = i; k < j; k++) out[ix[k][1]] = r; i = j; }
    return out;
  }
  const a = rank(x), b = rank(y), ma = (n - 1) / 2; let num = 0, da = 0, db = 0;
  for (let i = 0; i < n; i++) { num += (a[i] - ma) * (b[i] - ma); da += (a[i] - ma) ** 2; db += (b[i] - ma) ** 2; }
  return da && db ? num / Math.sqrt(da * db) : null;
}
function runH() {
  console.log('START H');
  const samples = lhs(200, SENS_DIMS, 1771201).map(paramsSample), effects = [];
  for (let si = 0; si < samples.length; si++) {
    const varied = samples[si], seedBase = 1900001 + si * 101, rc = [], budget = { lo: [], hi: [] }, carrier = { lo: [], hi: [] };
    // (1) Four release x capture cells, with common random numbers by replicate.
    const rcCells = [['lo','lo'], ['lo','hi'], ['hi','lo'], ['hi','hi']];
    for (let ci = 0; ci < rcCells.length; ci++) for (let ri = 0; ri < 2; ri++) {
      const [r, c] = rcCells[ci], params = Object.assign({}, varied, REL[r], CAP[c]), seed = seedBase + ri * 13;
      const m = newModel(params, seed); m.run(1500);
      const row = writeRun('H_grid', `set${si}_${r}release_${c}capture`, ri, seed, params, { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, { extinct: extinct(m), sample: si });
      rc.push({ cell: `${r}${c}`, row });
    }
    const rcVal = Object.fromEntries(['lolo','lohi','hilo','hihi'].map(k => [k, mean(rc.filter(x => x.cell === k).map(x => x.row.metrics.skill))]));
    const logInt = Math.log(Math.max(1e-6, rcVal.hihi)) - Math.log(Math.max(1e-6, rcVal.hilo)) - Math.log(Math.max(1e-6, rcVal.lohi)) + Math.log(Math.max(1e-6, rcVal.lolo));
    // (2) Isolated low/high developmental-share comparison, cost-stratified capture.
    for (const [label, factor] of [['lo', 0.5], ['hi', 1.5]]) for (let ri = 0; ri < 2; ri++) {
      const params = Object.assign({}, varied, { devShare: Math.min(1, DEFAULTS.devShare * factor) }), seed = seedBase + ri * 13;
      const m = newModel(params, seed); m.run(1500);
      const mm = m.metrics(300);
      const row = writeRun('H_budget', `set${si}_dev${label}`, ri, seed, params, { capCheap: mm.capCheap, capCostly: mm.capCostly, skill: mm.skill, N: mm.N }, { extinct: extinct(m), sample: si });
      budget[label].push(row);
    }
    const contrast = metric => budget.hi.map((r, i) => {
      const a = r.metrics[metric], b = budget.lo[i].metrics[metric];
      return Number.isFinite(a) && Number.isFinite(b) ? a - b : null;
    });
    const cheapDelta = mean(contrast('capCheap'));
    const costlyDelta = mean(contrast('capCostly'));
    const budgetInt = Number.isFinite(costlyDelta) && Number.isFinite(cheapDelta) ? costlyDelta - cheapDelta : null;
    // (3) Marked 70% crash, explicitly compare storage=0 and storage=0.8.
    for (const [label, storage] of [['lo', 0], ['hi', 0.8]]) for (let ri = 0; ri < 2; ri++) {
      const params = Object.assign({}, varied, { storage }), seed = seedBase + ri * 13;
      const m = newModel(params, seed); m.run(1350); m.crash(0.7, true); m.run(150);
      const mm = m.metrics(1);
      const row = writeRun('H_carrier', `set${si}_storage${label}`, ri, seed, params, { survHiNC: mm.survHiNC, survLoNC: mm.survLoNC, nNoCar: mm.nNoCar, N: mm.N }, { extinct: extinct(m), sample: si });
      carrier[label].push(row);
    }
    const matGain = mean(carrier.hi.map((r, i) => r.metrics.survHiNC != null && carrier.lo[i].metrics.survHiNC != null ? r.metrics.survHiNC - carrier.lo[i].metrics.survHiNC : null));
    const nonGain = mean(carrier.hi.map((r, i) => r.metrics.survLoNC != null && carrier.lo[i].metrics.survLoNC != null ? r.metrics.survLoNC - carrier.lo[i].metrics.survLoNC : null));
    const materialAdv = matGain != null && nonGain != null ? matGain - nonGain : null;
    const row = { sample: si, params: varied, logInteraction: clean(logInt), budgetInteraction: clean(budgetInt), carrierMaterialityAdvantage: clean(materialAdv), materialStorageGain: clean(matGain), nonmaterialStorageGain: clean(nonGain), noCarrierCounts: { storage0: carrier.lo.reduce((a, x) => a + (x.metrics.nNoCar || 0), 0), storage08: carrier.hi.reduce((a, x) => a + (x.metrics.nNoCar || 0), 0) } };
    effects.push(row); fs.writeSync(fd, JSON.stringify({ exp: 'H_effects', ...row }) + '\n');
    if ((si + 1) % 10 === 0) console.log(`H parameter_sets=${si + 1}/200 runs=${runCount}`);
  }
  const metrics = ['logInteraction', 'budgetInteraction', 'carrierMaterialityAdvantage'];
  const sensitivity = {};
  for (const k of metrics) {
    const valid = effects.filter(x => Number.isFinite(x[k])), vals = valid.map(x => x[k]);
    const directional = valid.filter(x => x[k] > 0).length;
    const rank = SENS_DIMS.map(d => ({ parameter: d.k, rho: spearman(valid.map(x => x.params[d.k]), vals) })).filter(x => x.rho != null).sort((a, b) => Math.abs(b.rho) - Math.abs(a.rho));
    sensitivity[k] = { valid_sets: valid.length, positive_sets: directional, share_positive: valid.length ? directional / valid.length : null, median: median(vals), q1: quantile(vals, 0.25), q3: quantile(vals, 0.75), strongest_rank_correlations: rank.slice(0, 8) };
  }
  const result = { parameter_count: SENS_DIMS.length, parameter_ranges: SENS_DIMS, n_sets: 200, replicates_per_cell: 2, runs_per_set: 16, total_runs: 3200, sensitivity, effects };
  console.log(JSON.stringify({ exp: 'H', summary: { parameter_count: result.parameter_count, n_sets: 200, runs_per_set: 16, sensitivity } }));
  return result;
}

function main() {
  const summary = {};
  summary.A = runA();
  summary.B = runB();
  summary.C = runC();
  summary.D = runD();
  summary.E = runE();
  summary.F = runF();
  summary.G = runG();
  summary.H = runH();
  summary.run_count = runCount;
  summary.raw_file = path.basename(OUT);
  fs.writeFileSync(SUM, JSON.stringify(summary, null, 2));
  fs.closeSync(fd);
  console.log(JSON.stringify({ complete: true, run_count: runCount, raw_file: OUT, summary_file: SUM }));
}
main();
