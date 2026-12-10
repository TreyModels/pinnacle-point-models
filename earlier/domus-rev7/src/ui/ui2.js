/* ---------- parameters and scenarios ---------- */
const GROUPS = [
  { id: 'release', title: 'Release', tag: 'rel', cls: 'rel-grp', open: true, tagText: 'time and energy for the young' },
  { id: 'capture', title: 'Capture', tag: 'cap', open: true, tagText: 'what persists' },
  { id: 'fire', title: 'Fire', tag: 'oth', tagText: '§7' },
  { id: 'pressure', title: 'Climate and group size', tag: 'oth', tagText: '§2, §8' },
  { id: 'feedback', title: 'Feedback and learning rules', tag: 'oth', tagText: '§3, §11' },
  { id: 'accom', title: 'Genetic accommodation', tag: 'oth', tagText: '§10' },
  { id: 'land', title: 'Landscape', tag: 'oth', tagText: 'applies on Reset', reset: true }
];
const PARAMS = [
  { k: 'coop', g: 'release', label: 'Cooperative provisioning', min: 0, max: 1, step: 0.05, ref: '§4', tip: 'Share of the surplus that helpers can pool for other people\'s children. At zero only mothers\' own households pay.' },
  { k: 'devShare', g: 'release', label: 'Surplus sent to development', min: 0, max: 1, step: 0.05, ref: '§4', tip: 'Share of the pooled surplus spent on the young instead of on births. This is developmental carrying capacity.' },
  { k: 'window', g: 'release', label: 'Dependency window (years)', min: 8, max: 26, step: 1, ref: '§4', tip: 'Age at which a child becomes a full producer. Longer windows raise the ceiling on what a child can learn and cost the band production.' },
  { k: 'explore', g: 'release', label: 'Adolescent slack spent exploring', min: 0, max: 0.9, step: 0.05, ref: '§6', tip: 'Share of an adolescent\'s free time used to try new things. The rest goes to learning from others.' },
  { k: 'maint', g: 'release', label: 'Upkeep crowds out exploring', min: 0, max: 1, step: 0.05, ref: '§11', tip: 'How far catching up on the band\'s common repertoire takes time away from exploring. At 0 exploring time is fixed; at 1 a learner who has mastered none of the common practices does not explore.' },
  { k: 'teach', g: 'capture', label: 'Teaching', min: 0, max: 1, step: 0.05, ref: '§3', tip: 'Speeds learning when a carrier lives in the learner\'s own band and raises copy fidelity.' },
  { k: 'fidelity', g: 'capture', label: 'Copy fidelity', min: 0.05, max: 1, step: 0.05, ref: '§3', tip: 'Chance that a finished learning attempt works. A failed attempt wastes all the time spent.' },
  { k: 'reach', g: 'capture', label: 'Long-range ties', min: 0, max: 1, step: 0.05, ref: '§5', tip: 'Chance per year that a tie to a distant band is in use. This is release from proximity.' },
  { k: 'neighbor', g: 'capture', label: 'Neighbor contact', min: 0, max: 1, step: 0.05, ref: '§5', tip: 'Chance per year that a tie to a nearby band is in use.' },
  { k: 'storage', g: 'capture', label: 'Material storage', min: 0, max: 1, step: 0.05, ref: '§5', tip: 'Chance per year that a carried practice leaves a durable trace at the site, weighted by how material the practice is.' },
  { k: 'decay', g: 'capture', label: 'Storage decay per year', min: 0, max: 0.15, step: 0.01, ref: '§5', tip: 'Stored traces fade at this rate unless carriers renew them.' },
  { k: 'traceUse', g: 'capture', label: 'Stored traces usable', min: 0, max: 1, step: 0.05, ref: '§11', tip: 'How easily a learner can relearn a practice from a stored trace, relative to learning from a living carrier. Low values mean records exist but are hard to read.' },
  { k: 'fireCook', g: 'fire', label: 'Cooking bonus to energy', min: 0, max: 0.5, step: 0.05, ref: '§7', tip: 'Adds to every producer\'s output multiplier.' },
  { k: 'fireSocial', g: 'fire', label: 'Fireside hours', min: 0, max: 1, step: 0.05, ref: '§7', tip: 'Extends social time. Raises learning speed by up to 35% and keeps long-range ties active.' },
  { k: 'climateVar', g: 'pressure', label: 'Climate variability', min: 0, max: 2, step: 0.05, ref: '§2', tip: 'Scales year-to-year swings in food and the chance that the climate regime flips, which devalues practices tuned to the old regime.' },
  { k: 'K0', g: 'pressure', label: 'Group size scale', min: 8, max: 90, step: 1, ref: '§11', tip: 'Band density at which per-person production halves. A stand-in for how many people share a connected range.' },
  { k: 'infraGain', g: 'feedback', label: 'Culture builds its own capture tools', min: 0, max: 3, step: 0.1, ref: '§3', tip: 'How strongly retained teaching, storage and exchange practices raise teaching, storage and long-range ties in a band.' },
  { k: 'G', g: 'feedback', label: 'Return to accumulated skill', min: 0.5, max: 4, step: 0.1, ref: '§11', tip: 'Maximum gain in output that skilled adults can reach.' },
  { k: 'innov', g: 'feedback', label: 'Innovation rate', min: 0.2, max: 3, step: 0.1, ref: '§6', tip: 'Scales how often exploring time yields something new.' },
  { k: 'payoff', g: 'feedback', label: 'Payoff bias in learning', min: 0.5, max: 3, step: 0.1, ref: '§5', tip: 'How strongly learners favor practices with a high value per unit of learning cost.' },
  { k: 'conform', g: 'feedback', label: 'Conformity', min: 0, max: 1, step: 0.05, ref: '§5', tip: 'Extra pull toward practices that many people in the band already carry.' },
  { k: 'accom', g: 'accom', label: 'Accommodation strength', min: 0, max: 1, step: 0.05, ref: '§10', tip: 'Lets the dependency window and copy fidelity drift upward over about 600 years, in proportion to the repertoire adults carry. A reduced-form stand-in for selection following the niche.' },
  { k: 'nBands', g: 'land', label: 'Number of bands', min: 6, max: 24, step: 1, ref: '§8', tip: 'Bands in the range.', reset: true },
  { k: 'refugiaShare', g: 'land', label: 'Share of bands that are refugia', min: 0.05, max: 1, step: 0.05, ref: '§8', tip: 'Refugia have dense, predictable resources.', reset: true },
  { k: 'refugiaRichness', g: 'land', label: 'Refugium richness', min: 0.6, max: 3.5, step: 0.1, ref: '§8', tip: 'Food multiplier in refugia.', reset: true },
  { k: 'poorRichness', g: 'land', label: 'Other band richness', min: 0.3, max: 1.5, step: 0.05, ref: '§8', tip: 'Food multiplier elsewhere.', reset: true }
];
const PMAP = {}; PARAMS.forEach(p => PMAP[p.k] = p);

const APE = { coop: 0.05, devShare: 0.1, window: 10, explore: 0.05, teach: 0, fidelity: 0.5, reach: 0, neighbor: 0.15, storage: 0, infraGain: 0 };
const SCEN = {
  full: { name: 'Full stack', blurb: 'Every lever is on and the range starts with four shared ape-grade habits.', watch: 'Skill capital climbs for about a thousand years, then depth keeps creeping up while population holds steady.', params: {}, events: [] },
  ape: { name: 'Ape-grade baseline', blurb: 'Little cooperative provisioning, short dependency, weak copying, no storage and few contacts.', watch: 'Innovations appear at a modest rate and few outlive their originators. Depth stays near one or two.', params: APE, events: [] },
  kanzi: { name: 'Release without capture', blurb: 'Rich provisioning, long dependency and lots of exploring, with poor copying, no teaching, no storage and no long ties.', watch: 'Innovation stays high and capture stays low. Skill capital plateaus far below the full stack.', params: { coop: 0.9, devShare: 0.7, window: 16, explore: 0.5, teach: 0, fidelity: 0.3, reach: 0, neighbor: 0.1, storage: 0, infraGain: 0 }, events: [] },
  capnorel: { name: 'Capture without release', blurb: 'Strong teaching, copying, storage and ties, with almost no surplus for development and a short dependency window.', watch: 'Capture is high but learning budgets are tiny, so there is little to retain.', params: { coop: 0.05, devShare: 0.1, window: 10, explore: 0.1, teach: 0.6, fidelity: 0.95, reach: 0.5, storage: 0.5 }, events: [] },
  stair: { name: 'The sequence', blurb: 'Starts from the ape-grade baseline and switches levers on in the order the paper proposes.', watch: 'Each switch lifts skill capital, and the late ones (storage, ties) lift depth and practices in use the most.', params: APE, events: [
    { t: 500, label: 'Provisioning and longer growth', set: { coop: 0.6, devShare: 0.5, window: 16 } },
    { t: 1200, label: 'Fire', set: { fireCook: 0.15, fireSocial: 0.6 } },
    { t: 1900, label: 'Storage and teaching', set: { storage: 0.25, teach: 0.4, infraGain: 1 } },
    { t: 2600, label: 'Release from proximity', set: { reach: 0.5, neighbor: 0.4, fidelity: 0.85 } },
    { t: 3300, label: 'Adolescent exploring', set: { explore: 0.3 } }] },
  msa: { name: 'Refugia and unstable climate', blurb: 'A few rich coastal-style refugia, poor land elsewhere, a shifting climate. Variability rises at year 2000 and settles at year 3000.', watch: 'Population and the count of practices swing with the climate. Depth survives because the refugia keep carriers and stores.', params: { climateVar: 1.0, refugiaShare: 0.17, refugiaRichness: 2.6, poorRichness: 0.7, storage: 0.1 }, events: [
    { t: 2000, label: 'Climate destabilizes', set: { climateVar: 1.7 } },
    { t: 3000, label: 'Climate settles', set: { climateVar: 1.0 } }] },
  isol: { name: 'Isolation and recovery', blurb: 'Full stack until year 2000, then one band is cut off and loses 90% of its people. The range reopens at year 3200.', watch: 'Practices in use fall by half or more. The remnant keeps its deepest skills. Breadth returns after the range reopens.', params: {}, events: [
    { t: 2000, label: 'Isolate to one band, lose 90%', isolate: 1, crash: 0.9 },
    { t: 3200, label: 'Range reopens', restore: true }] },
  nean: { name: 'Small networks', blurb: 'Fewer bands, thin contact, weak storage, modest teaching. A stylized low-connectivity population.', watch: 'Innovation rate and practices in use stay low even with long dependency. Treat as a stress test of the network argument, since the Neanderthal comparison is contested.', params: { nBands: 8, K0: 30, reach: 0.02, neighbor: 0.15, storage: 0.05, teach: 0.15, fidelity: 0.7, coop: 0.5, devShare: 0.5, window: 14, infraGain: 0.5 }, events: [] },
  hol: { name: 'External storage', blurb: 'Heavy storage and teaching with high returns to skill. An 85% crash hits at year 1500.', watch: 'Capture stays near 0.9 and practices in use recover fast after the crash.', params: { storage: 0.6, teach: 0.5, infraGain: 2, G: 2 }, events: [
    { t: 1500, label: 'Crash 85%', crash: 0.85 }] }
};

/* ---------- state ---------- */
let scenKey = 'full', base = {}, model = null, running = false, speed = 8, frameN = 0;
const charts = {};
const CH = [
  { id: 'N', title: 'Population', unit: 'people', ser: [{ k: 'N', name: 'People', cv: '--ink2' }] },
  { id: 'skill', title: 'Skill capital', unit: 'mean boost of an adult\'s best practices', ser: [{ k: 'skill', name: 'Skill capital', cv: '--s1' }] },
  { id: 'depth', title: 'Ratchet depth', unit: 'longest chain of improvements still in use', ser: [{ k: 'depth', name: 'Depth', cv: '--s1' }] },
  { id: 'C', title: 'Practices in use', unit: 'count', ser: [{ k: 'C', name: 'In use', cv: '--s1' }, { k: 'Cst', name: 'Held only in stores', cv: '--s3' }], legend: true },
  { id: 'cap', title: 'Capture', unit: 'share of practices still alive 30 years after their originator died', ser: [{ k: 'cap', name: 'Capture', cv: '--s1' }], yMax: 1 },
  { id: 'budget', title: 'Learning budget per child', unit: 'learning units before independence, 20-year average', ser: [{ k: 'budget', name: 'Budget', cv: '--s2', smooth: 20 }] },
  { id: 'dpl', title: 'Development resources per learner', unit: 'pooled food per dependent per year, smoothed', ser: [{ k: 'dpl', name: 'Per learner', cv: '--s2' }] },
  { id: 'rates', title: 'Innovation and loss', unit: 'per year', ser: [{ k: 'inn', name: 'New practices', cv: '--s2' }, { k: 'ext', name: 'Practices lost', cv: '--ink2', dash: [4, 3] }], legend: true },
  { id: 'infra', title: 'Capture infrastructure', unit: '0 to 1, band average', ser: [{ k: 'tau', name: 'Teaching', cv: '--s1' }, { k: 'sig', name: 'Storage', cv: '--s3' }, { k: 'rho', name: 'Long ties', cv: '--s7' }], yMax: 1, legend: true }
];

function initCharts() {
  const host = $('#charts');
  for (const c of CH) {
    const card = el('div', { class: 'card' });
    card.appendChild(el('h3', null, `${c.title} <small>${c.unit}</small>`));
    if (c.legend) card.appendChild(el('div', { class: 'leg', id: 'leg-' + c.id }));
    const box = el('div', { class: 'chartbox' });
    card.appendChild(box); host.appendChild(card);
    charts[c.id] = new Chart(box, { height: 150, shared: true, yMax: c.yMax != null ? c.yMax : null, label: c.title + ' over time', fmtX: (v) => Math.round(v).toLocaleString('en-US') });
    if (c.legend) $('#leg-' + c.id).innerHTML = legendHTML(c.ser.map(s => ({ name: s.name, cv: s.cv, dash: s.dash })));
  }
}
function smoothed(s, arr) {
  const w = s.smooth; const c = s.cache && s.cache.model === model ? s.cache : (s.cache = { model, y: [] });
  for (let i = c.y.length; i < arr.length; i++) { let a = 0, n = 0; for (let j = Math.max(0, i - w + 1); j <= i; j++) { a += arr[j]; n++; } c.y.push(a / n); }
  return c.y;
}
function updateCharts() {
  const S = model.series;
  for (const c of CH) {
    charts[c.id].set(c.ser.map(s => ({ x: S.t, y: s.smooth ? smoothed(s, S[s.k]) : S[s.k], name: s.name, cv: s.cv, dash: s.dash, short: s.name })), model.events);
  }
}

/* ---------- controls ---------- */
function buildControls() {
  const host = $('#ctls'); host.innerHTML = '';
  for (const g of GROUPS) {
    const d = el('details', { class: 'grp ' + (g.cls || '') }); if (g.open) d.open = true;
    d.appendChild(el('summary', null, `${g.title} <span class="tag ${g.tag}">${g.tagText}</span>`));
    const body = el('div', { class: 'body' });
    for (const p of PARAMS.filter(x => x.g === g.id)) {
      const c = el('div', { class: 'ctl' });
      c.appendChild(el('label', { for: 'p-' + p.k }, `${p.label}<em>${p.ref}</em>`));
      c.appendChild(el('output', { id: 'o-' + p.k, for: 'p-' + p.k }));
      const inp = el('input', { type: 'range', id: 'p-' + p.k, min: p.min, max: p.max, step: p.step });
      c.appendChild(inp); c.appendChild(el('div', { class: 'tip' }, p.tip));
      body.appendChild(c);
      inp.addEventListener('input', () => onSlider(p, +inp.value, false));
      inp.addEventListener('change', () => onSlider(p, +inp.value, true));
    }
    d.appendChild(body); host.appendChild(d);
  }
}
function fmtParam(p, v) { return p.step >= 1 ? String(Math.round(v)) : p.step >= 0.1 ? v.toFixed(1) : v.toFixed(2); }
function syncSliders() {
  for (const p of PARAMS) {
    const v = model.P[p.k]; const inp = $('#p-' + p.k); if (!inp) continue;
    inp.value = v; $('#o-' + p.k).textContent = fmtParam(p, v);
  }
}
function onSlider(p, v, commit) {
  $('#o-' + p.k).textContent = fmtParam(p, v);
  if (p.reset) { base[p.k] = v; model.P[p.k] = v; $('#o-' + p.k).textContent = fmtParam(p, v) + ' *'; return; }
  const old = model.P[p.k];
  model.setParam(p.k, v);
  if (commit && old !== v && model.t > 0) { model.events.push({ t: model.t, label: `${p.label}: ${fmtParam(p, old)} to ${fmtParam(p, v)}` }); updateCharts(); }
}

/* ---------- scenario and run control ---------- */
function startModel(warm) {
  const sc = SCEN[scenKey];
  const seed = Math.max(1, Math.round(+$('#seed').value || 5));
  const p = Object.assign({}, DEF, sc.params, base, { seed });
  model = new ABMc(p);
  model.schedule = (sc.events || []).map(e => Object.assign({}, e));
  lastEvN = 0;
  syncSliders();
  $('#scnbox').innerHTML = `<b>${sc.name}</b><p>${sc.blurb}</p><div class="watch"><span>Watch for</span>${sc.watch}</div>`;
  if (warm) { for (let i = 0; i < warm; i++) model.step(); }
  refresh();
}
let lastEvN = 0;
function refresh() { updateStats(); updateCharts(); drawMap(); }

function updateStats() {
  const S = model.series, k = S.t.length - 1;
  const g = (key, d) => k >= 0 && S[key][k] != null && !Number.isNaN(S[key][k]) ? fmt(S[key][k], d) : 'n/a';
  const items = [['Year', String(model.t)], ['People', g('N', 0)], ['Skill capital', g('skill')], ['Depth', g('depth', 0)], ['In use', g('C', 0)], ['Capture', g('cap')], ['Budget / child', g('budget', 1)]];
  const host = $('#stats');
  if (!host.children.length) items.forEach((it, i) => host.appendChild(el('div', { class: 'stat' }, `<div class="l"></div><div class="v"></div>`)));
  items.forEach((it, i) => { const s = host.children[i]; s.children[0].textContent = it[0]; s.children[1].textContent = it[1]; });
}

function frame() {
  if (running && model) {
    const t0 = performance.now();
    for (let i = 0; i < speed && performance.now() - t0 < 14; i++) model.step();
    if (model.events.length !== lastEvN) { lastEvN = model.events.length; syncSliders(); }
    if (model.series.N[model.series.N.length - 1] === 0 && model.t > 20) { running = false; setPlay(); }
    frameN++;
    updateStats(); drawMap();
    if (frameN % 4 === 0) updateCharts();
  }
  requestAnimationFrame(frame);
}
function setPlay() { const b = $('#play'); b.textContent = running ? 'Pause' : 'Run'; b.setAttribute('aria-pressed', running ? 'true' : 'false'); }

/* ---------- map ---------- */
const STAGE_VARS = ['--muted', '--s3', '--s2', '--ink', '--s7'];
const STAGE_NAMES = ['Infants (0 to 4)', 'Children (5 to 11)', 'Adolescents', 'Adults', 'Elders (55+)'];
let mapGeo = null;
function drawMap() {
  const cv = $('#map'), ctx = cv.getContext('2d'), dpr = window.devicePixelRatio || 1;
  const w = cv.clientWidth, h = cv.clientHeight; if (!w) return;
  if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) { cv.width = Math.round(w * dpr); cv.height = Math.round(h * dpr); }
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, w, h);
  const cInk = cssv('--ink'), cInk2 = cssv('--ink2'), cMuted = cssv('--muted'), cLine = cssv('--line'), cS1 = cssv('--s1'), cS3 = cssv('--s3'), cPanel = cssv('--panel');
  const stageCols = STAGE_VARS.map(cssv);
  const mx = 34, my = 30, W = w - 2 * mx, H = h - 2 * my;
  const B = model.bands;
  const nB = B.length, cols = Math.ceil(Math.sqrt(nB * 1.3)), rows = Math.ceil(nB / cols);
  const cell = Math.min(W / cols, H / rows), Rcap = Math.max(14, cell / 2 - 8);
  const px = (b) => mx + b.x * W, py = (b) => my + b.y * H;
  mapGeo = [];
  // ties
  ctx.lineWidth = 1;
  for (const b of B) for (const t of b.ties) {
    if (t.to < b.idx) continue; const o = B[t.to];
    const act = b.active.indexOf(o.idx) >= 0 || o.active.indexOf(b.idx) >= 0;
    ctx.beginPath(); ctx.moveTo(px(b), py(b)); ctx.lineTo(px(o), py(o));
    if (act) { ctx.strokeStyle = cS1; ctx.globalAlpha = t.long ? 0.55 : 0.9; ctx.lineWidth = t.long ? 1 : 1.8; ctx.setLineDash(t.long ? [5, 4] : []); }
    else { ctx.strokeStyle = cLine; ctx.globalAlpha = t.long ? 0.35 : 0.9; ctx.lineWidth = 1; ctx.setLineDash(t.long ? [2, 4] : []); }
    ctx.stroke(); ctx.globalAlpha = 1; ctx.setLineDash([]);
  }
  ctx.font = '10.5px ' + cssv('--mono'); ctx.textAlign = 'center'; ctx.textBaseline = 'top';
  let total = 0;
  for (const b of B) {
    const N = b.agents.length; total += N; const x = px(b), y = py(b);
    const R = N ? Math.min(Rcap, 9 + 3.4 * Math.sqrt(N)) : 10;
    mapGeo.push({ b, x, y, R: Math.max(R, 14) });
    if (!b.open) {
      ctx.strokeStyle = cMuted; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.arc(x, y, 12, 0, 7); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle = cMuted; ctx.fillText('flooded', x, y + 16); continue;
    }
    // tint by skill
    ctx.beginPath(); ctx.arc(x, y, R, 0, Math.PI * 2);
    ctx.fillStyle = cPanel; ctx.fill();
    ctx.globalAlpha = 0.08 + 0.5 * Math.min(1, b.skillB / 2.5); ctx.fillStyle = cS1; ctx.fill(); ctx.globalAlpha = 1;
    ctx.lineWidth = b.refugium ? 2.4 : 1; ctx.strokeStyle = b.refugium ? cInk2 : cMuted; ctx.stroke();
    // storage arc
    if (b.idxSto > 0.02) { ctx.beginPath(); ctx.arc(x, y, R + 4, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * Math.min(1, b.idxSto)); ctx.strokeStyle = cS3; ctx.lineWidth = 3; ctx.lineCap = 'round'; ctx.stroke(); ctx.lineCap = 'butt'; }
    // dots
    if (N) {
      const lists = [[], [], [], [], []];
      for (const a of b.agents) lists[a.age < 5 ? 0 : a.age < 12 ? 1 : a.age < a.w ? 2 : a.age < 55 ? 3 : 4].push(a);
      const c = Math.min(3.6, (R - 4) / Math.sqrt(N + 1) * 0.92), dr = Math.max(0.9, Math.min(1.8, c * 0.42));
      let i = 0;
      for (const order of [3, 4, 2, 1, 0]) {
        ctx.fillStyle = stageCols[order];
        for (const a of lists[order]) { const r = c * Math.sqrt(i + 0.5), th = i * 2.39996; ctx.beginPath(); ctx.arc(x + r * Math.cos(th), y + r * Math.sin(th), dr, 0, 7); ctx.fill(); i++; }
      }
    }
    ctx.fillStyle = cMuted; ctx.fillText(`${N} · ${b.skillB.toFixed(1)}`, x, y + R + 8);
  }
  if (total === 0) { ctx.fillStyle = cInk; ctx.font = '600 15px ' + cssv('--body'); ctx.textBaseline = 'middle'; ctx.fillText('No one is left. Press Reset to try again.', w / 2, h / 2); }
  $('#mapnote').textContent = 'label under each band: people · mean skill capital';
}
function initMapUI() {
  $('#maplegend').innerHTML = STAGE_NAMES.map((n, i) => `<span><i style="background:var(${STAGE_VARS[i]})"></i>${n}</span>`).join('') +
    '<span><i class="sq" style="background:var(--s1);opacity:.45"></i>Tint: skill capital</span><span><i class="sq" style="background:var(--s3)"></i>Arc: stored practices</span><span>Thick outline: refugium</span><span>Blue line: contact this year (dashed = long tie)</span>';
  const cv = $('#map'), tt = $('#maptt');
  cv.addEventListener('mousemove', (e) => {
    if (!mapGeo) return; const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    const hit = mapGeo.find(g => Math.hypot(g.x - x, g.y - y) <= g.R + 6);
    if (!hit) { tt.hidden = true; return; }
    const b = hit.b;
    tt.innerHTML = `<div><b>Band ${b.idx + 1}</b> ${b.refugium ? '(refugium)' : ''} ${b.open ? '' : '(flooded)'}</div>` +
      `<div>People <b>${b.agents.length}</b> · practices carried <b>${b.repN}</b></div><div>Skill capital <b>${b.skillB.toFixed(2)}</b> · food ratio <b>${b.phi.toFixed(2)}</b></div>` +
      `<div>Child slack <b>${b.s.toFixed(2)}</b> · richness <b>${b.rich.toFixed(2)}</b></div><div>Teaching <b>${b.tauEff.toFixed(2)}</b> · storage <b>${b.sigEff.toFixed(2)}</b> · long ties <b>${b.rhoEff.toFixed(2)}</b></div>`;
    tt.hidden = false; let left = hit.x + hit.R + 10; if (left + tt.offsetWidth > cv.clientWidth) left = hit.x - hit.R - tt.offsetWidth - 10;
    tt.style.left = Math.max(0, left) + 'px'; tt.style.top = Math.max(0, hit.y - 30) + 'px';
  });
  cv.addEventListener('mouseleave', () => { tt.hidden = true; });
  new ResizeObserver(() => { if (model) drawMap(); }).observe(cv);
}

function initSimUI() {
  const sel = $('#scn');
  for (const k in SCEN) sel.appendChild(el('option', { value: k }, SCEN[k].name));
  sel.value = scenKey;
  sel.addEventListener('change', () => { scenKey = sel.value; base = {}; running = false; startModel(0); setPlay(); });
  $('#play').addEventListener('click', () => { running = !running; setPlay(); });
  $('#step').addEventListener('click', () => { running = false; setPlay(); model.step(); if (model.events.length !== lastEvN) { lastEvN = model.events.length; syncSliders(); } refresh(); });
  $('#reset').addEventListener('click', () => { startModel(0); });
  $('#speed').addEventListener('change', (e) => { speed = +e.target.value; });
  $('#seed').addEventListener('change', () => startModel(0));
  $('#crash').addEventListener('click', () => { model.crash(0.9); refresh(); });
  $('#isolate').addEventListener('click', () => { model.isolate(2); refresh(); });
  $('#restore').addEventListener('click', () => { model.restore(); refresh(); });
  $('#defaults').addEventListener('click', () => { scenKey = 'full'; base = {}; sel.value = 'full'; startModel(0); });
}
