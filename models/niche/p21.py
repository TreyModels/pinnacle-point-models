"""P21: a carnivore-baseline null against a constructed niche (pre-registered in docs/prereg/p21_niche.md).

The test of section 8.2 of docs/brainstorm/2026-12-12-mechanism-review.md.

Agents start with the carnivore baseline only. They learn by trial that one visible sign predicts a hidden good later
("when the moon looks like k tonight, the shore pays L days from now"), and they follow others (a band goes when any
member's rule says go; newcomers and adults copy rules they see in use). They have no words, counts or teaching.

Food comes only from the reconstructed Mossel Bay tide (models/tide_abm/tide.py physics, through
models/numeracy/p20.daily_tide) and a seasonal calm sea. Nobody is paid a typed-in share of a perfect forecast.

World fixes (review 8.2):
  1. Yesterday's tide is known only to bands that were at the shore (persistence habit needs a visit).
  2. Decisions are made L days ahead (L swept 1 to 14).
  3. Two or more bands at the shore on the same day each gain G_meet inland days per person (swept from 0).

Arms: baseline, lore (stories in heads), trace (persistent marks at the shore naming the cue that led the trip),
decoy (same marks, same number and life, random cue), place (marks that say only "people ate here"),
moon (band convention "go to the shore L days after the moon looks like k"), scrambled (the same convention keyed to a
drifting 28-day decoy cycle).

Attention: K slots. A kept rule takes a slot. A candidate under test takes a slot for a year. A story about something not
in use (a dormant story) takes a slot to be told. slots='fixed': dormant stories are told first, search gets what is left
(P17). slots='priced': search for a problem the agent knows is open displaces dormant stories and idle rules; stories are
told only with spare room. No arm gets a learning multiplier: a story or a mark only chooses which candidate is tested, and a search
uses a story or mark with probability q_point (the same for both), else a random candidate.
"""
import numpy as np, math, os, sys, json, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'numeracy'))
import p20  # only for daily_tide (tide.py physics) and the seasonal calm table

YD = 365
NMOON = 8                     # moon shapes (45 degrees each); shape 0 (new moon) is never seen
NTRUEPOOL = 16                # tide candidates 0..7 moon shapes, 8..15 decoy-cycle shapes, 16..M-1 noise signs
P_NOISE_FIRE = 1.0 / 8        # a noise sign is in a given state on 1 night in 8
NO = 3                        # other problems (rain/fish, vultures/carcass, ...) that always pay

DEFAULTS = dict(
    arm='baseline', slots='priced', L=3, M=1024, G_meet=1.0, seed=1,
    B=6, N=12, K=4, MEM=6,
    sched='break', Y0=400, BREAK=100, YRET=300, Ylong=20000,
    V=3.0, p_opp=0.02, search=0.8, u_test=1.0, lam=0.8,
    M_O=256, rho_O=0.02, v_O=8.0, f_idle=0.1, f_story=0.2,
    p_obs=0.05, phi_rule=0.6, phi_story=0.6, p_tell=0.3, beta=5.0, fscale=10.0,
    hazard=0.025, amax=70, mig=0.02, agenda_years=5,
    p_dep=0.05, trace_life=1000.0, q_point=0.5,
    q_name=1.0, mark_noise=0.0,   # P21b: share of marks that name a cue; share of naming marks that name a wrong cue
    mu_c=0.05, p_adopt=0.3, delta_c=0.02,
    decoy_period=28.0, rec=1)

ARMS = ('baseline', 'lore', 'trace', 'decoy', 'place', 'moon', 'scrambled')
CLOUD = lambda calm: 0.15 + 0.35 * (1 - calm)   # cloudy-night probability, as P20 [A]


def schedule(P, rng):
    """need[y] = 1 when the shore is within reach and pays. 'break': Y0 on, BREAK off, YRET on.
    'long': Y0 on, then alternating off U(100, 3000) and on U(200, 2000) years until Ylong."""
    if P['sched'] == 'break':
        return np.r_[np.ones(P['Y0'], np.int8), np.zeros(P['BREAK'], np.int8), np.ones(P['YRET'], np.int8)]
    srng = np.random.default_rng(P['seed'] + 7 * 10**6)       # same sea-level history for every arm of a seed
    s = [np.ones(P['Y0'], np.int8)]; tot = P['Y0']; on = False
    while tot < P['Ylong']:
        d = int(srng.uniform(200, 2000)) if on else int(srng.uniform(100, 3000))
        s.append(np.full(d, 1 if on else 0, np.int8)); tot += d; on = not on
    return np.concatenate(s)[:P['Ylong']]


def environment(nyears, seed, decoy_period=28.0, walk=1.0):
    """Daily good-shore flag g, moon shape seen (-1 unseen) and decoy-cycle shape seen, for nyears (+1 lead year).
    The tide repeats its 19-year table; calm sea and cloud are drawn per day."""
    rng = np.random.default_rng(seed)
    ok, el, mo = p20.daily_tide(9.0, walk)
    ny = ok.shape[0]
    yi = np.arange(nyears + 1) % ny
    okd = ok[yi].ravel(); eld = el[yi].ravel(); mod = mo[yi].ravel()
    calm12 = p20.CALM12
    calm = rng.random(okd.size) < calm12[mod]
    g = okd & calm
    st = (((eld + 22.5) % 360) // 45).astype(np.int8)
    cloud = rng.random(okd.size) < CLOUD(calm12[mod])
    vis = ~cloud & (st != 0) & ~(((st == 1) | (st == 7)) & (rng.random(okd.size) < 0.5))
    moon = np.where(vis, st, -1).astype(np.int8)
    d = np.arange(okd.size)
    ph = rng.random() * decoy_period
    dec = (((d + ph) % decoy_period) / decoy_period * NMOON).astype(np.int8) % NMOON
    dec = np.where(rng.random(okd.size) < 0.9, dec, -1).astype(np.int8)
    return g, moon, dec


def fire_masks(moon, dec, t0, L):
    """Fire masks (16, 365) for the 16 structured tide candidates on days t0..t0+364: go on day d if the stream
    looked like k on night d-L. t0 >= L is guaranteed by the lead year."""
    mo = moon[t0 - L:t0 - L + YD]; de = dec[t0 - L:t0 - L + YD]
    F = np.zeros((NTRUEPOOL, YD), bool)
    for k in range(NMOON):
        F[k] = mo == k; F[NMOON + k] = de == k
    return F


def works_table(L, seed, V, decoy_period=28.0, years=19):
    """Held-out check (separate weather draw): which structured candidates work at lead L.
    Works = fires at least 6 times a year and precision >= max(1/V, 1.5 x base rate)."""
    g, moon, dec = environment(years, seed + 5 * 10**6, decoy_period)
    fire = np.zeros(NTRUEPOOL); succ = np.zeros(NTRUEPOOL)
    for y in range(1, years):
        F = fire_masks(moon, dec, y * YD, L); gy = g[y * YD:(y + 1) * YD]
        fire += F.sum(1); succ += (F & gy).sum(1)
    base = g[YD:].mean()
    prec = succ / np.maximum(fire, 1); per_year = fire / (years - 1)
    w = (per_year >= 6) & (prec >= max(1.0 / V, 1.5 * base))
    return w, prec, base


def persist(base, prevP, prevG, gy, usep, L):
    """Band presence with the persistence habit: a band that saw a good shore on day d goes back on day d+L
    (if its habit record pays). Only bands that were there know (world fix 1). prevP/prevG: last L days of last year."""
    ext = np.concatenate([prevP, base], 1); gext = np.concatenate([prevG, gy])
    for _ in range(YD // L + 2):
        trig = ext[:, :-L] & gext[None, :-L]
        new = base | (trig & usep[:, None])
        if np.array_equal(new, ext[:, L:]): break
        ext[:, L:] = new
    return ext[:, L:].copy()


def tide_test(nf, sg, u_test, V, rng):
    """A year's test of tide candidates. nf: days each candidate fired; sg: good days among them. The tester acts on a
    share u_test of firing days and keeps the cue if the lower 95% bound of its success rate exceeds 1/V.
    The same for every arm: where the candidate came from (search, story, mark) does not enter."""
    m = rng.binomial(nf, u_test); s = rng.binomial(m, sg / np.maximum(nf, 1))
    a_ = 1 + s; b_ = 1 + m - s
    lb = a_ / (a_ + b_) - 1.645 * np.sqrt(a_ * b_ / ((a_ + b_) ** 2 * (a_ + b_ + 1)))
    return lb > 1.0 / V, V * s - m


def run(**kw):
    P = dict(DEFAULTS); P.update(kw)
    arm = P['arm']; assert arm in ARMS, arm
    fixed = P['slots'] == 'fixed'
    rng = np.random.default_rng(P['seed'] * 1000 + (0 if fixed else 3))
    rng_m = np.random.default_rng(P['seed'] * 1000 + 555)   # P21b mark-content draws only   # same stream in every arm (paired)
    B, N, K, MEM = P['B'], P['N'], P['K'], P['MEM']; n = B * N; NREJ = 6
    L, M, V, Gm = P['L'], P['M'], P['V'], P['G_meet']; pbe = 1.0 / V
    need = schedule(P, rng); Y = len(need)
    # same tide, weather, moon and decoy for every arm of a seed (paired worlds)
    g, moon, dec = environment(Y, P['seed'], P['decoy_period'])
    W, wprec, wbase = works_table(L, P['seed'], V, P['decoy_period'])
    works_arr = np.where(W)[0]
    lore = arm == 'lore'; tr_pair = arm == 'trace'; tr_decoy = arm == 'decoy'; tr_place = arm == 'place'
    traces_on = tr_pair or tr_decoy or tr_place
    conv_on = arm in ('moon', 'scrambled'); conv_stream = dec if arm == 'scrambled' else moon
    conv_off = NMOON if arm == 'scrambled' else 0    # convention shape k is tide candidate conv_off + k
    cmin = 0 if arm == 'scrambled' else 1             # a convention is keyed to a shape people can see (no new moon)
    # ---- people
    band = np.repeat(np.arange(B), N); age = rng.integers(15, 60, n)
    rc = -np.ones((n, K), int); rj = -np.ones((n, K), int)       # kept rules: candidate, problem (0 tide, 1..NO other)
    ra = np.ones((n, K)); rb = np.ones((n, K))                    # running success / failure record
    sc = -np.ones((n, MEM), int); sj = -np.ones((n, MEM), int)   # story memory (lore arm)
    rej = -np.ones((n, NREJ), int); rejp = np.zeros(n, int)       # last tide cues this person tried and rejected
    told = np.zeros((n, MEM), bool)
    fit = np.zeros(n)
    otrue = rng.integers(0, P['M_O'], NO)
    BIG = 10**6
    # ---- band state
    lastgood = np.full(B, -10**6); pa = np.ones(B); pb = np.ones(B)     # persistence habit record
    conv = -np.ones(B, int); cv = np.zeros(B); cn = np.zeros(B)
    trace_c = {}   # candidate -> number of marks at the shore (pair and decoy arms)
    place_n = 0
    life_keep = math.exp(-1.0 / P['trace_life'])
    prevP = np.zeros((B, L), bool); prevG = np.zeros(L, bool)            # last L days of last year (persistence)
    # ---- outputs
    prac = np.zeros(Y, np.int8); prac_rule = np.zeros(Y, np.int8)
    shared = np.full(Y, np.nan); food = np.full(Y, np.nan); freesl = np.zeros(Y); tellsl = np.zeros(Y)
    tstory = np.zeros(Y); ntrace = np.zeros(Y); nconv_work = np.zeros(Y); ntide_rule = np.zeros(Y)
    presdays = np.full(Y, np.nan); convs = -np.ones((Y, B), np.int8)
    ar = np.arange(n)
    for y in range(Y):
        t0 = (y + 1) * YD                      # day index (year 0 of the environment is the lead year)
        act = bool(need[y])
        to = rng.random(NO) < P['rho_O']        # other problems turn over
        if to.any(): otrue[to] = rng.integers(0, P['M_O'], int(to.sum()))
        credit = np.zeros(n)
        visited = np.zeros(B, bool)
        if act:
            gy = g[t0:t0 + YD]; F = fire_masks(moon, dec, t0, L)
            Fs = F.sum(1); FG = (F & gy[None]).sum(1); gbar = float(gy.mean())
            # ---- band presence: kept tide rules (members follow), convention, opportunistic visits
            P0 = rng.random((B, YD)) < P['p_opp']
            rule_mask = np.zeros((B, YD), bool); ledby = -np.ones((B, YD), int)
            rows, cols = np.where(rj == 0)
            if len(rows):
                cands = rc[rows, cols]; st = cands < NTRUEPOOL
                cs_ = np.where(st, cands, 0)
                sgv = np.where(st, FG[cs_], 0); nfv = np.where(st, Fs[cs_], 0)
                noise_masks = {}
                for q in np.where(~st)[0]:
                    key = (int(band[rows[q]]), int(cands[q]))
                    if key not in noise_masks: noise_masks[key] = rng.random(YD) < P_NOISE_FIRE
                    f = noise_masks[key]; nfv[q] = f.sum(); sgv[q] = (f & gy).sum()
                np.add.at(credit, rows, V * sgv - nfv)
                ra[rows, cols] += sgv; rb[rows, cols] += nfv - sgv
                for b in range(B):
                    for c in np.unique(cands[band[rows] == b]):
                        f = F[c] if c < NTRUEPOOL else noise_masks[(b, int(c))]
                        rule_mask[b] |= f
                        if traces_on: ledby[b][f & (ledby[b] < 0)] = c
            conv_mask = np.zeros((B, YD), bool)
            if conv_on:
                cstr = conv_stream[t0 - L:t0 - L + YD]
                for b in range(B):
                    if conv[b] >= 0: conv_mask[b] = cstr == conv[b]
            base = P0 | rule_mask | conv_mask
            usep = (pa / (pa + pb)) >= pbe
            pres = persist(base, prevP, prevG, gy, usep, L)
            ponly = pres & ~base
            pa = P['lam'] * pa + (ponly & gy[None]).sum(1); pb = P['lam'] * pb + (ponly & ~gy[None]).sum(1)
            prevP = pres[:, -L:].copy(); prevG = gy[-L:].copy()
            nb = pres.sum(0); sh = nb >= 2
            visited = pres.any(1)
            goodseen = (pres & gy[None]).any(1); lastgood[goodseen] = y
            bfood = ((V * gy[None] - 1) * pres).sum(1) + Gm * (pres & sh[None]).sum(1)
            shared[y] = float(sh.sum()); food[y] = float(bfood.mean()); presdays[y] = float(pres.sum(1).mean())
            if conv_on:                              # convention record and change
                cv = P['lam'] * cv + ((V * gy[None] - 1) * conv_mask + Gm * (conv_mask & sh[None])).sum(1)
                cn = P['lam'] * cn + conv_mask.sum(1)
                drop = (conv >= 0) & (cn > 5) & (cv < 0)
                conv[drop] = -1; cv[drop] = 0; cn[drop] = 0
                old = conv.copy(); meet = (pres[:, None, :] & pres[None, :, :]).sum(2) > 0
                for b in range(B):
                    met = np.where(meet[b])[0]
                    met = met[(met != b) & (old[met] >= 0) & (old[met] != old[b])]
                    if len(met):
                        b2 = met[rng.integers(len(met))]
                        if (old[b] < 0 or bfood[b2] > bfood[b]) and rng.random() < P['p_adopt']:
                            conv[b] = old[b2]; cv[b] = 0; cn[b] = 0
                    if conv[b] < 0 and rng.random() < P['mu_c']:
                        conv[b] = int(rng.integers(cmin, NMOON)); cv[b] = 0; cn[b] = 0
            if traces_on:                            # marks left on good days led by a kept rule or the convention
                for b in range(B):
                    led = pres[b] & gy & ((ledby[b] >= 0) | conv_mask[b])
                    k = int(led.sum())
                    if k == 0: continue
                    nd = int(rng.binomial(k, P['p_dep']))
                    if nd == 0: continue
                    if tr_place: place_n += nd; continue
                    for d in rng.choice(np.where(led)[0], nd):
                        c = int(ledby[b][d]) if ledby[b][d] >= 0 else conv_off + int(conv[b])
                        if tr_decoy: c = int(rng.integers(M))
                        if P['q_name'] < 1.0 or P['mark_noise'] > 0.0:   # P21b; own stream, so defaults reproduce P21
                            if rng_m.random() >= P['q_name']: place_n += 1; continue     # says only "ate here"
                            if rng_m.random() < P['mark_noise']: c = int(rng_m.integers(M))   # names a wrong cue
                        trace_c[c] = trace_c.get(c, 0) + 1
        else:
            if conv_on:
                lose = (conv >= 0) & (rng.random(B) < P['delta_c']); conv[lose] = -1
            prevP[:] = False
        # ---- other-problem rule records
        orow, oslot = np.where(rj >= 1)
        if len(orow):
            tru = rc[orow, oslot] == otrue[rj[orow, oslot] - 1]
            s_ = rng.binomial(10, np.where(tru, 0.8, 0.1))
            ra[orow, oslot] += s_; rb[orow, oslot] += 10 - s_
            np.add.at(credit, orow, np.where(tru, P['v_O'], 0.0))
        # ---- drop failing rules; idle tide rules fade
        mean = ra / (ra + rb)
        drop = (rj >= 0) & (ra + rb > 4) & (((rj == 0) & (mean < pbe)) | ((rj >= 1) & (mean < 0.5)))
        if not act: drop |= (rj == 0) & (rng.random((n, K)) < P['f_idle'])
        rc[drop] = -1; rj[drop] = -1
        ra *= P['lam']; rb *= P['lam']; ra[rj < 0] = 1; rb[rj < 0] = 1
        # ---- attention and agenda
        hasj = np.stack([(rj == j).any(1) for j in range(NO + 1)], 1)
        openO = ~hasj[:, 1:]
        if not fixed and not act:              # priced: an idle tide rule yields its slot when search wants it
            yl = openO.any(1)[:, None] & (rj == 0)
            rc[yl] = -1; rj[yl] = -1; hasj[:, 0] &= ~yl.any(1)
        trace_tot = sum(trace_c.values()) if (tr_pair or tr_decoy) else 0
        sign_marks = traces_on and (trace_tot > 0 or place_n > 0)
        if act:
            ag = (y - lastgood[band] <= P['agenda_years'])
            if lore: ag |= (sj == 0).any(1)
            if sign_marks: ag |= visited[band]
            openT = ~hasj[:, 0] & ag
        else:
            openT = np.zeros(n, bool)
        openm = np.concatenate([openT[:, None], openO], 1); opn = openm.any(1)
        nr = (rj >= 0).sum(1)
        if lore:
            rkey = np.where(rj >= 0, rj * BIG + rc, -1); skey = np.where(sj >= 0, sj * BIG + sc, -2)
            backed = (skey[:, :, None] == rkey[:, None, :]).any(2)
            dorm = (sj >= 0) & ~backed
            cap = (K - nr) if fixed else np.where(opn, 0, K - nr)
            told = dorm & (np.cumsum(dorm, 1) <= cap[:, None])
            ntold = told.sum(1)
        else:
            ntold = np.zeros(n, int)
        nsearch = (K - nr - ntold) if fixed else np.where(opn, K - nr, 0)
        nsearch = np.maximum(nsearch, 0) * opn
        freesl[y] = float((K - nr - ntold).mean()); tellsl[y] = float(ntold.mean())
        # ---- search: draw candidates
        ti = np.repeat(ar, nsearch); ti = ti[rng.random(len(ti)) < P['search']]
        nt = len(ti)
        tj = np.argmax(openm[ti] * (rng.random((nt, NO + 1)) + 1e-9), 1)
        tc = -np.ones(nt, int); tsrc = -np.ones(nt, int)
        if lore and nt:
            sm = (sj[ti] == tj[:, None]) & (sc[ti] >= 0)
            hs = sm.any(1) & (rng.random(nt) < P['q_point']); pick = np.argmax(sm * (rng.random((nt, MEM)) + 1e-9), 1)
            tc[hs] = sc[ti[hs], pick[hs]]; tsrc[hs] = pick[hs]
        if trace_tot and nt:
            q = np.where((tc < 0) & (tj == 0) & visited[band[ti]] & (rng.random(nt) < P['q_point']))[0]
            if len(q):
                tkeys = np.fromiter(trace_c.keys(), int); tw = np.fromiter(trace_c.values(), float)
                cd = tkeys[rng.choice(len(tkeys), len(q), p=tw / tw.sum())]
                okd = ~(rej[ti[q]] == cd[:, None]).any(1)
                tc[q[okd]] = cd[okd]
        rnd = tc < 0
        tc[rnd] = np.where(tj[rnd] == 0, rng.integers(0, M, int(rnd.sum())), rng.integers(0, P['M_O'], int(rnd.sum())))
        if lore and fixed:                      # fixed slots: a told story about an open problem is tried in its slot
            r_, m_ = np.where(told & openm[ar[:, None], np.maximum(sj, 0)] & (sj >= 0))
            k_ = rng.random(len(r_)) < P['search']; r_ = r_[k_]; m_ = m_[k_]
            ti = np.r_[ti, r_]; tj = np.r_[tj, sj[r_, m_]]; tc = np.r_[tc, sc[r_, m_]]; tsrc = np.r_[tsrc, m_]
            nt = len(ti)
        # ---- evaluate tests (tide tests only happen in need years: openT is empty otherwise)
        ok = np.zeros(nt, bool)
        if nt:
            it = np.where(tj == 0)[0]
            if len(it):
                c = tc[it]; st = c < NTRUEPOOL; cs_ = np.where(st, c, 0)
                nf = np.where(st, Fs[cs_], 0); sg = np.where(st, FG[cs_], 0)
                nn = int((~st).sum())
                if nn:
                    nf_n = rng.binomial(YD, P_NOISE_FIRE, nn); nf[~st] = nf_n; sg[~st] = rng.binomial(nf_n, gbar)
                okt, gain = tide_test(nf, sg, P['u_test'], V, rng)
                np.add.at(credit, ti[it], gain); ok[it] = okt
            io = np.where(tj >= 1)[0]
            if len(io): ok[io] = (tc[io] == otrue[tj[io] - 1]) & (rng.random(len(io)) < 0.9)
            for q in np.where(ok)[0]:
                i = ti[q]; j = tj[q]
                if (rj[i] == j).any(): continue
                sl = np.where(rj[i] < 0)[0]
                if len(sl): rc[i, sl[0]] = tc[q]; rj[i, sl[0]] = j; ra[i, sl[0]] = 2; rb[i, sl[0]] = 1
            for q in np.where(~ok)[0]:
                i = ti[q]
                if tsrc[q] >= 0: sc[i, tsrc[q]] = -1; sj[i, tsrc[q]] = -1   # a story that failed is let go
                elif tj[q] == 0: rej[i, rejp[i] % NREJ] = tc[q]; rejp[i] += 1
        fit = 0.7 * fit + 0.3 * credit
        # ---- stories (lore arm): make from kept rules, forget if dormant and untold, tell
        if lore:
            rkey = np.where(rj >= 0, rj * BIG + rc, -1); skey = np.where(sj >= 0, sj * BIG + sc, -2)
            inmem = (rkey[:, :, None] == skey[:, None, :]).any(2)
            backed = (skey[:, :, None] == rkey[:, None, :]).any(2)
            told &= sj >= 0
            for i, s in zip(*np.where((rj >= 0) & ~inmem)):
                e = np.where(sj[i] < 0)[0]
                if len(e) == 0:
                    e = np.where(~backed[i] & ~told[i])[0]
                    if len(e) == 0: continue
                    e = [e[rng.integers(len(e))]]
                sc[i, e[0]] = rc[i, s]; sj[i, e[0]] = rj[i, s]; backed[i, e[0]] = True; told[i, e[0]] = False
            fg = (sj >= 0) & ~backed & ~told & (rng.random((n, MEM)) < P['f_story'])
            sc[fg] = -1; sj[fg] = -1
            speak = (sj >= 0) & (backed | told) & (rng.random((n, MEM)) < P['p_tell'])
            for i, m_ in zip(*np.where(speak)):
                k2 = rng.integers(n - 1); k2 = k2 + (k2 >= i)
                if band[k2] != band[i]:
                    mates = np.where(band == band[i])[0]; k2 = mates[rng.integers(len(mates))]
                    if k2 == i: continue
                if ((sc[k2] == sc[i, m_]) & (sj[k2] == sj[i, m_])).any(): continue
                e = np.where(sj[k2] < 0)[0]
                if len(e): sc[k2, e[0]] = sc[i, m_]; sj[k2, e[0]] = sj[i, m_]
        # ---- copying by observation (only rules in use can be seen)
        for i in np.where(rng.random(n) < P['p_obs'])[0]:
            mates = np.where((band == band[i]) & (fit > fit[i]))[0]
            if len(mates) == 0: continue
            t_ = mates[rng.integers(len(mates))]
            ss = [s for s in range(K) if rj[t_, s] >= 1 or (rj[t_, s] == 0 and act)]
            if not ss: continue
            s = ss[rng.integers(len(ss))]
            if (rj[i] == rj[t_, s]).any(): continue
            e = np.where(rj[i] < 0)[0]
            if len(e) and rng.random() < P['phi_rule']:
                rc[i, e[0]] = rc[t_, s]; rj[i, e[0]] = rj[t_, s]; ra[i, e[0]] = 2; rb[i, e[0]] = 1
        # ---- marks fade
        if trace_c:
            ks = list(trace_c.keys()); kept = rng.binomial(np.fromiter(trace_c.values(), int), life_keep)
            trace_c = {c: int(k) for c, k in zip(ks, kept) if k > 0}
        if place_n: place_n = int(rng.binomial(place_n, life_keep))
        # ---- deaths; newcomers learn by following a band adult (rules in use; told stories in the lore arm)
        age += 1
        for i in np.where((rng.random(n) < P['hazard']) | (age >= P['amax']))[0]:
            mates = np.where((band == band[i]) & (ar != i))[0]
            w = np.exp(P['beta'] * (fit[mates] - fit[mates].max()) / P['fscale']); t_ = rng.choice(mates, p=w / w.sum())
            rc[i] = -1; rj[i] = -1; ra[i] = 1; rb[i] = 1; age[i] = 15; fit[i] = 0; rej[i] = -1
            k = 0
            for s in range(K):
                if (rj[t_, s] >= 1 or (rj[t_, s] == 0 and act)) and rng.random() < P['phi_rule']:
                    rc[i, k] = rc[t_, s]; rj[i, k] = rj[t_, s]; k += 1
            if lore:
                tsc = sc[t_].copy(); tsj = sj[t_].copy()
                bk = np.array([((rc[t_] == tsc[m_]) & (rj[t_] == tsj[m_])).any() for m_ in range(MEM)])
                can = (tsj >= 0) & (bk | told[t_]) & (rng.random(MEM) < P['phi_story'])
                sc[i] = -1; sj[i] = -1; told[i] = False
                kk = np.where(can)[0]; sc[i, :len(kk)] = tsc[kk]; sj[i, :len(kk)] = tsj[kk]
        for i in np.where(rng.random(n) < P['mig'])[0]:
            others = np.where(band != band[i])[0]; j2 = others[rng.integers(len(others))]
            band[i], band[j2] = band[j2], band[i]
        # ---- record
        tide_rules = rc[rj == 0]
        nw = int(np.isin(tide_rules, works_arr).sum()) if len(tide_rules) else 0
        cw = int(sum(1 for b in range(B) if conv[b] >= 0 and W[conv_off + conv[b]])) if conv_on else 0
        prac_rule[y] = nw > 0; prac[y] = nw > 0 or cw > 0
        nconv_work[y] = cw; ntide_rule[y] = nw
        if conv_on: convs[y] = conv
        if lore: tstory[y] = float((sj == 0).sum())
        ntrace[y] = (sum(trace_c.values()) if trace_c else 0) + place_n
    return dict(params=P, need=need, prac=prac, prac_rule=prac_rule, shared=shared, food=food, presdays=presdays,
                freesl=freesl, tellsl=tellsl, tstory=tstory, ntrace=ntrace, nconv_work=nconv_work,
                ntide_rule=ntide_rule, convs=convs, works=works_arr.tolist(), wprec=wprec.tolist(), wbase=float(wbase))


def dig(prac, need, n_layers, rng, span=50, gap=5000):
    """P18-style dig filter. Shell layers form only in years the shore is in reach (need = 1). A digger dates n_layers
    layers drawn at random from those years; a layer covers `span` years and holds the practice if any of its shore
    years had it (prac = 1: someone held a working tide rule or convention). Returns (number of apparent gaps of
    `gap`+ years between practice-holding layers, share of sampled layers holding the practice, first and last
    holding layer)."""
    on = np.where(need)[0]
    if len(on) == 0: return 0, 0.0
    t = np.sort(rng.choice(on, n_layers, replace=len(on) < n_layers))
    cs = np.r_[0, np.cumsum(prac.astype(int))]
    hi = np.minimum(t + span, len(prac))
    hold = (cs[hi] - cs[t]) > 0
    th = t[hold]
    ng = int((np.diff(th) >= gap).sum()) if len(th) > 1 else 0
    return ng, float(hold.mean())


def summarize(o):
    """Per-world measures for the break design (see the pre-registration)."""
    P = o['params']; Y0, BR = P['Y0'], P['BREAK']; ret = Y0 + BR
    prac = o['prac']; pr = o['prac_rule']
    def first(x, a, b):
        w = np.where(x[a:b])[0]; return int(w[0]) + 1 if len(w) else None
    t_first = first(prac, 0, Y0)
    rel = first(prac, ret, len(prac)); rel_rule = first(pr, ret, len(pr))
    lit_pre = bool(prac[Y0 - 50:Y0].any())
    ss = slice(Y0 // 2, Y0)                  # steady state: second half of the burn-in (years 200-399)
    out = dict(t_first=t_first, relight=rel, relight_rule=rel_rule, censor=len(prac) - ret, lit_pre=lit_pre,
               shared_ss=float(np.nanmean(o['shared'][ss])), food_ss=float(np.nanmean(o['food'][ss])),
               pres_ss=float(np.nanmean(o['presdays'][ss])),
               prac_share_ss=float(prac[ss].mean()),
               free_ss=float(o['freesl'][Y0 - 20:Y0].mean()), free_break=float(o['freesl'][Y0:ret].mean()),
               free_ret=float(o['freesl'][ret:ret + 20].mean()), tell_ss=float(o['tellsl'][Y0 - 20:Y0].mean()),
               tell_break=float(o['tellsl'][Y0:ret].mean()),
               tstory_pre=float(o['tstory'][Y0 - 1]), tstory_ret=float(o['tstory'][ret - 1]),
               ntrace_pre=float(o['ntrace'][Y0 - 1]), ntrace_ret=float(o['ntrace'][ret - 1]),
               conv_work_ss=float(o['nconv_work'][ss].mean()),
               food_ret=float(np.nanmean(o['food'][ret:ret + 100])), shared_ret=float(np.nanmean(o['shared'][ret:ret + 100])),
               works=o['works'], wbase=o['wbase'])
    return out


if __name__ == '__main__':
    t0 = time.time()
    arm = sys.argv[1] if len(sys.argv) > 1 else 'baseline'
    kw = dict(arm=arm)
    for a in sys.argv[2:]:
        k, v = a.split('='); kw[k] = type(DEFAULTS[k])(v) if not isinstance(DEFAULTS[k], str) else v
    o = run(**kw)
    print('secs', round(time.time() - t0, 1))
    print(json.dumps(summarize(o)))
