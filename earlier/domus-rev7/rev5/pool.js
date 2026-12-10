/* Runs a list of specs on all cores, appends one JSON line per finished run, and skips runs already in the file (resume). */
const { Worker } = require('worker_threads');
const fs = require('fs'), os = require('os'), path = require('path');
const { execFileSync } = require('child_process');

function readDone(file) {
  const done = new Map();
  if (!fs.existsSync(file)) return done;
  for (const line of fs.readFileSync(file, 'utf8').split('\n')) {
    if (!line.trim()) continue;
    try { const r = JSON.parse(line); if (!r.error) done.set(r.id, r); } catch (e) { /* a half-written last line from an interrupted run is ignored */ }
  }
  return done;
}

function runPool(file, specs, opts = {}) {
  const nW = Math.max(1, +(process.env.WORKERS || opts.workers || Math.max(1, os.cpus().length - 1)));
  const done = readDone(file);
  // ENGINE=rust: hand the todo specs to the Rust engine (a drop-in for worker.js), then read rows back.
  if (process.env.ENGINE === 'rust') {
    const todo = specs.filter(s => !done.has(s.id));
    console.log(`${path.basename(file)}: ${specs.length} runs in total, ${done.size} already done, ${todo.length} to run, via abm-rs`);
    if (todo.length) {
      const tmp = path.join(os.tmpdir(), `abm-rs-specs-${process.pid}.jsonl`);
      fs.writeFileSync(tmp, todo.map(s => JSON.stringify(s)).join('\n') + '\n');
      const bin = path.join(__dirname, '..', 'engine', 'target', 'release', 'abm-rs');
      try {
        execFileSync(bin, ['--specs', tmp, '--out', file, '--threads', String(nW)], { stdio: 'inherit' });
      } finally {
        try { fs.unlinkSync(tmp); } catch (e) {}
      }
    }
    return Promise.resolve([...readDone(file).values()]);
  }
  const todo = specs.filter(s => !done.has(s.id));
  console.log(`${path.basename(file)}: ${specs.length} runs in total, ${done.size} already done, ${todo.length} to run, on ${nW} workers`);
  if (!todo.length) return Promise.resolve([...done.values()]);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const fd = fs.openSync(file, 'a');
  const t0 = Date.now();
  let next = 0, finished = 0, errors = 0;
  return new Promise(resolve => {
    const workers = [];
    let alive = nW;
    for (let i = 0; i < nW; i++) {
      const w = new Worker(path.join(__dirname, 'worker.js'));
      workers.push(w);
      w.on('message', row => {
        if (row.error) { errors++; console.log(`ERROR in run ${row.id}:\n${row.error}`); }
        else { fs.writeSync(fd, JSON.stringify(row) + '\n'); done.set(row.id, row); }
        finished++;
        if (finished % Math.max(1, Math.floor(todo.length / 50)) === 0 || finished === todo.length) {
          const el = (Date.now() - t0) / 1000, eta = el / finished * (todo.length - finished);
          console.log(`  ${finished}/${todo.length} done, ${errors} errors, elapsed ${(el / 60).toFixed(1)} min, about ${(eta / 60).toFixed(1)} min left`);
        }
        if (next < todo.length) w.postMessage(todo[next++]); else w.terminate();
      });
      w.on('error', e => { errors++; console.log('WORKER CRASH', e); });
      w.on('exit', () => { alive--; if (alive === 0) { fs.closeSync(fd); if (errors) console.log(`FINISHED WITH ${errors} ERRORS. Rerun the same command to retry them.`); resolve([...done.values()]); } });
      if (next < todo.length) w.postMessage(todo[next++]); else w.terminate();
    }
  });
}
module.exports = { runPool, readDone };
