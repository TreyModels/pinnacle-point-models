/* Experiment designs, aggregation and verdicts. No DOM here so Node can run the same code. */
const RCX = (function () {
  const M = {
    skill: { label: 'Skill capital', d: 2 }, depth: { label: 'Ratchet depth', d: 1 }, C: { label: 'Practices in use', d: 0 },
    cap: { label: 'Capture', d: 2 }, inn: { label: 'New practices per year', d: 2 }, N: { label: 'Population', d: 0 },
    rep: { label: 'Practices known per adult', d: 1 }, budget: { label: 'Learning budget per child', d: 1 },
    links: { label: 'Contacts per band per year', d: 2 }, ext: { label: 'Practices lost per year', d: 2 },
    adol: { label: 'Adolescent share of innovations', d: 2 }, slack: { label: 'Child slack', d: 2 },
    capCheap: { label: 'Capture, easiest third of practices', d: 2 }, capCostly: { label: 'Capture, hardest third of practices', d: 2 },
    survHi: { label: 'Survival after crash, material practices', d: 2 }, survLo: { label: 'Survival after crash, non-material practices', d: 2 },
    survHiNC: { label: 'Survival after total carrier loss, material practices', d: 2 }, survLoNC: { label: 'Survival after total carrier loss, non-material practices', d: 2 },
    nNoCar: { label: 'Practices with no carriers after crash', d: 0 },
    dpl: { label: 'Development resources per learner', d: 2 }, dcc: { label: 'Share of surplus to development', d: 2 }
  };
  const f = (v, d) => v == null || Number.isNaN(v) ? 'n/a' : v.toFixed(d == null ? 2 : d);
  const mean = (a) => { const b = a.filter(x => x != null && !Number.isNaN(x)); return b.length ? b.reduce((s, x) => s + x, 0) / b.length : null; };
  const sd = (a) => { const b = a.filter(x => x != null && !Number.isNaN(x)); if (b.length < 2) return 0; const m = mean(b); return Math.sqrt(b.reduce((s, x) => s + (x - m) ** 2, 0) / (b.length - 1)); };
  const se = (a) => { const b = a.filter(x => x != null && !Number.isNaN(x)); return b.length > 1 ? sd(b) / Math.sqrt(b.length) : 0; };
  function spearman(x, y) {
    const n = x.length; if (n < 3) return 0;
    const rk = (a) => { const idx = a.map((v, i) => [v, i]).sort((p, q) => p[0] - q[0]); const r = new Array(n); idx.forEach((p, k) => r[p[1]] = k); return r; };
    const rx = rk(x), ry = rk(y), mx = (n - 1) / 2; let num = 0, dx = 0, dy = 0;
    for (let i = 0; i < n; i++) { num += (rx[i] - mx) * (ry[i] - mx); dx += (rx[i] - mx) ** 2; dy += (ry[i] - mx) ** 2; }
    return dx && dy ? num / Math.sqrt(dx * dy) : 0;
  }
  function slope(x, y) { const n = x.length; if (n < 2) return null; const mx = mean(x), my = mean(y); let num = 0, den = 0; for (let i = 0; i < n; i++) { num += (x[i] - mx) * (y[i] - my); den += (x[i] - mx) ** 2; } return den ? num / den : null; }

  const REL = { lo: { coop: 0.05, devShare: 0.1, window: 10, explore: 0.05 }, hi: { coop: 0.8, devShare: 0.7, window: 16, explore: 0.3 } };
  const CAP = { lo: { teach: 0, fidelity: 0.25, reach: 0, neighbor: 0.1, storage: 0, infraGain: 0 }, hi: { teach: 0.5, fidelity: 0.9, reach: 0.4, neighbor: 0.4, storage: 0.3, infraGain: 1 } };

  const EXPS = [
    { id: 'grid', kind: 'grid', title: 'Release and capture together', ref: '§3',
      claim: 'Release acts only on a substrate able to capture what it releases. Neither lever alone should build much, and the two together should build far more than the sum of the parts.',
      design: 'Four settings: release low or high crossed with capture low or high. Release sets cooperative provisioning, surplus sent to development, dependency window and exploring. Capture sets teaching, copy fidelity, contacts, storage and self-built tools.',
      metrics: ['skill', 'depth', 'N'] },
    { id: 'budget', kind: 'sweep', title: 'Learning resources matter most for demanding practices', ref: '§11, prediction 1',
      claim: 'Additional learning resources should improve the persistence of practices that take long to master more than that of simple practices. A community short of learning time keeps its simple skills and loses the demanding ones first.',
      design: 'Sweeps the share of pooled surplus sent to development from 0 to 0.9, which sets resources per learner. Capture is split by learning cost: the easiest and hardest thirds of practices whose originator died 30 to 800 years before the end of the run. The test compares how much each third gains across the sweep.', x: 'devShare', xLabel: 'Surplus sent to development', values: [0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9],
      series: [{ name: 'Default settings', over: {} }], metrics: ['capCheap', 'capCostly', 'skill', 'budget'], test: { type: 'interact', lo: 'capCheap', hi: 'capCostly' } },
    { id: 'capture', kind: 'sweep', title: 'Capture infrastructure improves persistence', ref: '§5, prediction 2',
      claim: 'Practices with more carriers, teaching and material support persist longer.',
      design: 'Sweeps material storage from 0 to 0.8 with self-built tools switched off so storage acts alone. Capture is the share of practices still alive 30 years after their originator died.',
      x: 'storage', xLabel: 'Material storage', values: [0, 0.1, 0.2, 0.4, 0.6, 0.8], base: { infraGain: 0 },
      series: [{ name: 'Storage only', over: {} }], metrics: ['cap', 'depth'], test: { type: 'mono', metric: 'cap' } },
    { id: 'slack', kind: 'sweep', title: 'Exploratory slack increases novelty', ref: '§6, prediction 3',
      claim: 'More discretionary time raises experimentation, independent of transmission fidelity.',
      design: 'Sweeps the share of adolescent slack spent exploring from 0 to 0.8. Time spent exploring is time not spent learning, so the second chart shows what it costs.',
      x: 'explore', xLabel: 'Adolescent slack spent exploring', values: [0, 0.15, 0.3, 0.45, 0.6, 0.8],
      series: [{ name: 'Default settings', over: {} }], metrics: ['inn', 'skill'], test: { type: 'mono', metric: 'inn', tradeoff: 'skill' } },
    { id: 'constrain', kind: 'sweep', title: 'Developmental budgets constrain accumulation', ref: '§4, prediction 4',
      claim: 'The amount of culture a population can accumulate is bounded by how much development it can finance.',
      design: 'Sweeps cooperative provisioning, which sets how much of the surplus helpers can pool for other people\'s children, from 0 to 1.',
      x: 'coop', xLabel: 'Cooperative provisioning', values: [0, 0.2, 0.4, 0.6, 0.8, 1],
      series: [{ name: 'Default settings', over: {} }], metrics: ['skill', 'depth'], test: { type: 'mono', metric: 'skill' } },
    { id: 'threshold', kind: 'sweep', title: 'History dependence where retention feedback is strong', ref: '§11, prediction 5',
      claim: 'Where retention rises steeply with existing culture, populations with the same current size and slack can hold different stocks because of their history. Smooth accumulation alone is compatible with the model; the test is history dependence.',
      design: 'Equal-time design. Every run spends its first half at a starting group size (small, middle or large) and its second half at the same middle size, so all runs end with identical parameters and identical time at them. Capture is weak (no storage or teaching), so retention depends on self-built tools. Uses twice the replicates. If runs that started large end above the run held at the middle size throughout, and runs that started small end below it, the past matters. If the large start ends no higher than the constant run, a gap between starts reflects slow catching up, not a second resting state.',
      x: 'K0', xLabel: 'Starting group size scale (all runs end at 19)', values: [14, 19, 35], switchAt: 0.5, switchSet: { K0: 19 }, repMult: 2,
      base: { infraGain: 3, storage: 0, teach: 0, reach: 0.02, neighbor: 0.2 }, series: [{ name: 'Weak capture', over: {} }], metrics: ['skill', 'depth', 'N'], test: { type: 'history', metric: 'skill', mid: 19 } },
    { id: 'decouple', kind: 'sweep', title: 'External storage reduces vulnerability to carrier loss', ref: '§11, prediction 6',
      claim: 'After comparable losses of practitioners, practices with accessible, interpretable records should persist or recover more reliably. (An earlier version predicted that storage flattens the link between population size and complexity; an earlier run of this model and an analytic check both rejected that, and the paper dropped it.)',
      design: 'Sweeps material storage with self-built tools off. 150 years before the end, a crash kills 85% of people. The test compares the survival, 150 years later, of practices alive just before the crash, split by materiality: only material practices leave traces, so storage should help them more than non-material ones.',
      x: 'storage', xLabel: 'Material storage', values: [0, 0.2, 0.5, 0.8], crashBeforeEnd: 150, crashFrac: 0.85,
      base: { infraGain: 0 }, series: [{ name: 'Default settings', over: {} }], metrics: ['survHi', 'survLo'], test: { type: 'carrier' } },
    { id: 'crowd', kind: 'sweep', title: 'A growing repertoire crowds out exploration', ref: '§11, prediction 7',
      claim: 'Accumulated culture can crowd out the free time that created it: learners spend more of their budget catching up on what exists and less exploring.',
      design: 'Sweeps upkeep, the strength with which an unmastered common repertoire takes time away from exploring. At 0 exploring time is fixed; at 1 a learner who knows none of the band\'s common practices does not explore at all. The crowding is assumed, so the informative outputs are what it does to innovation, depth and skill.',
      x: 'maint', xLabel: 'Upkeep crowding out exploring', values: [0, 0.25, 0.5, 0.75, 1],
      series: [{ name: 'Default settings', over: {} }], metrics: ['inn', 'depth', 'skill'], test: { type: 'crowd' } },
    { id: 'adol', kind: 'sweep', sub: true, title: 'Adolescents supply a large share of innovation', ref: '§6, prediction 8',
      claim: 'Innovation disproportionately originates among adolescents in small-scale societies.',
      design: 'Sweeps the adolescent exploring share and compares the adolescent share of new practices with the adolescent share of the population. This follows from the model\'s assumption that adolescents hold the most free time, so it checks the arithmetic more than the empirical claim.',
      x: 'explore', xLabel: 'Adolescent slack spent exploring', values: [0, 0.15, 0.3, 0.45, 0.6],
      series: [{ name: 'Default settings', over: {} }], metrics: ['adol', 'inn'], test: { type: 'adol' } },
    { id: 'fire', kind: 'sweep', sub: true, title: 'Fire and the fireside niche', ref: '§7, prediction 9',
      claim: 'Firelit settings should be associated with narrative about absent people and events.',
      design: 'The model has no narrative variable, so it cannot test this claim as stated. Fireside hours enter only as extra learning speed and as upkeep of long-range ties. The sweep shows whether that much helps retention.',
      x: 'fireSocial', xLabel: 'Fireside hours', values: [0, 0.25, 0.5, 0.75, 1],
      series: [{ name: 'Default settings', over: {} }], metrics: ['skill', 'links'], test: { type: 'fire' } }
  ];

  function buildSpecs(exp, base, ticks, reps) {
    const specs = [], meta = [];
    const seedOf = (ri) => 1000 + ri * 7;
    if (exp.kind === 'sweep') {
      const R = reps * (exp.repMult || 1);
      const sched = [];
      if (exp.switchAt) sched.push({ t: Math.round(ticks * exp.switchAt), set: exp.switchSet, label: 'Switch to common setting' });
      if (exp.crashBeforeEnd) sched.push({ t: Math.max(1, ticks - exp.crashBeforeEnd), crash: exp.crashFrac, mark: true, label: 'Crash' });
      exp.series.forEach((s, si) => exp.values.forEach((v, xi) => { for (let ri = 0; ri < R; ri++) {
        const spec = { kind: 'sweep', params: Object.assign({}, base, exp.base || {}, s.over, { [exp.x]: v }), ticks, seed: seedOf(ri) };
        if (sched.length) spec.schedule = sched;
        if (exp.switchAt) spec.tail = Math.round(ticks * 0.15);
        specs.push(spec); meta.push({ si, xi, ri });
      } }));
    } else if (exp.kind === 'grid') {
      [['lo', 'lo'], ['lo', 'hi'], ['hi', 'lo'], ['hi', 'hi']].forEach(([r, c], ci) => { for (let ri = 0; ri < reps; ri++) {
        specs.push({ kind: 'sweep', params: Object.assign({}, base, REL[r], CAP[c]), ticks, seed: seedOf(ri) }); meta.push({ ci, ri });
      } });
    } else if (exp.kind === 'ramp') {
      reps = reps * 2;
      for (let ri = 0; ri < reps; ri++) {
        specs.push({ kind: 'ramp', params: Object.assign({}, base, exp.base || {}), param: exp.param, levels: exp.levels, L: exp.L, seed: seedOf(ri) }); meta.push({ ri });
      }
      for (let ri = 0; ri < reps; ri++) {
        specs.push({ kind: 'sweep', params: Object.assign({}, base, exp.base || {}, { [exp.param]: exp.levels[0] }), ticks: 2 * exp.levels.length * exp.L, tail: Math.round(exp.L * 0.25), seed: seedOf(ri) }); meta.push({ ri, ctrl: true });
      }
    }
    return { specs, meta };
  }

  function aggregate(exp, meta, results) {
    if (exp.kind === 'sweep') {
      const out = exp.series.map(s => ({ name: s.name, per: exp.values.map(() => []) }));
      meta.forEach((m, i) => out[m.si].per[m.xi][m.ri] = results[i]);
      return out.map(o => {
        const stat = {};
        for (const k of Object.keys(M).concat(['adolPop'])) {
          stat[k] = { mean: o.per.map(r => mean(r.map(x => x[k]))), se: o.per.map(r => se(r.map(x => x[k]))), vals: o.per.map(r => r.map(x => x[k])) };
        }
        return { name: o.name, xs: exp.values.slice(), stat };
      });
    }
    if (exp.kind === 'grid') {
      const cells = [[], [], [], []]; meta.forEach((m, i) => cells[m.ci][m.ri] = results[i]);
      const stat = {}; for (const k of Object.keys(M).concat(['adolPop'])) stat[k] = cells.map(r => ({ mean: mean(r.map(x => x[k])), se: se(r.map(x => x[k])), vals: r.map(x => x[k]) }));
      return { cells: stat };
    }
    if (exp.kind === 'ramp') {
      const st = {};
      const ctrl = results.filter((_, i) => meta[i].ctrl); results = results.filter((_, i) => !meta[i].ctrl);
      for (const k of Object.keys(M)) {
        const up = exp.levels.map((_, li) => results.map(r => r.up[li][k])), dn = exp.levels.map((_, li) => results.map(r => r.down[li][k]));
        st[k] = { up: { mean: up.map(mean), se: up.map(se), vals: up }, down: { mean: dn.map(mean), se: dn.map(se), vals: dn } };
      }
      const cs = {}; for (const k of Object.keys(M)) cs[k] = { mean: mean(ctrl.map(x => x[k])), se: se(ctrl.map(x => x[k])), vals: ctrl.map(x => x[k]) };
      return { xs: exp.levels.slice(), stat: st, reps: results.length, ctrl: cs };
    }
  }

  function verdict(exp, data) {
    const T = exp.test;
    if (exp.kind === 'grid') {
      const s = data.cells.skill, dpt = data.cells.depth; // order: neither, capture only, release only, both
      const [n0, c1, r1, b1] = s.map(x => x.mean);
      const syn = b1 - r1 - c1 + n0, synSe = Math.sqrt(s.reduce((a, x) => a + x.se ** 2, 0));
      const best1 = Math.max(r1, c1);
      const ok = b1 - best1 > 2 * Math.sqrt(s[3].se ** 2 + s[best1 === r1 ? 2 : 1].se ** 2) && syn > 2 * synSe;
      const L = (x) => Math.log(Math.max(x, 1e-3)), logInt = L(b1) - L(r1) - L(c1) + L(n0);
      const logTxt = ` On a log scale the interaction is ${f(logInt)}. A value near zero means the two act as independent multipliers (release multiplies skill by about ${f(r1 / Math.max(n0, 1e-3), 1)}, capture by about ${f(c1 / Math.max(n0, 1e-3), 1)}): they are complements, each raising what the other is worth, but the model shows no synergy beyond multiplication. A clearly positive value would mean more than multiplicative synergy.`;
      return { cls: ok ? 'ok' : 'no', head: ok ? 'Complements in this model.' : 'Not supported at these settings.',
        text: logTxt.trim() + ' ' + `Skill capital is ${f(n0)} with neither, ${f(r1)} with release only, ${f(c1)} with capture only and ${f(b1)} with both. Adding the two single effects to the baseline would give ${f(r1 + c1 - n0)}, so the interaction is ${f(syn)} (± ${f(synSe)}). Depth runs ${f(dpt[0].mean, 1)}, ${f(dpt[2].mean, 1)}, ${f(dpt[1].mean, 1)} and ${f(dpt[3].mean, 1)}.` };
    }
    if (exp.kind === 'ramp') {
      const st = data.stat[T.metric], nn = data.stat.N;
      const gaps = []; // per-rep mean gap
      for (let r = 0; r < data.reps; r++) { let g = 0, c = 0; for (let li = 0; li < data.xs.length; li++) { const u = st.up.vals[li][r], d = st.down.vals[li][r]; if (u != null && d != null) { g += d - u; c++; } } gaps.push(c ? g / c : null); }
      const gm = mean(gaps), gs = se(gaps), lvl = mean(st.up.mean.concat(st.down.mean));
      const nGaps = []; for (let r = 0; r < data.reps; r++) { let g = 0, c = 0; for (let li = 0; li < data.xs.length; li++) { const u = nn.up.vals[li][r], d = nn.down.vals[li][r]; if (u != null && d != null) { g += d - u; c++; } } nGaps.push(c ? g / c : null); }
      const ngm = mean(nGaps), ngs = se(nGaps);
      const surv = (arr) => arr.filter(v => v != null && v > 0.02);
      const dv = st.down.vals[0], cv = data.ctrl[T.metric].vals;
      const dS = surv(dv), cS = surv(cv);
      const dm = mean(dS), cm = mean(cS), dse = se(dS), cse = se(cS);
      const beats = dS.length > 1 && cS.length > 1 && dm - cm > 2 * Math.sqrt(dse ** 2 + cse ** 2);
      const ok = gm > 2 * gs && beats;
      const tot = 2 * exp.levels.length * exp.L;
      return { cls: ok ? 'ok' : 'mix', head: ok ? 'History dependence found.' : 'The gap between branches is explained by elapsed time.',
        text: `Averaged over the levels, skill capital on the falling branch exceeds the rising branch by ${f(gm)} (± ${f(gs)}, ${f(100 * gm / Math.max(lvl, 1e-9), 0)}% of the mean level) and population by ${f(ngm, 0)} (± ${f(ngs, 0)}). At the lowest group size, ${dS.length} of ${dv.length} falling-branch runs survive with a mean of ${f(dm)}, and ${cS.length} of ${cv.length} control runs held at that size for the same ${tot.toLocaleString('en-US')} years survive with a mean of ${f(cm)}. ` + (ok ? 'A group that already holds a deep stock keeps more of it at a given size than a group building it from scratch, so the past matters beyond elapsed time.' : 'Among survivors the control reaches about the same level, so the ratchet keeps turning slowly with time at any size where people persist. The model shows no separate high state at a given group size.' + (dS.length / dv.length > cS.length / cv.length ? ` The survival counts (${dS.length} of ${dv.length} against ${cS.length} of ${cv.length}) hint that earlier history raises the chance of persisting at a small size, but this many runs cannot settle it.` : '')) };
    }
    const S0 = data[0];
    const edgeGain = (k) => { const m = S0.stat[k].mean, se2 = S0.stat[k].se; const n = m.length; return { g: (m[n - 1] + m[n - 2]) / 2 - (m[0] + m[1]) / 2, se: Math.sqrt((se2[0] ** 2 + se2[1] ** 2 + se2[n - 1] ** 2 + se2[n - 2] ** 2) / 4) }; };
    if (T.type === 'interact') {
      const a = edgeGain(T.lo), b = edgeGain(T.hi), d = b.g - a.g, dse = Math.sqrt(a.se ** 2 + b.se ** 2);
      const ok = d > 2 * dse && b.g > 0;
      return { cls: ok ? 'ok' : (d > 0 ? 'mix' : 'no'), head: ok ? 'Supported in this model.' : (d > 0 ? 'Direction as predicted, within noise.' : 'Not supported at these settings.'),
        text: `From the lowest to the highest budgets, capture of the easiest third of practices changes by ${f(a.g)} (± ${f(a.se)}) and capture of the hardest third by ${f(b.g)} (± ${f(b.se)}), a difference of ${f(d)} (± ${f(dse)}). The hardest third also gets harder as budgets rise, because richer populations sustain costlier practices, which works against the prediction.` };
    }
    if (T.type === 'history') {
      const m = S0.stat[T.metric], xs = S0.xs, iLo = 0, iMid = xs.indexOf(T.mid), iHi = xs.length - 1;
      const lo = m.mean[iLo], mid = m.mean[iMid], hi = m.mean[iHi], sLo = m.se[iLo], sMid = m.se[iMid], sHi = m.se[iHi];
      const hiAbove = hi - mid > 2 * Math.sqrt(sHi ** 2 + sMid ** 2), loBelow = mid - lo > 2 * Math.sqrt(sLo ** 2 + sMid ** 2);
      const ok = hiAbove && loBelow;
      const zHi = (hi - mid) / Math.max(1e-9, Math.sqrt(sHi ** 2 + sMid ** 2));
      if (hiAbove && !loBelow) return { cls: 'mix', head: 'Weak sign of a persistent high state.',
        text: `After equal time at the same final setting, skill capital is ${f(lo)} (± ${f(sLo)}) for runs that started small, ${f(mid)} (± ${f(sMid)}) for runs held at the middle size throughout and ${f(hi)} (± ${f(sHi)}) for runs that started large. Runs that started large end ${f(zHi, 1)} standard errors above the constant run, which is what a second, higher resting state would produce, but runs that started small do not end below it. Treat this as a lead: rerun with more replicates and longer runs before drawing a conclusion.` };
      return { cls: ok ? 'ok' : 'mix', head: ok ? 'History dependence found.' : (loBelow ? 'Slow catching up, no second resting state.' : 'No history dependence at this horizon.'),
        text: `After equal time at the same final setting, skill capital is ${f(lo)} (± ${f(sLo)}) for runs that started small, ${f(mid)} (± ${f(sMid)}) for runs held at the middle size throughout and ${f(hi)} (± ${f(sHi)}) for runs that started large. ` + (ok ? 'Runs that started large stay above the constant run and runs that started small stay below it, so the past matters at this horizon. Longer runs would show whether the gap closes.' : (loBelow ? 'Runs that started small lag, but runs that started large do not stay above the constant run, so the gap reflects slow accumulation after a poor start rather than a separate high state. The paper\'s bistability needs retention to rise more steeply with existing culture than it does here.' : 'Starting conditions leave no lasting mark at these settings.')) };
    }
    if (T.type === 'carrier') {
      const a = edgeGain('survLo'), b = edgeGain('survHi'), d = b.g - a.g, dse = Math.sqrt(a.se ** 2 + b.se ** 2);
      const ok = d > 2 * dse && b.g > 2 * b.se;
      return { cls: ok ? 'ok' : (d > 0 ? 'mix' : 'no'), head: ok ? 'Supported in this model.' : (d > 0 ? 'Direction as predicted, within noise.' : 'Not supported at these settings.'),
        text: `From no storage to heavy storage, post-crash survival of material practices changes by ${f(b.g)} (± ${f(b.se)}) and of non-material practices by ${f(a.g)} (± ${f(a.se)}). The prediction needs the first to exceed the second. Survival here counts practices that are carried or held as a usable trace 150 years after the crash.` };
    }
    if (T.type === 'crowd') {
      const im = S0.stat.inn.mean, dm = S0.stat.depth.mean, sm = S0.stat.skill.mean, xs = S0.xs, n = xs.length;
      return { cls: 'mix', head: 'Partly built in; read the consequences.',
        text: `Raising upkeep from ${xs[0]} to ${xs[n - 1]} changes new practices per year from ${f(im[0])} to ${f(im[n - 1])}, ratchet depth from ${f(dm[0], 1)} to ${f(dm[n - 1], 1)} and skill capital from ${f(sm[0])} to ${f(sm[n - 1])}. The crowding is an assumption, so a fall in innovation is expected. What the model adds is whether depth and skill suffer, which depends on whether time moved from exploring to learning pays for itself.` };
    }
    if (T.type === 'mono') {
      const mm = S0.stat[T.metric].mean, xs = S0.xs, ss = S0.stat[T.metric].se;
      const rho = spearman(xs, mm), gain = (mm[mm.length - 1] + mm[mm.length - 2]) / 2 - (mm[0] + mm[1]) / 2;
      const pse = Math.sqrt(mean(ss.map(x => x * x)) * 2 / 2);
      const ok = rho >= 0.8 && gain > 2 * pse;
      let extra = '';
      if (T.tradeoff) {
        const tm = S0.stat[T.tradeoff].mean; let bi = 0; tm.forEach((v, i) => { if (v > tm[bi]) bi = i; });
        extra = ` ${M[T.tradeoff].label} peaks at ${xs[bi]} and is ${f(tm[bi] > 0 ? 100 * (tm[bi] - tm[tm.length - 1]) / tm[bi] : 0, 0)}% lower at ${xs[xs.length - 1]}, so exploring buys variation at the price of learning time.`;
      }
      return { cls: ok ? 'ok' : 'no', head: ok ? 'Supported in this model.' : 'Not supported at these settings.',
        text: `${M[T.metric].label} moves from ${f(mm[0], M[T.metric].d)} at ${xs[0]} to ${f(mm[mm.length - 1], M[T.metric].d)} at ${xs[xs.length - 1]} (Spearman ρ = ${f(rho)}).${extra}` };
    }
    if (T.type === 'decouple') {
      const per = data.map(S => { const sl = []; const reps = S.stat.N.vals[0].length; for (let r = 0; r < reps; r++) { const lx = [], ly = []; S.xs.forEach((_, xi) => { const n = S.stat.N.vals[xi][r], y = S.stat[T.metric].vals[xi][r]; if (n > 5 && y > 0) { lx.push(Math.log(n)); ly.push(Math.log(y)); } }); const s = slope(lx, ly); if (s != null) sl.push(s); } return { m: mean(sl), se: se(sl) }; });
      const [a, b] = per; const ok = b.m < 0.8 * a.m && a.m - b.m > 2 * Math.sqrt(a.se ** 2 + b.se ** 2);
      const cm0 = data[0].stat[T.metric].mean, cm1 = data[1].stat[T.metric].mean;
      const lift = mean(cm0.map((v, i) => cm0[i] > 0 ? cm1[i] / cm0[i] : null));
      return { cls: ok ? 'ok' : 'no', head: ok ? 'Supported in this model.' : 'Not supported in this model.',
        text: `The log-log slope of practices in use against population is ${f(a.m)} (± ${f(a.se)}) with no storage and ${f(b.m)} (± ${f(b.se)}) with heavy storage. ` + (ok ? 'Storage flattens the link between population and complexity.' : `Heavy storage raises practices in use by a factor of ${f(lift)} on average but leaves the slope where it was, so the stock still scales with the number of people. The paper's claim may hold for another measure of complexity, such as depth, or for loss rates in very small populations, which this sweep does not isolate.`) };
    }
    if (T.type === 'adol') {
      const sh = S0.stat.adol.mean, ap = S0.stat.adolPop.mean, xs = S0.xs;
      const rows = xs.map((x, i) => ({ x, sh: sh[i], ap: ap[i], r: sh[i] != null && ap[i] ? sh[i] / ap[i] : null })).filter(r => r.x >= 0.15);
      const ok = rows.length && rows.every(r => r.r != null && r.r >= 1.5);
      const mid = rows.find(r => r.x >= 0.3) || rows[0];
      return { cls: ok ? 'ok' : 'no', head: ok ? 'Follows from the model\'s assumptions.' : 'Not found.',
        text: mid ? `At an exploring share of ${mid.x}, adolescents account for ${f(100 * mid.sh, 0)}% of new practices and make up ${f(100 * mid.ap, 0)}% of the population, a ratio of ${f(mid.r, 1)}. The ratio comes from the assumption that adolescents hold the most free time, so it shows the accounting works and gives no independent evidence.` : 'No data.' };
    }
    if (T.type === 'fire') {
      const sm = S0.stat.skill.mean, sSe = S0.stat.skill.se, lm = S0.stat.links.mean;
      const gain = sm[sm.length - 1] - sm[0], pse = Math.sqrt(sSe[0] ** 2 + sSe[sSe.length - 1] ** 2);
      return { cls: 'mix', head: 'Only partly testable.',
        text: `Full fireside hours change skill capital from ${f(sm[0])} to ${f(sm[sm.length - 1])} (${gain > 2 * pse ? 'a clear rise' : 'within noise'}) and contacts per band per year from ${f(lm[0])} to ${f(lm[lm.length - 1])}. The prediction about narrative needs a comparative ethnographic test, since the model has no way to represent storytelling.` };
    }
    return { cls: 'mix', head: '', text: '' };
  }

  return { M, EXPS, buildSpecs, aggregate, verdict, REL, CAP, f, mean, se };
})();
if (typeof module !== 'undefined') module.exports = RCX;
