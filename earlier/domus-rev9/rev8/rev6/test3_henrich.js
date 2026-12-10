/* REV6 TEST 3: Henrich's collective brain, fair version (PREREG_rev6.md).
   Isolate a far-end region at year 3000, follow up +3000. Medium budget, rediscovery off.
   Cells: size {5, 40} x xBand {0.25, 1, 3}, plus budget cells at 5 slots / xBand 1.
   Phase 2 measure: out.iso (groupStats of exactly the region slots) recorded in both the
   isolated and the control run; effect = control minus isolated, paired by seed. */
const path = require('path'), fs = require('fs');
const { runPool, readDone } = require('../rev5/pool.js');
const { base } = require('../rev5/common.js');
const SQ = require('./sequential.js');
const CFG = require('./config.js');
const S = require('../rev5/stats.js');
const { get } = S;

const BURN = CFG.yrs(3000), AFTER = CFG.yrs(3000);
const SEI = 0.05; // 5 percentage points of region complexity (PREREG_rev6.md, revised before any run)
const REGIONS = { 5: [90, 91, 92, 93, 94], 40: [60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95, 96, 97, 98, 99] };
const XBANDS = [0.25, 1, 3];
const BUDGETS = { low: { devShare: 0.2, coop: 0.2 }, medium: { devShare: 0.6, coop: 0.6 }, high: { devShare: 0.9, coop: 0.9 } };
const RESULTS = CFG.RESULTS;
const FILE = path.join(RESULTS, 'test3_henrich.jsonl');
const SEED = r => 500003 + r * 7919;

function mkSpec(size, xb, budget, iso, r) {
  const B = base();
  const region = REGIONS[size];
  const sched = [
    { t: BURN, bands: region, bandSet: Object.assign({ ov: BUDGETS[budget] }, iso ? { iso: 1 } : {}) },
    { t: BURN, bands: region, snapshot: 'region' },
    { t: BURN, bands: region, isoRegion: true },
  ];
  return { id: `s${size}_x${xb}_${budget}_${iso ? 'iso' : 'ctrl'}_r${r}`, cell: `s${size}_x${xb}_${budget}_${iso ? 'iso' : 'ctrl'}`,
    rep: r, seed: SEED(r), params: Object.assign({}, B, { xBand: xb }),
    years: BURN + AFTER, schedule: sched,
    measure: [{ t: BURN, tag: 'pre' }, { t: BURN + AFTER, tag: 'post' }] };
}
const cells = [];
for (const size of [5, 40]) for (const xb of XBANDS) cells.push({ size, xb, budget: 'medium' });
cells.push({ size: 5, xb: 1, budget: 'low' }, { size: 5, xb: 1, budget: 'high' });
const cid = c => `s${c.size}_x${c.xb}_${c.budget}`;
const diffs = (rows, c, key) => {
  const d = [];
  for (let r = 0; r < 16; r++) {
    const a = rows.find(x => x.id === `${cid(c)}_ctrl_r${r}`), b = rows.find(x => x.id === `${cid(c)}_iso_r${r}`);
    const u = a && get(a.out.post, 'iso.' + key), v = b && get(b.out.post, 'iso.' + key);
    if (Number.isFinite(u) && Number.isFinite(v)) d.push(u - v); // control minus isolated
  }
  return d;
};
// relative isolation loss per seed: (control - isolated) / control, region complexity.
// A 40-slot region holds about 8 times the complexity of a 5-slot region, so absolute losses
// cannot be compared across sizes; the share lost can.
const rel = (rows, c) => {
  const d = [];
  for (let r = 0; r < 16; r++) {
    const a = rows.find(x => x.id === `${cid(c)}_ctrl_r${r}`), b = rows.find(x => x.id === `${cid(c)}_iso_r${r}`);
    const u = a && get(a.out.post, 'iso.complexity'), v = b && get(b.out.post, 'iso.complexity');
    if (Number.isFinite(u) && Number.isFinite(v) && u > 0) d.push((u - v) / u);
  }
  return d;
};
// predictions
function evaluate(rows) {
  const eff = (size, xb) => rel(rows, { size, xb, budget: 'medium' });
  const out = [];
  { // H1: Henrich size effect on region complexity at xBand 1
    const a = eff(5, 1), b = eff(40, 1);
    const d = []; for (let r = 0; r < Math.min(a.length, b.length); r++) d.push(a[r] - b[r]);
    out.push({ id: 'H1_henrich_size', diffs: d, sei: SEI, dir: 1 });
  }
  { // H2: network dependence
    const e = xb => { const a = eff(5, xb), b = eff(40, xb); const d = []; for (let r = 0; r < Math.min(a.length, b.length); r++) d.push(a[r] - b[r]); return d; };
    const hi = e(3), lo = e(0.25);
    const d = []; for (let r = 0; r < Math.min(hi.length, lo.length); r++) d.push(hi[r] - lo[r]);
    out.push({ id: 'H2_network_dependence', diffs: d, sei: SEI, dir: 1 });
  }
  { // H3: budget, at 5 slots xBand 1: low loses more than high
    const lo = rel(rows, { size: 5, xb: 1, budget: 'low' });
    const hi = rel(rows, { size: 5, xb: 1, budget: 'high' });
    const d = []; for (let r = 0; r < Math.min(lo.length, hi.length); r++) d.push(lo[r] - hi[r]);
    out.push({ id: 'H3_budget', diffs: d, sei: SEI, dir: 1 });
  }
  return out.map(p => { let v = SQ.decide(p.diffs, p.sei, p.dir, CFG.LOOKS); if (v === 'undecided') v = 'inconclusive'; return { ...p, verdict: v }; });
}
(async () => {
  fs.mkdirSync(RESULTS, { recursive: true });
  let P = [];
  for (let k = 1; k <= CFG.LOOKS; k++) {
    const rows = [...readDone(FILE).values()];
    P = evaluate(rows);
    // stop once every prediction is decided (amendment 7); 'inconclusive' before the last look means undecided
    const n = Math.min(...P.map(p => p.diffs.length));
    if (n >= 4 && P.every(p => p.verdict !== 'inconclusive')) break;
    const done = new Set(rows.map(r => r.id));
    const specs = [];
    for (const c of cells) for (let r = 0; r < 4 * k; r++) {
      if (!done.has(`${cid(c)}_ctrl_r${r}`)) specs.push(mkSpec(c.size, c.xb, c.budget, false, r));
      if (!done.has(`${cid(c)}_iso_r${r}`)) specs.push(mkSpec(c.size, c.xb, c.budget, true, r));
    }
    if (specs.length) await runPool(FILE, specs);
  }
  const rows = [...readDone(FILE).values()];
  P = evaluate(rows);
  const L = ['# REV6 Test 3: Henrich collective brain, fair version\n',
    `Region isolated at year ${BURN}, follow-up +${AFTER}. Medium budget, rediscovery off.` + ' Predictions use the share of region complexity lost to isolation, (control - isolated) / control, paired by seed. SEI 0.05 (5 percentage points). Region = exactly the isolated slots, measured in both runs (out.iso).\n',
    '| prediction | paired difference | SEI | verdict |', '|---|---|---|---|'];
  for (const p of P) L.push(`| ${p.id} | ${SQ.fci(p.diffs)} | ${p.sei} | **${p.verdict.toUpperCase()}** |`);
  L.push('\n## Cells (isolation effect on region skill and complexity; region band size)\n');
  L.push('| cell | share of complexity lost | skill effect (control - isolated) | complexity effect (control - isolated) | iso.N (isolated) | iso.N (control) |');
  L.push('|---|---|---|---|---|---|');
  for (const c of cells) {
    const sk = diffs(rows, c, 'skill'), cx = diffs(rows, c, 'complexity');
    const nIso = rows.filter(x => x.cell === `${cid(c)}_iso`).map(x => get(x.out.post, 'iso.N'));
    const nCtrl = rows.filter(x => x.cell === `${cid(c)}_ctrl`).map(x => get(x.out.post, 'iso.N'));
    L.push(`| ${cid(c)} | ${SQ.fci(rel(rows, c))} | ${SQ.fci(sk)} | ${SQ.fci(cx)} | ${SQ.fci(nIso, 0)} | ${SQ.fci(nCtrl, 0)} |`);
  }
  L.push('\n## Turnover (old snapshot measure, control minus isolated, share of region practices still present)\n');
  L.push('| cell | keptNow effect |');
  L.push('|---|---|');
  for (const c of cells) {
    const d = [];
    for (let r = 0; r < 16; r++) {
      const a = rows.find(x => x.id === `${cid(c)}_ctrl_r${r}`), b = rows.find(x => x.id === `${cid(c)}_iso_r${r}`);
      const u = a && get(a.out.post, 'regions.region.keptNow'), v = b && get(b.out.post, 'regions.region.keptNow');
      if (Number.isFinite(u) && Number.isFinite(v)) d.push(u - v);
    }
    L.push(`| ${cid(c)} | ${SQ.fci(d)} |`);
  }
  fs.writeFileSync(path.join(RESULTS, 'test3_summary.md'), L.join('\n'));
  console.log('\n' + L.join('\n') + '\n\nWritten: ' + path.relative(path.join(__dirname, '..'), path.join(RESULTS, 'test3_summary.md')) + '');
})();
