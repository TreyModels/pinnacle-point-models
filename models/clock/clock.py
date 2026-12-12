"""E2: broadcast clock vs local drifting convention vs no clock (pre-registered in docs/prereg/e2_clock.md).

Bands forage apart. A regime says when each band returns to the shared gathering place. Two or more bands who arrive
within W days of each other meet (a meeting day for each of them). Output: per model year, the pair meetings and the
number of meeting days of each band. models/clock/cult_clock.py turns these into knowledge transfer and a mortality buffer.

Regimes
  none     no rendezvous. Only background chance meetings of neighbouring bands (rate bg per pair per year).
  local    each band counts days. Interval T*(1+delta_i) + counting noise (sd sqrt(T*q) days). delta_i is a fixed
           per-band rate error (sd d). Bands that meet adopt a common phase (rendezvous meeting: restart from that day;
           chance meeting: average their planned dates). Nothing else re-synchronises them.
  moon     each band counts half-lunations (new or full moon, 14.765 d). Interval round(T/U) units. A miscount (Poisson,
           rate q per unit counted, +-1 unit) shifts the band by a whole unit. No drift. The moon is read directly
           at every arrival, so the day error (sd sd_moon) does not accumulate. Bands that meet adopt the rounded mean
           count. Same chance meetings as every regime.
  perfect  error-free convention (ceiling): everyone returns every T days.
Start: all bands in phase (a freshly agreed convention), the kindest start for the local regime.
"""
import numpy as np, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'cult_network'))
import cult
U = 29.53 / 2.0
YD = 365


def simulate(regime, T, d, q, seed, B=10, Y=1000, bg=0.05, w=1, sd_moon=0.5, coast_share=0.4):
    rng = np.random.default_rng(seed * 1000003 + 17)
    _, _, D = cult.layout(B, coast_share)
    pairs = [(a, b) for a in range(B) for b in range(a + 1, B) if D[a, b] <= 1.6]
    pc = [dict() for _ in range(Y)]
    nm = np.zeros((Y, B)); rv = np.zeros((Y, B))
    att = 0; hit = 0
    delta = rng.normal(0, d, B) if regime == 'local' else np.zeros(B)
    L = max(1, int(round(T / U)))
    sdT = math.sqrt(T * q)
    if regime == 'local' or regime == 'perfect':
        plan = [float(T)] * B
        k = None
    elif regime == 'moon':
        k = [L] * B
        plan = [U * k[i] + rng.normal(0, sd_moon) for i in range(B)]
    else:
        plan = None

    def moon_miscount():
        m = rng.poisson(L * q)
        return int(rng.choice([-1, 1], size=m).sum()) if m else 0

    for y in range(Y):
        if plan is not None:
            yend = YD * (y + 1)
            while True:
                rd = [int(round(x)) for x in plan]
                d0 = min(rd)
                if d0 >= yend: break
                grp = [i for i in range(B) if rd[i] <= d0 + w]
                yy = min(max(d0 // YD, 0), Y - 1)
                att += len(grp)
                if len(grp) >= 2:
                    hit += len(grp)
                    for i in grp: nm[yy, i] += 1; rv[yy, i] += 1
                    for a in range(len(grp)):
                        for b in range(a + 1, len(grp)):
                            key = (grp[a], grp[b]) if grp[a] < grp[b] else (grp[b], grp[a])
                            pc[yy][key] = pc[yy].get(key, 0) + 1
                if regime == 'perfect':
                    for i in grp: plan[i] = plan[i] + T
                elif regime == 'local':
                    for i in grp:
                        base = float(d0) if len(grp) >= 2 else plan[i]
                        plan[i] = base + T * (1 + delta[i]) + rng.normal(0, sdT)
                else:
                    kg = int(round(np.mean([k[i] for i in grp]))) if len(grp) >= 2 else None
                    for i in grp:
                        if kg is not None: k[i] = kg
                        k[i] += L + moon_miscount()
                        plan[i] = U * k[i] + rng.normal(0, sd_moon)
        # background chance meetings of neighbouring bands, resynchronise the plans
        for (a, b) in pairs:
            if rng.random() < bg:
                pc[y][(a, b)] = pc[y].get((a, b), 0) + 1; nm[y, a] += 1; nm[y, b] += 1
                if regime == 'local':
                    m = 0.5 * (plan[a] + plan[b]); plan[a] = plan[b] = m
                elif regime == 'moon':
                    kk = int(round(0.5 * (k[a] + k[b]))); k[a] = k[b] = kk
                    plan[a] = U * kk + rng.normal(0, sd_moon); plan[b] = U * kk + rng.normal(0, sd_moon)
    return dict(pairs=pc, nmeet=nm, rv=rv, attempts=att, hits=hit)


def metrics(sc, last=None):
    nm = sc['nmeet']; Y = nm.shape[0]
    s = slice(Y // 2, Y) if last is None else last          # drop the first half as burn-in for the clock layer
    return dict(enc=float(nm[s].mean()), enc_rv=float(sc['rv'][s].mean()), cover=float((nm[s] > 0).mean()),
                hit=float(sc['hits'] / sc['attempts']) if sc['attempts'] else float('nan'))
