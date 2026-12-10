/* REV6 TEST 1: windfall durability (PREREG_rev6.md). Sequential batches of 4 paired reps, up to 16.
   Cells: type {low, skill} x T {1000, 4000} x devShare {0.2, 0.9} x capture {low, default}, dispersal 0.
   Windfall on the coast from year 1500 for T years; durable gain at +3000 after it ends. */
const path = require('path'), fs = require('fs');
const { runPool, readDone } = require('../rev5/pool.js');
const { base, CAPTURE, seedOf } = require('../rev5/common.js');
const SQ = require('./sequential.js');
const CFG = require('./config.js');
const S = require('../rev5/stats.js');
const { get } = S;

const BURN = CFG.yrs(1500), AFTER = CFG.yrs(3000);
const T_REAL = [1000, 4000]; // cell names always use the real T
const TYPES = ['low', 'skill'], TS = T_REAL, DEVS = [0.2, 0.9], CAPS = ['low', 'default'];
const METRICS = ['all.skill', 'all.complexity', 'coast.skill'];
const RESULTS = CFG.RESULTS;
const FILE = path.join(RESULTS, 'test1_windfall.jsonl');
const SEED = r => 500003 + r * 7919;
// SEIs from PREREG_rev6.md (0.5 x SD of Luna's rev5 paired differences)
const P1_SEI = {
  'low_1000_0.2_low': [0.027, 86, 0.019], 'low_1000_0.2_default': [0.063, 223, 0.099],
  'low_1000_0.9_low': [0.096, 317, 0.157], 'low_1000_0.9_default': [0.177, 954, 0.224],
  'low_4000_0.2_low': [0.039, 46, 0.034], 'low_4000_0.2_default': [0.047, 104, 0.067],
  'low_4000_0.9_low': [0.141, 448, 0.148], 'low_4000_0.9_default': [0.216, 76, 0.248],
  'skill_1000_0.2_low': [0.034, 68, 0.035], 'skill_1000_0.2_default': [0.080, 143, 0.098],
  'skill_1000_0.9_low': [0.097, 208, 0.166], 'skill_1000_0.9_default': [0.282, 536, 0.305],
  'skill_4000_0.2_low': [0.031, 53, 0.036], 'skill_4000_0.2_default': [0.062, 182, 0.066],
  'skill_4000_0.9_low': [0.155, 266, 0.180], 'skill_4000_0.9_default': [0.190, 65, 0.248],
};
const P2_SEI = { // [type_T_cap] -> [skill, complexity, coast]
  'low_1000_low': [0.090, 305, 0.165], 'low_1000_default': [0.188, 933, 0.259],
  'low_4000_low': [0.129, 446, 0.154], 'low_4000_default': [0.226, 100, 0.279],
  'skill_1000_low': [0.094, 197, 0.166], 'skill_1000_default': [0.336, 594, 0.305],
  'skill_4000_low': [0.146, 305, 0.180], 'skill_4000_default': [0.213, 206, 0.326],
};
const P3_SEI = { // [type_T_dev] -> [skill, complexity, coast]
  'low_1000_0.2': [0.085, 261, 0.098], 'low_1000_0.9': [0.211, 1078, 0.302],
  'low_4000_0.2': [0.078, 136, 0.079], 'low_4000_0.9': [0.272, 453, 0.302],
  'skill_1000_0.2': [0.097, 191, 0.120], 'skill_1000_0.9': [0.283, 588, 0.227],
  'skill_4000_0.2': [0.079, 184, 0.075], 'skill_4000_0.9': [0.242, 267, 0.375],
};
const P4_SEI = { 'low_low': 0.141, 'low_default': 0.215, 'skill_low': 0.155, 'skill_default': 0.190 };

const cellId = (type, T, dev, cap) => `wf_${type}_T${T}_dev${dev}_cap${cap}`;
const ctrlId = (dev, cap) => `ctrl_dev${dev}_cap${cap}`;
const cellKey = (type, T, dev, cap) => `${type}_${T}_${dev}_${cap}`;

function wfSpec(type, Tname, dev, cap, r) {
  const B = base();
  const T = CFG.yrs(Tname);
  const years = BURN + T + AFTER;
  const set = type === 'low' ? { wfLow: 1.6 } : { wfSkill: 1.6 };
  return { id: `${cellId(type, Tname, dev, cap)}_r${r}`, cell: cellId(type, Tname, dev, cap), rep: r, seed: SEED(r),
    params: Object.assign({}, B, { devShare: dev, dispersal: 0 }, CAPTURE[cap]), years,
    schedule: [{ t: BURN, originStart: true }, { t: BURN, bands: 'coast', bandSet: set },
               { t: BURN + T, bands: 'coast', bandSet: { wfLow: 1, wfSkill: 1 } }],
    measure: [{ t: BURN, tag: 'pre' }, { t: BURN + T, tag: 'end' }, { t: BURN + T + AFTER, tag: 'fu' }] };
}
function ctrlSpec(dev, cap, r) {
  const B = base();
  return { id: `${ctrlId(dev, cap)}_r${r}`, cell: ctrlId(dev, cap), rep: r, seed: SEED(r),
    params: Object.assign({}, B, { devShare: dev, dispersal: 0 }, CAPTURE[cap]), years: BURN + CFG.yrs(4000) + AFTER,
    schedule: [{ t: BURN, originStart: true }],
    measure: [{ t: BURN, tag: 'pre' }, { t: BURN + CFG.yrs(1000), tag: 'end1000' }, { t: BURN + CFG.yrs(4000), tag: 'end4000' },
              { t: BURN + CFG.yrs(1000) + AFTER, tag: 'fu1000' }, { t: BURN + CFG.yrs(4000) + AFTER, tag: 'fu4000' }] };
}
// gain per rep: treatment minus control at follow-up
function gains(rows) {
  const byId = new Map(rows.map(r => [r.id, r]));
  const g = {};
  for (const type of TYPES) for (const T of TS) for (const dev of DEVS) for (const cap of CAPS) {
    const arr = [[], [], []];
    for (let r = 0; r < 16; r++) {
      const w = byId.get(`${cellId(type, T, dev, cap)}_r${r}`), k = byId.get(`${ctrlId(dev, cap)}_r${r}`);
      if (!w || !k) continue;
      const wt = w.out.fu, kt = T === 1000 ? k.out.fu1000 : k.out.fu4000;
      for (let m = 0; m < 3; m++) {
        const a = get(wt, METRICS[m]), b = get(kt, METRICS[m]);
        if (Number.isFinite(a) && Number.isFinite(b)) arr[m].push(a - b);
      }
    }
    g[cellKey(type, T, dev, cap)] = arr;
  }
  return g;
}
function evaluate(g) {
  const P = [];
  for (const type of TYPES) for (const T of TS) for (const dev of DEVS) for (const cap of CAPS) {
    const key = cellKey(type, T, dev, cap), seis = P1_SEI[key], arr = g[key];
    const st = METRICS.map((m, i) => ({ metric: m, diffs: arr[i], sei: seis[i], verdict: SQ.decide(arr[i], seis[i], 1, CFG.LOOKS) }));
    P.push({ id: `P1_${key}`, kind: 'P1', st });
  }
  for (const type of TYPES) for (const T of TS) for (const cap of CAPS) {
    const seis = P2_SEI[`${type}_${T}_${cap}`];
    const st = METRICS.map((m, i) => {
      const hi = g[cellKey(type, T, 0.9, cap)][i], lo = g[cellKey(type, T, 0.2, cap)][i];
      const d = []; for (let r = 0; r < Math.min(hi.length, lo.length); r++) d.push(hi[r] - lo[r]);
      return { metric: m, diffs: d, sei: seis[i], verdict: SQ.decide(d, seis[i], 1, CFG.LOOKS) };
    });
    P.push({ id: `P2_${type}_${T}_${cap}`, kind: 'P2', st });
  }
  for (const type of TYPES) for (const T of TS) for (const dev of DEVS) {
    const seis = P3_SEI[`${type}_${T}_${dev}`];
    const st = METRICS.map((m, i) => {
      const hi = g[cellKey(type, T, dev, 'default')][i], lo = g[cellKey(type, T, dev, 'low')][i];
      const d = []; for (let r = 0; r < Math.min(hi.length, lo.length); r++) d.push(hi[r] - lo[r]);
      return { metric: m, diffs: d, sei: seis[i], verdict: SQ.decide(d, seis[i], 1, CFG.LOOKS) };
    });
    P.push({ id: `P3_${type}_${T}_${dev}`, kind: 'P3', st });
  }
  for (const type of TYPES) for (const cap of CAPS) {
    const arr = g[cellKey(type, 4000, 0.9, cap)][0];
    P.push({ id: `P4_${type}_${cap}`, kind: 'P4', st: [{ metric: 'all.skill', diffs: arr, sei: P4_SEI[`${type}_${cap}`], verdict: SQ.decide(arr, P4_SEI[`${type}_${cap}`], -1, CFG.LOOKS) }] });
  }
  return P;
}
// A prediction is decided once any metric is SUPPORTED (P1-P3: support needs only one metric)
// or every metric is decided. P4 has one metric.
const decided = p => p.st.some(s => s.verdict === 'supported') || p.st.every(s => s.verdict !== 'undecided');
// which cells still need runs at look k (reps < 4k), given the current verdicts
function cellsNeeded(P, k) {
  const need = new Set();
  const n = 4 * k;
  for (const p of P) {
    if (decided(p)) continue;
    const cells = p.kind === 'P1' ? [p.id.slice(3)] :
      p.kind === 'P2' ? (() => { const [type, T, cap] = p.id.slice(3).split('_'); return [cellKey(type, T, 0.9, cap), cellKey(type, T, 0.2, cap)]; })() :
      p.kind === 'P3' ? (() => { const [type, T, dev] = p.id.slice(3).split('_'); return [cellKey(type, T, dev, 'default'), cellKey(type, T, dev, 'low')]; })() :
      (() => { const [type, cap] = p.id.slice(3).split('_'); return [cellKey(type, 4000, 0.9, cap)]; })();
    for (const c of cells) need.add(c + '|' + n);
  }
  return [...need].map(s => s.split('|'));
}
(async () => {
  fs.mkdirSync(RESULTS, { recursive: true });
  let P = null, rows = [];
  for (let k = 1; k <= CFG.LOOKS; k++) {
    rows = [...readDone(FILE).values()];
    P = evaluate(gains(rows));
    const specs = [];
    for (const [c, n] of cellsNeeded(P, k)) {
      const parts = c.split('_'); const type = parts[0], T = Number(parts[1]), dev = Number(parts[2]), cap = parts[3];
      const done = new Set(rows.map(r => r.id));
      for (let r = 0; r < n; r++) {
        if (!done.has(`${cellId(type, T, dev, cap)}_r${r}`)) specs.push(wfSpec(type, T, dev, cap, r));
        if (!done.has(`${ctrlId(dev, cap)}_r${r}`)) specs.push(ctrlSpec(dev, cap, r));
      }
    }
    if (specs.length) await runPool(FILE, specs);
  }
  rows = [...readDone(FILE).values()];
  P = evaluate(gains(rows));
  // summary
  const L = ['# REV6 Test 1: windfall durability\n',
    'Sequential design: batches of 4 paired replicates, up to 16. O\'Brien-Fleming boundaries. SEIs from PREREG_rev6.md.\n'];
  const vd = s => s.verdict === 'undecided' ? 'NOT DECIDED (prediction already settled by another metric)' : s.verdict.toUpperCase();
  const line = s => `  ${s.metric}: ${SQ.fci(s.diffs)}  SEI ${s.sei}  ->  **${vd(s)}**`;
  const pv = p => p.st.some(s => s.verdict === 'supported') ? 'SUPPORTED' : p.st.some(s => s.verdict === 'not supported') && p.st.every(s => s.verdict !== 'undecided' && s.verdict !== 'inconclusive') ? 'NOT SUPPORTED' : p.st.every(s => s.verdict === 'futile' || s.verdict === 'not supported') ? 'FUTILE' : 'INCONCLUSIVE';
  const head = p => `- ${p.id.slice(3)}: **${pv(p)}**`;
  L.push('## P1 durable gain (per cell; SUPPORTED if any metric crosses and reaches its SEI)');
  for (const p of P.filter(p => p.kind === 'P1')) { L.push(head(p)); for (const s of p.st) L.push(line(s)); }
  L.push('\n## P2 development matters (gain@0.9 minus gain@0.2)');
  for (const p of P.filter(p => p.kind === 'P2')) { L.push(head(p)); for (const s of p.st) L.push(line(s)); }
  L.push('\n## P3 capture matters (gain@default minus gain@low)');
  for (const p of P.filter(p => p.kind === 'P3')) { L.push(head(p)); for (const s of p.st) L.push(line(s)); }
  L.push('\n## P4 overshoot (two-sided, predicted below control; T4000 dev0.9)');
  for (const p of P.filter(p => p.kind === 'P4')) { L.push(`- ${p.id.slice(3)}: **${p.st[0].verdict.toUpperCase()}**`); for (const s of p.st) L.push(line(s)); }
  fs.writeFileSync(path.join(RESULTS, 'test1_summary.md'), L.join('\n'));
  fs.writeFileSync(path.join(RESULTS, 'test1_summary.json'), JSON.stringify(P.map(p => ({ id: p.id, kind: p.kind,
    st: p.st.map(s => ({ metric: s.metric, sei: s.sei, verdict: s.verdict, mean: S.mean(s.diffs), se: S.se(s.diffs), n: s.diffs.filter(Number.isFinite).length })) })), null, 1));
  console.log('\n' + L.join('\n') + '\n\nWritten: ' + path.relative(path.join(__dirname, '..'), path.join(RESULTS, 'test1_summary.md')) + '');
})();
