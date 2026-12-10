/* Step 7. TEST 1: WINDFALL. The 10 coastal band slots get extra food for T years, then it ends.
   Does what was built during the windfall outlast it, and does it spread inland?
   Every windfall run is paired with a no-windfall control that has the same seed and the same settings. */
const path = require('path'), fs = require('fs');
const { runPool } = require('./pool.js');
const { base, CAPTURE, RESULTS, seedOf, QUICK } = require('./common.js');
const S = require('./stats.js');

const REPS = +process.env.REPS || 12;
const BURN = QUICK ? 100 : 1500, AFTER = QUICK ? [50, 150] : [1000, 3000], TS = QUICK ? [20, 50, 200] : [250, 1000, 4000];
const TYPES = ['low', 'skill'], DEVS = [0.2, 0.6, 0.9], CAPS = ['low', 'default'], DISPS = [0, 0.3];
const FILE = path.join(RESULTS, 'test1_windfall.jsonl');

function wfSet(type, size) { return type === 'low' ? { wfLow: size } : { wfSkill: size }; }
function buildSpecs() {
  const B = base(), specs = [];
  const ctrlTimes = new Set([BURN]);
  for (const T of TS) { ctrlTimes.add(BURN + T); for (const a of AFTER) ctrlTimes.add(BURN + T + a); }
  const settings = [];
  for (const dev of DEVS) for (const cap of CAPS) for (const disp of DISPS) settings.push({ dev, cap, disp });
  const cells = [];
  for (const st of settings) for (const type of TYPES) for (const T of TS) cells.push(Object.assign({ type, T, size: 1.6 }, st));
  for (const size of [1.3, 2.0]) for (const type of TYPES) cells.push({ type, T: TS[1], size, dev: 0.6, cap: 'default', disp: 0.3 });
  const params = st => Object.assign({}, B, { devShare: st.dev, dispersal: st.disp }, CAPTURE[st.cap]);
  for (const st of settings) for (let r = 0; r < REPS; r++) {
    const years = BURN + Math.max(...TS) + Math.max(...AFTER);
    specs.push({ id: `ctrl_dev${st.dev}_cap${st.cap}_disp${st.disp}_r${r}`, cell: `ctrl_dev${st.dev}_cap${st.cap}_disp${st.disp}`, rep: r, seed: seedOf(0, r),
      params: params(st), years, schedule: [{ t: BURN, originStart: true }], measure: [...ctrlTimes].sort((a, b) => a - b).map(t => ({ t, tag: 't' + t })) });
  }
  for (const c of cells) for (let r = 0; r < REPS; r++) {
    const cell = `wf_${c.type}_size${c.size}_T${c.T}_dev${c.dev}_cap${c.cap}_disp${c.disp}`;
    const times = [BURN, BURN + c.T, ...AFTER.map(a => BURN + c.T + a)];
    specs.push({ id: `${cell}_r${r}`, cell, rep: r, seed: seedOf(0, r), params: params(c), years: BURN + c.T + Math.max(...AFTER),
      schedule: [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: wfSet(c.type, c.size) }, { t: BURN + c.T, bands: 'coast', bandSet: { wfLow: 1, wfSkill: 1 } }],
      measure: times.map(t => ({ t, tag: 't' + t })), meta: c });
  }
  return specs;
}

function analyze(rows, specs) {
  const byId = new Map(rows.map(r => [r.id, r]));
  const L = [], J = { cells: [] };
  const cells = [...new Set(specs.filter(s => s.meta).map(s => s.cell))];
  L.push('# Test 1: windfall\n');
  L.push(`Replicates per cell: ${REPS}. Windfall starts at year ${BURN} on the 10 coastal slots. "Gain" = windfall run minus its paired no-windfall control (same seed, same settings) at the same year. Means with 95% confidence intervals.\n`);
  L.push('Columns: skill = mean food skill of adults (all 100 slots); complexity = summed learning cost of all practices carried anywhere; inland = the 90 non-coastal slots. "end" = the year the windfall stops; "+1000" and "+3000" = years after it stopped.\n');
  L.push('| windfall | size | T | devShare | capture | dispersal | skill gain at end | skill gain +1000 | skill gain +3000 | complexity gain +3000 | inland skill gain +1000 | inland complexity gain +3000 | coast skill gain at end | coast skill gain +3000 | population gain at end | coast-origin ratio of complex practices (windfall runs) |');
  L.push('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|');
  for (const cell of cells) {
    const sp = specs.find(s => s.cell === cell), c = sp.meta;
    const tEnd = BURN + c.T, t1 = tEnd + AFTER[0], t3 = tEnd + AFTER[1];
    const g = (t, key) => { const d = []; for (let r = 0; r < REPS; r++) {
      const w = byId.get(`${cell}_r${r}`), k = byId.get(`ctrl_dev${c.dev}_cap${c.cap}_disp${c.disp}_r${r}`);
      if (!w || !k) continue; const a = S.get(w.out['t' + t], key), b = S.get(k.out['t' + t], key);
      if (Number.isFinite(a) && Number.isFinite(b)) d.push(a - b); } return d; };
    const ratio = []; for (let r = 0; r < REPS; r++) { const w = byId.get(`${cell}_r${r}`); if (w) ratio.push(S.get(w.out['t' + tEnd], 'sinceOriginStart.coastOriginRatio')); }
    const rec = { cell, ...c,
      skillEnd: g(tEnd, 'all.skill'), skill1000: g(t1, 'all.skill'), skill3000: g(t3, 'all.skill'), cx3000: g(t3, 'all.complexity'),
      inSkill1000: g(t1, 'inland.skill'), inCx3000: g(t3, 'inland.complexity'), nEnd: g(tEnd, 'all.N'), cx1000: g(t1, 'all.complexity'), inSkillEnd: g(tEnd, 'inland.skill'), coastEnd: g(tEnd, 'coast.skill'), coast3000: g(t3, 'coast.skill'), ratio };
    J.cells.push(Object.fromEntries(Object.entries(rec).map(([k, v]) => [k, Array.isArray(v) ? { mean: S.mean(v), ci: S.ci(v), n: S.finite(v).length } : v])));
    L.push(`| ${c.type} | ${c.size} | ${c.T} | ${c.dev} | ${c.cap} | ${c.disp} | ${S.fci(rec.skillEnd)} | ${S.fci(rec.skill1000)} | ${S.fci(rec.skill3000)} | ${S.fci(rec.cx3000, 0)} | ${S.fci(rec.inSkill1000)} | ${S.fci(rec.inCx3000, 0)} | ${S.fci(rec.coastEnd)} | ${S.fci(rec.coast3000)} | ${S.fci(rec.nEnd, 0)} | ${S.fci(rec.ratio, 2)} |`);
  }
  // Verdicts (rules fixed in PREREG_rev5.md)
  const C = J.cells, pos = x => x.ci[0] != null && x.ci[0] > 0;
  L.push('\n## Preregistered verdicts\n');
  const main = C.filter(x => x.size === 1.6);
  const durable = main.filter(x => pos(x.skill3000) || pos(x.cx3000) || pos(x.coast3000));
  L.push(`**P1a (a temporary windfall leaves a lasting gain):** ${durable.length ? 'SUPPORTED' : 'NOT SUPPORTED'}. Cells with a gain 3,000 years after the windfall ended (whole-world skill, whole-world complexity, or coastal skill; 95% CI above 0): ${durable.length} of ${main.length}.`);
  const minT = (filter) => { const ok = main.filter(filter).filter(x => pos(x.skill3000) || pos(x.cx3000) || pos(x.coast3000)).map(x => x.T); return ok.length ? Math.min(...ok) : 'none'; };
  L.push('\n**P1b (shortest windfall that leaves a lasting gain), by settings:**\n');
  L.push('| windfall | devShare | capture | dispersal | shortest T with a lasting gain |'); L.push('|---|---|---|---|---|');
  for (const type of TYPES) for (const dev of DEVS) for (const cap of CAPS) for (const disp of DISPS)
    L.push(`| ${type} | ${dev} | ${cap} | ${disp} | ${minT(x => x.type === type && x.dev === dev && x.cap === cap && x.disp === disp)} |`);
  L.push('\nP1b is SUPPORTED if the shortest T is shorter (or a lasting gain exists only) at devShare 0.9 than at 0.2, and at default capture than at low capture. Read it off the table above.');
  const inland = main.filter(x => pos(x.inSkill1000) || pos(x.inCx3000));
  L.push(`\n**P2 (the gain spreads inland):** ${inland.length ? 'SUPPORTED' : 'NOT SUPPORTED'} in ${inland.length} of ${main.length} cells (inland skill gain at +1000 or inland complexity gain at +3000, 95% CI above 0).`);
  // dispersal comparison: paired by rep, same other settings
  const dd = [];
  for (const x of main.filter(x => x.disp === 0.3)) { const y = main.find(z => z.type === x.type && z.T === x.T && z.dev === x.dev && z.cap === x.cap && z.disp === 0); if (y && x.inSkill1000.mean != null && y.inSkill1000.mean != null) dd.push(x.inSkill1000.mean - y.inSkill1000.mean); }
  L.push(`Dispersal 0.3 minus dispersal 0, inland skill gain at +1000, averaged over matched cells: ${S.fci(dd)}. P2 says this is above 0.`);
  const low = main.filter(x => x.dev === 0.2), lowDur = low.filter(x => pos(x.skill3000) || pos(x.cx3000) || pos(x.coast3000));
  const nLow = S.mean(low.map(x => x.nEnd.mean)), nHigh = S.mean(main.filter(x => x.dev === 0.9).map(x => x.nEnd.mean));
  L.push(`\n**P3 (with devShare 0.2 the windfall becomes people, and the gain vanishes):** lasting gains at devShare 0.2 in ${lowDur.length} of ${low.length} cells. Average population gain at the end of the windfall: ${S.f(nLow, 0)} at devShare 0.2 vs ${S.f(nHigh, 0)} at 0.9. SUPPORTED if lasting gains at 0.2 are rare (fewer than at 0.9) and the population gain is larger at 0.2.`);
  const rat = main.map(x => x.ratio.mean).filter(Number.isFinite);
  const ratAbove = main.filter(x => x.ratio.ci[0] != null && x.ratio.ci[0] > 1).length;
  L.push(`\n**P4 (complex practices are born disproportionately on the coast during the windfall):** coast-origin ratio above 1 (95% CI) in ${ratAbove} of ${main.length} cells; mean ratio ${S.f(S.mean(rat), 2)}. A ratio of 1 means the coast invents its population share. SUPPORTED if most cells are above 1.`);
  return { md: L.join('\n'), json: J };
}

if (require.main === module) (async () => {
  const specs = buildSpecs();
  const rows = await runPool(FILE, specs);
  const { md, json } = analyze(rows, specs);
  fs.writeFileSync(path.join(RESULTS, 'test1_summary.md'), md);
  fs.writeFileSync(path.join(RESULTS, 'test1_summary.json'), JSON.stringify(json, null, 1));
  console.log('\n' + md + '\n\nWritten: results/test1_summary.md');
})();
module.exports = { buildSpecs, analyze, FILE };
