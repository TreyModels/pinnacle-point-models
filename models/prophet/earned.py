"""Earned pay-off for the prophet model (review fix 1, 12 Dec 2026).

The old tier_gain pays a full holder 0.9 x perfect + 0.1 x moon-day table, and a holder of moon, shift and season
0.5 x perfect + 0.5 x table. 'perfect' is an oracle that knows today's tide. The shares 0.9 and 0.5 are typed in.

This file builds what each tier can actually EARN on the same Mossel Bay tides, one hour inland (d = 1.0), with the
P16 scoring in medium_tide.py:

1. Rule. A five-number calendar rule (centre in days after new or full moon, half-width in days, leave time, daily shift
   of the leave time, seasonal change of the half-width), scored by medium_tide.gains on the tide pay-off table.
2. Moon reading. On every day the holder places today in the moon's cycle with a normal error of sd EYE days
   (EYE = 1.0, P16's eye error for a person who does not count). This is "the model's own moon reading".
3. Best rule. The rule is fitted (same random search plus shrinking local search as medium_tide._fit) on the ten
   training years medium_tide.build uses, but scored WITH the reading error (4 fixed noise draws), so the fitted rule
   is the best one a holder with that error could follow, not the best one for a perfect reader.
4. Tiers (pieces: moon count, daily shift, season, depth):
     full (all four)        -> best rule, all five numbers free
     ms (moon+shift+season) -> best rule with the half-width fixed at P16's default 3.7 days (depth not known)
   The other tiers keep the old prov.py strategies: moon -> moon-day table ('learned'), shift -> repeat yesterday,
   none -> watch the water ('live').
5. Nobody is forced to use a losing method. Each tier takes whichever of the methods it can build has the higher
   nine-year mean: full and ms choose among their rule, the table (needs the moon count), repeat yesterday (needs the
   shift) and watching; moon-only chooses table or watching; shift-only chooses yesterday or watching.
   (The old code has no such max; review finding 1, line 42.)
6. Scoring. Test days are the same 9 years (3,288 days) as daily_gain.json and daily_res.json, with the same weather.
   Each day's value is the mean over 64 independent reading-error draws.

Writes earned_gain.json: for each ratio, daily series per tier (same layout as daily_gain.json) plus the rules.
Run: python3 earned.py [EYE]   (EYE defaults to 1.0; EYE=0 gives the perfect-reader version, earned_gain_eye0.json)
"""
import json, os, sys
import numpy as np
import medium_tide as mt
import prov

HERE = os.path.dirname(os.path.abspath(__file__))
D = 1.0; NDAY = 3288; HALF = mt.HALF; LT = mt.LT
DEFAULT_HALF = 3.7


def daily(V, phase, doy, q, noise):
    """Per-day pay-off of one rule q (5,) on days V (days x leave times); noise (days,) or (R, days)."""
    x = (phase + noise - q[0] + HALF / 2) % HALF - HALF / 2
    w = q[1] + q[4] * np.cos(4 * np.pi * (doy - 80) / 365.25)
    j = np.clip(np.rint((q[2] + q[3] * x - LT[0]) / 0.5), 0, len(LT) - 1).astype(int)
    return V[np.arange(V.shape[0]), j] * (np.abs(x) <= w)


def fit(V, phase, doy, eye, fixed=None, seed=0, R=4):
    rng = np.random.default_rng(seed); lo = np.array([0, 0.5, 4, 0, -2.0]); hi = np.array([HALF, 7, 16, 2, 2.0])
    if fixed:
        for k, v in fixed.items(): lo[k] = hi[k] = v
    sd = (hi - lo) / 8
    N = np.random.default_rng(seed + 1).standard_normal((R, len(phase))) * eye

    def f(Q):
        out = []
        for c in np.array_split(Q, max(1, len(Q) // 100)):
            out.append(np.mean([mt.gains(V, phase, doy, c, N[r][None]) for r in range(R)], 0))
        return np.concatenate(out)
    Q = rng.uniform(lo, hi, (3000, 5)); g = f(Q); top = Q[np.argsort(-g)[:10]]
    for k in range(12):
        C = np.vstack([top, np.clip(np.repeat(top, 40, 0) + rng.normal(0, 1, (400, 5)) * sd * 0.75 ** k, lo, hi)])
        g = f(C); top = C[np.argsort(-g)[:10]]
    return top[0]


def build(s, eye):
    z, hr, rise, sett, _, season, step = prov.tides(mt.YEARS + 10)
    nd = int(mt.YEARS * 365.25); calm = np.random.default_rng(1).random(nd) < prov.CALM[season[:nd]]
    n2 = len(z); calm = np.concatenate([calm, np.random.default_rng(99).random(n2 - nd) < prov.CALM[season[nd:]]])
    phase, doy = mt._angles(mt.YEARS + 10); n2 = min(n2, len(phase))
    Vt = mt._payoff(z, hr, rise, sett, calm, step, D, s, nd, n2)
    q_full = fit(Vt, phase[nd:n2], doy[nd:n2], eye)
    q_ms = fit(Vt, phase[nd:n2], doy[nd:n2], eye, fixed={1: DEFAULT_HALF})
    a, b = mt.KD, mt.KD + NDAY
    V = mt._payoff(z, hr, rise, sett, calm, step, D, s, a, b)
    ph, dy = phase[a:b], doy[a:b]
    noise = np.random.default_rng(2024).standard_normal((64, NDAY)) * eye
    rule = lambda q: daily(V, ph, dy, q, noise).mean(0)
    return dict(full_rule=rule(q_full), ms_rule=rule(q_ms), q_full=q_full, q_ms=q_ms)


def tiers(s, eye):
    old = {k: np.array(v) for k, v in json.load(open(os.path.join(HERE, 'daily_gain.json')))[s].items()}
    r = build(float(s), eye)
    pick = lambda opts: max(opts, key=lambda o: o[1].mean())
    live, yest, tab = ('live', old['live']), ('yesterday', old['yesterday']), ('learned', old['learned'])
    choice = dict(full=pick([('rule', r['full_rule']), tab, yest, live]), ms=pick([('rule', r['ms_rule']), tab, yest, live]),
                  moonshift=pick([tab, yest, live]), moon=pick([tab, live]), shift=pick([yest, live]), none=live)
    out = {k: v[1].tolist() for k, v in choice.items()}
    meta = dict(q_full=r['q_full'].tolist(), q_ms=r['q_ms'].tolist(), full_rule_mean=float(r['full_rule'].mean()),
                ms_rule_mean=float(r['ms_rule'].mean()), method={k: v[0] for k, v in choice.items()},
                mean={k: float(v[1].mean()) for k, v in choice.items()},
                old_mean={k: float(v.mean()) for k, v in old.items()},
                typed_full=float((0.9 * old['perfect'] + 0.1 * old['learned']).mean()),
                typed_ms=float((0.5 * old['perfect'] + 0.5 * old['learned']).mean()))
    return out, meta


if __name__ == '__main__':
    eye = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
    res = {}; M = {}
    for s in ('1.5', '3.0', '4.5'):
        res[s], M[s] = tiers(s, eye); print(s, json.dumps(M[s]), flush=True)
    name = 'earned_gain.json' if eye == 1.0 else 'earned_gain_eye%g.json' % eye
    json.dump(dict(eye=eye, d=D, series=res, meta=M), open(os.path.join(HERE, name), 'w'))
