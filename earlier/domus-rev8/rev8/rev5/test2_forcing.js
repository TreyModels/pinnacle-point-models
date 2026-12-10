/* Step 8. TEST 2: CLIMATE STRUGGLE (Turchin, Potts) AGAINST WINDFALL.
   Part A (validation): can the model reproduce the standard result that fast environmental change favours individual
   learning (exploring) over copying? If not, the model cannot represent the forcing account: Part B still runs, but its
   forcing-account verdicts are printed as NOT TESTABLE. The windfall-account verdicts do not depend on Part A.
   Part B: four environments with the SAME average food per slot, differing only in timing. Childhood length (w) and
   the exploring share (xs) are inherited and evolve. */
const path = require('path'), fs = require('fs');
const { runPool } = require('./pool.js');
const { base, RESULTS, seedOf, QUICK } = require('./common.js');
const S = require('./stats.js');

const REPS_V = +process.env.REPS_V || 8, REPS = +process.env.REPS || 12, REPS_SENS = +process.env.REPS_SENS || 6;
const PERIODS = [10, 30, 100, 300, 1000, 3000, 10000];
const VYEARS = QUICK ? 400 : 10000, YEARS = QUICK ? 600 : 12000;
const FILE_V = path.join(RESULTS, 'test2a_validation.jsonl'), FILE = path.join(RESULTS, 'test2b_environments.jsonl');

function validationSpecs() {
  const B = base(), specs = [];
  for (const per of PERIODS) for (let r = 0; r < REPS_V; r++)
    specs.push({ id: `v_period${per}_r${r}`, cell: `period${per}`, rep: r, seed: seedOf(0, r), meta: { period: per },
      params: Object.assign({}, B, { herit: 1, fertBeta: 0.2, climateVar: 0, regimePeriod: per }), years: VYEARS,
      measure: [{ t: VYEARS / 2, tag: 'mid' }, { t: VYEARS, tag: 'end' }] });
  return specs;
}
// Environments. Inland slots are identical in all four. Coastal slots have the same average food in all four.
function envSchedule(env) {
  const ev = [{ t: 1, originStart: true }];
  if (env === 'struggle') { // normal food x1.0909, and every 300 years a 50-year drop to half: average 1.0
    ev.push({ t: 1, bands: 'coast', bandSet: { richMul: 1.0909 } });
    for (let t = 300; t < YEARS; t += 300) { ev.push({ t, bands: 'coast', bandSet: { richMul: 0.5455 } }); ev.push({ t: t + 50, bands: 'coast', bandSet: { richMul: 1.0909 } }); }
  }
  if (env === 'windfall') { // normal food x0.8, and every 2000 years a 500-year low-skill windfall adding 0.8: average 1.0
    ev.push({ t: 1, bands: 'coast', bandSet: { richMul: 0.8 } });
    for (let t = 1000; t < YEARS; t += 2000) { ev.push({ t, bands: 'coast', bandSet: { wfLow: 1.8 } }); ev.push({ t: t + 500, bands: 'coast', bandSet: { wfLow: 1 } }); }
  }
  return ev;
}
function mainSpecs() {
  const B = base(), specs = [];
  const add = (beta, reps) => { for (const env of ['constant', 'variable', 'struggle', 'windfall']) for (let r = 0; r < reps; r++)
    specs.push({ id: `${env}_beta${beta}_r${r}`, cell: `${env}_beta${beta}`, rep: r, seed: seedOf(0, r), meta: { env, beta },
      params: Object.assign({}, B, { herit: 1, fertBeta: beta, climateVar: 0.5, regimePeriod: env === 'variable' ? 100 : 1e9 }),
      years: YEARS, schedule: envSchedule(env), measure: [{ t: YEARS / 2, tag: 'mid' }, { t: YEARS, tag: 'end' }] }); };
  add(0.2, REPS); add(0.05, REPS_SENS); add(0.5, REPS_SENS);
  return specs;
}
function buildSpecs() { return validationSpecs().concat(mainSpecs()); }

function analyzeValidation(rows) {
  const L = ['# Test 2A: validation (does fast change favour exploring over copying?)\n',
    `Replicates: ${REPS_V}. Climate food noise off; regimes switch on average every P years; childhood length and exploring share evolve (fertility link 0.2). Evolved exploring share of adults at year ${VYEARS}:\n`,
    '| regime period (years) | evolved exploring share | evolved childhood length |', '|---|---|---|'];
  const xs = {};
  for (const per of PERIODS) { const rs = rows.filter(r => r.cell === `period${per}`); xs[per] = rs.map(r => S.get(r.out.end, 'traits.meanExplore'));
    L.push(`| ${per} | ${S.fci(xs[per])} | ${S.fci(rs.map(r => S.get(r.out.end, 'traits.meanWindow')), 2)} |`); }
  const d = []; for (let r = 0; r < REPS_V; r++) { const f = S.mean([xs[10][r], xs[30][r]]), s = S.mean([xs[1000][r], xs[3000][r], xs[10000][r]]); if (f != null && s != null) d.push(f - s); }
  const ci = S.ci(d), pass = ci[0] != null && ci[0] > 0;
  L.push(`\nFast (10, 30) minus slow (1000, 3000, 10000) exploring share, paired by seed: ${S.fci(d)}.`);
  L.push(`\n**Validation ${pass ? 'PASSED' : 'FAILED'}.** ${pass ? 'Fast change favours exploring, as the standard models say.' : 'The model does not reproduce the standard result, so it cannot represent the forcing account. In Part B the forcing-account verdicts are NOT TESTABLE; the windfall-account verdicts still stand.'}`);
  L.push('\nNote: the model has no genetic alternative to learning, so it cannot show the other half of the standard result (very slow change favouring fixed, inborn behaviour).');
  return { pass, md: L.join('\n') };
}
function analyzeMain(rows, validated) {
  const L = ['\n# Test 2B: four environments with the same average food\n',
    'Inland slots identical in all four. Coast: constant; variable = climate regimes switch every ~100 years everywhere; struggle = coast drops to half food for 50 of every 300 years; windfall = coast gets a low-skill windfall for 500 of every 2,000 years. Coastal average food is equal across environments. Differences are each environment minus "constant", paired by seed, at year ' + YEARS + '.\n'];
  for (const beta of [0.2, 0.05, 0.5]) {
    L.push(`\n## Fertility link ${beta}${beta === 0.2 ? ' (main)' : ' (sensitivity)'}\n`);
    L.push('| environment | skill | complexity | evolved childhood length | evolved exploring share | coast-origin ratio of complex practices | skill minus constant | complexity minus constant | childhood minus constant |');
    L.push('|---|---|---|---|---|---|---|---|---|');
    const get = (env, key) => rows.filter(r => r.cell === `${env}_beta${beta}`).sort((a, b) => a.rep - b.rep).map(r => ({ rep: r.rep, v: S.get(r.out.end, key) }));
    const diff = (env, key) => { const a = get(env, key), c = get('constant', key); const d = []; for (const x of a) { const y = c.find(z => z.rep === x.rep); if (y && Number.isFinite(x.v) && Number.isFinite(y.v)) d.push(x.v - y.v); } return d; };
    for (const env of ['constant', 'variable', 'struggle', 'windfall']) {
      const v = k => get(env, k).map(x => x.v);
      L.push(`| ${env} | ${S.fci(v('all.skill'))} | ${S.fci(v('all.complexity'), 0)} | ${S.fci(v('traits.meanWindow'), 2)} | ${S.fci(v('traits.meanExplore'))} | ${S.fci(v('coastOriginRatio'), 2)} | ${env === 'constant' ? '' : S.fci(diff(env, 'all.skill'))} | ${env === 'constant' ? '' : S.fci(diff(env, 'all.complexity'), 0)} | ${env === 'constant' ? '' : S.fci(diff(env, 'traits.meanWindow'), 2)} |`);
    }
    if (beta === 0.2) {
      const up = (env, key) => { const c = S.ci(diff(env, key)); return c[0] != null && c[0] > 0; };
      L.push('\n**Preregistered verdicts (main run):**');
      const fv = ok => validated ? (ok ? 'SUPPORTED' : 'NOT SUPPORTED') : 'NOT TESTABLE (validation failed)';
      L.push(`- Forcing account: variable or struggle raises complexity above constant: ${fv(up('variable', 'all.complexity') || up('struggle', 'all.complexity'))}. Raises evolved childhood length: ${fv(up('variable', 'traits.meanWindow') || up('struggle', 'traits.meanWindow'))}.`);
      L.push(`- Windfall account: windfall raises complexity above constant: ${up('windfall', 'all.complexity') ? 'SUPPORTED' : 'NOT SUPPORTED'}. Raises evolved childhood length: ${up('windfall', 'traits.meanWindow') ? 'SUPPORTED' : 'NOT SUPPORTED'}.`);
      const rw = S.ci(get('windfall', 'coastOriginRatio').map(x => x.v)), rs = S.ci(get('struggle', 'coastOriginRatio').map(x => x.v));
      L.push(`- Where complex practices are born: windfall coast-origin ratio CI [${S.f(rw[0], 2)}, ${S.f(rw[1], 2)}], struggle [${S.f(rs[0], 2)}, ${S.f(rs[1], 2)}]. Windfall account predicts windfall above 1; forcing account predicts struggle above 1.`);
      L.push('- Both can be partly true. Report the sizes, not only the labels.');
    }
  }
  return L.join('\n');
}

if (require.main === module) (async () => {
  const v = await runPool(FILE_V, validationSpecs());
  const va = analyzeValidation(v);
  let md = va.md;
  const rows = await runPool(FILE, mainSpecs()); md += '\n' + analyzeMain(rows, va.pass);
  fs.writeFileSync(path.join(RESULTS, 'test2_summary.md'), md);
  console.log('\n' + md + '\n\nWritten: results/test2_summary.md');
})();
module.exports = { buildSpecs, validationSpecs, mainSpecs };
