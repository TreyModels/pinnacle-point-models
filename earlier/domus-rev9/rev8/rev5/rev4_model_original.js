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
  jw: 0.45, G: 1.5, B0: 2.5, cb: 6, f0: 0.05, fmax: 0.25, poolBase: 0.25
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
    this.nB = P.nBands;
    const nB = this.nB, rng = this.rng;
    // practices
    this.pc = new Float32Array(MAXP); this.pb = new Float32Array(MAXP);
    this.pkind = new Uint8Array(MAXP); this.ptag = new Int8Array(MAXP);
    this.pmat = new Float32Array(MAXP);
    this.pp1 = new Int32Array(MAXP).fill(-1); this.pp2 = new Int32Array(MAXP).fill(-1);
    this.pdepth = new Uint8Array(MAXP); this.pbirth = new Int32Array(MAXP);
    this.pext = new Int32Array(MAXP).fill(-1); this.porigDead = new Int32Array(MAXP).fill(-1);
    this.pcar = new Int32Array(MAXP);
    this.effv = new Float32Array(MAXP);
    this.mark = new Int32Array(MAXP); this.stamp = 0;
    this.bandCount = new Int16Array(nB * MAXP);
    this.stock = new Float32Array(nB * MAXP);
    this.qual = new Uint8Array(nB * MAXP);
    this.nextP = 0;
    this.live = [];
    this.totalInnov = 0; this.totalExt = 0;
    this.innovByClass = [0, 0, 0]; // decayed counts: children, adolescents, adults
    this.regime = 0; this.cl = 0;
    this.windowPop = P.window; this.fidPop = P.fidelity;
    this.events = []; this.schedule = []; this.full = false;
    this.preCrash = null;
    this.series = { t: [], N: [], C: [], Ccar: [], Cst: [], cx: [], depth: [], cap: [], dcc: [], dpl: [], slack: [], mult: [], skill: [], budget: [], adolPop: [], inn: [], ext: [], red: [], adol: [], rep: [], phi: [], links: [], tau: [], sig: [], rho: [] };
    this.innRate = 0; this.extRate = 0; this.dccEma = 0; this.capture = 0; this.captureN = 0;
    // bands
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
    // founders: four ape-grade traditions
    for (let k = 0; k < 4; k++) this.newPractice({ c: 3, b: 0.08, kind: 0, tag: -1, mat: 0.3, p1: -1, p2: -1, depth: 0, orig: null });
    for (const b of this.bands) {
      for (let k = 0; k < 16; k++) this.spawn(b, Math.floor(rng() * 40), true);
    }
    this.refreshLive();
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

  spawn(b, age, founder, motherG) {
    const rng = this.rng, P = this.P;
    const a = {
      id: this.nextAgentId++, age, sex: rng() < 0.5 ? 0 : 1, band: b.idx,
      w: clamp(Math.round(this.windowPop + this.gauss()), 8, 30),
      know: new Set(), target: -1, prog: 0, tcost: 0, orig: null, mult: 1,
      g: motherG == null ? 1 : motherG,
      litProg: 0, lit: P.cLit <= 0 ? 1 : 0
    };
    if (founder && age >= 8) for (let p = 0; p < 4; p++) this.acquire(a, b, p);
    b.agents.push(a);
    return a;
  }

  acquire(a, b, p) {
    if (a.know.has(p)) return;
    a.know.add(p);
    this.bandCount[b.idx * MAXP + p]++;
    this.pcar[p]++;
  }

  newPractice(o) {
    if (this.nextP >= MAXP) { this.full = true; return -1; }
    const p = this.nextP++;
    this.pc[p] = o.c * this.P.costScale; this.pb[p] = o.b; this.pkind[p] = o.kind; this.ptag[p] = o.tag;
    this.pmat[p] = o.mat; this.pp1[p] = o.p1; this.pp2[p] = o.p2;
    this.pdepth[p] = o.depth; this.pbirth[p] = this.t;
    this.live.push(p);
    return p;
  }

  removeAgent(a) {
    const off = a.band * MAXP;
    for (const p of a.know) { this.bandCount[off + p]--; this.pcar[p]--; }
    if (a.orig) for (const p of a.orig) if (this.porigDead[p] < 0) this.porigDead[p] = this.t;
    a.dead = true;
  }

  refreshLive() {
    const nl = [];
    const nB = this.nB, st = this.stock;
    for (const p of this.live) {
      let keep = this.pcar[p] > 0;
      if (!keep) for (let b = 0; b < nB; b++) if (st[b * MAXP + p] >= 0.3) { keep = true; break; }
      if (keep) nl.push(p);
      else {
        this.pext[p] = this.t; this.totalExt++; this.extRate += 1;
        for (let b = 0; b < nB; b++) st[b * MAXP + p] = 0;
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
      for (let p = 0; p < this.nextP; p++) this.stock[b.idx * MAXP + p] = 0;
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
    for (const ev of this.schedule) {
      if (ev.t !== t || ev.done) continue;
      ev.done = true;
      if (ev.set) { for (const k in ev.set) this.setParam(k, ev.set[k]); this.events.push({ t, label: ev.label || 'Parameters change' }); }
      if (ev.crash) this.crash(ev.crash, ev.mark);
      if (ev.isolate) this.isolate(ev.isolate);
      if (ev.restore) this.restore();
    }
    const bands = this.bands;
    // climate
    if (rng() < 0.02 * P.climateVar) { this.regime = (this.regime + 1 + Math.floor(rng() * (NREG - 1))) % NREG; }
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
      for (const tie of b.ties) {
        const o = bands[tie.to];
        if (!o.open) continue;
        if (rng() < (tie.long ? b.rhoEff : pn)) b.active.push(tie.to);
      }
    }
    // availability of practices for learners in each band
    const qual = this.qual, bc = this.bandCount, st = this.stock;
    for (const b of bands) {
      b.avail.length = 0;
      const off = b.idx * MAXP;
      let Ist = 0, Inet = 0, Itch = 0, repN = 0;
      for (const p of this.live) {
        let q = 0;
        const cnt = bc[off + p];
        if (cnt > 0) { q = 3; repN++; }
        else if (st[off + p] >= 0.3) q = 1;
        else {
          for (let k = 0; k < b.active.length; k++) if (bc[b.active[k] * MAXP + p] > 0) { q = 2; break; }
        }
        qual[off + p] = q;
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
      const Reff = clamp(b.rich * Math.exp(this.cl + b.loc), 0.3, 2.6);
      let Pb = 0, Need = 0, nd = 0, nFem = 0, femMult = 0, mAdult = 0, nAdult = 0, bSum = 0;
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
        Pb += wt * P.y0 * Reff * mult * dens;
        Need += need;
        if (a.sex === 0 && age >= 15 && age < 45) { nFem++; femMult += mult; }
      }
      const phi = Need > 0 ? Pb / Need : 1;
      b.phi = phi;
      const S = Math.max(0, Pb - Need);
      const F = P.devShare * S * (P.coop + (1 - P.coop) * P.poolBase);
      const Rf = S - F;
      b.S = S; b.F = F; b.nd = nd; ndAll += nd;
      sumF += F; sumS += S;
      const meanMult = nAdult > 0 ? mAdult / nAdult : 1;
      b.mult = meanMult; b.skillB = nAdult ? bSum / nAdult : 0;
      sumMult += mAdult; nProd += nAdult;
      const cS = P.jw * P.y0 * Reff * dens * meanMult;
      const sNext = nd > 0 ? clamp(F / (nd * cS), 0, 1) : 0;
      // survival
      const starve = phi < 1 ? Math.min(0.6, 0.6 * (1 - phi)) : 0;
      const survivors = [];
      for (const a of ags) {
        let hz = baseHazard(a.age) + starve * (a.age < 5 ? 1.5 : 1);
        if (a.age >= 80 || rng() < hz) this.removeAgent(a); else survivors.push(a);
      }
      // births
      const pb = clamp(P.f0 + Rf / (Math.max(1, nFem) * P.cb), 0, P.fmax);
      const newborns = [];
      const meanFemMult = femMult > 0 ? femMult / nFem : 1;
      for (const a of survivors) {
        const fitnessWeight = P.gSelect > 0 ? Math.min(2, a.mult / meanFemMult) : 1;
        if (a.sex === 0 && a.age >= 15 && a.age < 45 && rng() < pb * fitnessWeight) newborns.push(a);
      }
      // learning and innovation (survivors only)
      const sCur = b.s;
      // upkeep: the band's common repertoire (practices known by at least half its adults), weighted by learning cost
      let comTot = 0; const com = [];
      if (P.maint > 0) {
        const off = b.idx * MAXP, half = Math.max(1, 0.5 * nAdult);
        for (const p of this.live) if (bc[off + p] >= half) { com.push(p); comTot += this.pc[p]; }
      }
      const fidEff = clamp(this.fidPop + (1 - this.fidPop) * 0.5 * b.tauEff, 0, 1);
      const social = 1 + 0.35 * P.fireSocial;
      for (const a of survivors) {
        const age = a.age;
        let learnT = 0, expT = 0;
        if (age >= 5 && age < a.w) {
          const slack = P.Lmax * sCur;
          // backlog: cost-weighted share of the common repertoire this learner has not yet mastered
          let back = 0;
          if (comTot > 0) { let miss = 0; for (const p of com) if (!a.know.has(p)) miss += this.pc[p]; back = miss / comTot; }
          const crowd = 1 - clamp(P.maint, 0, 1) * back;
          const xs = (age < 12 ? 0.1 : P.explore) * crowd;
          learnT = slack * (1 - xs); expT = slack * xs;
          sSum += sCur; ndTot++;
        } else if (age >= a.w) {
          learnT = P.Lmax * P.adultLearn * (age >= 55 ? 0.5 : 1);
          expT = P.Lmax * P.adultExplore * (age >= 55 ? 0.3 : 1);
        }
        if (P.cLit > 0 && a.lit < 1 && learnT > 0) {
          const invest = Math.min(learnT, P.cLit - a.litProg);
          a.litProg += invest;
          a.lit = clamp(a.litProg / P.cLit, 0, 1);
          learnT -= invest;
        }
        if (learnT > 0) this.learn(a, b, learnT * social, fidEff);
        const gEff = P.gEffect === 0 ? 1 : a.g;
        if (expT > 0 && rng() < 1 - Math.exp(-0.006 * P.innov * P.cog * gEff * expT)) {
          if (this.innovate(a, b)) {
            newInnov++;
            this.innovByClass[age < 12 ? 0 : age < a.w ? 1 : 2] += 1;
          }
        }
      }
      for (const m of newborns) this.spawn(b, 0, false, m.g);
      for (const a of survivors) a.age++;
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
      const cands = b.ties.map(x => bands[x.to]).filter(o => o.open && o.agents.length < 6);
      if (!cands.length) continue;
      const tgt = cands[Math.floor(rng() * cands.length)];
      const movers = [];
      const pool = b.agents.filter(a => a.age >= 5 && a.age < 40);
      for (let k = 0; k < 8 && pool.length; k++) movers.push(pool.splice(Math.floor(rng() * pool.length), 1)[0]);
      for (const a of movers) this.moveAgent(a, b, tgt);
      b.agents = b.agents.filter(a => a.band === b.idx);
    }
    // storage deposit and decay
    for (const b of bands) {
      const off = b.idx * MAXP;
      for (const p of this.live) {
        const cnt = bc[off + p];
        let s = st[off + p];
        if (cnt > 0 && b.sigEff > 0 && rng() < b.sigEff * this.pmat[p] * Math.min(1, cnt / 2)) s = 1;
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
    // bookkeeping
    this.record(sumF, sumS, sumMult, nProd, sSum, ndTot, newInnov, sumB, ndAll);
    return this;
  }

  moveAgent(a, from, to) {
    const fo = from.idx * MAXP, tf = to.idx * MAXP;
    for (const p of a.know) { this.bandCount[fo + p]--; this.bandCount[tf + p]++; }
    a.band = to.idx; a.target = -1; a.prog = 0;
    to.agents.push(a);
  }

  meanRepertoire() {
    let s = 0, n = 0;
    for (const b of this.bands) for (const a of b.agents) if (a.age >= a.w) { s += a.know.size; n++; }
    return n ? s / n : 0;
  }

  learn(a, b, learnT, fidEff) {
    const rng = this.rng, qual = this.qual, off = b.idx * MAXP;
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
      const eff = (q === 3 ? 1 + b.tauEff * 1.5 : q === 2 ? 0.7 : this.P.traceUse * traceSkill) * cogEff;
      const need = (a.tcost - a.prog) / eff;
      if (T >= need) {
        T -= need;
        if (rng() < fidCognitive) { this.acquire(a, b, p); a.target = -1; a.prog = 0; }
        else a.prog = 0;
      } else { a.prog += T * eff; T = 0; }
    }
  }

  pickTarget(a, b) {
    const av = b.avail, n = av.length;
    if (!n) return -1;
    const rng = this.rng, P = this.P, off = b.idx * MAXP;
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
      const qf = q === 3 ? 1 : q === 2 ? 0.6 : 0.85 * P.traceUse;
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

  innovate(a, b) {
    const rng = this.rng, P = this.P;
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
