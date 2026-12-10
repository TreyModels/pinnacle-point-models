/* ---------- experiments ---------- */
const SER_CV = ['--s1', '--s2', '--s3'];
let busy = false;
const pool = {
  mode: 'init', ws: [],
  init() {
    if (this.mode !== 'init') return;
    try {
      const src = document.getElementById('abm-model').textContent +
        '\nself.onmessage=function(e){var d=e.data;var g=ABM_makeJob(d.spec);var r,last=0;while(!(r=g.next()).done){if(r.value-last>0.08){last=r.value;self.postMessage({id:d.id,p:r.value});}}self.postMessage({id:d.id,result:r.value});};';
      this.url = URL.createObjectURL(new Blob([src], { type: 'text/javascript' }));
      const n = Math.max(1, Math.min(6, (navigator.hardwareConcurrency || 2) - 1));
      for (let i = 0; i < n; i++) this.ws.push(new Worker(this.url));
      this.mode = 'worker';
    } catch (e) { this.mode = 'main'; this.ws = []; }
    this.info();
  },
  info() { $('#poolinfo').textContent = this.mode === 'worker' ? `${this.ws.length} background ${this.ws.length === 1 ? 'worker' : 'workers'}` : 'running on the main thread'; },
  async run(specs, onProg) {
    this.init();
    if (this.mode === 'worker') {
      try { return await this.runWorkers(specs, onProg); }
      catch (e) { this.mode = 'main'; this.ws.forEach(w => w.terminate()); this.ws = []; this.info(); }
    }
    return this.runMain(specs, onProg);
  },
  runWorkers(specs, onProg) {
    const n = specs.length, results = new Array(n), prog = new Array(n).fill(0); let next = 0, done = 0;
    return new Promise((resolve, reject) => {
      const report = () => onProg && onProg(prog.reduce((a, b) => a + b, 0) / n);
      const send = (w) => { if (next >= n) return; const id = next++; w.postMessage({ id, spec: specs[id] }); };
      let got = false;
      const guard = setTimeout(() => { if (!got) reject(new Error('worker timeout')); }, 8000);
      this.ws.forEach(w => {
        w.onerror = (e) => { clearTimeout(guard); reject(e); };
        w.onmessage = (e) => {
          got = true; const d = e.data;
          if (d.p != null) { prog[d.id] = d.p; report(); }
          else { results[d.id] = d.result; prog[d.id] = 1; done++; report(); if (done === n) resolve(results); else send(w); }
        };
        send(w);
      });
    });
  },
  async runMain(specs, onProg) {
    const results = [];
    for (let i = 0; i < specs.length; i++) {
      const g = ABM_makeJob(specs[i]); let r, t0 = performance.now();
      while (!(r = g.next()).done) {
        if (performance.now() - t0 > 30) { onProg && onProg((i + r.value) / specs.length); await new Promise(res => setTimeout(res, 0)); t0 = performance.now(); }
      }
      results.push(r.value); onProg && onProg((i + 1) / specs.length);
    }
    return results;
  }
};

function baseParams() {
  if ($('#useLive').checked && model) { const p = Object.assign({}, model.P); delete p.seed; return p; }
  return Object.assign({}, DEF);
}
function expSettings() { return { ticks: Math.max(300, Math.min(6000, +$('#xTicks').value || 1500)), reps: Math.max(1, Math.min(8, Math.round(+$('#xReps').value || 3))) }; }

function tableHTML(head, rows) {
  return `<div class="scroll"><table class="dt"><thead><tr>${head.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.map(r => `<tr>${r.map(c => `<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`;
}
const pm = (m, s, d) => `${RCX.f(m, d)} ± ${RCX.f(s, d)}`;

function renderSweep(exp, data, host, metrics) {
  const res = host.querySelector('.res'); res.innerHTML = '';
  for (const k of metrics) {
    const M = RCX.M[k];
    const card = el('div', { class: 'card' }); card.appendChild(el('h3', null, M.label));
    const series = data.map((S, i) => {
      const mean = S.stat[k].mean, sev = S.stat[k].se;
      return { x: exp.xMetric ? S.stat[exp.xMetric].mean : S.xs, y: mean, lo: mean.map((v, j) => v == null ? null : v - sev[j]), hi: mean.map((v, j) => v == null ? null : v + sev[j]), se: sev, name: S.name, cv: SER_CV[i % 3], short: S.name };
    });
    if (series.length > 1) card.appendChild(el('div', { class: 'leg', style: 'margin-top:4px' })).innerHTML = legendHTML(series);
    const box = el('div', { class: 'chartbox' }); card.appendChild(box); res.appendChild(card);
    const ch = new Chart(box, { height: 190, markers: true, xName: exp.xLabel, xLabel: '', yMin: k === 'cap' ? 0 : 0, yMax: k === 'cap' ? 1 : null, fmtY: (v) => RCX.f(v, M.d > 1 ? (Math.abs(v) >= 100 ? 0 : 1) : 2), fmtX: (v) => fmt(v), label: M.label + ' by ' + exp.xLabel, xTicks: 5 });
    ch.set(series, []);
  }
  const rows = []; const head = [exp.xLabel]; data.forEach(S => metrics.forEach(k => head.push(`${data.length > 1 ? S.name + ': ' : ''}${RCX.M[k].label}`)));
  data[0].xs.forEach((x, xi) => { const r = [fmt(x)]; data.forEach(S => metrics.forEach(k => r.push(pm(S.stat[k].mean[xi], S.stat[k].se[xi], RCX.M[k].d)))); rows.push(r); });
  return tableHTML(head, rows);
}
function renderRamp(exp, data, host) {
  const res = host.querySelector('.res'); res.innerHTML = '';
  for (const k of exp.metrics) {
    const M = RCX.M[k], st = data.stat[k];
    const card = el('div', { class: 'card' }); card.appendChild(el('h3', null, M.label));
    const mk = (b, name, cv) => ({ x: data.xs, y: b.mean, lo: b.mean.map((v, j) => v - b.se[j]), hi: b.mean.map((v, j) => v + b.se[j]), se: b.se, name, cv });
    const series = [mk(st.up, 'Group size rising', '--s1'), mk(st.down, 'Group size falling', '--s2')];
    card.appendChild(el('div', { class: 'leg', style: 'margin-top:4px' })).innerHTML = legendHTML(series);
    const box = el('div', { class: 'chartbox' }); card.appendChild(box); res.appendChild(card);
    new Chart(box, { height: 190, markers: true, xName: exp.xLabel, fmtY: (v) => RCX.f(v, M.d > 1 ? (Math.abs(v) >= 100 ? 0 : 1) : 2), fmtX: (v) => fmt(v), label: M.label + ' on the rising and falling branches' }).set(series, []);
  }
  const rows = data.xs.map((x, i) => [fmt(x)].concat(exp.metrics.flatMap(k => [pm(data.stat[k].up.mean[i], data.stat[k].up.se[i], RCX.M[k].d), pm(data.stat[k].down.mean[i], data.stat[k].down.se[i], RCX.M[k].d)])));
  const head = [exp.xLabel].concat(exp.metrics.flatMap(k => [RCX.M[k].label + ' rising', RCX.M[k].label + ' falling']));
  return tableHTML(head, rows);
}
function renderGrid(exp, data, host) {
  const res = host.querySelector('.res'); res.innerHTML = '';
  const c = data.cells; const mx = Math.max(...c.skill.map(x => x.mean), 0.01);
  const cell = (i) => `<div class="gcell"><div class="n">Skill capital</div><div class="v">${RCX.f(c.skill[i].mean)} <span style="font-size:12px;color:var(--muted)">± ${RCX.f(c.skill[i].se)}</span></div><div class="b"><i style="width:${Math.max(2, 100 * c.skill[i].mean / mx)}%"></i></div><div class="n" style="margin-top:6px">Depth ${RCX.f(c.depth[i].mean, 1)} · People ${RCX.f(c.N[i].mean, 0)}</div></div>`;
  const g = el('div', { class: 'grid22' });
  g.innerHTML = `<span></span><span class="ghead">Capture low</span><span class="ghead">Capture high</span><span class="ghead">Release low</span>${cell(0)}${cell(1)}<span class="ghead">Release high</span>${cell(2)}${cell(3)}`;
  res.appendChild(g);
  const names = ['Neither', 'Capture only', 'Release only', 'Both'];
  return tableHTML(['Setting', 'Skill capital', 'Depth', 'People'], names.map((n, i) => [n, pm(c.skill[i].mean, c.skill[i].se), pm(c.depth[i].mean, c.depth[i].se, 1), pm(c.N[i].mean, c.N[i].se, 0)]));
}

function buildExpCards() {
  const host = $('#exps');
  for (const exp of RCX.EXPS) {
    const card = el('div', { class: 'exp', id: 'exp-' + exp.id });
    card.innerHTML = `<div class="row1"><div><h2>${exp.title}<span class="sub-tag">${exp.ref}${exp.sub ? ', subsidiary' : ''}</span></h2></div><button class="btn primary run">Run</button></div>` +
      `<p class="claim">${exp.claim}</p><p class="design">${exp.design}</p><div class="bar" hidden><i></i></div><div class="out" hidden><div class="res"></div><div class="verdict"></div><details class="data"><summary>Show the numbers</summary><div class="tbl"></div></details></div>`;
    host.appendChild(card);
    card.querySelector('.run').addEventListener('click', () => runExp(exp));
  }
  // custom sweep
  const c = el('div', { class: 'exp', id: 'exp-custom' });
  const opts = PARAMS.filter(p => !p.reset).map(p => `<option value="${p.k}">${p.label}</option>`).join('');
  const mets = Object.keys(RCX.M).map(k => `<option value="${k}">${RCX.M[k].label}</option>`).join('');
  c.innerHTML = `<div class="row1"><div><h2>Your own sweep</h2></div><button class="btn primary run">Run</button></div><p class="claim">Vary one parameter across a range and read off one outcome. Optionally split into two lines by a second parameter.</p>` +
    `<div class="custom"><label class="field">Parameter<select id="cu-p">${opts}</select></label><label class="field">From<input type="number" id="cu-a" step="any" style="width:80px"></label><label class="field">To<input type="number" id="cu-b" step="any" style="width:80px"></label><label class="field">Points<input type="number" id="cu-n" value="7" min="3" max="15" style="width:64px"></label><label class="field">Outcome<select id="cu-m">${mets}</select></label>` +
    `<label class="field">Split by<select id="cu-s"><option value="">Nothing</option>${opts}</select></label><label class="field">Line A<input type="number" id="cu-sa" step="any" style="width:80px"></label><label class="field">Line B<input type="number" id="cu-sb" step="any" style="width:80px"></label></div>` +
    `<div class="bar" hidden><i></i></div><div class="out" hidden><div class="res"></div><details class="data" open><summary>The numbers</summary><div class="tbl"></div></details></div>`;
  host.appendChild(c);
  const setRange = () => { const p = PMAP[$('#cu-p').value]; $('#cu-a').value = p.min; $('#cu-b').value = p.max; };
  const setSplit = () => { const p = PMAP[$('#cu-s').value]; if (p) { $('#cu-sa').value = p.min; $('#cu-sb').value = p.max; } else { $('#cu-sa').value = ''; $('#cu-sb').value = ''; } $('#cu-sa').disabled = $('#cu-sb').disabled = !p; };
  $('#cu-p').addEventListener('change', setRange); $('#cu-s').addEventListener('change', setSplit);
  $('#cu-p').value = 'coop'; setRange(); setSplit(); $('#cu-m').value = 'skill';
  c.querySelector('.run').addEventListener('click', runCustom);
}

function setBusy(b) { busy = b; $$('#pane-exp .run, #runAll').forEach(x => x.disabled = b); }
async function runExp(exp) {
  if (busy) return; setBusy(true);
  const card = $('#exp-' + exp.id), bar = card.querySelector('.bar'), fill = bar.firstElementChild, out = card.querySelector('.out');
  bar.hidden = false; fill.style.width = '0%';
  try {
    const { ticks, reps } = expSettings();
    const { specs, meta } = RCX.buildSpecs(exp, baseParams(), ticks, reps);
    const results = await pool.run(specs, (p) => { fill.style.width = Math.round(p * 100) + '%'; });
    const data = RCX.aggregate(exp, meta, results);
    out.hidden = false;
    let tbl;
    if (exp.kind === 'sweep') tbl = renderSweep(exp, data, card, exp.metrics);
    else if (exp.kind === 'ramp') tbl = renderRamp(exp, data, card);
    else tbl = renderGrid(exp, data, card);
    card.querySelector('.tbl').innerHTML = tbl;
    const v = RCX.verdict(exp, data);
    const vb = card.querySelector('.verdict'); vb.className = 'verdict ' + v.cls; vb.innerHTML = `<b>${v.head}</b>${v.text}`;
  } catch (e) {
    out.hidden = false; card.querySelector('.res').innerHTML = ''; const vb = card.querySelector('.verdict'); vb.className = 'verdict no'; vb.innerHTML = '<b>The run failed.</b>' + String(e && e.message || e);
  }
  bar.hidden = true; setBusy(false);
}
async function runCustom() {
  if (busy) return; setBusy(true);
  const card = $('#exp-custom'), bar = card.querySelector('.bar'), fill = bar.firstElementChild, out = card.querySelector('.out');
  bar.hidden = false; fill.style.width = '0%';
  try {
    const { ticks, reps } = expSettings();
    const key = $('#cu-p').value, a = +$('#cu-a').value, b = +$('#cu-b').value, n = Math.max(3, Math.min(15, Math.round(+$('#cu-n').value || 7)));
    const metric = $('#cu-m').value, sk = $('#cu-s').value;
    const p = PMAP[key];
    const xs = Array.from({ length: n }, (_, i) => +(a + (b - a) * i / (n - 1)).toFixed(4));
    const series = sk ? [{ name: `${PMAP[sk].label} ${$('#cu-sa').value}`, over: { [sk]: +$('#cu-sa').value } }, { name: `${PMAP[sk].label} ${$('#cu-sb').value}`, over: { [sk]: +$('#cu-sb').value } }] : [{ name: 'All runs', over: {} }];
    const exp = { id: 'custom', kind: 'sweep', title: 'Your own sweep', x: key, xLabel: p.label, values: xs, series, metrics: [metric] };
    const { specs, meta } = RCX.buildSpecs(exp, baseParams(), ticks, reps);
    const results = await pool.run(specs, (q) => { fill.style.width = Math.round(q * 100) + '%'; });
    const data = RCX.aggregate(exp, meta, results);
    out.hidden = false;
    card.querySelector('.tbl').innerHTML = renderSweep(exp, data, card, [metric]);
  } catch (e) { out.hidden = false; card.querySelector('.res').innerHTML = '<p>The run failed: ' + String(e && e.message || e) + '</p>'; }
  bar.hidden = true; setBusy(false);
}
async function runAll() { for (const exp of RCX.EXPS) await runExp(exp); }
