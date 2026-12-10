const fs = require('fs');
const path = require('path');
const { ABM } = require('../src/model.js');

const rows = [];
for (const storage of [0, 0.8]) for (let replicate = 0; replicate < 16; replicate++) {
  const seed = 2001 + replicate * 7;
  const params = { infraGain: 0, storage };
  const m = new ABM(Object.assign({}, params, { seed }));
  m.run(1350);
  m.crash(0.7, true);
  m.run(150);
  const metrics = m.metrics(1);
  const row = { storage, replicate, seed, survHiNC: metrics.survHiNC, survLoNC: metrics.survLoNC, nNoCar: metrics.nNoCar, N: metrics.N, extinct: m.bands.every(b => b.agents.length === 0) };
  rows.push(row);
}
const avg = a => { const x = a.filter(Number.isFinite); return x.length ? x.reduce((s, v) => s + v, 0) / x.length : null; };
const se = a => { const x = a.filter(Number.isFinite), m = avg(x); return x.length > 1 ? Math.sqrt(x.reduce((s, v) => s + (v - m) ** 2, 0) / (x.length - 1) / x.length) : 0; };
const paired = key => rows.filter(r => r.storage === 0).map((r, i) => {
  const hi = rows.find(x => x.storage === 0.8 && x.replicate === r.replicate);
  return Number.isFinite(r[key]) && Number.isFinite(hi[key]) ? hi[key] - r[key] : null;
});
const summary = {
  design: { crash: 0.7, year: 1350, followup: 150, storage_levels: [0, 0.8], replicates_per_level: 16, infraGain: 0 },
  material_storage_gain: { mean: avg(paired('survHiNC')), se: se(paired('survHiNC')), n_valid: paired('survHiNC').filter(Number.isFinite).length },
  nonmaterial_storage_gain: { mean: avg(paired('survLoNC')), se: se(paired('survLoNC')), n_valid: paired('survLoNC').filter(Number.isFinite).length },
  no_carrier_counts: Object.fromEntries([0, 0.8].map(storage => [storage, rows.filter(r => r.storage === storage).map(r => r.nNoCar)])),
  extinctions: Object.fromEntries([0, 0.8].map(storage => [storage, rows.filter(r => r.storage === storage && r.extinct).length])),
  rows
};
const out = path.join(__dirname, 'RESULTS_rev4_rebuild_checks.json');
fs.writeFileSync(out, JSON.stringify(summary, null, 2));
console.log(JSON.stringify({ ...summary, rows: undefined, output: out }));
