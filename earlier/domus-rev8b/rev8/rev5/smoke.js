/* Step 3. Smoke test: runs a small world with every rev5 mechanism switched on and checks that the bookkeeping is consistent.
   Takes under a minute. Expected last line: SMOKE TEST PASS */
const path = require('path');
const { ABM } = require(path.join(__dirname, '..', 'src', 'model.js'));
let fails = 0;
const check = (cond, msg) => { console.log((cond ? 'ok    ' : 'FAIL  ') + msg); if (!cond) fails++; };
const m = new ABM({ world: 1, gridW: 6, gridH: 6, maxP: 30000, firstBirthLink: 1, fbGap: 0, redisc: 1, herit: 1, fertBeta: 0.2,
  dispersal: 0.3, poorRichness: 1.3, K0: 60, seed: 5 });
const region = [30, 31, 32, 33, 34, 35];
m.schedule = [
  { t: 150, originStart: true },
  { t: 150, bands: 'coast', bandSet: { wfLow: 1.8 } },
  { t: 300, bands: region, bandSet: { iso: 1, ov: { devShare: 0.9, coop: 0.9 } } },
  { t: 300, bands: region, snapshot: 'region' },
  { t: 400, bands: 'coast', bandSet: { wfLow: 1 } },
];
m.run(600);
const r = m.metrics5();
check(r.cal.N > 0, `population alive (N = ${r.cal.N})`);
let cross = 0; for (const b of m.bands) for (const j of b.active) if (m.bands[j].iso !== b.iso) cross++;
check(cross === 0, 'no active tie crosses the isolation boundary');
let bad = 0;
for (const p of m.live) { let s = 0; for (const b of m.bands) s += m.bandCount[b.idx * m.MX + p]; if (s !== m.pcar[p]) bad++; }
check(bad === 0, 'carrier counts add up across bands');
let bad2 = 0; for (const b of m.bands) for (const a of b.agents) { if (a.band !== b.idx) bad2++; for (const p of a.know) if (m.bandCount[b.idx * m.MX + p] <= 0) bad2++; }
check(bad2 === 0, 'every agent is in the right band and counted as a carrier');
check(m.bands.every(b => !b.coast || b.wfAdd === 0), 'windfall switched off again on schedule');
check(r.redisc && r.redisc.nLoss > 0 && r.redisc.regainedEver > 0, `rediscovery log works (losses ${r.redisc.nLoss}, came back ${(100 * r.redisc.regainedEver).toFixed(0)}%)`);
check(m.revived > 0, `reinvention happens (revived ${m.revived})`);
check(r.regions && r.regions.region && r.regions.region.n > 0, 'region snapshot recorded');
check(r.traits && r.traits.meanWindow > 8 && r.traits.meanWindow < 30, `heritable childhood length in range (${r.traits.meanWindow.toFixed(2)})`);
check(r.sinceOriginStart && r.sinceOriginStart.practicesMade > 0, 'origin tracking works');
check(r.cal.ageFirstBirth >= 15, `first births not before 15 (mean ${r.cal.ageFirstBirth.toFixed(1)})`);
console.log(fails ? `SMOKE TEST FAIL (${fails} checks failed)` : 'SMOKE TEST PASS');
process.exit(fails ? 1 : 0);
