// Resume only unrecorded cells of the preregistered H batch. Existing rows are
// read and skipped by sample/cell/replicate key; this never replays a completed run.
const fs = require('fs');
const path = require('path');
const { ABM, DEFAULTS } = require('../src/model.js');
const { REL, CAP } = require('../src/exp_logic.js');
const OUT = path.join(__dirname, 'RESULTS_rev4_runs.jsonl');
const old = fs.readFileSync(OUT, 'utf8').trim().split('\n').filter(Boolean).map(JSON.parse);
const seen = new Map();
const effects = new Map();
for (const r of old) {
  if (r.exp === 'H_effects') effects.set(r.sample, r);
  else if (['H_grid', 'H_budget', 'H_carrier'].includes(r.exp)) seen.set(`${r.exp}|${r.sample}|${r.condition}|${r.replicate}`, r);
}
const fd = fs.openSync(OUT, 'a');
function clean(x) { return Number.isFinite(x) ? x : null; }
function mean(a) { const x = a.filter(Number.isFinite); return x.length ? x.reduce((s, v) => s + v, 0) / x.length : null; }
function median(a) { const x = a.filter(Number.isFinite).slice().sort((u, v) => u - v); if (!x.length) return null; const m = x.length >> 1; return x.length % 2 ? x[m] : (x[m - 1] + x[m]) / 2; }
function quantile(a, q) { const x = a.filter(Number.isFinite).slice().sort((u, v) => u - v); return x.length ? x[Math.floor(q * (x.length - 1))] : null; }
function rng32(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function shuffle(a, rng) { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; }
function lhs(n, dims, seed) {
  const rng = rng32(seed), matrix = Array.from({ length: n }, () => ({}));
  for (const d of dims) { const strata = shuffle(Array.from({ length: n }, (_, i) => i), rng); for (let i = 0; i < n; i++) { const u = (strata[i] + rng()) / n; matrix[i][d.k] = d.lo + u * (d.hi - d.lo); } }
  return matrix;
}
const SENS_DIMS = Object.keys(DEFAULTS).filter(k => k !== 'seed').map(k => {
  const d = DEFAULTS[k]; let lo, hi;
  if (k === 'window') { lo = 8; hi = 24; }
  else if (k === 'nBands') { lo = Math.max(2, Math.round(d * 0.5)); hi = Math.round(d * 1.5); }
  else if (k === 'cLit' || d === 0) { lo = d; hi = d; }
  else if (['coop','devShare','explore','maint','adultExplore','adultLearn','teach','fidelity','reach','neighbor','storage','decay','traceUse','fireSocial','conform','f0','fmax','poolBase','jw'].includes(k)) { lo = Math.max(0, d * 0.5); hi = Math.min(1, d * 1.5); }
  else { lo = d * 0.5; hi = d * 1.5; }
  return { k, lo, hi };
});
function paramsSample(s) { const p = { ...s }; p.nBands = Math.max(2, Math.round(p.nBands)); p.window = Math.min(24, Math.max(8, p.window)); p.f0 = Math.max(0, Math.min(p.f0, p.fmax)); p.fmax = Math.max(p.fmax, p.f0); return p; }
function extinct(m) { return m.bands.reduce((n, b) => n + b.agents.length, 0) === 0; }
function seedAt(base, i) { return base + i * 13; }
function key(exp, si, condition, ri) { return `${exp}|${si}|${condition}|${ri}`; }
let appended = 0;
function runCell(exp, si, condition, ri, seed, params, execute) {
  const k = key(exp, si, condition, ri);
  if (seen.has(k)) return seen.get(k);
  const m = new ABM(Object.assign({}, params, { seed }));
  const result = execute(m);
  const row = { exp, condition, replicate: ri, seed, params, metrics: result.metrics, extinct: result.extinct, sample: si };
  fs.writeSync(fd, JSON.stringify(row) + '\n'); seen.set(k, row); appended++;
  return row;
}
const samples = lhs(200, SENS_DIMS, 1771201).map(paramsSample);
for (let si = 0; si < samples.length; si++) {
  if (effects.has(si)) continue;
  const varied = samples[si], seedBase = 1900001 + si * 101, rc = [], budget = { lo: [], hi: [] }, carrier = { lo: [], hi: [] };
  const rcCells = [['lo','lo'], ['lo','hi'], ['hi','lo'], ['hi','hi']];
  for (const [r, c] of rcCells) for (let ri = 0; ri < 2; ri++) {
    const condition = `set${si}_${r}release_${c}capture`, params = Object.assign({}, varied, REL[r], CAP[c]), seed = seedAt(seedBase, ri);
    const row = runCell('H_grid', si, condition, ri, seed, params, m => { m.run(1500); return { metrics: { skill: m.tail('skill', 300), depth: m.tail('depth', 300), N: m.tail('N', 300) }, extinct: extinct(m) }; });
    rc.push({ cell: `${r}${c}`, row });
  }
  const rcVal = Object.fromEntries(['lolo','lohi','hilo','hihi'].map(k => [k, mean(rc.filter(x => x.cell === k).map(x => x.row.metrics.skill))]));
  const logInt = Math.log(Math.max(1e-6, rcVal.hihi)) - Math.log(Math.max(1e-6, rcVal.hilo)) - Math.log(Math.max(1e-6, rcVal.lohi)) + Math.log(Math.max(1e-6, rcVal.lolo));
  for (const [label, factor] of [['lo', 0.5], ['hi', 1.5]]) for (let ri = 0; ri < 2; ri++) {
    const condition = `set${si}_dev${label}`, params = Object.assign({}, varied, { devShare: Math.min(1, DEFAULTS.devShare * factor) }), seed = seedAt(seedBase, ri);
    const row = runCell('H_budget', si, condition, ri, seed, params, m => { m.run(1500); const mm = m.metrics(300); return { metrics: { capCheap: mm.capCheap, capCostly: mm.capCostly, skill: mm.skill, N: mm.N }, extinct: extinct(m) }; });
    budget[label].push(row);
  }
  const contrast = metric => budget.hi.map((r, i) => { const a = r.metrics[metric], b = budget.lo[i].metrics[metric]; return Number.isFinite(a) && Number.isFinite(b) ? a - b : null; });
  const cheapDelta = mean(contrast('capCheap')), costlyDelta = mean(contrast('capCostly'));
  const budgetInt = Number.isFinite(costlyDelta) && Number.isFinite(cheapDelta) ? costlyDelta - cheapDelta : null;
  for (const [label, storage] of [['lo', 0], ['hi', 0.8]]) for (let ri = 0; ri < 2; ri++) {
    const condition = `set${si}_storage${label}`, params = Object.assign({}, varied, { storage }), seed = seedAt(seedBase, ri);
    const row = runCell('H_carrier', si, condition, ri, seed, params, m => { m.run(1350); m.crash(0.7, true); m.run(150); const mm = m.metrics(1); return { metrics: { survHiNC: mm.survHiNC, survLoNC: mm.survLoNC, nNoCar: mm.nNoCar, N: mm.N }, extinct: extinct(m) }; });
    carrier[label].push(row);
  }
  const matGain = mean(carrier.hi.map((r, i) => r.metrics.survHiNC != null && carrier.lo[i].metrics.survHiNC != null ? r.metrics.survHiNC - carrier.lo[i].metrics.survHiNC : null));
  const nonGain = mean(carrier.hi.map((r, i) => r.metrics.survLoNC != null && carrier.lo[i].metrics.survLoNC != null ? r.metrics.survLoNC - carrier.lo[i].metrics.survLoNC : null));
  const effect = { sample: si, params: varied, logInteraction: clean(logInt), budgetInteraction: clean(budgetInt), carrierMaterialityAdvantage: matGain != null && nonGain != null ? matGain - nonGain : null, materialStorageGain: clean(matGain), nonmaterialStorageGain: clean(nonGain), noCarrierCounts: { storage0: carrier.lo.reduce((a, x) => a + (x.metrics.nNoCar || 0), 0), storage08: carrier.hi.reduce((a, x) => a + (x.metrics.nNoCar || 0), 0) } };
  fs.writeSync(fd, JSON.stringify({ exp: 'H_effects', ...effect }) + '\n'); effects.set(si, effect);
  if ((si + 1) % 10 === 0) console.log(`H parameter_sets=${si + 1}/200 appended_runs=${appended}`);
}
const vals = [...effects.values()].sort((a, b) => a.sample - b.sample);
function spearman(x, y) { const rank = a => { const ix = a.map((v, i) => [v, i]).sort((u, v) => u[0] - v[0]), o = Array(a.length); let i = 0; while (i < a.length) { let j = i + 1; while (j < a.length && ix[j][0] === ix[i][0]) j++; const r = (i + j - 1) / 2; for (let k = i; k < j; k++) o[ix[k][1]] = r; i = j; } return o; }; const a = rank(x), b = rank(y), n = x.length, m = (n - 1) / 2; let num = 0, da = 0, db = 0; for (let i = 0; i < n; i++) { num += (a[i] - m) * (b[i] - m); da += (a[i] - m) ** 2; db += (b[i] - m) ** 2; } return da && db ? num / Math.sqrt(da * db) : null; }
function se(a) { const x = a.filter(Number.isFinite), m = mean(x); return x.length > 1 ? Math.sqrt(x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1) / x.length) : 0; }
const sensitivity = {};
for (const metric of ['logInteraction', 'budgetInteraction', 'carrierMaterialityAdvantage']) {
  const valid = vals.filter(x => Number.isFinite(x[metric])), x = valid.map(v => v[metric]);
  const rank = SENS_DIMS.map(d => ({ parameter: d.k, rho: spearman(valid.map(v => v.params[d.k]), x) })).filter(v => v.rho != null).sort((a, b) => Math.abs(b.rho) - Math.abs(a.rho));
  sensitivity[metric] = { valid_sets: valid.length, positive_sets: x.filter(v => v > 0).length, share_positive: valid.length ? x.filter(v => v > 0).length / valid.length : null, mean: mean(x), se: se(x), median: median(x), q1: quantile(x, .25), q3: quantile(x, .75), strongest_rank_correlations: rank.slice(0, 8) };
}
const result = { parameter_count: SENS_DIMS.length, parameter_ranges: SENS_DIMS, n_sets: 200, replicates_per_cell: 2, runs_per_set: 16, total_runs: 3200, sensitivity, effects: vals };
fs.writeFileSync(path.join(__dirname, 'RESULTS_rev4_H_summary.json'), JSON.stringify(result, null, 2));
console.log(JSON.stringify({ exp: 'H', appended_runs: appended, completed_sets: effects.size, sensitivity }, null, 2));
fs.closeSync(fd);
