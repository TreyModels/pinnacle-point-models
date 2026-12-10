const fs = require('fs'), path = require('path');
const { RESULTS, QUICK } = require('../rev5/common.js');
const { fci, get } = require('../rev5/stats.js');
const OUT = path.join(RESULTS, 'rev10a' + (QUICK ? '_quick' : ''));
const rows = fs.readFileSync(path.join(OUT, 'rev10a.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => !r.error);
const C = {}; for (const r of rows) (C[r.cell] = C[r.cell] || {})[r.rep] = r;
const FN = { cxPP: o => get(o, 'all.complexity') / Math.max(1, get(o, 'cal.N')), N: o => get(o, 'cal.N'), coastOrigin: o => get(o, 'sinceOriginStart.coastOriginRatio'), lcShare: o => get(o, 'rev8.lc.shareBandGt150'), lcBand: o => get(o, 'rev8.lc.medBand'), depth: o => get(o, 'all.depthMax'),
  bandsWith: o => { const s = get(o, 'rev9.series'); return s && s.length ? s[s.length - 1][4] : null; }, medBand: o => get(o, 'cal.medianBandSize') };
const reps = c => Object.keys(C[c] || {}).map(Number);
const val = (c, r, k, tag) => { const x = C[c] && C[c][r]; return x && x.out[tag] ? FN[k](x.out[tag]) : null; };
const vals = (c, k, tag) => reps(c).map(r => val(c, r, k, tag)).filter(v => v != null && isFinite(v));
const diff = (a, b, k, tag) => reps(a).filter(r => C[b] && C[b][r]).map(r => { const x = val(a, r, k, tag), y = val(b, r, k, tag); return x == null || y == null ? null : x - y; }).filter(v => v != null && isFinite(v));
const MIGS = [0.03, 0.1, 0.2], FIS = [40, 70];
const md = ['# Revision 10a results (contact sweep)', '', `Generated ${new Date().toISOString()}. Design and predictions: PREREG_rev10a.md. Windfall effect = cell minus the no-windfall cell with the same mig and fission, paired by seed. Mean [95% CI].`, '',
  '## Windfall effect on complexity per person over time', '', '| mig | fission | structure | early (+300 y) | +750 y | mid (+1500 y) | end (+3000 y) | median band size | share of lifetimes >150 band mates | coast origin ratio |', '|---|---|---|---|---|---|---|---|---|---|'];
for (const m of MIGS) for (const f of FIS) for (const S of ['S0', 'S1']) { const c = `C_m${m}_f${f}_${S}`, k = `C_m${m}_f${f}_ctrl`;
  md.push(`| ${m} | ${f} | ${S} | ${['early', 'q', 'mid', 'end'].map(t => fci(diff(c, k, 'cxPP', t), 3)).join(' | ')} | ${fci(vals(c, 'medBand', 'end'), 0)} | ${fci(vals(c, 'lcShare', 'end'), 2)} | ${fci(vals(c, 'coastOrigin', 'end'), 2)} |`); }
const pair = (fa, fb, S, label, k = 'cxPP', tag = 'end') => `| ${label} | ${fci(diff(`C_${fa}_${S}`, `C_${fb}_${S}`, k, tag), k === 'cxPP' ? 3 : 2)} |`;
md.push('', '## Contrasts (paired by seed, end of run)', '', '| contrast | difference |', '|---|---|',
  pair('m0.2_f70', 'm0.03_f70', 'S0', 'P1 high - low migration, public ladder, fission 70, complexity per person'),
  pair('m0.2_f40', 'm0.03_f40', 'S0', 'P1b same, fission 40'),
  pair('m0.2_f70', 'm0.03_f70', 'S0', 'P3 high - low migration, coast origin ratio', 'coastOrigin'),
  pair('m0.2_f40', 'm0.03_f40', 'S0', 'P3b same, fission 40', 'coastOrigin'),
  pair('m0.03_f40', 'm0.03_f70', 'S0', 'P2 fission 40 - 70, share of lifetimes >150 band mates', 'lcShare'),
  pair('m0.2_f70', 'm0.03_f70', 'S1', 'P4 high - low migration, stratified, complexity per person'),
  `| P4b benefit of contact, public minus stratified (fission 70) | ${fci(reps('C_m0.2_f70_S0').map(r => { const a = val('C_m0.2_f70_S0', r, 'cxPP', 'end') - val('C_m0.03_f70_S0', r, 'cxPP', 'end'), b = val('C_m0.2_f70_S1', r, 'cxPP', 'end') - val('C_m0.03_f70_S1', r, 'cxPP', 'end'); return a - b; }).filter(isFinite), 3)} |`, '');
fs.writeFileSync(path.join(OUT, 'RESULTS_rev10a.md'), md.join('\n')); console.log('wrote', path.join(OUT, 'RESULTS_rev10a.md'));
