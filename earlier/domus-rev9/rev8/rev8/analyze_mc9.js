/* Monte Carlo analysis: rank correlations of each parameter with each outcome, and an ABC-style acceptance on model-internal targets (see PREREG_rev9.md). */
const fs = require('fs'), path = require('path');
const { RESULTS, QUICK } = require('../rev5/common.js');
const { get } = require('../rev5/stats.js');
const OUT = path.join(RESULTS, 'rev9' + (QUICK ? '_quick' : ''));
const draws = JSON.parse(fs.readFileSync(path.join(OUT, 'mc_draws.json'), 'utf8'));
const rows = fs.readFileSync(path.join(OUT, 'mc9.jsonl'), 'utf8').trim().split('\n').filter(Boolean).map(l => JSON.parse(l)).filter(r => !r.error);
const lastS = (o, i) => { const s = get(o, 'rev9.series'); return s && s.length ? s[s.length - 1][i] : null; };
const OUTC = { keepers: o => get(o, 'rev9.keeperShareCoast'), meanRung: o => get(o, 'rev9.meanRungCoast'), seedShare: o => lastS(o, 2), bandsWith: o => lastS(o, 4), lost: o => get(o, 'rev9.lost'), fameTop: o => get(o, 'rev9.fameTopShare'),
  cxPP: o => get(o, 'all.complexity') / Math.max(1, get(o, 'cal.N')), lcShare: o => get(o, 'rev8.lc.shareBandGt150'), coastOrigin: o => get(o, 'sinceOriginStart.coastOriginRatio') };
const data = rows.map(r => ({ d: draws[r.rep], o: Object.fromEntries(Object.entries(OUTC).map(([k, f]) => [k, r.out.end ? f(r.out.end) : null])) })).filter(x => x.o.keepers != null);
const rank = v => { const idx = v.map((x, i) => [x, i]).sort((a, b) => a[0] - b[0]); const r = Array(v.length); idx.forEach(([, i], k) => r[i] = k); return r; };
const spear = (x, y) => { const rx = rank(x), ry = rank(y), n = x.length, mx = (n - 1) / 2; let sxy = 0, sxx = 0, syy = 0; for (let i = 0; i < n; i++) { sxy += (rx[i] - mx) * (ry[i] - mx); sxx += (rx[i] - mx) ** 2; syy += (ry[i] - mx) ** 2; } return sxx && syy ? sxy / Math.sqrt(sxx * syy) : 0; };
const params = Object.keys(draws[0]), outs = Object.keys(OUTC);
const md = ['# Revision 9 Monte Carlo', '', `Generated ${new Date().toISOString()}. ${data.length} Latin-hypercube draws (one run each). Entries are Spearman rank correlations of parameter with outcome; |rho| above about ${(2 / Math.sqrt(data.length)).toFixed(2)} is roughly beyond noise. Exploratory unless a prediction in PREREG_rev9.md names it.`, '',
  '| parameter | ' + outs.join(' | ') + ' |', '|---|' + outs.map(() => '---').join('|') + '|'];
for (const p of params) md.push(`| ${p} | ` + outs.map(k => { const xs = [], ys = []; for (const r of data) if (r.o[k] != null && isFinite(r.o[k])) { xs.push(r.d[p]); ys.push(r.o[k]); } return xs.length > 5 ? spear(xs, ys).toFixed(2) : 'n/a'; }).join(' | ') + ' |');
// ABC acceptance: scarce-but-persistent knowledge: keepers between 5% and 60% of coast adults, seed lineage still holds 20-90% of keepers, at most 5 band losses
const acc = data.filter(r => r.o.keepers >= 0.05 && r.o.keepers <= 0.6 && r.o.seedShare >= 0.2 && r.o.seedShare <= 0.9 && r.o.lost <= 5);
md.push('', `## Acceptance on model-internal targets (scarce but persistent knowledge)`, '', `Accepted ${acc.length} of ${data.length} draws (${(100 * acc.length / Math.max(1, data.length)).toFixed(1)}%). Median parameter value in accepted vs all draws:`, '', '| parameter | all | accepted |', '|---|---|---|');
const med = a => { const s = a.slice().sort((x, y) => x - y); return s.length ? s[s.length >> 1] : NaN; };
for (const p of params) md.push(`| ${p} | ${med(data.map(r => r.d[p])).toFixed(3)} | ${acc.length ? med(acc.map(r => r.d[p])).toFixed(3) : 'n/a'} |`);
fs.writeFileSync(path.join(OUT, 'RESULTS_mc9.md'), md.join('\n')); console.log('wrote', path.join(OUT, 'RESULTS_mc9.md'));
