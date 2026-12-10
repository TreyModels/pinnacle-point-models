const fs = require('fs'), path = require('path');
const { RESULTS, QUICK } = require('../rev5/common.js');
const { fci, mean, get } = require('../rev5/stats.js');
const OUT = path.join(RESULTS, 'rev8' + (QUICK ? '_quick' : ''));
const rows = fs.readFileSync(path.join(OUT, 'rev8.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => !r.error);
const C = {}; for (const r of rows) (C[r.cell] = C[r.cell] || {})[r.rep] = r;
const FN = { cxPP: o => get(o, 'all.complexity') / Math.max(1, get(o, 'cal.N')), skill: o => get(o, 'all.skill'), N: o => get(o, 'cal.N'), coastOrigin: o => get(o, 'sinceOriginStart.coastOriginRatio'),
  coastPop: o => get(o, 'rev8.coastPop'), coastMax: o => get(o, 'rev8.coastMaxBand'), closed: o => get(o, 'rev8.closed'), strDrops: o => get(o, 'rev8.strangerDrops'), provSd: o => get(o, 'rev8.coastProvSd'), lcBand: o => get(o, 'rev8.lc.medBand'), lcNet: o => get(o, 'rev8.lc.medNet'), lcShare: o => get(o, 'rev8.lc.shareBandGt150') };
const val = (c, r, k) => { const x = C[c] && C[c][r]; return x && x.out.end ? FN[k](x.out.end) : null; };
const reps = c => Object.keys(C[c] || {}).map(Number);
const vals = (c, k) => reps(c).map(r => val(c, r, k)).filter(v => v != null && isFinite(v));
const diff = (a, b, k) => reps(a).filter(r => C[b] && C[b][r]).map(r => { const x = val(a, r, k), y = val(b, r, k); return x == null || y == null ? null : x - y; }).filter(v => v != null && isFinite(v));
const names = [...new Set(Object.keys(C).map(c => c.replace(/_(wf|ctrl)$/, '')))];
const md = ['# Revision 8 results', '', `Generated ${new Date().toISOString()}. Design and predictions: PREREG_rev8.md (written before any run). Mean [95% CI] (n), paired by seed.`, '',
  '## Windfall effect (windfall minus paired control), end of run', '', '| cell | complexity per person | skill | population | coast origin ratio (wf) | coast pop (wf) | largest coast band (wf) | closed ties | stranger drops |', '|---|---|---|---|---|---|---|---|---|'];
for (const n of names) { const w = n + '_wf', c = n + '_ctrl'; const has = C[c];
  md.push(`| ${n} | ${has ? fci(diff(w, c, 'cxPP'), 3) : 'n/a'} | ${has ? fci(diff(w, c, 'skill'), 2) : 'n/a'} | ${has ? fci(diff(w, c, 'N'), 0) : 'n/a'} | ${fci(vals(w, 'coastOrigin'), 2)} | ${fci(vals(w, 'coastPop'), 0)} | ${fci(vals(w, 'coastMax'), 0)} | ${fci(vals(w, 'closed'), 0)} | ${fci(vals(w, 'strDrops'), 0)} |`); }
const pair = (a, b, label) => { const f = k => fci(diff(a + '_wf', b + '_wf', k), k === 'cxPP' ? 3 : 1); return `| ${label} | ${f('cxPP')} | ${f('N')} | ${f('skill')} |`; };
md.push('', '## Contrasts between cells (both with the windfall, paired by seed)', '', '| contrast | complexity per person | population | skill |', '|---|---|---|---|',
  pair('D_lin', 'D_base', 'P1 lin - base'), pair('D_earned', 'D_lin', 'P2 earned - lin'), pair('D_inherited', 'D_earned', 'P3 inherited - earned'), pair('D_inheritedElite', 'D_inherited', 'P4 elite - inherited'),
  pair('D_inheritedClosed', 'D_inherited', 'P5 closed - inherited'), pair('M_markers', 'M_noMarkers', 'P6/8 markers - no markers'), pair('E_duty05', 'D_base', 'P7 duty .5 - base'), pair('E_nostore', 'D_base', 'P7 nostore - base'), '');
md.push('', '## Lifetime contacts (exploratory addendum): median people met by age 45, and share of lifetimes above 150 co-resident contacts', '', '| cell | median band mates met (wf) | (ctrl) | share >150 (wf) | (ctrl) | median incl. tied bands (wf) |', '|---|---|---|---|---|---|');
for (const n of names) { const w = n + '_wf', c = n + '_ctrl'; md.push(`| ${n} | ${fci(vals(w, 'lcBand'), 0)} | ${C[c] ? fci(vals(c, 'lcBand'), 0) : 'n/a'} | ${fci(vals(w, 'lcShare'), 2)} | ${C[c] ? fci(vals(c, 'lcShare'), 2) : 'n/a'} | ${fci(vals(w, 'lcNet'), 0)} |`); }
fs.writeFileSync(path.join(OUT, 'RESULTS_rev8.md'), md.join('\n')); console.log('wrote', path.join(OUT, 'RESULTS_rev8.md'));
