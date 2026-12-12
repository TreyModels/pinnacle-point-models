"""P21 dig filter (after P18). Turns each arm's shore-use curve into a site record and asks
whether a digger could tell the arms apart.

Site: 60,000 years in units of 50 years. The coast is near or far in alternating episodes
(near: exponential, mean 4,000 years; far: mean 2,000). When far, nobody uses the shore.
When near, shore trips per band-year follow the arm's measured curve after a return
(first 60 years), then its steady level. Every arm sees the same episode sequence (paired).
A sampled layer holds shell with probability 1 - exp(-trips / 10) (trips = mean per band-year
in that unit). Layers per site: 10, 20, 50, 100, sampled at random depths.
A gap is two consecutive positive layers 5,000 or more years apart, or a positive layer
followed by 5,000+ years with no positive layer to the end of the sampled span.
"""
import numpy as np

SPAN, UNIT = 60_000, 50
NU = SPAN // UNIT


def episodes(rng, near_mean=4000, far_mean=2000):
    """Years since the coast last came near (or -1 when far), per unit."""
    since = -np.ones(NU, int)
    t = 0; near = rng.random() < 0.67
    while t < SPAN:
        dur = rng.exponential(near_mean if near else far_mean)
        a, b = int(t // UNIT), int(min(SPAN, t + dur) // UNIT)
        if near:
            since[a:b] = (np.arange(a, b) - a) * UNIT
        t += dur; near = not near
    return since


def trips(since, curve, steady):
    """Mean trips per band-year in each 50-year unit (0 when the coast is far)."""
    c = np.asarray(curve, float)
    ext = np.concatenate([c, np.full(2 * UNIT, steady)])
    k = (since // UNIT).clip(min=0)
    # unit k after a return covers years k*UNIT .. k*UNIT+49; past the curve it is steady
    first = ext[:UNIT].mean(); second = ext[UNIT:2 * UNIT].mean()
    out = np.where(k == 0, first, np.where(k == 1, second, steady))
    return np.where(since >= 0, out, 0.0)


def gaps(pos_years, span_end, min_gap=5000):
    """Count gaps of min_gap+ years in a sorted list of positive-layer dates."""
    if len(pos_years) == 0:
        return 1
    d = np.diff(pos_years)
    g = int((d >= min_gap).sum())
    if span_end - pos_years[-1] >= min_gap:
        g += 1
    return g


def site(rng, since, tr, n_layers):
    idx = np.sort(rng.choice(NU, n_layers, replace=False))
    p = 1 - np.exp(-tr[idx] / 10.0)
    pos = rng.random(n_layers) < p
    yrs = idx[pos] * UNIT
    return gaps(yrs, idx[-1] * UNIT), pos.mean()


def auc(a, b):
    """P(random a > random b) + half ties."""
    a = np.asarray(a); b = np.asarray(b)
    gt = (a[:, None] > b[None, :]).mean(); eq = (a[:, None] == b[None, :]).mean()
    return gt + 0.5 * eq


def compare(curves, n_sites=400, layers=(10, 20, 50, 100), seed=0):
    """curves: arm -> (curve list, steady trips). Returns rows of AUC vs base."""
    rng = np.random.default_rng(seed)
    eps = [episodes(rng) for _ in range(n_sites)]
    res = {}
    for arm, (cv, st) in curves.items():
        trs = [trips(e, cv, st) for e in eps]
        for nl in layers:
            r2 = np.random.default_rng(seed + nl)   # same layer draws in every arm
            g, f = zip(*[site(r2, e, t, nl) for e, t in zip(eps, trs)])
            res[(arm, nl)] = (np.array(g), np.array(f))
    rows = []
    for (arm, nl), (g, f) in res.items():
        gb, fb = res[('base', nl)]
        rows.append(dict(arm=arm, layers=nl, mean_gaps=float(g.mean()), share_2plus=float((g >= 2).mean()),
                         pos_share=float(f.mean()), auc_gaps=float(auc(g, gb)), auc_pos=float(auc(f, fb))))
    return rows
