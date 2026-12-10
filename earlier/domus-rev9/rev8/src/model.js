/* Release and Capture ABM core. Runs in Node and in the browser. */
(function (root) {
'use strict';

const MAXP = 24000;     // max practices ever created in one run
const NREG = 3;         // climate regimes
const KINDS = ['subsistence', 'storage', 'network', 'teaching'];

const DEFAULTS = {
  seed: 1,
  nBands: 12,
  refugiaShare: 0.25, refugiaRichness: 1.8, poorRichness: 0.9,
  K0: 45, y0: 1.5,
  climateVar: 0.5,
  // release levers
  coop: 0.6,          // cooperative provisioning: share of surplus that can be pooled for others' young
  devShare: 0.6,      // share of pooled surplus sent to development rather than births
  window: 16,         // years of dependency before independent production
  explore: 0.3,       // share of adolescent slack spent on exploration
  maint: 0.6,         // upkeep: how far catching up on the band's common repertoire crowds out exploring (0 = never)
  adultExplore: 0.05, // adult exploration time as fraction of Lmax
  adultLearn: 0.04,   // adult learning time as fraction of Lmax
  cLit: 0,            // learning units required to install trace-reading capacity (0 = free/off)
  Lmax: 10,
  // capture levers
  teach: 0.2, fidelity: 0.75, reach: 0.25, neighbor: 0.35, storage: 0.03, decay: 0.03,
  traceUse: 0.7,      // how usable a stored trace is for a learner, relative to a living carrier (old fixed value was about 0.4)
  // rival-account mechanisms, switched off at defaults
  cog: 1,             // global cognitive multiplier
  gEffect: 1,         // inherited individual g has effect only when g differs from 1
  gSelect: 0,         // individual-fertility weighting is enabled only in the g-selection experiment
  sigRet: 0, sigMid: 32, sigWidth: 1.5,
  costScale: 1,
  // fire
  fireCook: 0, fireSocial: 0,
  // feedback and innovation
  infraGain: 1, innov: 1, recomb: 0.6, conform: 0.5, payoff: 1.5,
  accom: 0,
  // demography and economy
  mig: 0.03, fission: 70,
  jw: 0.45, G: 1.5, B0: 2.5, cb: 6, f0: 0.05, fmax: 0.25, poolBase: 0.25,
  // ---- revision 5 switches. All are off/neutral at these defaults, so rev4 output is reproduced exactly. ----
  maxP: 24000,        // capacity for practices ever created in one run (raise for big or long runs)
  world: 0,           // 0 = rev4 layout (nBands bands, 3 near + 3 random ties, fixed refugia); 1 = grid world
  gridW: 10, gridH: 10, // grid world size in band slots; row 0 is the coast
  nLong: 3,           // grid world: random long ties per band
  tieDecay: 3,        // grid world: long ties are drawn with probability proportional to exp(-distance / tieDecay), distance in slots
  initPerBand: 16,    // agents per band at start
  firstBirthLink: 0,  // 1 = a woman cannot give birth before max(15, w + fbGap)
  fbGap: 2,
  dispersal: 0,       // share of a hungry band that leaves after 5 straight years with food ratio below 0.8
  redisc: 0,          // 1 = rediscovery mechanics on (lost practices can be reinvented; losses and regains are logged)
  pdRho: 0.5,         // correlation between log learning cost and log discovery difficulty
  pdK: 0.5,           // reinvention: chance per exploration success = min(1, pdK * 5 / pd) for an eligible lost practice
  herit: 0,           // 1 = dependency window w and exploring share xs are inherited from the mother with mutation
  wMut: 0.5, xsMut: 0.03,
  fertBeta: 0,        // with herit = 1: fertility multiplied by max(0, 1 + fertBeta * (own productivity / band mean - 1))
  hazChild: 1,        // multiplier on background mortality before age 15 (demographic calibration)
  regimePeriod: 0,    // > 0: climate regime switches with probability 1 / regimePeriod per year (0 = rev4 rule)
  // ---- revision 6 switches. Off/neutral at these defaults, so rev5 output is reproduced exactly. ----
  novelRegimes: 0,    // 1 = every regime switch creates a brand-new regime (old tags stay obsolete forever); 0 = rev5 rule, 3 recurring regimes
  xBand: 1,           // multiplier on learning from other bands (source quality q = 2): 0.7 in learn(), 0.6 in pickTarget()
  // ---- revision 7 switches (exploratory). Off/neutral at these defaults, so rev6 output is reproduced exactly. ----
  pfInfert: 0,        // postpartum infertility: years after a birth before the next birth is possible (0 = none)
  mobCost: 0,         // food-production loss of a mobile (unsettled) band, 0..1 (follow-the-herds cost: carrying dependants, travel)
  wfDuty: 1,          // rev8: share of the year the shellfish windfall is reachable (tides, season); scales windfall food and the settlement index
  wfNoStore: 0,       // rev8: share of windfall surplus that spoils or cannot be hoarded (excluded from storable/divertable surplus)
  sedThresh: 0,       // a band is settled when its smoothed food abundance index (richness + low-skill windfall) is at least this
  sedStore: 1,        // multiplier on the chance that a settled band deposits a trace in storage (reoccupied sites, persistent material)
  adultTime: 0,       // surplus buys adult learning/exploring time: adult times x (1 + adultTime x surplus share of need)
  tide: 0,            // rev9: 1 = the windfall needs taught tide/season knowledge, a ladder of 4 rungs (0 daily timing only; 1 lunar; 2 seasonal; 3 site and hazard)
  tideBlind: 0.25,    // rev9: share of the windfall a rung-0 person (daily low-tide timing only) can harvest
  tideCum: [0, 0.5, 0.8, 1], // rev9: cumulative share of the remaining windfall unlocked at each rung
  tideTeachY: [1, 2, 5], // rev9: years beside a keeper (rung >= target) to be taught rung 1, 2, 3 (before the encoding cost)
  tideFindP: [0.3, 0.1, 0.025], // rev9: yearly chance of working out rung 1, 2, 3 alone, once the rung below is held (and 1 - opacity applies)
  opacity: 0,         // rev9: 0 = the rule can be read off by anyone watching; 1 = encoded in ritual and symbol, opaque to outsiders
  codeCost: 0,        // rev9: encoding makes teaching slower: teaching years x (1 + codeCost x opacity)
  tideSeed: 3,        // rev9: adults of one lineage in one coast band who hold rung 3 when the windfall starts
  hoard: 0,           // rev9: opportunity hoarding: share by which teaching of rungs 2 and 3 to non-kin is withheld, if the teacher can tell they are outsiders
  emulate: 0,         // rev9: yearly chance of picking a rung up by watching, x share of the band that holds it x (1 - opacity)^rung
  tideTake: 0,        // rev9: share of dependent (below rung 3) windfall withheld by keepers as a debt (moka-style)
  debtLag: 8,         // rev9: years before the withheld food comes back to the band pool
  moka: 0.3,          // rev9: increment on the repayment
  tideKeep: 0,        // rev9: share of each repayment the keeper lineage keeps as prestige
  initAge: 14,        // rev9: age at which kin of keepers receive the visible mark (needs markers = 1)
  forge: 0,           // rev9: yearly chance (age 14-19) an outsider teen gets a mark anyway
  markDur: 0,         // rev9: 0 = cheap paint, 1 = permanent marking; forge chance x (1 - markDur)
  markRecall: 0,      // rev9: the mark carries the code: where no keeper is left, marked adults can re-teach lost rungs at this yearly chance per teen (x min(1, marked adults / 10))
  lcTrack: 0,         // rev8: 1 = follow every 25th agent from birth; at age 45 record distinct people met (band mates; band mates plus members of tied bands)
  linN: 0,            // rev8: founder lineages (ancestries) per band; 0 = off. A child inherits its mother's lineage, so lineages follow women between bands
  tilt: 0,            // rev8: how strongly a lineage's rank tilts the share of juvenile provisioning (0 = equal; weights exp(tilt x rank), band mean held at 1)
  kinRank: 0,         // rev8: 0 = rank follows the skills a lineage's adults carry (earned); 1 = rank follows the lineage's accumulated past advantage (inherited)
  eliteTake: 0,       // rev8: share of surplus taken out of the pool each year by rank (a cost of hierarchy; nobody is fed by it)
  closure: 0,         // rev8: chance per year that a tie from a non-coast band into a coast band is refused (coast closed to outsiders, open outward)
  dunbar: 150,        // rev8: number of people one can know personally; contacts beyond it are strangers
  strangerPen: 0,     // rev8: without markers, chance a tie is unusable per year x the share of the potential network that is strangers
  markers: 0,         // rev8: 1 = durable identity markers (ochre, ornaments) remove the stranger penalty, at a production cost
  markerCost: 0.03,   // rev8: share of band production spent on markers when markers = 1
  teenMul: 1          // multiplier on the innovation rate of adolescents (age 12 to the end of the dependency window)
};

function mulberry32(a) {
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let t = Math.imul(a ^ a >>> 15, 1 | a);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
const clamp = (x, a, b) => x < a ? a : x > b ? b : x;

function baseHazard(a) {
  if (a < 1) return 0.12;
  if (a < 5) return 0.03;
  if (a < 15) return 0.008;
  if (a < 40) return 0.01;
  if (a < 60) return 0.01 + 0.0025 * (a - 40);
  return 0.06 + 0.01 * (a - 60);
}

class ABM {
  constructor(params) {
    this.P = Object.assign({}, DEFAULTS, params || {});
    this.reset();
  }

  reset() {
    const P = this.P;
    this.rng = mulberry32(P.seed >>> 0);
    this.t = 0;
    this.nextAgentId = 1;
    this.nB = P.world === 1 ? P.gridW * P.gridH : P.nBands;
    const nB = this.nB, rng = this.rng;
    // practices
    this.MX = P.maxP || MAXP;
    this.pc = new Float32Array(this.MX); this.pb = new Float32Array(this.MX);
    this.pkind = new Uint8Array(this.MX); this.ptag = new Int16Array(this.MX); // Int16: novelRegimes pushes regime past 127
    this.pmat = new Float32Array(this.MX);
    this.pp1 = new Int32Array(this.MX).fill(-1); this.pp2 = new Int32Array(this.MX).fill(-1);
    this.pdepth = new Uint8Array(this.MX); this.pbirth = new Int32Array(this.MX);
    this.pext = new Int32Array(this.MX).fill(-1); this.porigDead = new Int32Array(this.MX).fill(-1);
    this.pcar = new Int32Array(this.MX);
    this.effv = new Float32Array(this.MX);
    this.mark = new Int32Array(this.MX); this.stamp = 0;
    this.bandCount = new Int16Array(nB * this.MX);
    this.stock = new Float32Array(nB * this.MX);
    this.qual = new Uint8Array(nB * this.MX);
    this.nextP = 0;
    this.live = [];
    this.totalInnov = 0; this.totalExt = 0;
    this.innovByClass = [0, 0, 0]; // decayed counts: children, adolescents, adults
    this.regime = 0; this.regimeCount = 0; this.cl = 0;
    this.windowPop = P.window; this.fidPop = P.fidelity;
    this.events = []; this.schedule = []; this.full = false;
    this.regionSlots = null; // rev6 Phase 2: set by an isoRegion schedule event
    this.preCrash = null;
    this.series = { t: [], N: [], C: [], Ccar: [], Cst: [], cx: [], depth: [], cap: [], dcc: [], dpl: [], slack: [], mult: [], skill: [], budget: [], adolPop: [], inn: [], ext: [], red: [], adol: [], rep: [], phi: [], links: [], tau: [], sig: [], rho: [] };
    this.r8 = { closed: 0, strangerDrops: 0 };
    this.lcRec = [];
    this.r9 = { seedT: -1, seedLin: null, lost: 0, t50: -1, withheld: 0, returned: 0, kept: 0, fame: new Map(), series: [], forged: 0, taught: [0, 0, 0], watched: [0, 0, 0], found: [0, 0, 0], recalled: 0 };
    this.tideSeeded = 0;
    this.innRate = 0; this.extRate = 0; this.dccEma = 0; this.capture = 0; this.captureN = 0;
    // bands
    this.rng2 = mulberry32(((P.seed >>> 0) ^ 0x9E3779B9) >>> 0); // second stream: every rev5 draw uses it, so rev4 draws are untouched
    this.bands = [];
    if (P.world === 1) this.buildGrid(); else {
      const cols = Math.ceil(Math.sqrt(nB * 1.3));
      const rows = Math.ceil(nB / cols);
      this.bands = [];
      const nRef = Math.max(1, Math.round(P.refugiaShare * nB));
      const refIdx = new Set();
      while (refIdx.size < nRef) refIdx.add(Math.floor(rng() * nB));
      for (let i = 0; i < nB; i++) {
        const c = i % cols, r = Math.floor(i / cols);
        const b = {
          idx: i,
          x: (c + 0.5 + (rng() - 0.5) * 0.5) / cols,
          y: (r + 0.5 + (rng() - 0.5) * 0.5) / rows,
          refugium: refIdx.has(i),
          rich: refIdx.has(i) ? P.refugiaRichness : P.poorRichness * (0.85 + 0.3 * rng()),
          open: true, agents: [], loc: 0, s: 0.3, phi: 1,
          idxSto: 0, idxNet: 0, idxTch: 0, tauEff: 0, sigEff: 0, rhoEff: 0,
          ties: [], active: [], avail: [], mult: 1, skillB: 0, S: 0, F: 0, nd: 0, repN: 0
        };
        this.bands.push(b);
      }
      for (let i = 0; i < nB; i++) {
        const d = this.bands.map((o, j) => [j === i ? 9 : Math.hypot(o.x - this.bands[i].x, o.y - this.bands[i].y), j]).sort((a, b) => a[0] - b[0]);
        for (let k = 0; k < Math.min(3, nB - 1); k++) this.addTie(i, d[k][1], false);
        let added = 0, guard = 0;
        while (added < 3 && guard++ < 60 && nB > 5) {
          const j = Math.floor(rng() * nB);
          if (j !== i && !this.bands[i].ties.some(t => t.to === j)) { this.addTie(i, j, true); added++; }
        }
      }
    }
    this.initBandsRev5();

    // founders: four ape-grade traditions
    for (let k = 0; k < 4; k++) this.newPractice({ c: 3, b: 0.08, kind: 0, tag: -1, mat: 0.3, p1: -1, p2: -1, depth: 0, orig: null });
    for (const b of this.bands) {
      for (let k = 0; k < P.initPerBand; k++) this.spawn(b, Math.floor(rng() * 40), true);
    }
    this.refreshLive();
  }

  // ---- rev5: grid world. Row 0 is the coast. Short ties to the 4 neighbouring slots, plus nLong distance-decayed long ties.
  buildGrid() {
    const P = this.P, W = P.gridW, H = P.gridH, r2 = this.rng2;
    for (let i = 0; i < W * H; i++) {
      const c = i % W, r = Math.floor(i / W);
      this.bands.push({
        idx: i, gx: c, gy: r, x: (c + 0.5) / W, y: (r + 0.5) / H,
        refugium: false, coast: r === 0,
        rich: P.poorRichness * (0.85 + 0.3 * r2()),
        open: true, agents: [], loc: 0, s: 0.3, phi: 1,
        idxSto: 0, idxNet: 0, idxTch: 0, tauEff: 0, sigEff: 0, rhoEff: 0,
        ties: [], active: [], avail: [], mult: 1, skillB: 0, S: 0, F: 0, nd: 0, repN: 0
      });
    }
    for (const b of this.bands) {
      for (const [dx, dy] of [[1, 0], [0, 1]]) {
        const c = b.gx + dx, r = b.gy + dy;
        if (c < W && r < H) this.addTie(b.idx, r * W + c, false);
      }
    }
    for (const b of this.bands) {
      let added = 0, guard = 0;
      while (added < P.nLong && guard++ < 500) {
        const j = Math.floor(r2() * W * H);
        if (j === b.idx || b.ties.some(t => t.to === j)) continue;
        const o = this.bands[j], d = Math.hypot(o.gx - b.gx, o.gy - b.gy);
        if (r2() < Math.exp(-d / P.tieDecay)) { this.addTie(b.idx, j, true); added++; }
      }
    }
  }

  // ---- rev5: per-band and per-practice bookkeeping (no random draws here)
  initBandsRev5() {
    const MX = this.MX, nB = this.nB, P = this.P;
    for (const b of this.bands) {
      if (b.coast === undefined) b.coast = false;
      b.wfAdd = 0; b.wfMult = 1; b.hungry = 0; b.py = 0; b.iso = 0; b.ov = null; b.lost = null; b.rich0 = b.rich; b.nAdult = 0;
    }
    this.pOrig = new Int16Array(MX).fill(-1);
    this.pd = new Float32Array(MX);
    this.revived = 0;
    if (P.redisc) {
      this.bandHas = new Uint8Array(nB * MX);
      for (const b of this.bands) b.lost = new Set();
      this.lossLog = []; // rows: [band, practice, tLoss, aliveElsewhere, tRegain(-1), route(0 none,1 contact,2 reinvent,3 migrant,4 trace)]
      this.lossOpen = new Map(); // key band*MX+p -> index in lossLog
    }
    this.cal = { reached15: 0, died15: 0, fbSum: 0, fbN: 0, ibiSum: 0, ibiN: 0, tfrSum: 0, tfrN: 0,
      deathAge: new Int32Array(100), births: 0, momAgeSum: 0, N0: null };
  }

  // rev8: unequal provisioning of juveniles by lineage rank. Weights average 1 over juveniles, so total provisioning is conserved.
  rankWeights(b, ags) {
    const P = this.P; if (!b.linW) b.linW = new Map();
    const st = new Map();
    for (const a of ags) {
      let e = st.get(a.lin); if (!e) { e = { k: 0, n: 0, j: 0 }; st.set(a.lin, e); }
      if (a.age >= a.w && a.age < 55) { e.k += a.know.size; e.n++; } else if (a.age >= 5 && a.age < a.w) e.j++;
    }
    const lins = [...st.keys()];
    b.nLin = lins.length; b.swSd = 0;
    if (lins.length < 2) return null;
    for (const l of lins) if (!b.linW.has(l)) b.linW.set(l, 0.3 * this.gauss2());
    const z = arr => { const m = arr.reduce((x, y) => x + y, 0) / arr.length; const sd = Math.sqrt(arr.reduce((x, y) => x + (y - m) * (y - m), 0) / arr.length) || 1; return arr.map(v => (v - m) / sd); };
    const zp = z(lins.map(l => { const e = st.get(l); return e.n ? e.k / e.n : 0; }));
    const zw = z(lins.map(l => b.linW.get(l)));
    const om = new Map(); let tot = 0, nj = 0;
    lins.forEach((l, i) => { const w = Math.exp(P.tilt * ((1 - P.kinRank) * zp[i] + P.kinRank * zw[i])); om.set(l, w); const j = st.get(l).j; tot += w * j; nj += j; });
    if (!nj) return null;
    const mean = tot / nj, sw = new Map(); let v = 0;
    lins.forEach(l => { const w = om.get(l) / mean; sw.set(l, w); b.linW.set(l, 0.9 * b.linW.get(l) + 0.1 * (w - 1)); const j = st.get(l).j; v += j * (w - 1) * (w - 1); });
    b.swSd = Math.sqrt(v / nj);
    return sw;
  }


  // ---- rev9: tide and season knowledge as a taught ladder (rungs 0-3), hoarding, moka-style debt, marks given at the teen stage
  tideSeedCheck() {
    const P = this.P, R = this.r9, t = this.t, bands = this.bands;
    if (!this.tideSeeded) {
      let best = null;
      for (const b of bands) if (b.wfAdd > 0 && b.agents.length >= 10 && (!best || b.agents.length > best.agents.length)) best = b;
      if (!best) return;
      const ad = best.agents.filter(a => a.age >= 18 && a.age < 50);
      if (!ad.length) return;
      const lin = P.linN > 0 ? ad[Math.floor(this.rng2() * ad.length)].lin : null;
      let pool = P.linN > 0 ? ad.filter(a => a.lin === lin) : ad;
      if (pool.length < P.tideSeed) pool = ad;
      for (let i = 0; i < Math.min(P.tideSeed, pool.length); i++) { const a = pool[i]; a.tl = 3; if (P.markers) a.mark = 1; }
      best.tideLin = lin; best.hadTide = true; best.maxTide = 3; R.seedT = t; R.seedLin = lin; this.tideSeeded = 1;
    }
    if (t % 25 === 0) {
      let nk = 0, nkSeed = 0, ca = 0, ck = 0, ma = 0, withT = 0, lv = 0;
      for (const b of bands) { let has = false; for (const a of b.agents) { if (a.tl >= 2) { nk++; has = true; if (R.seedLin != null && a.lin === R.seedLin) nkSeed++; } if (b.coast && a.age >= 15) { ca++; if (a.tl >= 2) ck++; lv += a.tl; if (a.mark) ma++; } } if (has) withT++; }
      R.series.push([t, nk, nk ? nkSeed / nk : 0, ca ? ck / ca : 0, withT, ca ? ma / ca : 0, ca ? lv / ca : 0]);
      if (R.t50 < 0 && ca > 0 && ck / ca >= 0.5) R.t50 = t - R.seedT;
    }
  }
  tideStep(b, survivors, t) {
    const P = this.P, R = this.r9, rng = this.rng2;
    if (!this.tideSeeded || !b.coast) return;
    const keepers = survivors.filter(a => a.tl >= 2);
    const top = survivors.reduce((m, a) => Math.max(m, a.tl), 0);
    if (top >= (b.maxTide || 0)) b.maxTide = top;
    if (!keepers.length) { if (b.hadTide) { R.lost++; b.hadTide = false; } } else { b.hadTide = true; if (b.tideLin == null || !keepers.some(a => a.lin === b.tideLin)) b.tideLin = keepers[0].lin; }
    const kin = new Set(keepers.map(a => a.lin));
    let pot = b.agents.length; for (const tie of b.ties) pot += this.bands[tie.to].agents.length;
    const detect = P.markers ? 1 : Math.min(1, P.dunbar / Math.max(1, pot));
    const hoardEff = P.hoard * detect, nS = Math.max(1, survivors.length);
    const holdShare = [0, 1, 2, 3].map(k => survivors.filter(a => a.tl >= k).length / nS);
    const markedAd = survivors.filter(a => a.mark && a.age >= 20).length;
    for (const a of survivors) {
      if (P.markers && !a.mark && a.age >= P.initAge && a.age < 20) {
        if (kin.has(a.lin)) { if (a.age === P.initAge) a.mark = 1; }
        else if (P.forge > 0 && rng() < P.forge * (1 - P.markDur)) { a.mark = 1; R.forged++; }
      }
      if (a.tl >= 3 || a.age < 12 || a.age >= 26) continue;
      const k = a.tl + 1; // the rung this person could reach next
      const insider = kin.has(a.lin) || (P.markers && a.mark);
      const teacherHere = holdShare[k] > 0;
      let got = false;
      if (teacherHere) {
        const yrs = P.tideTeachY[k - 1] * (1 + P.codeCost * P.opacity), gate = (k >= 2 && !insider) ? 1 - hoardEff : 1;
        if (rng() < gate) { a.tprog++; if (a.tprog >= yrs) { a.tl = k; a.tprog = 0; R.taught[k - 1]++; got = true; } }
      } else if (P.markRecall > 0 && (b.maxTide || 0) >= k && markedAd > 0 && rng() < P.markRecall * Math.min(1, markedAd / 10)) { a.tl = k; a.tprog = 0; R.recalled++; got = true; }
      if (got) continue;
      if (rng() < P.tideFindP[k - 1] * (1 - P.opacity)) { a.tl = k; a.tprog = 0; R.found[k - 1]++; continue; }
      if (P.emulate > 0 && rng() < P.emulate * holdShare[k] * Math.pow(1 - P.opacity, k)) { a.tl = k; a.tprog = 0; R.watched[k - 1]++; }
    }
  }

  gauss2() {
    const r = this.rng2;
    return Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r());
  }

  addTie(i, j, isLong) {
    const A = this.bands[i], B = this.bands[j];
    if (!A.ties.some(t => t.to === j)) A.ties.push({ to: j, long: isLong });
    if (!B.ties.some(t => t.to === i)) B.ties.push({ to: i, long: isLong });
  }

  gauss() {
    const r = this.rng;
    return Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r());
  }

  spawn(b, age, founder, motherG, mother) {
    const rng = this.rng, P = this.P;
    const a = {
      id: this.nextAgentId++, age, sex: rng() < 0.5 ? 0 : 1, band: b.idx,
      w: clamp(Math.round(this.windowPop + this.gauss()), 8, 30),
      know: new Set(), target: -1, prog: 0, tcost: 0, orig: null, mult: 1,
      g: motherG == null ? 1 : motherG,
      litProg: 0, lit: P.cLit <= 0 ? 1 : 0,
      nb: 0, lastBirth: -1, lcm: !founder && age === 0, tl: 0, tprog: 0, mark: 0
    };
    // rev5 heritable traits: genotype wg (dependency window, years) and xsg (exploring share)
    if (P.herit) {
      if (mother && mother.wg != null) {
        a.wg = clamp(mother.wg + P.wMut * this.gauss2(), 8, 30);
        a.xsg = clamp(mother.xsg + P.xsMut * this.gauss2(), 0, 1);
        a.w = clamp(Math.round(a.wg), 8, 30);
      } else { a.wg = a.w; a.xsg = P.explore; }
    }
    if (P.linN > 0) a.lin = mother && mother.lin != null ? mother.lin : b.idx * 64 + Math.floor(this.rng2() * P.linN);
    if (founder && age >= 8) for (let p = 0; p < 4; p++) this.acquire(a, b, p, 0);
    b.agents.push(a);
    return a;
  }

  // route (rev5 logging only): 0 founder/new, 1 learned from a partner band (contact), 2 reinvented, 3 arrived with a migrant
  acquire(a, b, p, route) {
    if (a.know.has(p)) return;
    a.know.add(p);
    const k = b.idx * this.MX + p;
    if (this.bandHas && this.bandCount[k] === 0 && this.stock[k] < 0.3) this.noteRegain(b, p, route || 1);
    this.bandCount[k]++;
    this.pcar[p]++;
  }

  // rev5 rediscovery bookkeeping
  noteRegain(b, p, route) {
    const k = b.idx * this.MX + p;
    this.bandHas[k] = 1;
    const li = this.lossOpen.get(k);
    if (li === undefined) return;
    const row = this.lossLog[li];
    row[4] = this.t; row[5] = route;
    this.lossOpen.delete(k);
    this.lostDel(b, p);
  }
  noteLoss(b, p, aliveElsewhere) {
    const k = b.idx * this.MX + p;
    this.bandHas[k] = 0;
    if (this.lossOpen.has(k)) return;
    this.lossOpen.set(k, this.lossLog.length);
    this.lossLog.push([b.idx, p, this.t, aliveElsewhere ? 1 : 0, -1, 0]);
    this.lostAdd(b, p);
  }
  lostAdd(b, p) {
    if (!b.lostArr) { b.lostArr = []; b.lostIdx = new Map(); }
    if (b.lostIdx.has(p)) return;
    b.lostIdx.set(p, b.lostArr.length); b.lostArr.push(p);
  }
  lostDel(b, p) {
    if (!b.lostArr || !b.lostIdx.has(p)) return;
    const i = b.lostIdx.get(p), last = b.lostArr.pop();
    if (last !== p) { b.lostArr[i] = last; b.lostIdx.set(last, i); }
    b.lostIdx.delete(p);
  }

  newPractice(o) {
    if (this.nextP >= this.MX) { this.full = true; return -1; }
    const p = this.nextP++;
    this.pc[p] = o.c * this.P.costScale; this.pb[p] = o.b; this.pkind[p] = o.kind; this.ptag[p] = o.tag;
    this.pmat[p] = o.mat; this.pp1[p] = o.p1; this.pp2[p] = o.p2;
    this.pdepth[p] = o.depth; this.pbirth[p] = this.t;
    this.pOrig[p] = o.orig ? o.orig.band : -1;
    if (this.P.redisc) {
      const r = clamp(this.P.pdRho, -1, 1);
      this.pd[p] = 5 * Math.exp(r * Math.log(this.pc[p] / 5) + Math.sqrt(1 - r * r) * 0.7 * this.gauss2());
    }
    this.live.push(p);
    return p;
  }

  removeAgent(a) {
    const off = a.band * this.MX;
    for (const p of a.know) { this.bandCount[off + p]--; this.pcar[p]--; }
    if (a.orig) for (const p of a.orig) if (this.porigDead[p] < 0) this.porigDead[p] = this.t;
    a.dead = true;
    const c = this.cal;
    if (c) { c.deathAge[Math.min(99, a.age)]++; if (a.age < 15) c.died15++; }
  }

  refreshLive() {
    const nl = [];
    const nB = this.nB, st = this.stock;
    for (const p of this.live) {
      let keep = this.pcar[p] > 0;
      if (!keep) for (let b = 0; b < nB; b++) if (st[b * this.MX + p] >= 0.3) { keep = true; break; }
      if (keep) nl.push(p);
      else {
        if (this.bandHas) for (let b = 0; b < nB; b++) if (this.bandHas[b * this.MX + p]) this.noteLoss(this.bands[b], p, false);
        this.pext[p] = this.t; this.totalExt++; this.extRate += 1;
        for (let b = 0; b < nB; b++) st[b * this.MX + p] = 0;
      }
    }
    this.live = nl;
  }

  setParam(k, v) { this.P[k] = v; if (k === 'window') { /* new cohorts adopt it */ this.windowPop = v; } if (k === 'fidelity') this.fidPop = v; }

  // ---- events -------------------------------------------------------
  crash(frac, mark) {
    if (mark) this.preCrash = { t: this.t, live: this.live.slice(), carriersBefore: new Map(this.live.map(p => [p, this.pcar[p]])) };
    let killed = 0;
    for (const b of this.bands) {
      const keep = [];
      for (const a of b.agents) {
        if (this.rng() < frac) { this.removeAgent(a); killed++; } else keep.push(a);
      }
      b.agents = keep;
    }
    if (mark && this.preCrash) {
      this.preCrash.carriersAfter = new Map(this.preCrash.live.map(p => [p, this.pcar[p]]));
      this.preCrash.noCarrier = this.preCrash.live.filter(p =>
        (this.preCrash.carriersBefore.get(p) || 0) > 0 && (this.preCrash.carriersAfter.get(p) || 0) === 0
      );
    }
    this.events.push({ t: this.t, label: 'Crash ' + Math.round(frac * 100) + '%' });
    this.refreshLive();
    return killed;
  }

  isolate(k) {
    const nB = this.nB;
    // keep the k bands nearest to the most populous band
    let hub = this.bands[0];
    for (const b of this.bands) if (b.agents.length > hub.agents.length) hub = b;
    const order = this.bands.map(b => [Math.hypot(b.x - hub.x, b.y - hub.y), b.idx]).sort((a, b) => a[0] - b[0]);
    const keep = new Set(order.slice(0, k).map(o => o[1]));
    for (const b of this.bands) {
      if (keep.has(b.idx)) continue;
      for (const a of b.agents) this.removeAgent(a);
      b.agents = []; b.open = false;
      for (let p = 0; p < this.nextP; p++) this.stock[b.idx * this.MX + p] = 0;
    }
    this.events.push({ t: this.t, label: 'Isolate to ' + k + ' bands' });
    this.refreshLive();
  }

  restore() {
    for (const b of this.bands) b.open = true;
    this.events.push({ t: this.t, label: 'Restore range' });
  }

  // ---- one year -----------------------------------------------------
  step() {
    const P = this.P, rng = this.rng, nB = this.nB;
    this.t++;
    const t = this.t;
    if (this.P.tide) this.tideSeedCheck();
    for (const ev of this.schedule) {
      if (ev.t !== t || ev.done) continue;
      ev.done = true;
      if (ev.set) { for (const k in ev.set) this.setParam(k, ev.set[k]); this.events.push({ t, label: ev.label || 'Parameters change' }); }
      if (ev.crash) this.crash(ev.crash, ev.mark);
      if (ev.isolate) this.isolate(ev.isolate);
      if (ev.restore) this.restore();
      if (ev.bandSet) this.bandSet(ev.bands, ev.bandSet, ev.label);
      if (ev.snapshot) this.snapshotRegion(ev.bands, ev.snapshot);
      if (ev.isoRegion) this.regionSlots = this.selectBands(ev.bands).map(b => b.idx);
      if (ev.originStart) this.orig0 = { t, p: this.nextP, py: this.bands.map(b => b.py) };
    }
    const bands = this.bands;
    // climate
    if (P.regimePeriod > 0) {
      if (this.rng2() < 1 / P.regimePeriod) {
        if (P.novelRegimes) this.regime = ++this.regimeCount; // rev6: brand-new regime, no extra draw
        else this.regime = (this.regime + 1 + Math.floor(this.rng2() * (NREG - 1))) % NREG;
      }
    }
    else if (rng() < 0.02 * P.climateVar) { this.regime = (this.regime + 1 + Math.floor(rng() * (NREG - 1))) % NREG; }
    this.cl = 0.85 * this.cl + 0.2 * P.climateVar * this.gauss();
    for (const b of bands) b.loc = 0.7 * b.loc + 0.15 * P.climateVar * this.gauss();
    // effective value of practices under the current regime
    for (const p of this.live) {
      this.effv[p] = this.pkind[p] === 0 ? this.pb[p] * ((this.ptag[p] < 0 || this.ptag[p] === this.regime) ? 1 : 0.2) : 0;
    }
    // band effective capture parameters (lagged infrastructure) and active links
    for (const b of bands) {
      const g = P.infraGain;
      const sigX = (b.repN - P.sigMid) / Math.max(1e-6, P.sigWidth);
      const sigBoost = P.sigRet > 0 ? P.sigRet / (1 + Math.exp(-clamp(sigX, -60, 60))) : 0;
      b.tauEff = clamp(P.teach + 0.45 * g * b.idxTch + sigBoost, 0, 1);
      b.sigEff = clamp(P.storage + 0.5 * g * b.idxSto + sigBoost, 0, 1);
      b.rhoEff = clamp(P.reach + 0.4 * g * b.idxNet + 0.3 * P.fireSocial + sigBoost, 0, 1);
      b.active = [];
      if (!b.open) continue;
      const pn = clamp(P.neighbor + 0.5 * b.rhoEff, 0, 1);
      let strP = 0;
      if (P.strangerPen > 0 && !P.markers) {
        let net = b.agents.length;
        for (const tie of b.ties) net += bands[tie.to].agents.length;
        strP = P.strangerPen * Math.max(0, 1 - P.dunbar / Math.max(1, net));
      }
      for (const tie of b.ties) {
        const o = bands[tie.to];
        if (!o.open) continue;
        if (o.iso !== b.iso) continue; // rev5: no tie of any kind crosses an isolation boundary
        if (rng() < (tie.long ? b.rhoEff : pn)) {
          if (P.closure > 0 && P.world === 1 && o.coast && !b.coast && this.rng2() < P.closure) { this.r8.closed++; continue; }
          if (strP > 0 && this.rng2() < strP) { this.r8.strangerDrops++; continue; }
          b.active.push(tie.to);
        }
      }
    }
    // availability of practices for learners in each band
    const qual = this.qual, bc = this.bandCount, st = this.stock;
    for (const b of bands) {
      b.avail.length = 0;
      const off = b.idx * this.MX;
      let Ist = 0, Inet = 0, Itch = 0, repN = 0;
      for (const p of this.live) {
        let q = 0;
        const cnt = bc[off + p];
        if (cnt > 0) { q = 3; repN++; }
        else if (st[off + p] >= 0.3) q = 1;
        else {
          for (let k = 0; k < b.active.length; k++) if (bc[b.active[k] * this.MX + p] > 0) { q = 2; break; }
        }
        qual[off + p] = q;
        if (this.bandHas) {
          const present = q === 3 || q === 1;
          if (present) this.bandHas[off + p] = 1;
          else if (this.bandHas[off + p]) this.noteLoss(b, p, true);
        }
        if (q > 0) b.avail.push(p);
        if (q === 3 || q === 1) {
          const kd = this.pkind[p];
          if (kd === 1) Ist += this.pb[p]; else if (kd === 2) Inet += this.pb[p]; else if (kd === 3) Itch += this.pb[p];
        }
      }
      b.repN = repN;
      b.nextIdxSto = 1 - Math.exp(-Ist / 0.5);
      b.nextIdxNet = 1 - Math.exp(-Inet / 0.5);
      b.nextIdxTch = 1 - Math.exp(-Itch / 0.5);
    }
    // economy, survival, births, learning per band
    let sumF = 0, sumS = 0, popN = 0, sumMult = 0, nProd = 0, ndTot = 0, sSum = 0, sumB = 0, ndAll = 0;
    let newInnov = 0;
    for (const b of bands) {
      const ags = b.agents;
      const Nb = ags.length;
      if (Nb === 0) { b.s = 0; b.phi = 1; b.skillB = 0; b.mult = 1; continue; }
      const dens = 1 / (1 + Nb / P.K0);
      const Reff = clamp(b.rich * b.wfMult * Math.exp(this.cl + b.loc), 0.3, 2.6);
      const wfA = b.wfAdd * P.wfDuty; // rev5 low-skill windfall: food per worker-equivalent that the skill multiplier does not touch
      let mob = 1;
      if (P.mobCost > 0 || P.sedStore !== 1) {
        const ab = Reff + wfA;
        b.sedI = b.sedI == null ? ab : 0.9 * b.sedI + 0.1 * ab;
        b.settled = b.sedI >= P.sedThresh;
        if (!b.settled) mob = 1 - P.mobCost;
      }
      b.py += Nb;
      let Wn = 0, knowersN = 0, Pb = 0, Need = 0, nd = 0, nFem = 0, femMult = 0, mAdult = 0, nAdult = 0, bSum = 0;
      for (const a of ags) {
        let B = 0, Braw = 0;
        const stamp = ++this.stamp, mk = this.mark;
        for (const p of a.know) { const q1 = this.pp1[p]; if (q1 >= 0) { mk[q1] = stamp; mk[this.pp2[p]] = stamp; } }
        for (const p of a.know) if (mk[p] !== stamp) { B += this.effv[p]; if (this.pkind[p] === 0) Braw += this.pb[p]; }
        const mult = 1 + P.G * (1 - Math.exp(-B / P.B0)) + P.fireCook;
        a.mult = mult;
        const age = a.age;
        let wt, need;
        if (age < 5) { wt = 0; need = 0.4; }
        else if (age < a.w) { wt = P.jw * (1 - b.s); need = age < 12 ? 0.6 : 0.85; nd++; }
        else if (age < 55) { wt = 1; need = 1; mAdult += mult; nAdult++; sumB += Braw; bSum += Braw; }
        else { wt = 0.5; need = 0.85; }
        Pb += wt * P.y0 * Reff * mult * dens * mob;
        if (wfA) { const lv = P.tide ? (a.tl | 0) : 3, f = P.tide ? P.tideBlind + (1 - P.tideBlind) * P.tideCum[lv] : 1, wv = wt * P.y0 * wfA * dens * mob * f; Pb += wv; if (P.tide) { if (lv < 3) Wn += wv; if (lv >= 2) knowersN++; } }
        Need += need;
        if (a.sex === 0 && age >= 15 && age < 45) { nFem++; femMult += mult; }
      }
      if (P.markers) Pb *= 1 - P.markerCost;
      if (P.tide) {
        const R = this.r9, tn = this.t;
        if (P.tideTake > 0 && Wn > 0 && knowersN > 0) { const take = P.tideTake * Wn; Pb -= take; (b.debtQ = b.debtQ || []).push({ due: tn + P.debtLag, amt: take * (1 + P.moka), lin: b.tideLin }); R.withheld += take; }
        if (b.debtQ && b.debtQ.length) { const keep = []; for (const d of b.debtQ) { if (d.due <= tn) { const back = d.amt * (1 - P.tideKeep), kept = d.amt - back; Pb += back; R.returned += back; R.kept += kept; if (d.lin != null) R.fame.set(d.lin, (R.fame.get(d.lin) || 0) + d.amt); } else keep.push(d); } b.debtQ = keep; }
      }
      const phi = Need > 0 ? Pb / Need : 1;
      b.phi = phi;
      let S0 = Math.max(0, Pb - Need);
      if (P.wfNoStore > 0 && wfA > 0) { let Pw = 0; for (const a of ags) { const ag = a.age; const wt = ag < 5 ? 0 : ag < a.w ? P.jw * (1 - b.s) : ag < 55 ? 1 : 0.5; Pw += wt * P.y0 * wfA * dens * mob; } S0 = Math.max(0, S0 - P.wfNoStore * Math.min(Pw, S0)); }
      const S = P.eliteTake > 0 ? S0 * (1 - P.eliteTake) : S0;
      const ov = b.ov;
      const devShareB = ov && ov.devShare != null ? ov.devShare : P.devShare;
      const coopB = ov && ov.coop != null ? ov.coop : P.coop;
      const F = devShareB * S * (coopB + (1 - coopB) * P.poolBase);
      b.hungry = phi < 0.8 ? b.hungry + 1 : 0;
      b.nAdult = nAdult;
      const Rf = S - F;
      b.S = S; b.F = F; b.nd = nd; ndAll += nd;
      sumF += F; sumS += S;
      const meanMult = nAdult > 0 ? mAdult / nAdult : 1;
      b.mult = meanMult; b.skillB = nAdult ? bSum / nAdult : 0;
      sumMult += mAdult; nProd += nAdult;
      let cS = P.jw * P.y0 * Reff * dens * meanMult * mob;
      if (wfA) cS += P.jw * P.y0 * wfA * dens * mob;
      const sNext = nd > 0 ? clamp(F / (nd * cS), 0, 1) : 0;
      // survival
      const starve = phi < 1 ? Math.min(0.6, 0.6 * (1 - phi)) : 0;
      const survivors = [];
      for (const a of ags) {
        let hz = baseHazard(a.age) * (a.age < 15 ? P.hazChild : 1) + starve * (a.age < 5 ? 1.5 : 1);
        if (a.age >= 80 || rng() < hz) this.removeAgent(a); else survivors.push(a);
      }
      // births
      const pb = clamp(P.f0 + Rf / (Math.max(1, nFem) * P.cb), 0, P.fmax);
      const newborns = [];
      const meanFemMult = femMult > 0 ? femMult / nFem : 1;
      for (const a of survivors) {
        let fitnessWeight = P.gSelect > 0 ? Math.min(2, a.mult / meanFemMult) : 1;
        if (P.herit && P.fertBeta) fitnessWeight *= Math.max(0, 1 + P.fertBeta * (a.mult / meanFemMult - 1));
        if (P.pfInfert > 0 && a.lastBirth >= 0 && t - a.lastBirth < P.pfInfert) continue;
        const minAge = P.firstBirthLink ? Math.max(15, a.w + P.fbGap) : 15;
        if (a.sex === 0 && a.age >= minAge && a.age < 45 && rng() < pb * fitnessWeight) newborns.push(a);
      }
      // learning and innovation (survivors only)
      const sCur = b.s;
      const swMap = (P.linN > 0 && P.tilt > 0) ? this.rankWeights(b, survivors) : null;
      if (P.tide) this.tideStep(b, survivors, t);
      // upkeep: the band's common repertoire (practices known by at least half its adults), weighted by learning cost
      let comTot = 0; const com = [];
      if (P.maint > 0) {
        const off = b.idx * this.MX, half = Math.max(1, 0.5 * nAdult);
        for (const p of this.live) if (bc[off + p] >= half) { com.push(p); comTot += this.pc[p]; }
      }
      const fidEff = clamp(this.fidPop + (1 - this.fidPop) * 0.5 * b.tauEff, 0, 1);
      const adultMul = P.adultTime > 0 ? 1 + P.adultTime * clamp(Need > 0 ? S / Need : 0, 0, 1) : 1;
      const social = 1 + 0.35 * P.fireSocial;
      for (const a of survivors) {
        const age = a.age;
        let learnT = 0, expT = 0;
        if (age >= 5 && age < a.w) {
          const slack = P.Lmax * (swMap ? clamp(sCur * (swMap.get(a.lin) || 1), 0, 1) : sCur);
          // backlog: cost-weighted share of the common repertoire this learner has not yet mastered
          let back = 0;
          if (comTot > 0) { let miss = 0; for (const p of com) if (!a.know.has(p)) miss += this.pc[p]; back = miss / comTot; }
          const crowd = 1 - clamp(P.maint, 0, 1) * back;
          const xs = (age < 12 ? 0.1 : (P.herit ? a.xsg : P.explore)) * crowd;
          learnT = slack * (1 - xs); expT = slack * xs;
          sSum += sCur; ndTot++;
        } else if (age >= a.w) {
          learnT = P.Lmax * P.adultLearn * (age >= 55 ? 0.5 : 1) * adultMul;
          expT = P.Lmax * P.adultExplore * (age >= 55 ? 0.3 : 1) * adultMul;
        }
        if (P.cLit > 0 && a.lit < 1 && learnT > 0) {
          const invest = Math.min(learnT, P.cLit - a.litProg);
          a.litProg += invest;
          a.lit = clamp(a.litProg / P.cLit, 0, 1);
          learnT -= invest;
        }
        if (learnT > 0) this.learn(a, b, learnT * social, fidEff);
        const gEff = P.gEffect === 0 ? 1 : a.g;
        const tm = (P.teenMul !== 1 && age >= 12 && age < a.w) ? P.teenMul : 1;
        if (expT > 0 && rng() < 1 - Math.exp(-0.006 * P.innov * P.cog * gEff * expT * tm)) {
          if (this.innovate(a, b)) {
            newInnov++;
            this.innovByClass[age < 12 ? 0 : age < a.w ? 1 : 2] += 1;
          }
        }
      }
      const cal = this.cal;
      for (const m of newborns) {
        this.spawn(b, 0, false, m.g, m);
        cal.births++; cal.momAgeSum += m.age;
        if (m.lastBirth < 0) { cal.fbSum += m.age; cal.fbN++; } else { cal.ibiSum += t - m.lastBirth; cal.ibiN++; }
        m.lastBirth = t; m.nb++;
      }
      for (const a of survivors) {
        if (P.lcTrack && a.lcm && a.id % 25 === 0) { if (!a.lcb) { a.lcb = new Set(); a.lcn = new Set(); } for (const o of b.agents) { a.lcb.add(o.id); a.lcn.add(o.id); } for (const tie of b.ties) for (const o of bands[tie.to].agents) a.lcn.add(o.id); }
        if (P.lcTrack && a.lcm && a.age === 44 && a.lcb) { this.lcRec.push({ t, band: a.lcb.size - 1, net: a.lcn.size - 1 }); a.lcb = a.lcn = null; }
        a.age++;
        if (a.age === 15) cal.reached15++;
        if (a.age === 45 && a.sex === 0) { cal.tfrSum += a.nb; cal.tfrN++; }
      }
      // rebuild list: survivors plus newborns (spawn pushed onto b.agents which still holds old array)
      const born = b.agents.slice(Nb);
      b.agents = survivors.concat(born);
      b.sNext = sNext;
    }
    for (const b of bands) { if (b.sNext !== undefined) { b.s = 0.65 * b.s + 0.35 * b.sNext; b.sNext = undefined; } }
    for (const b of bands) { b.idxSto = b.nextIdxSto; b.idxNet = b.nextIdxNet; b.idxTch = b.nextIdxTch; }
    // migration between active partners
    for (const b of bands) {
      if (!b.open || b.active.length === 0 || b.agents.length === 0) continue;
      const stay = [];
      for (const a of b.agents) {
        if (a.sex === 0 && a.age >= 14 && a.age <= 22 && rng() < P.mig) {
          let best = -1, bw = 0, tw = 0;
          const ws = b.active.map(j => Math.max(0.05, bands[j].phi));
          for (const w of ws) tw += w;
          let r = rng() * tw;
          for (let k = 0; k < ws.length; k++) { r -= ws[k]; if (r <= 0) { best = b.active[k]; break; } }
          if (best < 0) best = b.active[b.active.length - 1];
          this.moveAgent(a, b, bands[best]);
        } else stay.push(a);
      }
      b.agents = stay.filter(a => a.band === b.idx);
    }
    // fission into empty or thin bands
    for (const b of bands) {
      if (b.agents.length < P.fission) continue;
      const cands = b.ties.map(x => bands[x.to]).filter(o => o.open && o.agents.length < 6 && o.iso === b.iso);
      if (!cands.length) continue;
      const tgt = cands[Math.floor(rng() * cands.length)];
      const movers = [];
      const pool = b.agents.filter(a => a.age >= 5 && a.age < 40);
      for (let k = 0; k < 8 && pool.length; k++) movers.push(pool.splice(Math.floor(rng() * pool.length), 1)[0]);
      for (const a of movers) this.moveAgent(a, b, tgt);
      b.agents = b.agents.filter(a => a.band === b.idx);
    }
    // rev5 dispersal: a band hungry for 5 straight years sends a share of its people to the best-fed partner band,
    // or to an empty neighbouring slot if no partner is well fed. Never across an isolation boundary.
    if (P.dispersal > 0) {
      const r2 = this.rng2;
      for (const b of bands) {
        if (b.hungry < 5 || b.agents.length === 0) continue;
        b.hungry = 0;
        const partners = b.ties.map(x => bands[x.to]).filter(o => o.open && o.iso === b.iso);
        if (!partners.length) continue;
        let tgt = null, bestPhi = -1;
        for (const o of partners) if (o.agents.length > 0 && o.phi > bestPhi) { bestPhi = o.phi; tgt = o; }
        if (!tgt || bestPhi < 1) { const empty = partners.filter(o => o.agents.length === 0); if (empty.length) tgt = empty[Math.floor(r2() * empty.length)]; }
        if (!tgt) continue;
        const stay = [];
        for (const a of b.agents) { if (r2() < P.dispersal) this.moveAgent(a, b, tgt); else stay.push(a); }
        b.agents = stay;
      }
    }
    // storage deposit and decay
    for (const b of bands) {
      const off = b.idx * this.MX;
      for (const p of this.live) {
        const cnt = bc[off + p];
        let s = st[off + p];
        if (cnt > 0 && b.sigEff > 0 && rng() < b.sigEff * (P.sedStore !== 1 && b.settled ? P.sedStore : 1) * this.pmat[p] * Math.min(1, cnt / 2)) s = 1;
        s *= (1 - P.decay);
        if (s < 0.05) s = 0;
        st[off + p] = s;
      }
    }
    this.refreshLive();
    // accommodation (reduced form): genome follows the cultural environment slowly
    if (P.accom > 0 && t % 10 === 0) {
      const rep = this.meanRepertoire();
      const drive = 1 - Math.exp(-rep / 12);
      const wT = P.window + P.accom * (24 - P.window) * drive;
      const fT = P.fidelity + P.accom * (0.98 - P.fidelity) * drive;
      this.windowPop += (wT - this.windowPop) * (10 / 600);
      this.fidPop += (fT - this.fidPop) * (10 / 600);
    } else if (P.accom === 0) { this.windowPop = P.window; this.fidPop = P.fidelity; }
    if (this.snaps && t % 25 === 0) this.trackSnaps();
    // bookkeeping
    this.record(sumF, sumS, sumMult, nProd, sSum, ndTot, newInnov, sumB, ndAll);
    return this;
  }

  moveAgent(a, from, to) {
    const fo = from.idx * this.MX, tf = to.idx * this.MX;
    for (const p of a.know) {
      this.bandCount[fo + p]--;
      if (this.bandHas && this.bandCount[tf + p] === 0 && this.stock[tf + p] < 0.3) this.noteRegain(to, p, 3);
      this.bandCount[tf + p]++;
    }
    a.band = to.idx; a.target = -1; a.prog = 0;
    to.agents.push(a);
  }

  meanRepertoire() {
    let s = 0, n = 0;
    for (const b of this.bands) for (const a of b.agents) if (a.age >= a.w) { s += a.know.size; n++; }
    return n ? s / n : 0;
  }

  learn(a, b, learnT, fidEff) {
    const rng = this.rng, qual = this.qual, off = b.idx * this.MX;
    const gEff = this.P.gEffect === 0 ? 1 : a.g;
    const cogEff = this.P.cog * gEff;
    const fidCognitive = clamp(1 - (1 - fidEff) / Math.max(1e-9, cogEff), 0, 1);
    let T = learnT, guard = 0;
    while (T > 1e-6 && guard++ < 4) {
      if (a.target < 0 || qual[off + a.target] === 0 || a.know.has(a.target)) {
        a.target = this.pickTarget(a, b);
        a.prog = 0;
        if (a.target < 0) return;
      }
      const p = a.target, q = qual[off + p];
      const traceSkill = this.P.cLit > 0 ? a.lit : 1;
      const eff = (q === 3 ? 1 + b.tauEff * 1.5 : q === 2 ? 0.7 * this.P.xBand : this.P.traceUse * traceSkill) * cogEff;
      const need = (a.tcost - a.prog) / eff;
      if (T >= need) {
        T -= need;
        if (rng() < fidCognitive) { this.acquire(a, b, p, q === 2 ? 1 : 0); a.target = -1; a.prog = 0; }
        else a.prog = 0;
      } else { a.prog += T * eff; T = 0; }
    }
  }

  pickTarget(a, b) {
    const av = b.avail, n = av.length;
    if (!n) return -1;
    const rng = this.rng, P = this.P, off = b.idx * this.MX;
    const Nb = Math.max(1, b.agents.length);
    let tw = 0;
    const cand = [], wts = [], costs = [];
    for (let k = 0; k < 14; k++) {
      const p = av[Math.floor(rng() * n)];
      if (a.know.has(p) || cand.indexOf(p) >= 0) continue;
      const p1 = this.pp1[p];
      let cost = this.pc[p], val = this.pb[p];
      if (p1 >= 0) {
        const k1 = a.know.has(p1), k2 = a.know.has(this.pp2[p]);
        if (k1 || k2) {
          const p2 = this.pp2[p];
          val = Math.max(0.01, val - Math.max(k1 ? this.pb[p1] : 0, k2 ? this.pb[p2] : 0));
          cost = Math.max(1, cost - Math.max(k1 ? this.pc[p1] : 0, k2 ? this.pc[p2] : 0) + 0.5);
        } else cost *= 1.6;
      }
      if (this.pkind[p] === 0) { if (!(this.ptag[p] < 0 || this.ptag[p] === this.regime)) val *= 0.5; } else val *= 0.8;
      const q = this.qual[off + p];
      const qf = q === 3 ? 1 : q === 2 ? 0.6 * P.xBand : 0.85 * P.traceUse;
      // a stored practice nobody carries is not penalized to zero by conformity: the trace itself is evidence others once used it
      const prev = Math.max(this.bandCount[off + p] / Nb, q === 1 ? 0.3 * P.traceUse * Math.min(1, this.stock[off + p]) : 0);
      const w = Math.pow(val / cost, P.payoff) * qf * Math.pow(0.15 + prev, P.conform);
      cand.push(p); wts.push(w); costs.push(cost); tw += w;
    }
    if (!cand.length) return -1;
    let r = rng() * tw, pick = cand.length - 1;
    for (let k = 0; k < cand.length; k++) { r -= wts[k]; if (r <= 0) { pick = k; break; } }
    a.tcost = costs[pick];
    return cand[pick];
  }

  // rev5: try to reinvent a practice this band has lost. Eligible if the inventor knows its parent practices (or it has none).
  tryRevive(a, b) {
    const arr = b.lostArr;
    if (!arr || !arr.length) return false;
    const r2 = this.rng2;
    for (let k = 0; k < 6; k++) {
      const p = arr[Math.floor(r2() * arr.length)];
      const p1 = this.pp1[p];
      if (p1 >= 0 && !(a.know.has(p1) && a.know.has(this.pp2[p]))) continue;
      if (a.know.has(p)) continue;
      if (r2() < Math.min(1, this.P.pdK * 5 / this.pd[p])) {
        if (this.pext[p] >= 0 && this.pcar[p] === 0 && this.live.indexOf(p) < 0) this.live.push(p); // was extinct everywhere
        this.acquire(a, b, p, 2);
        this.revived++;
        return true;
      }
      return false;
    }
    return false;
  }

  innovate(a, b) {
    const rng = this.rng, P = this.P;
    if (P.redisc && this.tryRevive(a, b)) return false;
    let c, bo, p1 = -1, p2 = -1, depth = 0;
    if (a.know.size >= 2 && rng() < P.recomb) {
      const arr = Array.from(a.know);
      // tinkerers work on their best skills: parents are drawn in proportion to value^1.5
      let tw = 0; const ws = arr.map(p => { const w = Math.pow(this.pb[p] + 0.02, 1.5); tw += w; return w; });
      const draw = () => { let r = rng() * tw; for (let k = 0; k < arr.length; k++) { r -= ws[k]; if (r <= 0) return arr[k]; } return arr[arr.length - 1]; };
      p1 = draw(); p2 = draw();
      if (p2 === p1) { p2 = arr[(arr.indexOf(p1) + 1) % arr.length]; }
      c = Math.min(60, Math.max(this.pc[p1], this.pc[p2]) + 0.5 + 2 * rng());
      bo = Math.max(this.pb[p1], this.pb[p2]) + 0.03 + 0.07 * rng();
      depth = Math.min(250, Math.max(this.pdepth[p1], this.pdepth[p2]) + 1);
    } else {
      c = 2 + 3 * rng(); bo = 0.03 + 0.09 * rng();
    }
    const r = rng();
    let kind = r < 0.62 ? 0 : r < 0.74 ? 1 : r < 0.87 ? 2 : 3;
    let tag = kind === 0 && rng() < 0.5 ? this.regime : -1;
    if (p1 >= 0 && rng() < 0.8) { kind = this.pkind[p1]; tag = this.ptag[p1]; }
    const p = this.newPractice({ c, b: bo, kind, tag, mat: rng(), p1, p2, depth, orig: a });
    if (p < 0) return false;
    this.acquire(a, b, p);
    (a.orig || (a.orig = [])).push(p);
    this.totalInnov++; this.innRate += 1;
    return true;
  }

  record(sumF, sumS, sumMult, nProd, sSum, ndTot, newInnov, sumB, ndAll) {
    const S = this.series, t = this.t;
    let N = 0, Ccar = 0, cx = 0, depth = 0, cst = 0, links = 0, nAd = 0;
    for (const b of this.bands) { N += b.agents.length; links += b.active.length; for (const a of b.agents) if (a.age >= 12 && a.age < a.w) nAd++; }
    S.adolPop.push(N ? nAd / N : 0);
    let carSum = 0;
    for (const p of this.live) {
      cx += this.pc[p];
      if (this.pdepth[p] > depth) depth = this.pdepth[p];
      if (this.pcar[p] > 0) { Ccar++; carSum += this.pcar[p]; } else cst++;
    }
    // capture: survival to 30 years after the originator's death, cohorts with originator death in a recent window
    if (t % 10 === 0) {
      let n = 0, ok = 0;
      const lo = t - 430, hi = t - 30;
      for (let p = this.nextP - 1; p >= 0; p--) {
        const d = this.porigDead[p];
        if (d < 0) continue;
        if (d > hi) continue;
        if (d < lo) continue;
        n++;
        const e = this.pext[p];
        if (e < 0 || e > d + 30) ok++;
      }
      this.captureN = n;
      this.capture = n >= 5 ? ok / n : NaN;
    }
    this.innRate *= 0.99; this.extRate *= 0.99;
    for (let k = 0; k < 3; k++) this.innovByClass[k] *= 0.995;
    const icSum = this.innovByClass[0] + this.innovByClass[1] + this.innovByClass[2];
    const dcc = sumS > 1e-9 ? sumF / sumS : 0;
    this.dccEma = 0.9 * this.dccEma + 0.1 * dcc;
    const rep = t % 5 === 0 ? this.meanRepertoire() : (S.rep.length ? S.rep[S.rep.length - 1] : 0);
    let tauS = 0, sigS = 0, rhoS = 0, nbOpen = 0;
    for (const b of this.bands) if (b.open && b.agents.length) { tauS += b.tauEff; sigS += b.sigEff; rhoS += b.rhoEff; nbOpen++; }
    S.t.push(t); S.N.push(N); S.C.push(this.live.length); S.Ccar.push(Ccar); S.Cst.push(cst);
    S.cx.push(cx); S.depth.push(depth); S.cap.push(this.capture);
    S.dcc.push(this.dccEma);
    this.dplEma = 0.9 * (this.dplEma || 0) + 0.1 * (ndAll ? sumF / ndAll : 0);
    S.dpl.push(this.dplEma); S.slack.push(ndTot ? sSum / ndTot : 0);
    S.mult.push(nProd ? sumMult / nProd : 1);
    S.skill.push(nProd ? sumB / nProd : 0);
    S.budget.push(ndTot ? (sSum / ndTot) * this.P.Lmax * Math.max(0, this.windowPop - 5) : 0);
    S.inn.push(this.innRate * 0.01); S.ext.push(this.extRate * 0.01);
    S.red.push(Ccar ? carSum / Ccar : 0); S.adol.push(icSum > 0.5 ? this.innovByClass[1] / icSum : NaN);
    S.rep.push(rep);
    let phiS = 0; for (const b of this.bands) if (b.agents.length) phiS += b.phi * b.agents.length;
    S.phi.push(N ? phiS / N : 1);
    S.links.push(nbOpen ? links / nbOpen : 0);
    S.tau.push(nbOpen ? tauS / nbOpen : 0); S.sig.push(nbOpen ? sigS / nbOpen : 0); S.rho.push(nbOpen ? rhoS / nbOpen : 0);
  }

  // ================= rev5 events and metrics =================
  selectBands(sel) {
    if (Array.isArray(sel)) return sel.map(i => this.bands[i]);
    if (sel === 'coast') return this.bands.filter(b => b.coast);
    if (sel === 'inland') return this.bands.filter(b => !b.coast);
    if (sel === 'iso') return this.bands.filter(b => b.iso === 1);
    if (sel === 'mainland') return this.bands.filter(b => b.iso !== 1);
    return this.bands.slice();
  }
  // bandSet keys: richMul (richness = starting richness x value), wfLow (low-skill windfall of this size, e.g. 1.6 = +60% of
  // starting richness as food the skill multiplier does not touch), wfSkill (skill-intensive windfall: richness multiplier),
  // ov ({devShare, coop} overrides or null), iso (1 = cut off from bands with iso 0)
  bandSet(sel, o, label) {
    for (const b of this.selectBands(sel)) {
      if ('richMul' in o) b.rich = b.rich0 * o.richMul;
      if ('wfLow' in o) b.wfAdd = Math.max(0, o.wfLow - 1) * b.rich0;
      if ('wfSkill' in o) b.wfMult = o.wfSkill;
      if ('ov' in o) b.ov = o.ov;
      if ('iso' in o) b.iso = o.iso;
    }
    this.events.push({ t: this.t, label: label || 'Band settings change' });
  }
  presentIn(bands, p) {
    for (const b of bands) { const k = b.idx * this.MX + p; if (this.bandCount[k] > 0 || this.stock[k] >= 0.3) return true; }
    return false;
  }
  snapshotRegion(sel, name) {
    const bands = this.selectBands(sel);
    this.snaps = this.snaps || {};
    const ps = this.live.filter(p => this.presentIn(bands, p));
    this.snaps[name] = { t: this.t, bands: bands.map(b => b.idx), ps, lostT: new Int32Array(ps.length).fill(-1), backT: new Int32Array(ps.length).fill(-1) };
  }
  // every 25 years: for each practice present in a snapshot region at snapshot time, record when it first vanished from the
  // whole region and when (if ever) it came back
  trackSnaps() {
    for (const k in this.snaps) {
      const sn = this.snaps[k], bands = sn.bands.map(i => this.bands[i]);
      for (let i = 0; i < sn.ps.length; i++) {
        const present = this.presentIn(bands, sn.ps[i]);
        if (!present && sn.lostT[i] < 0) sn.lostT[i] = this.t;
        else if (present && sn.lostT[i] >= 0 && sn.backT[i] < 0) sn.backT[i] = this.t;
      }
    }
  }
  terciles(vals) {
    const x = vals.filter(Number.isFinite).slice().sort((a, b) => a - b);
    if (x.length < 3) return [Infinity, Infinity];
    return [x[Math.floor(x.length / 3)], x[Math.floor(2 * x.length / 3)]];
  }
  regionSurvival(name) {
    const sn = this.snaps && this.snaps[name];
    if (!sn) return null;
    const bands = sn.bands.map(i => this.bands[i]);
    const ps = sn.ps, alive = ps.map(p => this.presentIn(bands, p) ? 1 : 0);
    const tc = this.terciles(ps.map(p => this.pc[p])), td = this.terciles(ps.map(p => this.pd[p]));
    const ter = (v, th) => v < th[0] ? 0 : v < th[1] ? 1 : 2;
    const idx = ps.map((p, i) => i);
    const summ = ids => {
      const lost = ids.filter(i => sn.lostT[i] >= 0), back = lost.filter(i => sn.backT[i] >= 0);
      const yrs = lost.map(i => sn.lostT[i] - sn.t).sort((a, b) => a - b), yb = back.map(i => sn.backT[i] - sn.lostT[i]).sort((a, b) => a - b);
      return { n: ids.length, keptNow: ids.length ? ids.reduce((a, i) => a + alive[i], 0) / ids.length : null,
        everLost: ids.length ? lost.length / ids.length : null, cameBack: lost.length ? back.length / lost.length : null,
        medianYearsToLoss: yrs.length ? yrs[yrs.length >> 1] : null, medianYearsToReturn: yb.length ? yb[yb.length >> 1] : null };
    };
    const out = summ(idx);
    out.byCost = [0, 1, 2].map(k => summ(idx.filter(i => ter(this.pc[ps[i]], tc) === k)));
    out.byDiscovery = this.P.redisc ? [0, 1, 2].map(k => summ(idx.filter(i => ter(this.pd[ps[i]], td) === k))) : null;
    if (this.lossLog) out.bandLevel = this.rediscSummary(new Set(sn.bands), sn.t);
    return out;
  }
  groupStats(bands) {
    let N = 0, occ = 0, sk = 0, na = 0, phiW = 0;
    const sizes = [];
    for (const b of bands) {
      const n = b.agents.length; N += n;
      if (n > 0) { occ++; sizes.push(n); sk += (b.skillB || 0) * (b.nAdult || 0); na += (b.nAdult || 0); phiW += b.phi * n; }
    }
    let rep = 0, cx = 0, depth = 0;
    for (const p of this.live) {
      let has = false;
      for (const b of bands) if (this.bandCount[b.idx * this.MX + p] > 0) { has = true; break; }
      if (has) { rep++; cx += this.pc[p]; if (this.pdepth[p] > depth) depth = this.pdepth[p]; }
    }
    sizes.sort((a, b) => a - b);
    return { N, bandsOccupied: occ, medianBandSize: sizes.length ? sizes[sizes.length >> 1] : 0,
      skill: na ? sk / na : 0, practices: rep, complexity: cx, depthMax: depth, foodRatio: N ? phiW / N : null };
  }
  rediscSummary(bandFilter, tMin) {
    if (!this.lossLog) return null;
    const t = this.t, rows = this.lossLog.filter(r => (!bandFilter || bandFilter.has(r[0])) && (tMin == null || r[2] >= tMin));
    const all = []; for (let p = 0; p < this.nextP; p++) all.push(p);
    const tc = this.terciles(all.map(p => this.pc[p])), td = this.terciles(all.map(p => this.pd[p]));
    const ter = (v, th) => v < th[0] ? 0 : v < th[1] ? 1 : 2;
    const med = a => { const x = a.slice().sort((u, v) => u - v); return x.length ? x[x.length >> 1] : null; };
    const summ = rs => {
      const old = rs.filter(r => r[2] <= t - 500), reg = rs.filter(r => r[4] >= 0);
      const within = old.filter(r => r[4] >= 0 && r[4] - r[2] <= 500).length;
      const rt = k => reg.length ? reg.filter(r => r[5] === k).length / reg.length : null;
      return { nLoss: rs.length, lostEverywhere: rs.length ? rs.filter(r => r[3] === 0).length / rs.length : null,
        regainedEver: rs.length ? reg.length / rs.length : null, regained500: old.length ? within / old.length : null,
        medianYearsToRegain: med(reg.map(r => r[4] - r[2])),
        viaContact: rt(1), viaReinvention: rt(2), viaMigrant: rt(3) };
    };
    const out = summ(rows);
    out.byCost = [0, 1, 2].map(k => summ(rows.filter(r => ter(this.pc[r[1]], tc) === k)));
    out.byDiscovery = [0, 1, 2].map(k => summ(rows.filter(r => ter(this.pd[r[1]], td) === k)));
    return out;
  }
  // restart the demographic counters (used to measure calibration over a window after burn-in)
  resetCal() {
    this.cal = { reached15: 0, died15: 0, fbSum: 0, fbN: 0, ibiSum: 0, ibiN: 0, tfrSum: 0, tfrN: 0,
      deathAge: new Int32Array(100), births: 0, momAgeSum: 0, N0: null };
  }
  metrics5() {
    const c = this.cal, S = this.series, bands = this.bands;
    let dm = 15, dmax = -1; for (let a = 15; a < 100; a++) if (c.deathAge[a] > dmax) { dmax = c.deathAge[a]; dm = a; }
    const Nn = S.N.length, back = Math.min(1000, Nn - 1);
    const N1 = S.N[Nn - 1], N0 = S.N[Nn - 1 - back];
    const occ = bands.filter(b => b.agents.length > 0).map(b => b.agents.length).sort((a, b) => a - b);
    const cal = { N: N1, bandsOccupied: occ.length, medianBandSize: occ.length ? occ[occ.length >> 1] : 0,
      surv15: c.reached15 + c.died15 ? c.reached15 / (c.reached15 + c.died15) : null,
      ageFirstBirth: c.fbN ? c.fbSum / c.fbN : null, interbirth: c.ibiN ? c.ibiSum / c.ibiN : null,
      completedFertility: c.tfrN ? c.tfrSum / c.tfrN : null, modalAdultDeathAge: dm,
      meanMotherAge: c.births ? c.momAgeSum / c.births : null,
      growthPerYear: N0 > 0 && N1 > 0 && back > 0 ? Math.log(N1 / N0) / back : null };
    const out = { t: this.t, extinct: N1 === 0, cal, all: this.groupStats(bands), practicesCreated: this.nextP, capacityHit: this.full, revived: this.revived };
    out.rev7 = { innovByClass: Array.from(this.innovByClass || []), settledBands: bands.filter(b => b.settled && b.agents.length > 0).length, occupied: occ.length };
    { const occB = bands.filter(b => b.agents.length > 0), cb8 = occB.filter(b => b.coast);
      const mean = (arr, f) => arr.length ? arr.reduce((x, b) => x + (f(b) || 0), 0) / arr.length : null;
      let netMax = 0; for (const b of bands) { let n = b.agents.length; for (const tie of b.ties) n += bands[tie.to].agents.length; if (n > netMax) netMax = n; }
      out.rev8 = { closed: this.r8.closed, strangerDrops: this.r8.strangerDrops, nLin: mean(occB, b => b.nLin), provSd: mean(occB, b => b.swSd), coastProvSd: mean(cb8, b => b.swSd), coastNLin: mean(cb8, b => b.nLin), coastMaxBand: cb8.length ? Math.max(...cb8.map(b => b.agents.length)) : null, coastPop: cb8.reduce((x, b) => x + b.agents.length, 0), maxPotentialNet: netMax };
      if (this.P.tide) { const R = this.r9, fv = [...R.fame.values()].sort((x, y) => y - x), ft = fv.reduce((x, y) => x + y, 0); let na = 0, ck = 0, ca = 0, mk = 0, l3 = 0, lv = 0;
        for (const b of bands) for (const a of b.agents) if (a.age >= 15 && b.coast) { ca++; if (a.tl >= 2) ck++; if (a.tl >= 3) l3++; lv += a.tl; if (a.mark) mk++; }
        out.rev9 = { seedT: R.seedT, lost: R.lost, t50: R.t50, withheld: R.withheld, returned: R.returned, kept: R.kept, fameTopShare: ft ? fv[0] / ft : null, nFameLin: fv.length, keeperShareCoast: ca ? ck / ca : 0, rung3ShareCoast: ca ? l3 / ca : 0, meanRungCoast: ca ? lv / ca : 0, markShareCoast: ca ? mk / ca : 0, forged: R.forged, recalled: R.recalled, taught: R.taught, watched: R.watched, found: R.found, series: R.series }; }
      if (this.P.lcTrack) { const rec = this.lcRec.filter(r => r.t > this.t - 1000), med = (k) => { if (!rec.length) return null; const v = rec.map(r => r[k]).sort((x, y) => x - y); return v[v.length >> 1]; };
        out.rev8.lc = { n: rec.length, medBand: med('band'), medNet: med('net'), shareBandGt150: rec.length ? rec.filter(r => r.band > this.P.dunbar).length / rec.length : null, shareNetGt150: rec.length ? rec.filter(r => r.net > this.P.dunbar).length / rec.length : null }; } }
    if (this.P.world === 1) {
      const coast = bands.filter(b => b.coast), inland = bands.filter(b => !b.coast);
      out.coast = this.groupStats(coast); out.inland = this.groupStats(inland);
      // export: of live practices born on the coast, the share carried inland; of practices carried inland, the share born on the coast
      const cSet = new Set(coast.map(b => b.idx));
      let cb = 0, cbIn = 0, inl = 0, inlC = 0;
      for (const p of this.live) {
        const bornC = cSet.has(this.pOrig[p]);
        let carriedIn = false;
        for (const b of inland) if (this.bandCount[b.idx * this.MX + p] > 0) { carriedIn = true; break; }
        if (bornC) { cb++; if (carriedIn) cbIn++; }
        if (carriedIn) { inl++; if (bornC) inlC++; }
      }
      out.coastBornCarriedInland = cb ? cbIn / cb : null;
      out.inlandPracticesBornOnCoast = inl ? inlC / inl : null;
      // origin of complex practices: share of the costliest quarter of all practices ever made that were invented on the coast,
      // divided by the coast's share of person-years (1 = no coastal excess)
      const costs = []; for (let p = 4; p < this.nextP; p++) costs.push(this.pc[p]);
      costs.sort((a, b) => a - b);
      const cut = costs.length ? costs[Math.floor(0.75 * costs.length)] : Infinity;
      let nC = 0, nCc = 0; for (let p = 4; p < this.nextP; p++) if (this.pc[p] >= cut) { nC++; if (cSet.has(this.pOrig[p])) nCc++; }
      const pyAll = bands.reduce((a, b) => a + b.py, 0), pyC = coast.reduce((a, b) => a + b.py, 0);
      out.complexBornOnCoastShare = nC ? nCc / nC : null;
      out.coastPersonYearShare = pyAll ? pyC / pyAll : null;
      out.coastOriginRatio = nC && pyAll && pyC ? (nCc / nC) / (pyC / pyAll) : null;
      // the same ratio restricted to practices invented since the last originStart event (e.g. during a windfall)
      if (this.orig0) {
        const o = this.orig0, cs = [];
        for (let p = o.p; p < this.nextP; p++) cs.push(this.pc[p]);
        cs.sort((a, b) => a - b);
        const cut2 = cs.length ? cs[Math.floor(0.75 * cs.length)] : Infinity;
        let m = 0, mc = 0; for (let p = o.p; p < this.nextP; p++) if (this.pc[p] >= cut2) { m++; if (cSet.has(this.pOrig[p])) mc++; }
        let pa = 0, pc2 = 0; for (const b of bands) { const d = b.py - o.py[b.idx]; pa += d; if (b.coast) pc2 += d; }
        out.sinceOriginStart = { from: o.t, practicesMade: this.nextP - o.p, complexBornOnCoastShare: m ? mc / m : null,
          coastPersonYearShare: pa ? pc2 / pa : null, coastOriginRatio: m && pa && pc2 ? (mc / m) / (pc2 / pa) : null };
      }
    }
    if (bands.some(b => b.iso === 1)) { out.iso = this.groupStats(bands.filter(b => b.iso === 1)); out.mainland = this.groupStats(bands.filter(b => b.iso !== 1)); }
    // rev6 Phase 2: explicit measurement region (isoRegion event) takes precedence
    if (this.regionSlots) out.iso = this.groupStats(this.regionSlots.map(i => this.bands[i]));
    if (this.lossLog) {
      out.redisc = this.rediscSummary(null);
      if (out.iso) out.rediscIso = this.rediscSummary(new Set(bands.filter(b => b.iso === 1).map(b => b.idx)));
    }
    if (this.snaps) { out.regions = {}; for (const k in this.snaps) out.regions[k] = this.regionSurvival(k); }
    if (this.P.herit) {
      let sw = 0, sx = 0, n = 0;
      for (const b of bands) for (const a of b.agents) if (a.age >= 15) { sw += a.wg; sx += a.xsg; n++; }
      out.traits = { meanWindow: n ? sw / n : null, meanExplore: n ? sx / n : null };
    }
    return out;
  }

  run(n) { for (let i = 0; i < n; i++) this.step(); return this; }

  // survival 30 years after the originator's death, for the cheapest and costliest thirds of practices whose originator died 30 to 800 years ago
  captureByCost() {
    const t = this.t, rows = [];
    for (let p = 0; p < this.nextP; p++) { const d = this.porigDead[p]; if (d < 0 || d > t - 30 || d < t - 800) continue; const e = this.pext[p]; rows.push([this.pc[p], (e < 0 || e > d + 30) ? 1 : 0]); }
    if (rows.length < 9) return [null, null];
    rows.sort((a, b) => a[0] - b[0]);
    const n = rows.length, lo = rows.slice(0, Math.floor(n / 3)), hi = rows.slice(Math.floor(2 * n / 3));
    const mu = a => a.reduce((s, x) => s + x[1], 0) / a.length;
    return [mu(lo), mu(hi)];
  }
  // share of practices alive just before a marked crash that are still alive now, split by materiality
  crashSurvival() {
    if (!this.preCrash) return [null, null];
    const alive = new Set(this.live), pre = this.preCrash.live;
    const H = pre.filter(p => this.pmat[p] > 0.5), L = pre.filter(p => this.pmat[p] <= 0.5);
    const sh = a => a.length ? a.filter(p => alive.has(p)).length / a.length : null;
    return [sh(H), sh(L)];
  }

  crashNoCarrierSurvival() {
    if (!this.preCrash || !this.preCrash.noCarrier) return [null, null, 0];
    const alive = new Set(this.live), ids = this.preCrash.noCarrier;
    const H = ids.filter(p => this.pmat[p] > 0.5), L = ids.filter(p => this.pmat[p] <= 0.5);
    const sh = a => a.length ? a.filter(p => alive.has(p)).length / a.length : null;
    return [sh(H), sh(L), ids.length];
  }

  metrics(w) {
    const out = {};
    const cc = this.captureByCost(); out.capCheap = cc[0]; out.capCostly = cc[1];
    const cs = this.crashSurvival(); out.survHi = cs[0]; out.survLo = cs[1];
    const nc = this.crashNoCarrierSurvival(); out.survHiNC = nc[0]; out.survLoNC = nc[1]; out.nNoCar = nc[2];
    for (const k of ['N', 'C', 'Ccar', 'Cst', 'cx', 'depth', 'cap', 'dcc', 'dpl', 'slack', 'mult', 'skill', 'budget', 'adolPop', 'inn', 'ext', 'red', 'adol', 'rep', 'phi', 'links', 'tau', 'sig', 'rho']) {
      const v = this.tail(k, w); out[k] = Number.isNaN(v) ? null : v;
    }
    return out;
  }

  // mean of a series over the last `w` ticks (ignoring NaN)
  tail(key, w) {
    const a = this.series[key]; let s = 0, n = 0;
    for (let i = Math.max(0, a.length - w); i < a.length; i++) if (!Number.isNaN(a[i])) { s += a[i]; n++; }
    return n ? s / n : NaN;
  }
}

function* sweepJob(spec) {
  const m = new ABM(Object.assign({}, spec.params, { seed: spec.seed }));
  if (spec.schedule) m.schedule = spec.schedule.map(x => Object.assign({}, x));
  for (let i = 0; i < spec.ticks; i += 25) { m.run(Math.min(25, spec.ticks - i)); yield i / spec.ticks; }
  return m.metrics(spec.tail || Math.round(spec.ticks * 0.2));
}
function* rampJob(spec) {
  const m = new ABM(Object.assign({}, spec.params, { seed: spec.seed }));
  m.setParam(spec.param, spec.levels[0]);
  const up = [], down = [];
  const total = spec.levels.length * 2 * spec.L; let done = 0;
  function* pass(levels, out) {
    for (const v of levels) {
      m.setParam(spec.param, v);
      for (let i = 0; i < spec.L; i += 25) { const n = Math.min(25, spec.L - i); m.run(n); done += n; yield done / total; }
      out.push(m.metrics(Math.round(spec.L * 0.25)));
    }
  }
  yield* pass(spec.levels, up);
  yield* pass(spec.levels.slice().reverse(), down);
  down.reverse();
  return { up, down };
}
function makeJob(spec) { return spec.kind === 'ramp' ? rampJob(spec) : sweepJob(spec); }

root.ABM = ABM; root.ABM_makeJob = makeJob;
root.ABM_DEFAULTS = DEFAULTS;
root.ABM_KINDS = KINDS;
if (typeof module !== 'undefined') module.exports = { ABM, DEFAULTS, KINDS, makeJob };
})(typeof window !== 'undefined' ? window : globalThis);
