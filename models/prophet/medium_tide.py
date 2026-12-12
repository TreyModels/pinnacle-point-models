"""P16: the spring-tide problem. Turns the real Mossel Bay tides into pay-offs and scores a five-number calendar rule.
Rule: centre (days after new/full moon), half-width (days), leave time (h), daily shift (h/day), seasonal change of the
half-width (days, twice-yearly wave peaking at the equinoxes). All pay-offs are shares of a day's food above staying inland.
"""
import os, sys
from types import SimpleNamespace
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'provisioning'))
import prov
LT = np.arange(4, 18, 0.5); HALF = 29.5306 / 2; NY = 9; KD = int(3 * 365.25); YEARS = 12
CACHE = {}

def _payoff(z, hr, rise, sett, calm, step, d, s, lo, hi):
    """Pay-off of leaving at each time in LT, days lo..hi. Nobody walks out in a storm, so stormy days pay 0."""
    day = (hr[None] >= rise[:, None]) & (hr[None] <= sett[:, None]); ex = (z < -0.75) & day
    V = np.zeros((hi - lo, len(LT)))
    for i in range(lo, hi):
        if not calm[i]: continue
        for j, l in enumerate(LT):
            V[i - lo, j] = prov.day_value(ex[i], hr, step, l, d, s, 2.5, rise[i], sett[i])[0] / 8 - 1 if l + d >= rise[i] - 0.01 else -2 * d / 8
    return V

def _angles(years):
    t0 = np.arange(int(years * 365.25)) - prov.LON / 360 + 0.5      # local noon
    s = 218.3165 + 13.17639648 * t0; h = 280.4661 + 0.98564736 * t0
    return ((s - h) % 360) / 360 * 29.5306, ((h - 280.4661) % 360) / 360 * 365.25

def gains(V, phase, doy, Q, noise):
    """Mean daily pay-off of each rule in Q over the days in V. noise: error (days) in reading the moon, rules x days."""
    x = (phase[None] + noise - Q[:, :1] + HALF / 2) % HALF - HALF / 2
    w = Q[:, 1:2] + Q[:, 4:5] * np.cos(4 * np.pi * (doy[None] - 80) / 365.25)
    j = np.clip(np.rint((Q[:, 2:3] + Q[:, 3:4] * x - LT[0]) / 0.5), 0, len(LT) - 1).astype(int)
    return (V[np.arange(V.shape[0])[None], j] * (np.abs(x) <= w)).mean(1)

def _fit(V, phase, doy, seed=0):
    """Best rule on the training years: random search, then shrinking local search."""
    rng = np.random.default_rng(seed); lo = np.array([0, 0.5, 4, 0, -2]); hi = np.array([HALF, 7, 16, 2, 2]); sd = (hi - lo) / 8
    Q = rng.uniform(lo, hi, (3000, 5)); f = lambda Q: np.concatenate([gains(V, phase, doy, q, 0.0) for q in np.array_split(Q, max(1, len(Q) // 100))])
    g = f(Q); top = Q[np.argsort(-g)[:10]]
    for k in range(12):
        C = np.vstack([top, np.clip(np.repeat(top, 40, 0) + rng.normal(0, 1, (400, 5)) * sd * 0.75 ** k, lo, hi)])
        g = f(C); top = C[np.argsort(-g)[:10]]
    return top[0]

def build(d, s):
    """Society's nine years (prov.run's test years, same weather) plus a target rule fitted on ten other years."""
    if (d, s) in CACHE: return CACHE[d, s]
    z, hr, rise, sett, _, season, step = prov.tides(YEARS + 10)
    nd = int(YEARS * 365.25); calm = np.random.default_rng(1).random(nd) < prov.CALM[season[:nd]]
    n2 = len(z); calm = np.concatenate([calm, np.random.default_rng(99).random(n2 - nd) < prov.CALM[season[nd:]]])
    phase, doy = _angles(YEARS + 10); n2 = min(n2, len(phase))
    Vt = _payoff(z, hr, rise, sett, calm, step, d, s, nd, n2)
    q = _fit(Vt, phase[nd:n2], doy[nd:n2])
    end = KD + NY * 365
    V = _payoff(z, hr, rise, sett, calm, step, d, s, KD, end).reshape(NY, 365, -1)
    old = prov.run(d=d, s=s, years=YEARS, daily=True)
    yr = lambda k: np.array(old[k])[:NY * 365].reshape(NY, 365)
    t = SimpleNamespace(d=d, s=s, V=V, phase=phase[KD:end].reshape(NY, 365), doy=doy[KD:end].reshape(NY, 365), qstar=q,
                        live=yr('live'), yesterday=yr('yesterday'), perfect=np.maximum(yr('perfect'), V.max(2)))
    t.best = np.array([score(t, q[None], y, np.zeros((1, 365)))[0] for y in range(NY)])
    CACHE[d, s] = t
    return t

def score(t, Q, year, noise):
    return gains(t.V[year], t.phase[year], t.doy[year], Q, noise)
