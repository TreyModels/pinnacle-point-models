/* Step 9. TEST 3: TASMANIA (Henrich), WITH REDISCOVERY.
   After burn-in, a block of band slots in the south of the map is cut off completely. Each isolated run is paired with a
   control (same seed, same settings, no isolation) so that ordinary turnover of practices is subtracted out.
   Part A (validation, rediscovery off): smaller isolated regions must lose costly practices more (Henrich 2004).
   If not, Part B still runs, but the Henrich and budget verdicts are printed as NOT TESTABLE.
   Part B (rediscovery on): region size x learning budget in the region x how closely discovery difficulty tracks learning cost. */
const path = require('path'), fs = require('fs');
const { runPool } = require('./pool.js');
const { base, RESULTS, seedOf, QUICK } = require('./common.js');
const S = require('./stats.js');

const REPS = +process.env.REPS || 10;
const BURN = QUICK ? 200 : 3000, AFTER = QUICK ? [50, 100, 200] : [1000, 3000, 6000];
const W = 10;
const REGIONS = { 5: [90, 91, 92, 93, 94], 10: range(90, 100), 20: range(80, 100), 40: range(60, 100) }; // bottom rows, far from the coast (row 0)
function range(a, b) { return [...Array(b - a).keys()].map(i => a + i); }
const BUDGETS = { low: { devShare: 0.2, coop: 0.2 }, medium: { devShare: 0.6, coop: 0.6 }, high: { devShare: 0.9, coop: 0.9 } };
const FILE_V = path.join(RESULTS, 'test3a_validation.jsonl'), FILE = path.join(RESULTS, 'test3b_rediscovery.jsonl');

function spec(part, size, budget, rho, iso, r) {
  const B = base(), bands = REGIONS[size];
  const cell = `${part}_size${size}_${budget}_rho${rho}_${iso ? 'isolated' : 'control'}`;
  const sched = [{ t: BURN, bands, bandSet: Object.assign({ ov: BUDGETS[budget] }, iso ? { iso: 1 } : {}) }, { t: BURN, bands, snapshot: 'region' }];
  return { id: `${cell}_r${r}`, cell, rep: r, seed: seedOf(0, r), meta: { part, size, budget, rho, iso },
    params: Object.assign({}, B, part === 'B' ? { redisc: 1, pdRho: rho } : {}), years: BURN + Math.max(...AFTER),
    schedule: sched, measure: AFTER.map(a => ({ t: BURN + a, tag: 'p' + a })) };
}
function validationSpecs() { const s = []; for (const size of [5, 10, 20, 40]) for (const iso of [1, 0]) for (let r = 0; r < REPS; r++) s.push(spec('A', size, 'medium', 0, iso, r)); return s; }
function mainSpecs() { const s = []; for (const size of [5, 10, 20, 40]) for (const budget of ['low', 'medium', 'high']) for (const rho of [0, 0.9]) for (const iso of [1, 0]) for (let r = 0; r < REPS; r++) s.push(spec('B', size, budget, rho, iso, r)); return s; }
function buildSpecs() { return validationSpecs().concat(mainSpecs()); }

// isolation effect on a region metric: control minus isolated, paired by seed
function isoEffect(rows, part, size, budget, rho, key, tag) {
  const d = [];
  for (let r = 0; r < REPS; r++) {
    const a = rows.find(x => x.id === `${part}_size${size}_${budget}_rho${rho}_control_r${r}`), b = rows.find(x => x.id === `${part}_size${size}_${budget}_rho${rho}_isolated_r${r}`);
    if (!a || !b) continue;
    const u = S.get(a.out[tag], 'regions.region.' + key), v = S.get(b.out[tag], 'regions.region.' + key);
    if (Number.isFinite(u) && Number.isFinite(v)) d.push(u - v);
  }
  return d;
}
function vals(rows, part, size, budget, rho, iso, key, tag) {
  return rows.filter(x => x.cell === `${part}_size${size}_${budget}_rho${rho}_${iso ? 'isolated' : 'control'}`).map(x => S.get(x.out[tag], 'regions.region.' + key));
}
function analyzeValidation(rows) {
  const tag = 'p' + AFTER[AFTER.length - 1];
  const L = ['# Test 3A: validation (Henrich 2004: smaller isolated regions lose costly practices first)\n',
    `Replicates: ${REPS}. "Isolation loss" = share of the region's practices (present at isolation) still present ${AFTER[AFTER.length - 1]} years later in the control, minus the same share in the isolated run. Positive = isolation made the region lose more.\n`,
    '| region size (bands) | isolation loss, all practices | cheapest third | middle third | costliest third | people in region (isolated) |', '|---|---|---|---|---|---|'];
  const lossC = {}, lossA = {};
  for (const size of [5, 10, 20, 40]) {
    lossA[size] = isoEffect(rows, 'A', size, 'medium', 0, 'keptNow', tag);
    const t = [0, 1, 2].map(k => isoEffect(rows, 'A', size, 'medium', 0, `byCost.${k}.keptNow`, tag));
    lossC[size] = t;
    const Nn = rows.filter(x => x.cell === `A_size${size}_medium_rho0_isolated`).map(x => S.get(x.out[tag], 'iso.N'));
    L.push(`| ${size} | ${S.fci(lossA[size])} | ${S.fci(t[0])} | ${S.fci(t[1])} | ${S.fci(t[2])} | ${S.fci(Nn, 0)} |`);
  }
  const d1 = []; for (let r = 0; r < Math.min(lossC[5][2].length, lossC[40][2].length); r++) d1.push(lossC[5][2][r] - lossC[40][2][r]);
  const d2 = []; for (let r = 0; r < Math.min(lossC[5][2].length, lossC[5][0].length); r++) d2.push(lossC[5][2][r] - lossC[5][0][r]);
  const c1 = S.ci(d1), c2 = S.ci(d2);
  const pass = c1[0] != null && c1[0] > 0 && c2[0] != null && c2[0] > 0;
  L.push(`\nCostliest-third isolation loss, 5 bands minus 40 bands: ${S.fci(d1)}. Costliest minus cheapest third at 5 bands: ${S.fci(d2)}.`);
  L.push(`\n**Validation ${pass ? 'PASSED' : 'FAILED'}.** ${pass ? 'The model reproduces Henrich 2004.' : 'The model does not reproduce Henrich 2004, so it cannot adjudicate his account. In Part B the Henrich and budget verdicts are NOT TESTABLE; the rediscovery verdicts still stand.'}`);
  return { pass, md: L.join('\n') };
}
function analyzeMain(rows, validated) {
  const tag = 'p' + AFTER[AFTER.length - 1], L = ['\n# Test 3B: region size x learning budget x rediscovery\n',
    `Replicates: ${REPS}. Rediscovery on: every practice has a discovery difficulty separate from its learning cost; lost practices can be reinvented (harder = rarer) or relearned by contact. rho = correlation between the two difficulties. Numbers at ${AFTER[AFTER.length - 1]} years after isolation.\n`,
    '## Isolation loss of the costliest third (control minus isolated; positive = isolation cost practices)\n',
    '| region size | rho | low budget | medium budget | high budget |', '|---|---|---|---|---|'];
  for (const size of [5, 10, 20, 40]) for (const rho of [0, 0.9])
    L.push(`| ${size} | ${rho} | ${['low', 'medium', 'high'].map(b => S.fci(isoEffect(rows, 'B', size, b, rho, 'byCost.2.keptNow', tag))).join(' | ')} |`);
  L.push('\n## Came back after vanishing from the whole region (share of lost practices that returned), medium budget\n');
  L.push('| region size | rho | isolated: easiest to invent | isolated: hardest to invent | control: easiest to invent | control: hardest to invent | isolated: median years to vanish | isolated: median years to return |');
  L.push('|---|---|---|---|---|---|---|---|');
  for (const size of [5, 10, 20, 40]) for (const rho of [0, 0.9]) {
    const g = (iso, k) => vals(rows, 'B', size, 'medium', rho, iso, `byDiscovery.${k}.cameBack`, tag);
    L.push(`| ${size} | ${rho} | ${S.fci(g(1, 0))} | ${S.fci(g(1, 2))} | ${S.fci(g(0, 0))} | ${S.fci(g(0, 2))} | ${S.fci(vals(rows, 'B', size, 'medium', rho, 1, 'medianYearsToLoss', tag), 0)} | ${S.fci(vals(rows, 'B', size, 'medium', rho, 1, 'medianYearsToReturn', tag), 0)} |`);
  }
  L.push('\n## Band-level losses in the region: how practices came back (isolated runs, medium budget, rho 0)\n');
  L.push('| region size | losses | came back ever | via contact | via reinvention | via migrant | median years to come back |'); L.push('|---|---|---|---|---|---|---|');
  for (const size of [5, 10, 20, 40]) {
    const v = k => vals(rows, 'B', size, 'medium', 0, 1, 'bandLevel.' + k, tag);
    L.push(`| ${size} | ${S.fci(v('nLoss'), 0)} | ${S.fci(v('regainedEver'))} | ${S.fci(v('viaContact'))} | ${S.fci(v('viaReinvention'))} | ${S.fci(v('viaMigrant'))} | ${S.fci(v('medianYearsToRegain'), 0)} |`);
  }
  // verdicts
  const pos = d => { const c = S.ci(d); return c[0] != null && c[0] > 0; };
  const pair = (a, b) => { const d = []; for (let i = 0; i < Math.min(a.length, b.length); i++) d.push(a[i] - b[i]); return d; };
  L.push('\n## Preregistered verdicts\n');
  const h = pair(isoEffect(rows, 'B', 5, 'medium', 0, 'byCost.2.keptNow', tag), isoEffect(rows, 'B', 40, 'medium', 0, 'byCost.2.keptNow', tag));
  L.push(`- **Henrich (size governs loss of costly practices):** costliest-third isolation loss, 5 bands minus 40 bands (medium budget, rho 0): ${S.fci(h)} -> ${validated ? (pos(h) ? 'SUPPORTED' : 'NOT SUPPORTED') : 'NOT TESTABLE (validation failed)'}.`);
  for (const size of [5, 10, 20, 40]) {
    const b = pair(isoEffect(rows, 'B', size, 'low', 0, 'byCost.2.keptNow', tag), isoEffect(rows, 'B', size, 'high', 0, 'byCost.2.keptNow', tag));
    L.push(`- **Budget (at the same size, a higher budget slows the loss), ${size} bands:** low-budget loss minus high-budget loss: ${S.fci(b)} -> ${validated ? (pos(b) ? 'SUPPORTED' : 'NOT SUPPORTED') : 'NOT TESTABLE (validation failed)'}.`);
  }
  for (const size of [5, 10]) {
    const a = vals(rows, 'B', size, 'medium', 0, 0, 'byDiscovery.2.cameBack', tag), c = vals(rows, 'B', size, 'medium', 0, 1, 'byDiscovery.2.cameBack', tag);
    const d = pair(a, c);
    L.push(`- **Rediscovery, ${size} bands (hard-to-invent practices come back far less often when isolated):** control minus isolated, share that came back: ${S.fci(d)} -> ${pos(d) ? 'SUPPORTED' : 'NOT SUPPORTED'}.`);
  }
  L.push('- **Losing is faster than regaining:** compare the two median-years columns above (isolated runs). Supported if years to return are longer than years to vanish, or most practices never return.');
  return L.join('\n');
}

if (require.main === module) (async () => {
  const v = await runPool(FILE_V, validationSpecs());
  const va = analyzeValidation(v);
  let md = va.md;
  const rows = await runPool(FILE, mainSpecs()); md += '\n' + analyzeMain(rows, va.pass);
  fs.writeFileSync(path.join(RESULTS, 'test3_summary.md'), md);
  console.log('\n' + md + '\n\nWritten: results/test3_summary.md');
})();
module.exports = { buildSpecs, validationSpecs, mainSpecs };
