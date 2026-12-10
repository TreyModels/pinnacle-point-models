/* REV6 TEST 2: climate forcing, now testable (PREREG_rev6.md).
   Validation: novelRegimes 1, does fast regime switching raise the evolved exploring share?
   If SUPPORTED, Part B: four environments against constant. */
const path = require('path'), fs = require('fs');
const { runPool, readDone } = require('../rev5/pool.js');
const { base } = require('../rev5/common.js');
const SQ = require('./sequential.js');
const CFG = require('./config.js');
const S = require('../rev5/stats.js');
const { get } = S;

const PERIODS = [10, 30, 1000, 3000, 10000]; // only the periods the fast-minus-slow contrast uses (amendment 6)
const FAST = [10, 30], SLOW = [1000, 3000, 10000];
const V_SEI = 0.036, VYEARS = CFG.yrs(10000), YEARS = CFG.yrs(12000);
const RESULTS = CFG.RESULTS;
const FILE_V = path.join(RESULTS, 'test2a_validation.jsonl');
const FILE_B = path.join(RESULTS, 'test2b_environments.jsonl');
const SEED = r => 500003 + r * 7919;

function vSpec(per, r) {
  const B = base();
  return { id: `v_period${per}_r${r}`, cell: `period${per}`, rep: r, seed: SEED(r),
    params: Object.assign({}, B, { herit: 1, fertBeta: 0.2, climateVar: 0, regimePeriod: per, novelRegimes: 1 }),
    years: VYEARS, measure: [{ t: VYEARS, tag: 'end' }] };
}
function envSchedule(env) {
  const ev = [{ t: 1, originStart: true }];
  if (env === 'struggle') {
    ev.push({ t: 1, bands: 'coast', bandSet: { richMul: 1.0909 } });
    for (let t = 300; t < YEARS; t += 300) { ev.push({ t, bands: 'coast', bandSet: { richMul: 0.5455 } }); ev.push({ t: t + 50, bands: 'coast', bandSet: { richMul: 1.0909 } }); }
  }
  if (env === 'windfall') {
    ev.push({ t: 1, bands: 'coast', bandSet: { richMul: 0.8 } });
    for (let t = 1000; t < YEARS; t += 2000) { ev.push({ t, bands: 'coast', bandSet: { wfLow: 1.8 } }); ev.push({ t: t + 500, bands: 'coast', bandSet: { wfLow: 1 } }); }
  }
  return ev;
}
function envSpec(env, r) {
  const B = base();
  return { id: `${env}_r${r}`, cell: env, rep: r, seed: SEED(r),
    params: Object.assign({}, B, { herit: 1, fertBeta: 0.2, climateVar: 0.5, novelRegimes: 1,
      regimePeriod: env === 'variable' ? 100 : 1e9 }),
    years: YEARS, schedule: envSchedule(env), measure: [{ t: YEARS, tag: 'end' }] };
}
const vDiff = rows => {
  const byId = new Map(rows.map(r => [r.id, r]));
  const d = [];
  for (let r = 0; r < 16; r++) {
    const f = FAST.map(p => get(byId.get(`v_period${p}_r${r}`)?.out.end, 'traits.meanExplore'));
    const s = SLOW.map(p => get(byId.get(`v_period${p}_r${r}`)?.out.end, 'traits.meanExplore'));
    if (f.every(Number.isFinite) && s.every(Number.isFinite)) d.push(S.mean(f) - S.mean(s));
  }
  return d;
};
const BTESTS = [
  { id: 'forcing_complexity_variable', env: 'variable', key: 'all.complexity', sei: 44 },
  { id: 'forcing_complexity_struggle', env: 'struggle', key: 'all.complexity', sei: 30 },
  { id: 'forcing_childhood_variable', env: 'variable', key: 'traits.meanWindow', sei: 0.294 },
  { id: 'forcing_childhood_struggle', env: 'struggle', key: 'traits.meanWindow', sei: 0.377 },
  { id: 'windfall_complexity', env: 'windfall', key: 'all.complexity', sei: 68 },
  { id: 'windfall_childhood', env: 'windfall', key: 'traits.meanWindow', sei: 0.203 },
];
const bDiff = (rows, env, key) => {
  const byId = new Map(rows.map(r => [r.id, r]));
  const d = [];
  for (let r = 0; r < 16; r++) {
    const a = get(byId.get(`${env}_r${r}`)?.out.end, key), c = get(byId.get(`constant_r${r}`)?.out.end, key);
    if (Number.isFinite(a) && Number.isFinite(c)) d.push(a - c);
  }
  return d;
};
(async () => {
  fs.mkdirSync(RESULTS, { recursive: true });
  // validation, sequential
  let vd = [], vVerdict = 'undecided';
  for (let k = 1; k <= CFG.LOOKS && vVerdict === 'undecided'; k++) {
    const rows = [...readDone(FILE_V).values()];
    vd = vDiff(rows);
    vVerdict = SQ.decide(vd, V_SEI, 1, CFG.LOOKS);
    if (vVerdict === 'undecided') {
      const done = new Set(rows.map(r => r.id));
      const specs = [];
      for (const per of PERIODS) for (let r = 0; r < 4 * k; r++)
        if (!done.has(`v_period${per}_r${r}`)) specs.push(vSpec(per, r));
      if (specs.length) await runPool(FILE_V, specs);
      // decide again on the batch that just finished
      vd = vDiff([...readDone(FILE_V).values()]);
      vVerdict = SQ.decide(vd, V_SEI, 1, CFG.LOOKS);
    }
  }
  const vRows = [...readDone(FILE_V).values()];
  const vTable = PERIODS.map(per => { const rs = vRows.filter(r => r.cell === `period${per}`);
    return `| ${per} | ${SQ.fci(rs.map(r => get(r.out.end, 'traits.meanExplore')))} | ${SQ.fci(rs.map(r => get(r.out.end, 'traits.meanWindow')))} |`; });
  const vPass = vVerdict === 'supported';
  const vMd = `# REV6 Test 2A: validation (novelRegimes 1)\n\n` +
    `| regime period (years) | evolved exploring share | evolved childhood length |\n|---|---|---|\n${vTable.join('\n')}\n\n` +
    `Fast (${FAST}) minus slow (${SLOW}) evolved exploring share, paired by seed: ${SQ.fci(vd)}. SEI ${V_SEI}.\n\n` +
    `**Validation ${vPass ? 'PASSED' : 'FAILED'}** (sequential verdict: ${vVerdict.toUpperCase()}).` +
    (vPass ? '' : ' Part B still runs. Its forcing-account verdicts are NOT TESTABLE; its windfall-account verdicts stand (PREREG_rev6.md).') + '\n';
  console.log(vMd);
  // Part B
  let P = null, rows = [];
  for (let k = 1; k <= CFG.LOOKS; k++) {
    rows = [...readDone(FILE_B).values()];
    P = BTESTS.map(t => ({ ...t, diffs: bDiff(rows, t.env, t.key), verdict: SQ.decide(bDiff(rows, t.env, t.key), t.sei, 1, CFG.LOOKS) }));
    const specs = [];
    const done = new Set(rows.map(r => r.id));
    for (const env of ['constant', 'variable', 'struggle', 'windfall']) for (let r = 0; r < 4 * k; r++)
      if (!done.has(`${env}_r${r}`)) specs.push(envSpec(env, r));
    if (specs.length) await runPool(FILE_B, specs);
  }
  rows = [...readDone(FILE_B).values()];
  P = BTESTS.map(t => { const d = bDiff(rows, t.env, t.key); let v = SQ.decide(d, t.sei, 1, CFG.LOOKS);
    if (v === 'undecided') v = 'inconclusive';
    if (!vPass && t.id.startsWith('forcing')) v = 'not testable';
    return { ...t, diffs: d, verdict: v }; });
  const byId = new Map(rows.map(r => [r.id, r]));
  const L = [vMd, `\n# REV6 Test 2B: four environments, each against constant (paired)\n`,
    `All runs: herit 1, fertBeta 0.2, novelRegimes 1, ${YEARS} years, measured at the end.\n`];
  L.push('| test | paired difference | SEI | verdict |');
  L.push('|---|---|---|---|');
  for (const t of P) L.push(`| ${t.id} | ${SQ.fci(t.diffs)} | ${t.sei} | **${t.verdict.toUpperCase()}** |`);
  const dec = v => P.filter(t => t.id.startsWith(v));
  const forcing = dec('forcing'), wind = dec('windfall');
  const acc = ts => ts.some(t => t.verdict === 'not testable') ? 'NOT TESTABLE (validation failed)'
    : ts.some(t => t.verdict === 'supported') ? 'SUPPORTED' : 'NOT SUPPORTED';
  L.push(`\nForcing account: ${acc(forcing)}. Windfall account: ${acc(wind)}. Sizes above; both can be partly true.`);
  for (const env of ['constant', 'variable', 'struggle', 'windfall']) {
    const rs = rows.filter(r => r.cell === env);
    L.push(`\n${env}: skill ${SQ.fci(rs.map(r => get(r.out.end, 'all.skill')))}, complexity ${SQ.fci(rs.map(r => get(r.out.end, 'all.complexity')))}, childhood ${SQ.fci(rs.map(r => get(r.out.end, 'traits.meanWindow')))}, exploring ${SQ.fci(rs.map(r => get(r.out.end, 'traits.meanExplore')))}, coast-origin ratio ${SQ.fci(rs.map(r => get(r.out.end, 'coastOriginRatio')), 2)}`);
  }
  fs.writeFileSync(path.join(RESULTS, 'test2_summary.md'), L.join('\n'));
  console.log('\n' + L.slice(1).join('\n') + '\n\nWritten: ' + path.relative(path.join(__dirname, '..'), path.join(RESULTS, 'test2_summary.md')) + '');
})();
