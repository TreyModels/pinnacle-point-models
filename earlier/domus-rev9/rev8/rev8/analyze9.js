const fs = require('fs'), path = require('path');
const { RESULTS, QUICK } = require('../rev5/common.js');
const { fci, get } = require('../rev5/stats.js');
const OUT = path.join(RESULTS, 'rev9' + (QUICK ? '_quick' : ''));
const rows = fs.readFileSync(path.join(OUT, 'rev9.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => !r.error);
const C = {}; for (const r of rows) (C[r.cell] = C[r.cell] || {})[r.rep] = r;
const lastSeries = (o, i) => { const s = get(o, 'rev9.series'); return s && s.length ? s[s.length - 1][i] : null; };
const FN = { cxPP: o => get(o, 'all.complexity') / Math.max(1, get(o, 'cal.N')), N: o => get(o, 'cal.N'), skill: o => get(o, 'all.skill'),
  keepers: o => get(o, 'rev9.keeperShareCoast'), meanRung: o => get(o, 'rev9.meanRungCoast'), rung3: o => get(o, 'rev9.rung3ShareCoast'), seedShare: o => lastSeries(o, 2), bandsWith: o => lastSeries(o, 4),
  lost: o => get(o, 'rev9.lost'), t50: o => get(o, 'rev9.t50'), fameTop: o => get(o, 'rev9.fameTopShare'), withheld: o => get(o, 'rev9.withheld'), marked: o => get(o, 'rev9.markShareCoast'),
  lcShare: o => get(o, 'rev8.lc.shareBandGt150'), lcBand: o => get(o, 'rev8.lc.medBand'), coastOrigin: o => get(o, 'sinceOriginStart.coastOriginRatio') };
const reps = c => Object.keys(C[c] || {}).map(Number);
const val = (c, r, k) => { const x = C[c] && C[c][r]; return x && x.out.end ? FN[k](x.out.end) : null; };
const vals = (c, k) => reps(c).map(r => val(c, r, k)).filter(v => v != null && isFinite(v));
const diff = (a, b, k) => reps(a).filter(r => C[b] && C[b][r]).map(r => { const x = val(a, r, k), y = val(b, r, k); return x == null || y == null ? null : x - y; }).filter(v => v != null && isFinite(v));
const names = Object.keys(C).filter(c => c !== 'T_ctrl').sort((a, b) => parseInt(a.slice(1)) - parseInt(b.slice(1)));
const md = ['# Revision 9 results', '', `Generated ${new Date().toISOString()}. Design and predictions: PREREG_rev9.md. Mean [95% CI]. Windfall effect = cell minus the no-windfall T_ctrl cell paired by seed.`, '',
  '## Windfall effect and outcomes at the end of the run', '', '| cell | complexity per person (vs ctrl) | population (vs ctrl) | share of lifetimes >150 band mates | coast origin ratio |', '|---|---|---|---|---|'];
for (const n of names) md.push(`| ${n} | ${fci(diff(n, 'T_ctrl', 'cxPP'), 3)} | ${fci(diff(n, 'T_ctrl', 'N'), 0)} | ${fci(vals(n, 'lcShare'), 2)} | ${fci(vals(n, 'coastOrigin'), 2)} |`);
md.push('', '## Who holds the knowledge, and for how long', '', '| cell | keepers (rung>=2) share of coast adults | mean rung | seed lineage share of keepers | bands holding keepers | times a band lost its keepers | years until half the coast has it | top lineage share of debt gifts |', '|---|---|---|---|---|---|---|---|');
for (const n of names) md.push(`| ${n} | ${['keepers', 'meanRung', 'seedShare', 'bandsWith', 'lost', 't50', 'fameTop'].map(k => fci(vals(n, k), 2)).join(' | ')} |`);
const pair = (a, b, label) => `| ${label} | ${['cxPP', 'seedShare', 'keepers', 'lost', 'bandsWith'].map(k => fci(diff(a, b, k), k === 'cxPP' ? 3 : 2)).join(' | ')} |`;
md.push('', '## Contrasts (paired by seed)', '', '| contrast | complexity per person | seed lineage share | keepers share | band-loss events | bands with keepers |', '|---|---|---|---|---|---|',
  pair('T1_encoded', 'T0_public', 'P1 encoded - public'), pair('T2_hoard', 'T1_encoded', 'P2 hoard - encoded'), pair('T2_hoard', 'T0_public', 'P2b hoard - public'), pair('T3_debt', 'T2_hoard', 'P3 debt - hoard'),
  pair('T3_debt', 'T5_debtImmediate', 'P3b delayed - immediate debt'), pair('T6_hoardReadable', 'T2_hoard', 'P4 readable - encoded (hoard)'), pair('T7_cheapMarks', 'T2_hoard', 'P5 cheap marks - none'),
  pair('T8_permanentMarks', 'T2_hoard', 'P5b permanent marks - none'), pair('T7_cheapMarks', 'T8_permanentMarks', 'P5c cheap - permanent'), pair('T9_markStorage', 'T2_hoard', 'P6 mark storage - none'),
  pair('T10_noMarkers', 'T3_debt', 'P7 no markers - markers'), pair('T11_mobile', 'T3_debt', 'P8 mobile - stable'), pair('T12_hardFind', 'T3_debt', 'P9 hard to rediscover - base (debt cell)'), pair('T12_hardFind', 'T13_hardFindPublic', 'P9b encoded+debt+hoard - public, both hard to rediscover'), '');
fs.writeFileSync(path.join(OUT, 'RESULTS_rev9.md'), md.join('\n')); console.log('wrote', path.join(OUT, 'RESULTS_rev9.md'));
