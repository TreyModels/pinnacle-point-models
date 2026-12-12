"""P20: the invention of basic numeracy at Pinnacle Point (agent-based, pre-registered in
docs/prereg/p20_numeracy.md).

Nothing is handed over. People start able to read present signs (what the moon, a decoy cycle,
a 37-day cycle and six noise streams look like tonight) and to tell up to three at a glance.
They search, with limited attention, among candidate links "when stream s looks like k, the shore
pays L days later". Most links are false. Food is earned only from the reconstructed Mossel Bay
tide of models/tide_abm/tide.py (same constituents, amplitudes and astronomical arguments) with
seasonal sea calm drawn per world and day.
Counting past three is built from parts within a life (tally, two hands, body tally, nesting),
each invented rarely, forgotten if unused, and taught to the young.
Concept tests are run from outside on held-out years: Away, Moved, Swapped.
"""
import numpy as np, math, json, sys, os, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tide_abm'))
import tide as T

YD = 365
S_MOON, S_DECOY, S_X37 = 0, 1, 2
NS = 9            # streams: moon, decoy28, x37, six noise streams
NK = 8            # perceptual states per stream
OWN = 9           # own-body stream index (extra problems only)
LMAX = 40         # longest lag searched for tide count rules
LEAD = LMAX + 2   # days of previous year kept so anchors carry over
NSIGN = NS * NK   # sign rules: id = s*NK+k  (go the day after a night where s looks like k)
NRULE = NSIGN + NSIGN * LMAX   # count rules: id = NSIGN + (s*NK+k)*LMAX + (L-1)
CAP = np.array([3, 5, 10, 27, 100])  # count capacity by parts level: none, tally, two hands, body, nesting

# ------------------------------------------------------------------ world: tide.py physics
_CACHE = {}
def daily_tide(slh=9.0, walk=1.0, thr=-0.75, years=19, lat=-34.2, step=0.5):
    """Per day: does a daylight low below the bed level fall inside the reachable hours
    (sunrise+walk .. sunset-walk)? Also the moon's elongation. Same harmonic model as tide.py."""
    key = (slh, walk, thr)
    if key in _CACHE: return _CACHE[key]
    t = np.arange(0, years * 365.25 * 24, step); D = t / 24.0
    s = 218.3165 + 13.17639648 * D; h = 280.4661 + 0.98564736 * D; p = 83.3535 + 0.11140353 * D
    Th = (t % 24) * 15.0
    V = {'M2': 2*Th+2*h-2*s, 'S2': 2*Th, 'N2': 2*Th+2*h-3*s+p, 'K2': 2*Th+2*h, 'K1': Th+h+90,
         'O1': Th+h-2*s-90, 'P1': Th-h-90, 'Sa': h}
    gS2 = 30*slh - 180; g = {'M2': gS2-37, 'S2': gS2, 'N2': gS2-57, 'K2': gS2, 'K1': 0, 'O1': 0, 'P1': 0, 'Sa': 0}
    z = sum(T.AMP[k] * np.cos((V[k]-g[k]) * T.D2R) for k in T.AMP)
    per = int(24/step); nd = int(len(t)/per); z = z[:nd*per].reshape(nd, per); hr = np.arange(per)*step
    hd = h[::per][:nd]; sd = s[::per][:nd]
    dec = np.arcsin(math.sin(23.44*T.D2R) * np.sin(hd*T.D2R))
    H = np.arccos(np.clip(-math.tan(lat*T.D2R) * np.tan(dec), -1, 1)) / T.D2R / 15
    reach = (hr[None, :] >= 12-H[:, None]+walk) & (hr[None, :] <= 12+H[:, None]-walk)
    ok = np.where(reach, z, 9).min(1) < thr
    elong = (sd - hd) % 360
    month = (((hd - 280) % 360) // 30).astype(int)
    ny = nd // YD
    out = (ok[:ny*YD].reshape(ny, YD), elong[:ny*YD].reshape(ny, YD), month[:ny*YD].reshape(ny, YD))
    _CACHE[key] = out
    return out

CALM12 = np.repeat(T.CALM, 2)          # tide.py's seasonal calm-sea probabilities, by month
CLOUD12 = 0.15 + 0.35 * (1 - CALM12)    # cloudy-night probability, worse in the stormy season [A]

class World:
    """One world's environment, generated a year at a time; a separate generator makes test years."""
    def __init__(self, rng, slh=9.0, walk=1.0, decoy_period=28.0):
        self.rng = rng; self.ok, self.el, self.mo = daily_tide(slh, walk)
        self.decoy_period = decoy_period; self.ph_decoy = rng.random() * decoy_period
        self.ph37 = rng.random() * 37.0; self.noise = rng.integers(0, NK, NS-3); self.day0 = 0
    def year(self, y, shift_moon=0, shift_decoy=0, tide=None):
        rng = self.rng; yi = y % self.ok.shape[0]
        ok, el, mo = (tide or (self.ok, self.el, self.mo))
        ok = ok[yi]; el = el[yi]; mo = mo[yi]
        calm = rng.random(YD) < CALM12[mo]
        g = ok & calm
        d = np.arange(YD) + y * YD
        obs = np.full((NS, YD), -1, np.int8)
        elm = (el - shift_moon * 360/29.53) % 360   # moon appears shift_moon days late
        st = (((elm + 22.5) % 360) // 45).astype(int)
        cloud = rng.random(YD) < CLOUD12[mo]
        vis = ~cloud & (st != 0) & ~(((st == 1) | (st == 7)) & (rng.random(YD) < 0.5))
        obs[S_MOON] = np.where(vis, st, -1)
        dd = ((d - shift_decoy + self.ph_decoy) % self.decoy_period) / self.decoy_period * NK
        obs[S_DECOY] = np.where(rng.random(YD) < 0.9, dd.astype(int) % NK, -1)
        obs[S_X37] = np.where(rng.random(YD) < 0.9, (((d + self.ph37) % 37.0) / 37.0 * NK).astype(int) % NK, -1)
        for j in range(NS-3):
            x = np.empty(YD, int); cur = self.noise[j]
            ch = rng.random(YD) < 0.3; nv = rng.integers(0, NK, YD)
            for t_ in range(YD):
                if ch[t_]: cur = nv[t_]
                x[t_] = cur
            self.noise[j] = cur
            obs[3+j] = np.where(rng.random(YD) < 0.9, x, -1)
        return g.astype(np.float32), obs

def anchors(obs_ext):
    """A[s*NK+k, d] = 1 on the first observed night of a run in state k (previous observed night differs)."""
    ns, nd = obs_ext.shape
    A = np.zeros((ns*NK, nd), np.float32)
    for s in range(ns):
        o = obs_ext[s]; seen = np.where(o >= 0)[0]
        if len(seen) == 0: continue
        v = o[seen]; first = np.r_[True, v[1:] != v[:-1]]
        A[s*NK + v[first], seen[first]] = 1
    return A

def kernel(L, e_slip):
    if L <= 3: return np.array([1.0]), 0
    sd = math.sqrt(L * e_slip); r = int(math.ceil(3*sd)); x = np.arange(-r, r+1)
    k = np.exp(-0.5*(x/sd)**2); return k/k.sum(), r

class YearTable:
    """For one year: fire masks and expected success of any rule, computed on demand."""
    def __init__(self, g, obs, prev_obs, prev_g, e_slip):
        self.g = g; self.obs_ext = np.concatenate([prev_obs[:, -LEAD:], obs], 1)
        self.g_ext = np.concatenate([prev_g[-LEAD:], g, np.zeros(LEAD, np.float32)])
        self.A = anchors(self.obs_ext); self.e = e_slip; self.gs = {}
        so = np.zeros((NSIGN, YD), np.float32)
        o = self.obs_ext[:, LEAD-1:LEAD-1+YD]          # night before each day
        for s in range(NS):
            m = o[s] >= 0; so[s*NK + o[s][m], np.where(m)[0]] = 1
        self.sign = so; self.cache = {}
    def gsm(self, L):
        if L not in self.gs:
            k, r = kernel(L, self.e)
            self.gs[L] = np.convolve(self.g_ext, k, 'same') if r else self.g_ext
        return self.gs[L]
    def rule(self, rid):
        """(fire mask over the year's days, success prob on those days)."""
        if rid in self.cache: return self.cache[rid]
        if rid < NSIGN:
            f = self.sign[rid]; sp = f * self.g
        else:
            q = rid - NSIGN; sk = q // LMAX; L = q % LMAX + 1
            a = self.A[sk, LEAD-L:LEAD-L+YD]
            f = a; sp = a * self.gsm(L)[LEAD:LEAD+YD]
        self.cache[rid] = (f, sp); return f, sp
    def stats(self, rids):
        F = np.empty((len(rids), YD), np.float32); SP = np.empty_like(F)
        for i, r in enumerate(rids): F[i], SP[i] = self.rule(int(r))
        return F, SP

def rule_L(rid):
    rid = np.asarray(rid); return np.where(rid < NSIGN, 0, (rid - NSIGN) % LMAX + 1)
def rule_stream(rid):
    rid = np.asarray(rid); return np.where(rid < NSIGN, rid // NK, ((rid - NSIGN) // LMAX) // NK)
def need_level(L):
    L = np.asarray(L); return np.searchsorted(CAP, np.maximum(L, 3), 'left')

# ------------------------------------------------------------------ concept tests (outside)
def union_eval(F, SP):
    go = F.max(0) > 0; ps = SP.max(0)
    return go, ps

def away(F, SP, g, p_be):
    """Picks good days from an hour inland on a held-out year: precision and recall thresholds."""
    go, ps = union_eval(F, SP)
    n = go.sum(); base = g.mean()
    if n < 4: return False, 0.0, 0.0
    prec = ps[go].sum() / n; rec = ps[go].sum() / max(g.sum(), 1)
    return bool(prec >= max(p_be, 1.5*base) and rec >= 0.15), float(prec), float(rec)

def swapped(fire_fn, rids):
    """Plan moves by ~7 days when the moon is secretly shifted 7 days; does not move when the decoy is."""
    F0, _ = fire_fn('base', rids); Fm, _ = fire_fn('moon7', rids); Fd, _ = fire_fn('decoy7', rids)
    p0 = F0.max(0) > 0; pm = Fm.max(0) > 0; pd = Fd.max(0) > 0
    d0 = np.where(p0)[0]
    if len(d0) < 4: return False
    pmx = pm | np.r_[pm[1:], False] | np.r_[False, pm[:-1]]
    tgt = d0 + 7; tgt = tgt[tgt < YD]
    moved = pmx[tgt].mean() if len(tgt) else 0
    kept = pd[d0].mean()
    return bool(moved >= 0.5 and kept >= 0.8)

# ------------------------------------------------------------------ the model
DEFAULTS = dict(
    B=6, N=25, Y=5000, rec=10, V_s=3.0, e_slip=0.05,
    att=3, K_keep=4, search=0.8, u_keep=0.7, u_test=0.5, lam=0.8, q_reuse=0.5,
    p_inv=(1e-4, 5e-5, 2e-5, 1e-5), inv_mult=1.0, f_unused=0.2, phi_part=0.8, phi_unused=0.2, phi_rule=0.6,
    p_adult_learn=0.02, p_obs=0.05, v_parent=0.5, beta=5.0, sel=3.0,
    marry_f=0.6, marry_m=0.1,
    arm='tides', m_sign=True, m_moon=True, R_M=0.25, R_P=0.25, sigma_c=1.5, acc_P=0.6,
    nut=0.0, cult='off', p_form=0.1, p_freeze=0.5, c_cult=0.05, p_cult_end=0.005, phi_cult=0.95,
    gen=25.0, seed=1)

SILER = (0.422, 1.131, 0.013, 0.000147, 0.086)   # forager mortality, Gurven & Kaplan 2007 (from memory)
def hazard(a):
    a1, b1, a2, a3, b3 = SILER
    return 1 - np.exp(-(a1*np.exp(-b1*a) + a2 + a3*np.exp(b3*a)))

PROBS = {'shared': ('M', 'P'), 'decoupled': ('A', 'Bx'), 'tides': ()}
# Correct solutions (what the world rewards; agents are never told):
#  M  (menses ~29.5 d, shared arm): sign on the moon; or count from own onset L=28-30; or moon count L=own phase+-1
#  P  (birth ~10 moons, shared arm): count 9-10 full moons (units of the moon stream)
#  A  (23-day cycle, decoupled arm): count from own onset L=22-24
#  Bx (birth ~8 units of a 37-day cycle, decoupled arm): count 7-8 units of the x37 stream

def run(**kw):
    P = dict(DEFAULTS); P.update(kw)
    rng = np.random.default_rng(P['seed']); trng = np.random.default_rng(P['seed'] + 10**6)
    W = World(rng); WT = World(trng); WM = World(np.random.default_rng(P['seed'] + 2*10**6), slh=11.0, walk=2.0)
    B, N, Y = P['B'], P['N'], P['Y']; n = B*N
    V_s = P['V_s']; p_be = 1.0 / V_s
    # test years: held out, generated by separate generators
    tests = {}
    for tag, sm, sd in (('base', 0, 0), ('moon7', 7, 0), ('decoy7', 0, 7)):
        st = np.random.default_rng(P['seed'] + 3*10**6)          # same weather, only the shift differs
        WT.rng = st; g0, o0 = WT.year(7, sm, sd); g1, o1 = WT.year(8, sm, sd)
        tests[tag] = YearTable(g1, o1, o0, g0, P['e_slip'])
    WM.rng = np.random.default_rng(P['seed'] + 4*10**6)
    gm0, om0 = WM.year(3); gm1, om1 = WM.year(4); gm2, om2 = WM.year(5)
    tests['movedA'] = YearTable(gm1, om1, om0, gm0, P['e_slip']); tests['movedB'] = YearTable(gm2, om2, om1, gm1, P['e_slip'])
    fire_fn = lambda tag, rids: tests[tag].stats(rids)
    # perfect-forecaster annual gain (scale for extra-problem payoffs and costs)
    gfull = np.mean([W.ok[i].mean() for i in range(W.ok.shape[0])]) * np.mean(CALM12)
    Gstar = YD * gfull * (V_s - 1.0)
    arm = P['arm']; probs = PROBS[arm]
    # people
    band = np.repeat(np.arange(B), N); female = rng.random(n) < 0.5
    age = rng.integers(0, 50, n).astype(float); lvl = np.zeros(n, int)
    keep = -np.ones((n, P['K_keep']), int); ka = np.ones((n, P['K_keep'])); kb = np.ones((n, P['K_keep']))
    att = P['att']; hyp = -np.ones((n, att), int)            # tide hypotheses under test
    xsol = {j: np.zeros(n, int) for j in probs}               # 0 none, 1 sign, 2 count
    xanc = {j: -np.ones(n, int) for j in probs}               # anchor stream used (for slots)
    xreq = {j: np.zeros(n, int) for j in probs}               # count needed
    xhyp = -np.ones(n, int)                                   # which extra problem a woman is testing this year (index)
    cyc_mu = rng.normal(29.5, 1.0, n)                         # own cycle mean (shared arm menses)
    phase = rng.integers(0, 30, n)
    fit = np.zeros(n); parent = -np.ones(n, int); uid = np.arange(n); nextuid = n
    cult = np.zeros(B, int); canon = -np.ones(B, int); frozen = np.zeros(B, bool)
    # lineages of parts
    holders_prev = np.zeros(5, int); lineage_open = np.zeros(5, bool)
    lost_total = 0; lost_before = 0; inventions = 0
    first = {}; series = []; cult_events = []; tsolve = {}
    prev_g, prev_obs = W.year(-1)
    def acc_count(L): return math.erf(1.5 / math.sqrt(2*(P['sigma_c']**2 + L*P['e_slip']))) if True else 0
    nut = P['nut']
    for y in range(Y):
        g, obs = W.year(y); YT = YearTable(g, obs, prev_obs, prev_g, P['e_slip']); prev_g, prev_obs = g, obs
        adult = age >= 12; ad = np.where(adult)[0]
        cap = CAP[lvl]
        # ---- foraging with kept rules (expected food) and monitoring
        tide_gain = np.zeros(n); succ_trips = np.zeros(n)
        has = keep >= 0
        rows = np.where(adult & has.any(1))[0]
        if len(rows):
            ur = np.unique(keep[rows][has[rows]]); F, SP = YT.stats(ur); pos = {int(r): i for i, r in enumerate(ur)}
            nf = F.sum(1); ns_ = SP.sum(1)
            for i in rows:
                ks = [pos[int(r)] for r in keep[i] if r >= 0]
                go = F[ks].max(0) > 0; ps = SP[ks].max(0)
                tide_gain[i] = P['u_keep'] * (V_s * ps[go].sum() - go.sum())
                succ_trips[i] = P['u_keep'] * ps[go].sum()
                for j in range(P['K_keep']):
                    r = keep[i, j]
                    if r < 0: continue
                    q = pos[int(r)]; m = rng.binomial(int(nf[q]), P['u_keep'])
                    s = rng.binomial(m, min(1.0, ns_[q]/max(nf[q], 1)))
                    ka[i, j] = P['lam']*ka[i, j] + s; kb[i, j] = P['lam']*kb[i, j] + (m - s)
        # drop failing kept rules (unless frozen by a cult)
        mean = ka/(ka+kb); drop = has & (mean < p_be) & ((ka+kb) > 4)
        if frozen.any():
            fz = frozen[band][:, None] & (keep == canon[band][:, None]); drop &= ~fz
        keep[drop] = -1
        # ---- extra problems: payoff for women 15-45
        xpay = np.zeros(n); fert = female & (age >= 15) & (age < 45)
        for j in probs:
            sol = xsol[j]
            if j == 'M':
                drift = np.abs(cyc_mu - 29.53)
                a_sign = 0.5*(np.vectorize(math.erf)((1.5-drift)/math.sqrt(2*(P['sigma_c']**2+1.14))) +
                              np.vectorize(math.erf)((1.5+drift)/math.sqrt(2*(P['sigma_c']**2+1.14))))
                a_cnt = 0.5*(np.vectorize(math.erf)((1.5-drift*0)/math.sqrt(2*(P['sigma_c']**2+29*P['e_slip']))) * 2)
                acc = np.where(sol == 1, a_sign, np.where(sol == 2, a_cnt, 0))
                xpay += fert * P['R_M'] * Gstar * acc
            elif j == 'A':
                acc = np.where(sol == 2, acc_count(23), 0); xpay += fert * P['R_M'] * Gstar * acc
            else:
                acc = np.where(sol == 2, P['acc_P'], 0); xpay += fert * P['R_P'] * Gstar * acc
        cost = np.where(cult[band] > 0, P['c_cult'] * Gstar, 0) * adult
        f_now = tide_gain + xpay - cost
        fit[adult] = 0.7*fit[adult] + 0.3*f_now[adult]
        # ---- tallies (attention slots): distinct anchor streams of kept count rules (L>=4) and count solutions
        def tally_streams(i):
            st = set(int(rule_stream(r)) for r in keep[i] if r >= 0 and rule_L(r) >= 4)
            for j in probs:
                if xsol[j][i] == 2: st.add(int(xanc[j][i]))
            return st
        # ---- tide hypothesis testing
        boost = 1.0 + nut*(succ_trips >= 3)
        hy = np.where((hyp >= 0).any(1) & adult)[0]
        if len(hy):
            ur = np.unique(hyp[hy][hyp[hy] >= 0]); F, SP = YT.stats(ur); pos = {int(r): i for i, r in enumerate(ur)}
            nf = F.sum(1); ns_ = SP.sum(1)
            for i in hy:
                for j in range(att):
                    r = hyp[i, j]
                    if r < 0: continue
                    q = pos[int(r)]; m = rng.binomial(int(nf[q]), P['u_test'])
                    s = rng.binomial(m, min(1.0, ns_[q]/max(nf[q], 1)))
                    # keep if P(p > p_be) > 0.95 under Beta(1+s, 1+m-s); normal approx
                    a_, b_ = 1+s, 1+m-s; mu = a_/(a_+b_); sd = math.sqrt(a_*b_/((a_+b_)**2*(a_+b_+1)))
                    if mu - 1.645*sd > p_be and r not in keep[i]:
                        L = int(rule_L(r)); ok = True
                        if L >= 4:
                            ts = tally_streams(i)
                            if int(rule_stream(r)) not in ts and len(ts) + 1 > att - 1: ok = False
                        if ok:
                            slot = np.where(keep[i] < 0)[0]
                            if len(slot) == 0:
                                worst = np.argmin(ka[i]/(ka[i]+kb[i])); slot = [worst] if mu > ka[i, worst]/(ka[i, worst]+kb[i, worst]) else []
                            if len(slot):
                                keep[i, slot[0]] = r; ka[i, slot[0]] = s + 1; kb[i, slot[0]] = m - s + 1
                    hyp[i, j] = -1
        # ---- extra-problem hypothesis testing (women, one problem a year)
        if probs:
            xi = np.where(xhyp >= 0)[0]
            for i in xi:
                j = probs[xhyp[i]]; c = int(xanc_try[i]); L = int(xL_try[i]); meth = int(xm_try[i])
                ok = False
                if j == 'M':
                    ok = (P['m_sign'] and meth == 1 and c == S_MOON) or (meth == 2 and c == OWN and 28 <= L <= 30) or \
                         (P['m_moon'] and meth == 2 and c == S_MOON and abs(L - phase[i]) <= 1)
                elif j == 'P': ok = meth == 2 and c == S_MOON and L in (9, 10)
                elif j == 'A': ok = meth == 2 and c == OWN and 22 <= L <= 24
                elif j == 'Bx': ok = meth == 2 and c == S_X37 and L in (7, 8)
                if ok and meth == 2:
                    ts = tally_streams(i)
                    if c not in ts and len(ts) + 1 > att - 1: ok = False
                if ok and (xsol[j][i] == 0 or (meth == 2 and xsol[j][i] == 1)):
                    xsol[j][i] = meth; xanc[j][i] = c; xreq[j][i] = L if meth == 2 else 0
                xhyp[i] = -1
        # ---- draw new hypotheses for free attention
        xanc_try = np.zeros(n, int); xL_try = np.zeros(n, int); xm_try = np.zeros(n, int)
        for i in ad:
            free = att - len(tally_streams(i))
            if free <= 0: continue
            kst = [int(rule_stream(r)) for r in keep[i] if r >= 0]
            for j in range(free):
                if rng.random() > min(1.0, P['search'] * boost[i]): continue
                unsolved = [q for q, jj in enumerate(probs) if fert[i] and xsol[jj][i] < 2] if probs else []
                if j == 0 and unsolved and rng.random() < 0.5:
                    q = unsolved[rng.integers(len(unsolved))]; xhyp[i] = q
                    pool = list(set(kst + [int(xanc[jj][i]) for jj in probs if xanc[jj][i] >= 0]))
                    c = pool[rng.integers(len(pool))] if pool and rng.random() < P['q_reuse'] else int(rng.integers(0, NS+1))
                    xanc_try[i] = c
                    if rng.random() < 0.5: xm_try[i] = 1
                    else: xm_try[i] = 2; xL_try[i] = int(rng.integers(1, min(cap[i], 40) + 1))
                    continue
                # tide candidate: sign rule or count rule with L <= capacity (L<=3 always)
                Lc = min(int(cap[i]), LMAX)
                if kst and rng.random() < P['q_reuse']:
                    s = kst[rng.integers(len(kst))]
                else:
                    s = int(rng.integers(NS))
                k = int(rng.integers(NK))
                if rng.random() < 1.0/(1+Lc): r = s*NK + k
                else: r = NSIGN + (s*NK + k)*LMAX + int(rng.integers(Lc))
                hyp[i, j] = r
        # ---- parts: invention, use, forgetting
        req = np.zeros(n, int)
        Lk = np.where(keep >= 0, rule_L(np.maximum(keep, 0)), 0).max(1); req = np.maximum(req, Lk)
        for j in probs: req = np.maximum(req, np.where(xsol[j] == 2, xreq[j], 0))
        need = need_level(req)
        inv_p = P['inv_mult'] * np.array(list(P['p_inv']) + [0.0])[np.minimum(lvl, 4)] * (1 + nut*(succ_trips >= 3))
        inv = adult & (lvl < 4) & (rng.random(n) < inv_p)
        for i in np.where(inv)[0]:
            newl = lvl[i] + 1
            if not (lvl >= newl).any(): inventions += 1; lineage_open[newl] = True
            lvl[i] = newl
        incult = cult[band] > 0 if P['cult'] == 'on' else np.zeros(n, bool)
        forget = adult & (lvl > need) & (rng.random(n) < P['f_unused']) & ~incult & ~inv
        lvl[forget] -= 1
        # adult learning of parts from a band member who uses more
        for b in range(B):
            mb = np.where((band == b) & adult)[0]
            if len(mb) == 0: continue
            top = need[mb].max()
            pl = P['p_adult_learn'] * (5 if (P['cult'] == 'on' and cult[b]) else 1)
            lr = mb[(lvl[mb] < top) & (rng.random(len(mb)) < pl)]
            lvl[lr] += 1
        # adults copy a kept rule from a better band member
        for i in ad[rng.random(len(ad)) < P['p_obs']]:
            mates = np.where((band == band[i]) & adult & (fit > fit[i]) & (keep >= 0).any(1))[0]
            if len(mates) == 0: continue
            t_ = mates[rng.integers(len(mates))]; rr = keep[t_][keep[t_] >= 0]; r = rr[rng.integers(len(rr))]
            if r in keep[i] or rule_L(r) > cap[i] and rule_L(r) >= 4: continue
            if rng.random() > P['phi_rule']: continue
            if rule_L(r) >= 4:
                ts = tally_streams(i)
                if int(rule_stream(r)) not in ts and len(ts) + 1 > att - 1: continue
            slot = np.where(keep[i] < 0)[0]
            if len(slot): keep[i, slot[0]] = r; ka[i, slot[0]] = 2; kb[i, slot[0]] = 1
        # ---- cult formation (after a first successful count prediction in the band)
        cnt_success = adult & (succ_trips > 0) & (Lk >= 4)
        for b in range(B):
            if cult[b]:
                if rng.random() < P['p_cult_end']: cult[b] = 0; frozen[b] = False; canon[b] = -1
                continue
            if P['cult'] in ('on', 'placebo') and cnt_success[band == b].any() and rng.random() < P['p_form']:
                cult[b] = 1
                mb = np.where((band == b) & cnt_success)[0]; f0 = mb[np.argmax(fit[mb])]
                cr = [r for r in keep[f0] if r >= 0 and rule_L(r) >= 4]
                canon[b] = cr[0] if cr else -1
                frozen[b] = P['cult'] == 'on' and rng.random() < P['p_freeze'] and canon[b] >= 0
                if P['cult'] == 'on':
                    a_ok = False
                    if canon[b] >= 0:
                        F, SP = fire_fn('base', [canon[b]]); nfq = F.sum()
                        a_ok = bool(nfq >= 6 and SP.sum()/max(nfq, 1) >= max(p_be, 1.5*tests['base'].g.mean()))
                    cult_events.append(dict(y=y, band=b, rule=int(canon[b]), frozen=bool(frozen[b]), works_at_form=a_ok))
        # ---- apprenticeship at 12
        for i in np.where((age >= 12) & (age < 13))[0]:
            mates = np.where((band == band[i]) & (age >= 20))[0]
            if len(mates) == 0: continue
            t_ = -1
            if rng.random() < P['v_parent'] and parent[i] >= 0:
                pj = np.where(uid == parent[i])[0]
                if len(pj): t_ = pj[0]
            if t_ < 0:
                w = np.exp(P['beta']*(fit[mates] - fit[mates].max())/max(Gstar, 1e-9)); t_ = rng.choice(mates, p=w/w.sum())
            cultb = P['cult'] == 'on' and cult[band[i]] > 0
            l = 0
            for step in range(1, lvl[t_]+1):
                ph = P['phi_cult'] if cultb else (P['phi_part'] if need[t_] >= step else P['phi_unused'])
                if rng.random() < ph: l = step
                else: break
            lvl[i] = max(lvl[i], l)
            for r in keep[t_]:
                if r < 0 or (rule_L(r) >= 4 and rule_L(r) > CAP[lvl[i]]): continue
                ph = P['phi_cult'] if (cultb and r == canon[band[i]]) else P['phi_rule']
                if rng.random() < ph:
                    slot = np.where(keep[i] < 0)[0]
                    if len(slot) and r not in keep[i]: keep[i, slot[0]] = r; ka[i, slot[0]] = 2; kb[i, slot[0]] = 1
            if cultb and canon[band[i]] >= 0 and canon[band[i]] not in keep[i] and rule_L(canon[band[i]]) <= CAP[lvl[i]]:
                slot = np.where(keep[i] < 0)[0]
                if len(slot) and rng.random() < P['phi_cult']: keep[i, slot[0]] = canon[band[i]]; ka[i, slot[0]] = 2; kb[i, slot[0]] = 1
            if female[i] and female[t_]:
                for j in probs:
                    if xsol[j][t_] and (xsol[j][t_] == 1 or xreq[j][t_] <= CAP[lvl[i]]) and rng.random() < P['phi_rule']:
                        xsol[j][i] = xsol[j][t_]; xanc[j][i] = xanc[j][t_]; xreq[j][i] = xreq[j][t_]
                        if j == 'M' and xanc[j][i] == S_MOON and xsol[j][i] == 2: xanc[j][i] = OWN; xreq[j][i] = 29
        # ---- marriage between bands
        for i in np.where((age >= 16) & (age < 17))[0]:
            if rng.random() < (P['marry_f'] if female[i] else P['marry_m']):
                nb = (band[i] + rng.integers(1, B)) % B
                cand = np.where((band == nb) & (age >= 12))[0]
                if len(cand): j2 = cand[rng.integers(len(cand))]; band[i], band[j2] = band[j2], band[i]
        # ---- deaths and births
        age += 1
        dead = np.where(rng.random(n) < hazard(age))[0]
        for i in dead:
            moms = np.where((band == band[i]) & female & (age >= 16) & (age < 45) & (np.arange(n) != i))[0]
            if len(moms):
                w = np.exp(P['sel']*(fit[moms] - fit[moms].max())/max(Gstar, 1e-9)); m_ = rng.choice(moms, p=w/w.sum()); parent[i] = uid[m_]
            else: parent[i] = -1
            age[i] = 0; female[i] = rng.random() < 0.5; lvl[i] = 0; keep[i] = -1; ka[i] = 1; kb[i] = 1; hyp[i] = -1
            fit[i] = 0; uid[i] = nextuid; nextuid += 1; xhyp[i] = -1; cyc_mu[i] = rng.normal(29.5, 1.0); phase[i] = rng.integers(0, 30)
            for j in probs: xsol[j][i] = 0; xanc[j][i] = -1; xreq[j][i] = 0
        # ---- lineages of parts
        hold = np.array([(lvl >= l).sum() for l in range(5)])
        for l in range(1, 5):
            if lineage_open[l] and hold[l] == 0:
                lineage_open[l] = False; lost_total += 1
                if 'count_fc' not in first: lost_before += 1
        # ---- record + concept tests
        if y % P['rec'] == 0:
            adult = age >= 12
            sign_fc = cnt_fc = 0; work_cnt = 0; frac_sign = 0
            # who holds a working count beyond three
            cand = np.where(adult & (keep >= 0).any(1))[0]
            urs = np.unique(keep[cand][keep[cand] >= 0]) if len(cand) else np.array([], int)
            ok_rule = {}
            if len(urs):
                F, SP = fire_fn('base', urs)
                for q, r in enumerate(urs):
                    nfq = F[q].sum(); prec = SP[q].sum()/max(nfq, 1)
                    ok_rule[int(r)] = bool(nfq >= 6 and prec >= max(p_be, 1.5*tests['base'].g.mean()))
            xcount = np.zeros(n, bool)
            for j in probs: xcount |= (xsol[j] == 2) & (xreq[j] >= 4)
            gains = []
            for i in cand:
                rs = [int(r) for r in keep[i] if r >= 0]
                cnt_rules = [r for r in rs if rule_L(r) >= 4 and ok_rule.get(r)]
                if cnt_rules or xcount[i]: work_cnt += 1
                F, SP = fire_fn('base', rs); a_ok, prec, rec_ = away(F, SP, tests['base'].g, p_be)
                if not a_ok: continue
                if not swapped(fire_fn, rs): continue
                if cnt_rules:
                    # Moved: few-trial lag adjustment on a camp two hours away with a different tidal hour
                    alt = []
                    for r in rs:
                        L = int(rule_L(r))
                        if L == 0: alt.append([r] + [NSIGN + (r)*LMAX + d - 1 for d in (1, 2, 3)]); continue
                        sk = ((r - NSIGN) // LMAX); alt.append([NSIGN + sk*LMAX + LL - 1 for LL in range(max(1, L-3), min(LMAX, L+3)+1)
                                                             if LL <= 3 or LL <= CAP[lvl[i]]])
                    best = []
                    for vs in alt:
                        if not vs: continue
                        Fv, SPv = fire_fn('movedA', vs); nfv = Fv.sum(1)
                        m = rng.binomial(nfv.astype(int), 0.5); s = rng.binomial(m, np.minimum(1, SPv.sum(1)/np.maximum(nfv, 1)))
                        best.append(vs[int(np.argmax((s+1)/(m+2)))])
                    mv = away(*fire_fn('movedB', best), tests['movedB'].g, p_be)[0] if best else False
                    if mv: cnt_fc += 1
                else:
                    sign_fc += 1
                    gains.append(0)
            cnt_any = work_cnt > 0
            if sign_fc and 'sign_fc' not in first: first['sign_fc'] = y
            if cnt_fc and 'count_fc' not in first: first['count_fc'] = y
            if cnt_any and 'count_any' not in first: first['count_any'] = y
            # problems solved by a count anywhere in the population
            solved = set()
            for i in cand:
                if any(rule_L(r) >= 4 and ok_rule.get(int(r)) for r in keep[i] if r >= 0): solved.add('tide'); break
            for j in probs:
                if ((xsol[j] == 2) & (xreq[j] >= 4) & (age >= 12)).any(): solved.add(j)
            for j in solved:
                if j not in tsolve: tsolve[j] = y
            # sign-only food: mean tide gain of adults whose kept rules are sign/subitized only
            so = adult & (keep >= 0).any(1) & (Lk < 4); co = adult & (Lk >= 4)
            series.append([y, int(sign_fc), int(cnt_fc), int(work_cnt), float(tide_gain[so].mean()/Gstar) if so.any() else np.nan,
                           float(tide_gain[co].mean()/Gstar) if co.any() else np.nan,
                           float(tide_gain[adult].mean()/Gstar), int(cult.sum()), [int(x) for x in hold],
                           int(sum(((xsol[j] > 0) & fert).sum() for j in probs)),
                           # diagnostics (no random draws): adults holding a working tide count rule; per extra problem,
                           # living holders of a count solution (>= 4) and of a sign solution
                           int(sum(1 for i in cand if any(rule_L(r) >= 4 and ok_rule.get(int(r)) for r in keep[i] if r >= 0))),
                           {j: [int(((xsol[j] == 2) & (xreq[j] >= 4) & adult).sum()), int(((xsol[j] == 1) & adult).sum())] for j in probs}])
    S = series; last = [r for r in S if r[0] >= Y - 1000]
    diag = dict(tide_count=float(np.mean([r[10] > 0 for r in last])) if last else 0.0)
    for j in probs: diag[j + '_count'] = float(np.mean([r[11][j][0] > 0 for r in last])) if last else 0.0
    stable = float(np.mean([r[3] > 0 for r in last])) if last else 0.0
    ts = sorted(tsolve.values())
    out = dict(params={k: (list(v) if isinstance(v, tuple) else v) for k, v in P.items()}, Gstar=Gstar,
               first=first, stable_share=stable, stable=bool(stable >= 0.9),
               lost_total=lost_total, lost_before=lost_before, inventions=inventions,
               tsolve=tsolve, t2=(ts[1]-ts[0]) if len(ts) >= 2 else None, t1=ts[0] if ts else None,
               cult_events=cult_events, diag=diag, series=S[::10])
    # final frozen-wrong check: frozen canonical rule failing Away on the held-out year
    fw = []
    for e in cult_events:
        if e['frozen'] and e['rule'] >= 0:
            F, SP = fire_fn('base', [e['rule']]); nfq = F.sum()
            fw.append(not (nfq >= 6 and SP.sum()/max(nfq, 1) >= max(p_be, 1.5*tests['base'].g.mean())))
    out['frozen_wrong'] = int(sum(fw)); out['frozen_n'] = len(fw)
    sg = [r[4] for r in S if r[4] == r[4]]; cg = [r[5] for r in S if r[5] == r[5]]
    out['sign_gain'] = float(np.mean(sg)) if sg else None; out['count_gain'] = float(np.mean(cg)) if cg else None
    return out

if __name__ == '__main__':
    t0 = time.time(); o = run(Y=int(sys.argv[1]) if len(sys.argv) > 1 else 300, arm=sys.argv[2] if len(sys.argv) > 2 else 'shared')
    print('secs', round(time.time()-t0, 1))
    print({k: v for k, v in o.items() if k not in ('series', 'params')})
