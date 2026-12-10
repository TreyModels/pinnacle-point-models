/* One worker thread: receives a run spec, runs the model, sends back one result row. */
const { parentPort } = require('worker_threads');
const path = require('path');
const { ABM } = require(path.join(__dirname, '..', 'src', 'model.js'));

function runSpec(spec) {
  const t0 = Date.now();
  const m = new ABM(Object.assign({}, spec.params, { seed: spec.seed }));
  m.schedule = (spec.schedule || []).map(e => Object.assign({}, e));
  const out = {};
  const points = (spec.measure || [{ t: spec.years, tag: 'end' }]).slice().sort((a, b) => a.t - b.t);
  const cw = spec.calWindow; // optional [start, end]: demographic counters are reset at start and read at end
  const avg = {}; let nAvg = 0;
  const events = points.map(p => ({ t: p.t, kind: 'measure', p }));
  if (cw) { events.push({ t: cw[0], kind: 'calStart' }); for (let t = cw[0] + 100; t <= cw[1]; t += 100) events.push({ t, kind: 'calSample' }); }
  events.sort((a, b) => a.t - b.t || (a.kind === 'calStart' ? -1 : 1));
  for (const ev of events) {
    if (ev.t > m.t) m.run(ev.t - m.t);
    if (ev.kind === 'calStart') m.resetCal();
    else if (ev.kind === 'calSample') {
      const r = m.metrics5();
      for (const k of ['N', 'bandsOccupied', 'medianBandSize']) avg[k] = (avg[k] || 0) + r.cal[k];
      avg.skill = (avg.skill || 0) + r.all.skill; nAvg++;
    } else out[ev.p.tag] = m.metrics5();
  }
  if (cw && nAvg) { const c = m.metrics5().cal; for (const k in avg) avg[k] /= nAvg; out.calibration = Object.assign({}, c, avg); }
  return { id: spec.id, cell: spec.cell, rep: spec.rep, seed: spec.seed, years: m.t, secs: (Date.now() - t0) / 1000, out };
}

parentPort.on('message', spec => {
  let row;
  try { row = runSpec(spec); } catch (e) { row = { id: spec.id, cell: spec.cell, rep: spec.rep, seed: spec.seed, error: String(e && e.stack || e) }; }
  parentPort.postMessage(row);
});
