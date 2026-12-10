/* Analysis of exp7 results -> results/rev7/RESULTS_rev7.md. Exploratory; paired by seed; 95% t intervals. */
const fs = require('fs'), path = require('path');
const { RESULTS, QUICK } = require('../rev5/common.js');
const { fci, mean, f, get } = require('../rev5/stats.js');
const OUT = path.join(RESULTS, 'rev7' + (QUICK ? '_quick' : ''));
const load = n => { const p = path.join(OUT, n); return fs.existsSync(p) ? fs.readFileSync(p, 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => !r.error) : []; };
const byCell = rows => { const m = {}; for (const r of rows) (m[r.cell] = m[r.cell] || {})[r.rep] = r; return m; };
const FN = {
  skill: o => get(o, 'all.skill'), coastSkill: o => get(o, 'coast.skill'), N: o => get(o, 'cal.N'),
  complexity: o => get(o, 'all.complexity'), depth: o => get(o, 'all.depthMax'),
  cxPerPerson: o => get(o, 'all.complexity') / Math.max(1, get(o, 'cal.N')),
  coastOrigin: o => get(o, 'sinceOriginStart.coastOriginRatio'),
  teenShare: o => { const c = get(o, 'rev7.innovByClass'); return c ? c[1] / (c[0] + c[1] + c[2]) : null; },
  settled: o => get(o, 'rev7.settledBands'),
  interbirth: o => get(o, 'cal.interbirth'), tfr: o => get(o, 'cal.completedFertility'), a1: o => get(o, 'cal.ageFirstBirth')
};
const val = (cells, cell, tag, k, rep) => { const r = cells[cell] && cells[cell][rep]; return r && r.out[tag] ? FN[k](r.out[tag]) : null; };
const reps = (cells, cell) => Object.keys(cells[cell] || {}).map(Number);
const diff = (cells, a, b, tagA, tagB, k) => reps(cells, a).filter(r => cells[b] && cells[b][r]).map(r => { const x = val(cells, a, tagA, k, r), y = val(cells, b, tagB, k, r); return x == null || y == null ? null : x - y; }).filter(v => v != null);
const vals = (cells, cell, tag, k) => reps(cells, cell).map(r => val(cells, cell, tag, k, r)).filter(v => v != null);
let md = ['# Revision 7: exploratory results', '', `Generated ${new Date().toISOString()}. NOT preregistered. Paired by seed; mean [95% CI] (n). Written after the rev5/rev6 results and a critique of the model; every mechanism added here is a stylised assumption, not a fitted or literature-fixed value.`, ''];
const A = byCell(load('A_ladder.jsonl'));
if (Object.keys(A).length) {
  md.push('## A. Ladder: coastal windfall (persistent) minus paired no-windfall control', '', 'Columns are paired differences (windfall - control) at the end of the run (3,000 y after onset) unless noted.', '',
    '| level | all skill | coast skill | population | complexity | complexity per person | max depth | extinct (wf/ctrl) |', '|---|---|---|---|---|---|---|---|');
  for (const L of ['L0', 'L1', 'L2', 'L3']) {
    const w = `A_${L}_wf`, c = `A_${L}_ctrl`;
    const ext = cell => reps(A, cell).filter(r => A[cell][r].out.end && A[cell][r].out.end.extinct).length;
    md.push(`| ${L} | ${['skill', 'coastSkill', 'N', 'complexity', 'cxPerPerson', 'depth'].map(k => fci(diff(A, w, c, 'end', 'end', k), k === 'cxPerPerson' ? 3 : 2)).join(' | ')} | ${ext(w)}/${ext(c)} |`);
  }
  md.push('', '### Mechanism readouts in windfall runs (end of run)', '', '| level | coast origin ratio of complex practices | teen share of innovation | settled bands | interbirth (y) | completed fertility | age first birth |', '|---|---|---|---|---|---|---|');
  for (const L of ['L0', 'L1', 'L2', 'L3']) { const w = `A_${L}_wf`; md.push(`| ${L} | ${['coastOrigin', 'teenShare', 'settled', 'interbirth', 'tfr', 'a1'].map(k => fci(vals(A, w, 'end', k), 2)).join(' | ')} |`); }
  md.push('', 'Reading guide: L0 is the recalibrated rev6 model. A rung that changes the windfall effect relative to the one above it is the mechanism that matters for the spark. A coast origin ratio above 1 means complex practices are invented on the coast more than its share of person-years predicts.', '');
}
const B = byCell(load('B_split.jsonl'));
if (Object.keys(B).length) {
  md.push('## B. Childhood financing split (all cells have the windfall; level L3)', '', '| window | devShare | first-birth link | population | complexity | max depth | complexity per person | extinct |', '|---|---|---|---|---|---|---|---|');
  for (const w of [16, 18]) for (const d of [0.4, 0.7]) for (const fb of [0, 1]) {
    const c = `B_w${w}_d${d}_fb${fb}`; const ext = reps(B, c).filter(r => B[c][r].out.end && B[c][r].out.end.extinct).length;
    md.push(`| ${w} | ${d} | ${fb} | ${['N', 'complexity', 'depth', 'cxPerPerson'].map(k => fci(vals(B, c, 'end', k), k === 'cxPerPerson' ? 3 : 1)).join(' | ')} | ${ext} |`);
  }
  const main = (name, pick) => { const hi = [], lo = [];
    for (const w of [16, 18]) for (const d of [0.4, 0.7]) for (const fb of [0, 1]) { const c = `B_w${w}_d${d}_fb${fb}`; (pick(w, d, fb) ? hi : lo).push(c); }
    const out = {}; for (const k of ['N', 'complexity', 'cxPerPerson', 'depth']) { const dd = []; for (const r of reps(B, hi[0])) { const a = hi.map(c => val(B, c, 'end', k, r)).filter(v => v != null), b = lo.map(c => val(B, c, 'end', k, r)).filter(v => v != null); if (a.length && b.length) dd.push(mean(a) - mean(b)); } out[k] = fci(dd, k === 'cxPerPerson' ? 3 : 1); }
    return `| ${name} | ${out.N} | ${out.complexity} | ${out.cxPerPerson} | ${out.depth} |`; };
  md.push('', '### Main effects (high minus low, averaged over the other factors, paired by seed)', '', '| factor | population | complexity | complexity per person | max depth |', '|---|---|---|---|---|', main('window 18 vs 16', w => w === 18), main('devShare .7 vs .4', (w, d) => d === 0.7), main('first-birth link on vs off', (w, d, fb) => fb === 1), '');
}
const C = byCell(load('C_shock.jsonl'));
if (Object.keys(C).length) {
  md.push('## C. Abrupt shock (richness x0.6 everywhere for 1,200 y), windfall on', '', 'Retention = complexity at the end divided by complexity just before the shock; skill change is end minus pre.', '', '| level | shock | pre skill | skill during | end skill | retention of complexity | end population | extinct |', '|---|---|---|---|---|---|---|---|');
  for (const L of ['L0', 'L3']) for (const s of ['calm', 'shock']) {
    const c = `C_${L}_${s}`; const ret = reps(C, c).map(r => { const a = val(C, c, 'pre', 'complexity', r), b = val(C, c, 'end', 'complexity', r); return a && b != null ? b / a : null; }).filter(v => v != null);
    const ext = reps(C, c).filter(r => C[c][r].out.end && C[c][r].out.end.extinct).length;
    md.push(`| ${L} | ${s} | ${fci(vals(C, c, 'pre', 'skill'), 2)} | ${fci(vals(C, c, 'during', 'skill'), 2)} | ${fci(vals(C, c, 'end', 'skill'), 2)} | ${fci(ret, 2)} | ${fci(vals(C, c, 'end', 'N'), 0)} | ${ext} |`);
  }
  md.push('', '### Shock minus calm (paired), end of run', '', '| level | skill | complexity | population |', '|---|---|---|---|');
  for (const L of ['L0', 'L3']) md.push(`| ${L} | ${['skill', 'complexity', 'N'].map(k => fci(diff(C, `C_${L}_shock`, `C_${L}_calm`, 'end', 'end', k), 2)).join(' | ')} |`);
  md.push('');
}
fs.writeFileSync(path.join(OUT, 'RESULTS_rev7.md'), md.join('\n'));
console.log('wrote', path.join(OUT, 'RESULTS_rev7.md'));
