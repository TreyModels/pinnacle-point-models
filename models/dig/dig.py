"""P18: a reusable archaeological sampling filter.

dig(history, params, rng) -> observed record

history: dict with
    'ages'  : (T,) bin-centre ages in ka, oldest first (default grid AGES)
    'use'   : (S, T) float in [0, 1], share of the time the site-group uses the trait
    optional 'onset', 'kind'
Any model can build such a dict from its own output and pass it through the same dig.

Every number here is an assumption [A]; see docs/prereg/p18_dig_bias.md.
"""
import numpy as np

T_OLD, T_YOUNG, DT = 165.0, 40.0, 0.1
NBIN = int(round((T_OLD - T_YOUNG) / DT))
AGES = T_OLD - DT * (np.arange(NBIN) + 0.5)
GAP_KYR = 5.0
WIN_KYR = 5.0
HIGHSTAND_END = 118.0

# Hand-drawn sea-level curve (m), glacial shape only, NOT data [A].
_SEA_PTS = np.array([
    (165, -90), (155, -95), (145, -110), (138, -120), (132, -60), (128, 0), (124, 6), (118, 2),
    (113, -40), (108, -45), (104, -25), (100, -20), (93, -50), (88, -45), (84, -20), (78, -25),
    (72, -60), (67, -85), (62, -90), (57, -70), (50, -70), (45, -75), (40, -80)], float)


def sea_level(ages):
    a = _SEA_PTS[::-1]
    return np.interp(ages, a[:, 0], a[:, 1])


# ---------------------------------------------------------------- parameters
# name: (lo, hi, mid, scale)  scale in {'lin','log','int','choice'}
PARAM_SPACE = {
    'n_sites':      (5, 30, 17, 'int'),
    'layers_med':   (5, 40, 14, 'log'),
    'vol_med':      (0.05, 2.0, 0.32, 'log'),
    'vol_sdlog':    (0.5, 1.5, 1.0, 'lin'),
    'dens_med':     (0.5, 50.0, 5.0, 'log'),
    'dens_sdlog':   (0.5, 1.5, 1.0, 'lin'),
    'k_min':        (1, 3, 2, 'int'),
    'date_err':     (0.05, 0.20, 0.10, 'log'),
    'date_sys':     (0.0, 0.7, 0.35, 'lin'),
    'frac_dated':   (0.2, 1.0, 0.6, 'lin'),
    'pres_tau':     (50.0, 1000.0, 224.0, 'log'),
    'loss_tau':     (100.0, 2000.0, 447.0, 'log'),
    'occ_on':       (1.0, 10.0, 3.2, 'log'),
    'occ_off':      (1.0, 30.0, 5.5, 'log'),
    'coastal_frac': (0.3, 0.9, 0.6, 'lin'),
    'sea_thresh':   (-80.0, -40.0, -60.0, 'lin'),
    'low_sea_occ':  (0.0, 0.5, 0.25, 'lin'),
    'wash_prob':    (0.0, 0.5, 0.25, 'lin'),
    'drowned_frac': (0.0, 0.6, 0.3, 'lin'),
}
EFFORT = ('n_sites', 'layers_med', 'vol_med')


def mid_params():
    return {k: v[2] for k, v in PARAM_SPACE.items()}


def level(name, q):
    """Value of a parameter at quantile q in [0,1] of its range."""
    lo, hi, _, sc = PARAM_SPACE[name]
    if sc == 'log':
        return float(np.exp(np.log(lo) + q * (np.log(hi) - np.log(lo))))
    v = lo + q * (hi - lo)
    return int(round(v)) if sc == 'int' else float(v)


def draw_params(rng, fixed=None):
    p = {k: level(k, rng.random()) if PARAM_SPACE[k][3] != 'int'
         else int(rng.integers(PARAM_SPACE[k][0], PARAM_SPACE[k][1] + 1))
         for k in PARAM_SPACE}
    if fixed:
        p.update(fixed)
    return p


def n_total(params):
    return int(round(params['n_sites'] / (1.0 - params['drowned_frac'])))


# ---------------------------------------------------------------- histories
def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def _ar1(rng, n, tau_kyr, size=None):
    phi = np.exp(-DT / tau_kyr)
    s = np.sqrt(1 - phi ** 2)
    shape = (n,) if size is None else (n, size)
    e = rng.standard_normal(shape)
    x = np.empty(shape)
    x[0] = e[0]
    for t in range(1, n):
        x[t] = phi * x[t - 1] + s * e[t]
    return x


def _patchy(rng, S, onset_i):
    f_mean = rng.uniform(0.3, 0.8)
    lf = np.log(f_mean / (1 - f_mean)) + 1.0 * _ar1(rng, NBIN, rng.uniform(2, 20))
    f = _sig(lf)
    x = _ar1(rng, NBIN, rng.uniform(1, 10), S).T          # (S, T)
    use = (_sig(1.702 * x) < f[None, :]).astype(float)
    use[:, :onset_i] = 0
    none = use[:, onset_i:].sum(0) == 0
    if none.any():                                           # no loss of knowledge
        cols = np.where(none)[0] + onset_i
        use[np.argmin(x[:, cols], axis=0), cols] = 1
    return use


def make_history(kind, S, rng):
    lo, hi = (60, 80) if kind == 'd' else (110, 160)
    onset = rng.uniform(lo, hi)
    oi = int(np.searchsorted(-AGES, -onset))
    base = kind
    if kind == 'c':
        base = 'a' if rng.random() < 0.5 else 'b'
    if base == 'b':
        use = _patchy(rng, S, oi)
    else:
        use = np.zeros((S, NBIN))
        use[:, oi:] = 1
    gaps = []
    if kind == 'c':
        K = int(rng.integers(1, 5))
        while K > 0 and not gaps:
            for _ in range(300):
                L = rng.uniform(2, 15, K)
                starts = np.sort(rng.uniform(50 + L.max(), onset - 2, K))[::-1]   # gap older edges
                ends = starts - L
                ok = np.all(ends >= 50) and np.all(starts <= onset - 2)
                if ok and K > 1:
                    ok = np.all(ends[:-1] - starts[1:] >= 2)
                if ok:
                    gaps = list(zip(starts, ends))
                    break
            if not gaps:
                K -= 1
        for s0, e0 in gaps:
            use[:, (AGES <= s0) & (AGES > e0)] = 0
    return {'ages': AGES, 'use': use, 'onset': onset, 'kind': kind, 'base': base, 'gaps': gaps}


def truth(history):
    use, ages = history['use'], history['ages']
    anyu = use.max(0) > 0
    if not anyu.any():
        return dict(onset=np.nan, last_gap=np.nan, common=np.nan, n_gaps=0)
    oi = int(np.argmax(anyu))
    onset = ages[oi] + DT / 2
    # true gaps >= 5 kyr after onset
    off = ~anyu[oi:]
    lg, ng = onset, 0
    run = 0
    for t, o in enumerate(np.append(off, False)):
        if o:
            run += 1
        else:
            if run * DT >= GAP_KYR - 1e-9:
                ng += 1
                lg = ages[oi + t - 1] - DT / 2
            run = 0
    # common
    nw = int(round((T_OLD - T_YOUNG) / WIN_KYR))
    w = ((T_OLD - ages) // WIN_KYR).astype(int)
    share = np.array([(use[:, w == k].max(1) > 0).mean() for k in range(nw)])
    above = share > 0.5
    common = np.nan
    for k in range(nw):
        if above[k:].all():
            common = T_OLD - k * WIN_KYR
            break
    return dict(onset=onset, last_gap=lg, common=common, n_gaps=ng)


# ---------------------------------------------------------------- dig
def _occupation(rng, S, p, coastal):
    occ = np.zeros((S, NBIN), bool)
    on_b, off_b = p['occ_on'] / DT, p['occ_off'] / DT
    for s in range(S):
        t = 0
        state = rng.random() < on_b / (on_b + off_b)
        while t < NBIN:
            d = max(1, int(round(rng.exponential(on_b if state else off_b))))
            if state:
                occ[s, t:t + d] = True
            t += d
            state = not state
    low = sea_level(AGES) < p['sea_thresh']
    blk = (np.arange(NBIN) // 10)
    nb = blk[-1] + 1
    keep = rng.random((S, nb)) < p['low_sea_occ']
    mask = np.where(low[None, :], keep[:, blk], True)
    occ[coastal] &= mask[coastal]
    return occ


def dig(history, params, rng):
    p = params
    use = np.asarray(history['use'], float)
    ages = np.asarray(history.get('ages', AGES))
    assert ages.shape[0] == NBIN, 'history must be on the P18 grid'
    S = min(int(p['n_sites']), use.shape[0])
    coastal = rng.random(S) < p['coastal_frac']
    occ = history['occ'][:S] if 'occ' in history else _occupation(rng, S, p, coastal)
    cols = dict(site=[], j=[], true_age=[], u=[])
    for s in range(S):
        idx = np.flatnonzero(occ[s])
        if idx.size == 0:
            continue
        L = max(1, int(round(p['layers_med'] * np.exp(0.5 * rng.standard_normal()))))
        L = min(L, idx.size)
        hb = p.get('hiatus_break')               # post-hoc option: always break at empty spells >= hb kyr
        forced = np.flatnonzero(np.diff(idx) * DT >= hb) + 1 if hb else np.array([], int)
        nfree = max(0, L - 1 - forced.size)
        pool = np.setdiff1d(np.arange(1, idx.size), forced)
        free = rng.choice(pool, min(nfree, pool.size), replace=False) if nfree > 0 and pool.size else np.array([], int)
        brk = np.sort(np.concatenate([forced, free]).astype(int))
        L = brk.size + 1
        starts = np.concatenate([[0], brk])
        n = np.diff(np.concatenate([starts, [idx.size]]))
        ta = np.add.reduceat(ages[idx], starts) / n
        u = np.add.reduceat(use[s, idx], starts) / n
        cols['site'].append(np.full(L, s)); cols['j'].append(np.arange(L))
        cols['true_age'].append(ta); cols['u'].append(u)
    if not cols['site']:
        return _empty()
    site = np.concatenate(cols['site']); j = np.concatenate(cols['j'])
    ta = np.concatenate(cols['true_age']); u = np.concatenate(cols['u'])
    # washout of pre-highstand deposits at coastal sites, then age-dependent layer loss
    washed = coastal & (rng.random(S) < p['wash_prob'])
    keep = ~(washed[site] & (ta > HIGHSTAND_END))
    keep &= rng.random(ta.size) < np.exp(-(ta - T_YOUNG) / p['loss_tau'])
    site, j, ta, u = site[keep], j[keep], ta[keep], u[keep]
    n = ta.size
    if n == 0:
        return _empty()
    vol = p['vol_med'] * np.exp(p['vol_sdlog'] * rng.standard_normal(n))
    dens = p['dens_med'] * np.exp(p['dens_sdlog'] * rng.standard_normal(n))
    pres = np.exp(-(ta - T_YOUNG) / p['pres_tau'])
    count = rng.poisson(dens * vol * u * pres)
    pos = count >= p['k_min']
    # dating
    zs = rng.standard_normal(S)
    z = np.sqrt(p['date_sys']) * zs[site] + np.sqrt(1 - p['date_sys']) * rng.standard_normal(n)
    raw = ta * (1 + p['date_err'] * z)
    dated = rng.random(n) < p['frac_dated']
    obs = np.empty(n)
    for s in np.unique(site):
        m = np.flatnonzero(site == s)            # already in stratigraphic order (oldest first)
        d = dated[m]
        if not d.any():
            d = np.zeros(m.size, bool); d[rng.integers(m.size)] = True
        jj = np.arange(m.size)
        o = np.interp(jj, jj[d], raw[m][d])
        obs[m] = np.sort(o)[::-1]                # respect stratigraphic order
    obs = np.maximum(obs, 0.0)
    w = (obs <= T_OLD) & (obs >= T_YOUNG)
    return dict(site=site[w], strat=j[w], obs_age=obs[w], true_age=ta[w], u=u[w], vol=vol[w],
                count=count[w], pos=pos[w], n_sites=S)


def _empty():
    e = np.array([])
    return dict(site=e.astype(int), strat=e.astype(int), obs_age=e, true_age=e, u=e, vol=e,
                count=e.astype(int), pos=e.astype(bool), n_sites=0)


# ---------------------------------------------------------------- measures
def gaps(rec, G=GAP_KYR):
    """Return list of (older, younger, n_neg, n_neg_sites) between consecutive positive dates >= G."""
    P = np.sort(rec['obs_age'][rec['pos']])[::-1]
    negm = ~rec['pos']
    N = rec['obs_age'][negm]; Ns = rec['site'][negm]
    out = []
    for a, b in zip(P[:-1], P[1:]):
        if a - b >= G:
            inside = (N < a) & (N > b)
            out.append((a, b, int(inside.sum()), int(np.unique(Ns[inside]).size)))
    return out


def classify_gaps(gl):
    prim = [g for g in gl if g[2] >= 1]
    s1 = gl
    s2 = [g for g in gl if g[2] >= 3 and g[3] >= 2]
    return prim, s1, s2


def observed_dates(rec):
    P = np.sort(rec['obs_age'][rec['pos']])[::-1]
    if P.size == 0:
        return dict(first_seen=np.nan, possible=np.nan, last_gap=np.nan, common=np.nan)
    first = P[0]
    if P.size >= 2:
        R = P[0] - P[-1]
        possible = first + R * (0.05 ** (-1.0 / (P.size - 1)) - 1)
    else:
        possible = np.nan
    prim = classify_gaps(gaps(rec))[0]
    last_gap = min(g[1] for g in prim) if prim else first
    # common: well-dug sites
    sites = np.unique(rec['site'])
    tot = np.array([rec['vol'][rec['site'] == s].sum() for s in sites])
    well = sites[tot >= np.median(tot)]
    nw = int(round((T_OLD - T_YOUNG) / WIN_KYR))
    wk = np.clip(((T_OLD - rec['obs_age']) // WIN_KYR).astype(int), 0, nw - 1)
    share = np.full(nw, np.nan)
    inwell = np.isin(rec['site'], well)
    for k in range(nw):
        m = inwell & (wk == k)
        ss = np.unique(rec['site'][m])
        if ss.size >= 2:
            share[k] = np.mean([rec['pos'][m & (rec['site'] == s)].any() for s in ss])
    common = np.nan
    for k in range(nw):
        if np.isnan(share[k]) or share[k] <= 0.5:
            continue
        later = share[k:]
        later = later[~np.isnan(later)]
        if (later > 0.5).all():
            common = T_OLD - k * WIN_KYR
            break
    return dict(first_seen=first, possible=possible, last_gap=last_gap, common=common)


FEATURES = ['n_gap_p', 'n_gap_s1', 'n_gap_s2', 'max_gap_p', 'sum_gap_p', 'max_gap_s1', 'n_pos', 'n_neg_after',
            'frac_neg_after', 'n_sites_pos', 'flips', 'worst_win', 'evid_max', 'evid_sum', 'span']


def features(rec):
    gl = gaps(rec)
    prim, s1, s2 = classify_gaps(gl)
    pos = rec['pos']; obs = rec['obs_age']
    f = dict.fromkeys(FEATURES, 0.0)
    if pos.sum() == 0:
        return f
    first = obs[pos].max()
    after = obs <= first
    f['n_gap_p'], f['n_gap_s1'], f['n_gap_s2'] = len(prim), len(s1), len(s2)
    f['max_gap_p'] = max([g[0] - g[1] for g in prim], default=0.0)
    f['sum_gap_p'] = sum(g[0] - g[1] for g in prim)
    f['max_gap_s1'] = max([g[0] - g[1] for g in s1], default=0.0)
    f['n_pos'] = np.log1p(pos.sum())
    nneg = (after & ~pos).sum()
    f['n_neg_after'] = np.log1p(nneg)
    f['frac_neg_after'] = nneg / max(1, after.sum())
    f['n_sites_pos'] = np.unique(rec['site'][pos]).size
    fl = 0
    for s in np.unique(rec['site']):
        seq = pos[rec['site'] == s]            # stratigraphic order
        if seq.any():
            q = seq[np.argmax(seq):]
            q = q[:len(q) - np.argmax(q[::-1])]
            fl += int(np.sum(q[1:] & ~q[:-1]))   # returns after an absence
    f['flips'] = fl
    wk = ((T_OLD - obs) // WIN_KYR).astype(int)
    worst = 0
    for k in np.unique(wk[after]):
        m = after & (wk == k)
        if not pos[m].any():
            worst = max(worst, np.unique(rec['site'][m]).size)
    f['worst_win'] = worst
    dh = rec['count'][pos].sum() / max(1e-9, rec['vol'][pos].sum())
    ev = []
    for a, b, _, _ in prim:
        m = (~pos) & (obs < a) & (obs > b)
        ev.append(dh * rec['vol'][m].sum())
    f['evid_max'] = np.log1p(max(ev, default=0.0))
    f['evid_sum'] = np.log1p(sum(ev))
    f['span'] = first - T_YOUNG
    return f


def run_one(kind, params, rng):
    """Simulate one history and one dig; return a flat dict of outcomes."""
    S = n_total(params)
    h = make_history(kind, S, rng)
    tr = truth(h)
    rec = dig(h, params, rng)
    od = observed_dates(rec)
    ft = features(rec)
    out = dict(kind=kind, base=h['base'], K=len(h['gaps']),
               gap_len=float(np.mean([g[0] - g[1] for g in h['gaps']])) if h['gaps'] else 0.0,
               n_layers=int(rec['obs_age'].size), n_pos_layers=int(rec['pos'].sum()))
    out.update({'true_' + k: v for k, v in tr.items()})
    out.update({'obs_' + k: v for k, v in od.items()})
    out.update(ft)
    return out
