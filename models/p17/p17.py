"""P17: does the question outlive the answer?

One camp of about 25 adults (30 slots: adults 15+, youths 10-14), one hour inland from the Mossel Bay shore.
Days and the moon come from the harmonic tide model in models/tide_abm/tide.py (same constituents,
amplitudes and astronomical arguments). Nothing in an agent says the moon is about the sea.

World: 20 signs (cycles visible from camp) x 5 results = 100 sign-result pairs.
  signs 0 moon phase (from tide.py's lunar elongation), 1 close decoy (28.0-day cycle, drifts about
  1.5 days per month from the moon), 2 season (from the sun's longitude), 3..19 smooth decoy cycles.
  results 0 shellfish (real daylight low below -0.75 m at the hour you arrive, calm sea),
  1 night-hunting light (moon light in the early night; in the twin world the same curve on decoy 9),
  2 fish run (season), 3 honey (depends on nothing), 4 rain (decoy 13).
People track at most K pairs (attention). Each pair is a table of success counts over 16 bins of the
sign's phase. They decide each day by Thompson sampling, go if the draw beats a cost threshold or by
small random exploration, and update all tracked pairs for that result. Pairs that never become
"believed" are dropped and replaced. Departure time for the shore is learned by watching whether the
water is still falling (too early) or already rising (too late).
Stories: each month adults tell one pair they believe (from a tracked believed pair or from a story they
hold). Listeners keep it with a probability that depends only on whether the story's result is
currently needed (open) or, in the cult switch, youths keep every story they hear. A story is a pair
label only. When filling an empty attention slot, a person with stories picks one with probability
q_story. Truth gives a story no advantage in telling or memory.
Arms (run side by side with shared demography and weather):
  0 nothing   no stories
  1 own       stories as told
  2 scrambled the own arm's story memories, copied person by person each month, but each label points
              to a randomly permuted pair (fixed per world)  [main null]
  3 scrsign   as 2 but the permutation keeps the result and shuffles only the sign  [secondary null]
  4 full      no stories; when the need returns, the best pre-break holder's whole rule is restored to
              one living adult  [upper limit]
"""
import sys, os, math
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'tide_abm'))
import tide as T  # noqa: E402

D2R = math.pi / 180
S, R, NB = 20, 5, 16
NP = S * R
TIDE, NIGHT, FISH, HONEY, RAIN = range(5)
MOON, DECOY28, SEASON = 0, 1, 2
DECOY_PERIODS = [7.3, 9.1, 11.0, 13.3, 16.0, 19.4, 23.0, 25.5, 32.5, 37.0, 44.0, 53.0, 64.0, 80.0, 110.0, 150.0, 220.0]
PERIODS = np.array([np.nan, 28.0, np.nan] + DECOY_PERIODS)
TWIN_SIGN = 9      # 23.0-day decoy carries night light in the twin world
RAIN_SIGN = 13     # 44.0-day decoy
NDAY = 6940        # 19 years: 235 synodic months = 6939.7 days, so the moon nearly repeats


def pair(s, r):
    return s * R + r


# ---------------------------------------------------------------- calendar from tide.py
_CAL = None


def calendar(thr=-0.75, spring_low_hour=9.0, lat=-34.2):
    """Half-hourly tide height for 19 years using tide.py's constituents and arguments.
    Returns dict: z (NDAY,48), lowok (NDAY,48) daylight and below thr, elong (deg, 0 new 180 full),
    seas (phase 0..1 of the sun's longitude), season6 (0..5 bins as in tide.py), good (NDAY,) exposed at 8.5-9.5 h (the hour spring lows fall at)."""
    global _CAL
    if _CAL is not None and _CAL['thr'] == thr:
        return _CAL
    step = 0.5
    t = np.arange(0, NDAY * 24, step)
    Dd = t / 24.0
    s = 218.3165 + 13.17639648 * Dd
    h = 280.4661 + 0.98564736 * Dd
    p = 83.3535 + 0.11140353 * Dd
    TT = (t % 24) * 15.0
    V = {'M2': 2*TT+2*h-2*s, 'S2': 2*TT, 'N2': 2*TT+2*h-3*s+p, 'K2': 2*TT+2*h, 'K1': TT+h+90,
         'O1': TT+h-2*s-90, 'P1': TT-h-90, 'Sa': h}
    gS2 = 30 * spring_low_hour - 180
    g = {'M2': gS2-37, 'S2': gS2, 'N2': gS2-57, 'K2': gS2, 'K1': 0, 'O1': 0, 'P1': 0, 'Sa': 0}
    z = sum(T.AMP[k] * np.cos((V[k] - g[k]) * D2R) for k in T.AMP).reshape(NDAY, 48)
    hr = np.arange(48) * step
    hd = h[::48]
    sd = s[::48]
    dec = np.arcsin(math.sin(23.44 * D2R) * np.sin(hd * D2R))
    cH = np.clip(-math.tan(lat * D2R) * np.tan(dec), -1, 1)
    H = np.arccos(cH) / D2R / 15
    day = (hr[None, :] >= 12 - H[:, None]) & (hr[None, :] <= 12 + H[:, None])
    lowok = day & (z < thr)
    elong = (sd - hd) % 360
    seas = ((hd - 280) % 360) / 360.0
    season6 = (((hd - 280) % 360) // 60).astype(int)
    good = lowok[:, 17:20].any(1)   # exposed at the spring-low arrival window, 8.5-9.5 h
    _CAL = dict(z=z.astype(np.float32), lowok=lowok, elong=elong, seas=seas, season6=season6, good=good, thr=thr)
    return _CAL


def moon_light(elong_deg):
    """Assumed: moon up at about 21h if it rose 6h + elong/15 h after midnight (45<=elong<=225).
    Light = illuminated fraction then."""
    e = np.asarray(elong_deg) % 360
    illum = (1 - np.cos(e * D2R)) / 2
    return np.where((e >= 45) & (e <= 225), illum, 0.0)


def bump(phase, centre):
    return np.maximum(0.0, np.cos(2 * np.pi * (phase - centre))) ** 3


# ---------------------------------------------------------------- parameters (all assumed)
DEFAULTS = dict(
    N=30, K=4, M=6, n0=2.0, cost=0.35, eps=0.01, n_min=5, T_eval=2.0, lam=0.9,
    walk=1.0, q_story=0.5, gamma=2.0, p_int=0.5, p_low=0.05, p_cult=1.0, f_year=0.10,
    hear=2, v_teach=0.5, w_teach=0.5, d_adult=0.035, d_youth=0.01,
    p_honey=0.25, cult=False, twin=False, nsign=20,
)
ARM_NAMES = ['nothing', 'own', 'scrambled', 'scrsign', 'full']
STORY_ARMS = (1, 2, 3)


def periods_for(nsign):
    """Periods of the signs. The first 20 are fixed; extra decoys (larger-space extension) are log-spaced
    from 6 to 300 days, skipping 26-33 days so the 28-day sign stays the only close decoy."""
    if nsign <= 20:
        return PERIODS[:nsign]
    extra = []
    k = nsign - 20
    cand = np.exp(np.linspace(np.log(6), np.log(300), k + 20))
    cand = [c for c in cand if not (26 <= c <= 33)]
    idx = np.linspace(0, len(cand) - 1, k).round().astype(int)
    extra = [cand[i] * 1.013 for i in idx]   # small offset so no extra period equals an existing one
    return np.concatenate([PERIODS, np.array(extra)])


def make_perms(rng, S=S):
    NP = S * R
    """Main null: full random permutation of the 100 pairs with the true (moon, tide) label moved.
    Secondary null: keep each label's result, shuffle the sign within that result."""
    while True:
        pi = rng.permutation(NP)
        if pi[pair(MOON, TIDE)] != pair(MOON, TIDE) and pi[pair(MOON, NIGHT)] != pair(MOON, NIGHT):
            break
    ps = np.arange(NP)
    for r in range(R):
        while True:
            perm_s = rng.permutation(S)
            if perm_s[MOON] != MOON:
                break
        for s in range(S):
            ps[pair(s, r)] = pair(perm_s[s], r)
    return pi, ps


class Sim:
    """W worlds x len(arms) arms, simulated together, one step per day."""

    def __init__(self, W, seed, arms=(0, 1, 2, 3, 4), **kw):
        self.p = dict(DEFAULTS)
        self.p.update(kw)
        p = self.p
        self.cal = calendar()
        self.W, self.arms = W, tuple(arms)
        self.NA = len(self.arms)
        self.AW = AW = W * self.NA
        self.arm = np.repeat(np.array(self.arms), W)         # instance -> arm
        self.world = np.tile(np.arange(W), self.NA)            # instance -> world
        self.N, self.K, self.M = N, K, M = p['N'], p['K'], p['M']
        ss = np.random.SeedSequence(seed)
        s_env, s_demo, s_beh, s_perm = ss.spawn(4)
        self.renv = np.random.default_rng(s_env)    # shared across arms: weather, sign offsets
        self.rdemo = np.random.default_rng(s_demo)  # shared across arms: deaths, starting departure
        self.rng = np.random.default_rng(s_beh)
        rperm = np.random.default_rng(s_perm)
        self.off = self.renv.integers(0, NDAY, W)
        self.S = p.get('nsign', S)
        self.NP = self.S * R
        self.periods = periods_for(self.S)
        self.phi = self.renv.random((W, self.S))
        self.perm = np.tile(np.arange(self.NP), (AW, 1))
        for w in range(W):
            pi, psg = make_perms(rperm, self.S)
            for i in np.where(self.world == w)[0]:
                if self.arm[i] == 2:
                    self.perm[i] = pi
                elif self.arm[i] == 3:
                    self.perm[i] = psg
        self.t = 0
        # people
        age0 = self.rdemo.uniform(10, 55, (W, N))
        self.age = np.tile(age0, (self.NA, 1))
        dep0 = self.rdemo.uniform(5, 11, (W, N))
        self.dep = np.tile(dep0, (self.NA, 1))
        self.ps = -np.ones((AW, N, K), np.int16)
        self.A = np.zeros((AW, N, K, NB), np.float32)
        self.B = np.zeros((AW, N, K, NB), np.float32)
        self.sage = np.zeros((AW, N, K), np.int32)
        self.pa = np.zeros((AW, N, R), np.float32)
        self.pb = np.zeros((AW, N, R), np.float32)
        self.mem = -np.ones((AW, N, M), np.int16)
        self.need = np.ones((AW, R), bool)
        self.need[:, NIGHT] = False
        self.cost = np.full(R, p['cost'])
        self.stats = dict(trips=np.zeros(R))

    # ---------------------------------------------------------- environment
    def phases_at(self, t):
        """(W,S) sign phases on absolute day t (array or scalar)."""
        c = (t + self.off) % NDAY
        ph = (t / np.where(np.isnan(self.periods), 1, self.periods)[None, :] + self.phi) % 1.0
        ph[:, MOON] = self.cal['elong'][c] / 360.0
        ph[:, SEASON] = self.cal['seas'][c]
        return ph, c

    def phases_days(self, days):
        """(W,len(days),S) phases and (W,len(days)) calendar indices for absolute days."""
        days = np.asarray(days)
        c = (days[None, :] + self.off[:, None]) % NDAY
        per = np.where(np.isnan(self.periods), 1, self.periods)
        ph = (days[None, :, None] / per[None, None, :] + self.phi[:, None, :]) % 1.0
        ph[:, :, MOON] = self.cal['elong'][c] / 360.0
        ph[:, :, SEASON] = self.cal['seas'][c]
        return ph, c

    def result_prob(self, ph_inst, c_inst):
        """(AW,R) success probability for non-tide results given instance phases."""
        pr = np.zeros((ph_inst.shape[0], R))
        if self.p['twin']:
            light = moon_light(ph_inst[:, TWIN_SIGN] * 360)
        else:
            light = moon_light(self.cal['elong'][c_inst])
        pr[:, NIGHT] = 0.05 + 0.75 * light
        pr[:, FISH] = 0.05 + 0.65 * bump(ph_inst[:, SEASON], 0.3)
        pr[:, HONEY] = self.p['p_honey']
        pr[:, RAIN] = 0.05 + 0.65 * bump(ph_inst[:, RAIN_SIGN], 0.5)
        return pr

    # ---------------------------------------------------------- core helpers
    def post_mean(self):
        """(AW,N,K,NB) posterior mean of success per bin, prior centred on own pooled rate."""
        p0 = (self.pa + 1) / (self.pa + self.pb + 2)
        r = np.clip(self.ps, 0, None) % R
        p0s = np.take_along_axis(p0, r.astype(np.int64), 2)[..., None]
        n0 = self.p['n0']
        return (self.A + n0 * p0s) / (self.A + self.B + n0)

    def believed(self):
        """(AW,N,K) slot believed: some bin with >= n_min evidence and posterior mean above cost."""
        pm = self.post_mean()
        ok = ((self.A + self.B) >= self.p['n_min']) & (pm > self.p['cost'])
        return (self.ps >= 0) & ok.any(3)

    def adults(self):
        return self.age >= 15

    def youths(self):
        return (self.age >= 10) & (self.age < 15)

    # ---------------------------------------------------------- one day
    def step(self):
        p = self.p
        AW, N, K = self.AW, self.N, self.K
        rng = self.rng
        ph, c = self.phases_at(self.t)
        phi_ = ph[self.world]                     # (AW,S)
        ci = c[self.world]                        # (AW,)
        bins = np.minimum((phi_ * NB).astype(np.int64), NB - 1)
        valid = self.ps >= 0
        psi = np.clip(self.ps, 0, None).astype(np.int64)
        sgn = psi // R
        res = psi % R
        sb = np.take_along_axis(bins[:, None, :].repeat(N, 1), sgn, 2)   # (AW,N,K)
        p0 = (self.pa + 1) / (self.pa + self.pb + 2)
        p0s = np.take_along_axis(p0, res, 2)
        a = np.take_along_axis(self.A, sb[..., None], 3)[..., 0] + p['n0'] * p0s
        b = np.take_along_axis(self.B, sb[..., None], 3)[..., 0] + p['n0'] * (1 - p0s)
        x = np.where(valid, rng.beta(a, b), -1.0)
        est = np.full((AW, N, R), -1.0)
        for r in range(R):
            est[:, :, r] = np.where(valid & (res == r), x, -1.0).max(2)
        adult = self.adults()
        go = adult[:, :, None] & self.need[:, None, :] & ((est > self.cost[None, None, :]) | (rng.random((AW, N, R)) < p['eps']))
        # outcomes
        succ = np.zeros((AW, N, R), bool)
        calm_w = self.renv.random(self.W) < T.CALM[self.cal['season6'][c]]
        calm = calm_w[self.world]
        arr = self.dep + p['walk']
        slot = np.clip(np.rint(arr * 2).astype(np.int64), 0, 46)
        low = self.cal['lowok'][ci[:, None], slot]
        succ[:, :, TIDE] = calm[:, None] & low
        pr = self.result_prob(phi_, ci)
        succ[:, :, 1:] = rng.random((AW, N, R - 1)) < pr[:, None, 1:]
        succ &= go
        # learning
        go_s = valid & np.take_along_axis(go, res, 2)
        if go_s.any():
            ii, nn, kk = np.nonzero(go_s)
            bb = sb[ii, nn, kk]
            sc = np.take_along_axis(succ, res, 2)[ii, nn, kk]
            self.A[ii, nn, kk, bb] += sc
            self.B[ii, nn, kk, bb] += ~sc
        self.pa += succ
        self.pb += go & ~succ
        # departure learning on calm shore trips that failed
        tt = go[:, :, TIDE] & calm[:, None] & ~succ[:, :, TIDE]
        if tt.any():
            zz = self.cal['z']
            ii, nn = np.nonzero(tt)
            cc = ci[ii]
            sl = slot[ii, nn]
            falling = zz[cc, sl + 1] < zz[cc, sl]
            self.dep[ii, nn] = np.clip(self.dep[ii, nn] + np.where(falling, 0.5, -0.5), 3.0, 14.0)
        self.stats['trips'] += go.sum((0, 1))
        self.sage += valid
        # demography (shared across arms)
        u = self.rdemo.random((self.W, N))
        depn = self.rdemo.uniform(5, 11, (self.W, N))
        u = np.tile(u, (self.NA, 1))
        depn = np.tile(depn, (self.NA, 1))
        rate = np.where(self.age >= 15, p['d_adult'], p['d_youth']) / 365.0
        dead = u < rate
        old = self.age.copy()
        self.age += 1 / 365.0
        if dead.any():
            self._reset(dead, depn)
        grad = (old < 15) & (self.age >= 15)
        if grad.any():
            self._teach(grad)
        self.t += 1
        if self.t % 30 == 0:
            self.monthly()
        if self.t % 365 == 0:
            for X in (self.A, self.B, self.pa, self.pb):
                X *= p['lam']

    def _reset(self, dead, depn):
        self.age[dead] = 10.0
        self.ps[dead] = -1
        self.A[dead] = 0
        self.B[dead] = 0
        self.sage[dead] = 0
        self.pa[dead] = 0
        self.pb[dead] = 0
        self.mem[dead] = -1
        self.dep[dead] = depn[dead]

    def _teach(self, grad):
        """Apprenticeship at 15: copy one believed pair of a currently needed result from a random adult,
        with counts scaled by w_teach (and departure time if it is a shore pair)."""
        p = self.p
        bel = self.believed()
        adult = self.adults()
        for i, n in zip(*np.nonzero(grad)):
            if self.rng.random() > p['v_teach']:
                continue
            cand = np.where(adult[i] & (np.arange(self.N) != n))[0]
            if len(cand) == 0:
                continue
            j = cand[self.rng.integers(len(cand))]
            ks = [k for k in range(self.K) if bel[i, j, k] and self.need[i, self.ps[i, j, k] % R]]
            if not ks:
                continue
            k = ks[self.rng.integers(len(ks))]
            self.ps[i, n, 0] = self.ps[i, j, k]
            self.A[i, n, 0] = self.A[i, j, k] * p['w_teach']
            self.B[i, n, 0] = self.B[i, j, k] * p['w_teach']
            self.sage[i, n, 0] = 0
            if self.ps[i, j, k] % R == TIDE:
                self.dep[i, n] = self.dep[i, j]

    # ---------------------------------------------------------- monthly: attention and stories
    def monthly(self):
        p = self.p
        rng = self.rng
        AW, N, K = self.AW, self.N, self.K
        bel = self.believed()
        valid = self.ps >= 0
        res = np.clip(self.ps, 0, None) % R
        needed_slot = np.take_along_axis(self.need[:, None, :].repeat(N, 1), res.astype(np.int64), 2)
        drop = valid & ~bel & ((self.sage >= p['T_eval'] * 365) | ~needed_slot)
        if drop.any():
            self.ps[drop] = -1
            self.A[drop] = 0
            self.B[drop] = 0
            self.sage[drop] = 0
        self._fill(bel & ~drop)
        if any(a in STORY_ARMS for a in self.arms):
            self._stories(bel & ~drop)

    def _fill(self, bel):
        """Each adult with an empty slot adopts one new pair of a currently needed result."""
        p = self.p
        rng = self.rng
        AW, N, K = self.AW, self.N, self.K
        empty = (self.ps < 0)
        has_empty = empty.any(2) & self.adults()
        if not has_empty.any():
            return
        psi = np.clip(self.ps, 0, None).astype(np.int64)
        S, NP = self.S, self.NP
        tracked = np.zeros((AW, N, NP), bool)
        ii, nn, kk = np.nonzero(self.ps >= 0)
        tracked[ii, nn, psi[ii, nn, kk]] = True
        needp = np.repeat(self.need[:, None, :], S, 1).reshape(AW, NP)   # pair s*R+r -> need[r]
        sal = np.zeros((AW, N, S))
        ii, nn, kk = np.nonzero(bel)
        sal[ii, nn, psi[ii, nn, kk] // R] = 1.0
        wgt = (1 + p['gamma'] * np.repeat(sal, R, 2)) * needp[:, None, :] * ~tracked
        choice = -np.ones((AW, N), np.int64)
        # story-guided choice
        story_arm = np.isin(self.arm, STORY_ARMS)
        if story_arm.any() and p['q_story'] > 0:
            mp = np.where(self.mem >= 0, np.take_along_axis(self.perm[:, None, :].repeat(N, 1),
                                                           np.clip(self.mem, 0, None).astype(np.int64), 2), -1)
            ok = (mp >= 0)
            mpc = np.clip(mp, 0, None)
            ok &= np.take_along_axis(needp[:, None, :].repeat(N, 1), mpc, 2)
            ok &= ~np.take_along_axis(tracked, mpc, 2)
            use = has_empty & story_arm[:, None] & ok.any(2) & (rng.random((AW, N)) < p['q_story'])
            if use.any():
                r_ = rng.random(ok.shape) * ok
                pick = r_.argmax(2)
                ch = np.take_along_axis(mpc, pick[..., None], 2)[..., 0]
                choice = np.where(use, ch, choice)
        rest = has_empty & (choice < 0)
        tot = wgt.sum(2)
        rest &= tot > 0
        if rest.any():
            cw = np.cumsum(wgt, 2)
            u = rng.random((AW, N)) * tot
            ch = (cw < u[..., None]).sum(2)
            choice = np.where(rest, np.minimum(ch, NP - 1), choice)
        ii, nn = np.nonzero(choice >= 0)
        kk = np.argmax(self.ps[ii, nn] < 0, axis=1)
        self.ps[ii, nn, kk] = choice[ii, nn]
        self.A[ii, nn, kk] = 0
        self.B[ii, nn, kk] = 0
        self.sage[ii, nn, kk] = 0

    def _stories(self, bel):
        p = self.p
        rng = self.rng
        N, K, M = self.N, self.K, self.M
        own = np.where(self.arm == 1)[0]
        if len(own):
            adult = self.adults()[own]
            youth = self.youths()[own]
            alive = adult | youth
            # what each adult would tell: one label from its believed set (believed tracked pairs, held stories)
            lab = np.concatenate([np.where(bel[own], self.ps[own], -1), self.mem[own]], 2).astype(np.int64)
            okl = lab >= 0
            r_ = rng.random(lab.shape) * okl
            told = np.where(okl.any(2) & adult, np.take_along_axis(lab, r_.argmax(2)[..., None], 2)[..., 0], -1)
            needo = self.need[own]
            for _ in range(p['hear']):
                tel = rng.integers(0, N, (len(own), N))
                heard = np.take_along_axis(told, tel, 1)
                heard = np.where(tel == np.arange(N)[None, :], -1, heard)
                hr = np.clip(heard, 0, None) % R
                need_h = np.take_along_axis(needo, hr, 1)
                pk = np.where(need_h, p['p_int'], p['p_low'])
                if p['cult']:
                    pk = np.where(youth, p['p_cult'], pk)
                keep = alive & (heard >= 0) & (rng.random(heard.shape) < pk)
                mem = self.mem[own]
                have = (mem == heard[..., None]).any(2)
                keep &= ~have
                if keep.any():
                    emp = mem < 0
                    slot_e = np.argmax(emp, 2)
                    slot_r = rng.integers(0, M, heard.shape)
                    sl = np.where(emp.any(2), slot_e, slot_r)
                    ii, nn = np.nonzero(keep)
                    mem[ii, nn, sl[ii, nn]] = heard[ii, nn]
                    self.mem[own] = mem
            fm = 1 - (1 - p['f_year']) ** (1 / 12)
            forget = (self.mem[own] >= 0) & (rng.random((len(own), N, M)) < fm)
            mem = self.mem[own]
            mem[forget] = -1
            self.mem[own] = mem
            # yoke the scrambled arms: same memories, person by person (demography is shared)
            wo = self.world[own]
            for a in (2, 3):
                ia = np.where(self.arm == a)[0]
                if len(ia):
                    src = own[np.searchsorted(wo, self.world[ia])]
                    self.mem[ia] = self.mem[src]

    # ---------------------------------------------------------- full-rule arm
    def snapshot_rule(self, result=TIDE):
        """Upper-limit arm: remember, per world, the full-arm adult whose plan scores best on the Away test."""
        self.rule_store = {}
        ia = np.where(self.arm == 4)[0]
        if not len(ia):
            return
        sc = away_scores(self, ia, result)
        for j, i in enumerate(ia):
            n = int(np.argmax(sc[j]))
            if sc[j, n] < 0:
                continue
            ks = [k for k in range(self.K) if self.ps[i, n, k] >= 0 and self.ps[i, n, k] % R == result]
            self.rule_store[i] = [(self.ps[i, n, k], self.A[i, n, k].copy(), self.B[i, n, k].copy()) for k in ks] + [self.dep[i, n], self.pa[i, n, result], self.pb[i, n, result]]

    def restore_rule(self, result=TIDE):
        for i, st in self.rule_store.items():
            ad = np.where(self.adults()[i])[0]
            if not len(ad):
                continue
            n = ad[self.rng.integers(len(ad))]
            slots = st[:-3]
            for k, (pp, a, b) in enumerate(slots[:self.K]):
                self.ps[i, n, k] = pp
                self.A[i, n, k] = a
                self.B[i, n, k] = b
                self.sage[i, n, k] = 0
            self.dep[i, n] = st[-3]
            self.pa[i, n, result] = st[-2]
            self.pb[i, n, result] = st[-1]


# ==================================================================== concept tests (outside behaviour only)
TEST_DAYS = 360      # 12 blocks of 30 days
PICKS = 4            # days picked per block
SHIFT_BINS = 4       # 4 of 16 bins = about 7.4 days of moon


def plan_scores(sim, inst, result, t0, shift=None):
    """What each agent would expect on each of the next 360 days, using only signs visible at camp.
    Uses the agent's own decision quantities (posterior means of the pairs it tracks for this result)
    as a black box: the test reads only the resulting choices. shift=(sign, bins) perturbs a sign as perceived.
    Returns (len(inst), N, TEST_DAYS)."""
    days = t0 + np.arange(TEST_DAYS)
    ph, _ = sim.phases_days(days)
    ph = ph[sim.world[inst]]                                     # (n,days,S)
    bins = np.minimum((ph * NB).astype(np.int64), NB - 1)
    if shift is not None:
        s_, k_ = shift
        bins[:, :, s_] = (bins[:, :, s_] + k_) % NB
    pm = sim.post_mean()[inst]                                   # (n,N,K,NB)
    ps = sim.ps[inst]
    valid = (ps >= 0) & (np.clip(ps, 0, None) % R == result)
    sgn = np.clip(ps, 0, None) // R                              # (n,N,K)
    # bins of each slot's sign on each day: (n,N,K,days)
    bsl = np.take_along_axis(bins.transpose(0, 2, 1)[:, None, :, :].repeat(sim.N, 1), sgn[..., None].astype(np.int64).repeat(TEST_DAYS, 3), 2)
    val = np.take_along_axis(pm, bsl, 3)
    val = np.where(valid[..., None], val, -1.0).max(2)          # (n,N,days)
    p0 = (sim.pa[inst][:, :, result] + 1) / (sim.pa[inst][:, :, result] + sim.pb[inst][:, :, result] + 2)
    val = np.where(val < 0, p0[..., None], val)
    return val


def picks_from_scores(val, seed=12345):
    """Top PICKS days in each 30-day block; ties broken by fixed noise (same noise for every call)."""
    noise = np.random.default_rng(seed).random(val.shape[-1]) * 1e-7
    v = (val + noise).reshape(val.shape[:-1] + (TEST_DAYS // 30, 30))
    top = np.argsort(-v, -1)[..., :PICKS]
    top = top + 30 * np.arange(TEST_DAYS // 30)[:, None]
    return np.sort(top.reshape(val.shape[:-1] + (-1,)), -1)     # (..., 48) day offsets


def good_matrix(sim, inst, result, t0):
    """(len(inst), TEST_DAYS) truth of the result on each test day (no weather)."""
    days = t0 + np.arange(TEST_DAYS)
    ph, c = sim.phases_days(days)
    w = sim.world[inst]
    if result == TIDE:
        return sim.cal['good'][c[w]]
    if result == NIGHT:
        light = moon_light(ph[w][:, :, TWIN_SIGN] * 360) if sim.p['twin'] else moon_light(sim.cal['elong'][c[w]])
        return light >= 0.5
    raise ValueError


def away_scores(sim, inst, result=TIDE, t0=None):
    """Hit rate of picked days from camp. -1 for non-adults."""
    t0 = sim.t if t0 is None else t0
    val = plan_scores(sim, inst, result, t0)
    pk = picks_from_scores(val)
    g = good_matrix(sim, inst, result, t0)
    hit = np.take_along_axis(g[:, None, :].repeat(sim.N, 1), pk, 2).mean(2)
    return np.where(sim.adults()[inst], hit, -1.0)


def moved_scores(sim, inst, t0=None, new_walk=3.0, trials=4, evalk=8):
    """Camp moved: walk becomes new_walk hours. The agent makes `trials` trips on its own first picks,
    corrects its departure with its own rule, then is scored on its next `evalk` picks."""
    t0 = sim.t if t0 is None else t0
    val = plan_scores(sim, inst, TIDE, t0)
    pk = picks_from_scores(val)
    days = t0 + np.arange(TEST_DAYS)
    _, c = sim.phases_days(days)
    cw = c[sim.world[inst]]                                      # (n,days)
    cal = sim.cal
    dep = sim.dep[inst].copy()
    n_, N = dep.shape
    for j in range(trials):
        cc = cw[np.arange(n_)[:, None], pk[:, :, j]]
        sl = np.clip(np.rint((dep + new_walk) * 2).astype(np.int64), 0, 46)
        ok = cal['lowok'][cc, sl]
        falling = cal['z'][cc, sl + 1] < cal['z'][cc, sl]
        dep = np.where(ok, dep, np.clip(dep + np.where(falling, 0.5, -0.5), 3.0, 14.0))
    sl = np.clip(np.rint((dep + new_walk) * 2).astype(np.int64), 0, 46)
    hits = []
    for j in range(trials, trials + evalk):
        cc = cw[np.arange(n_)[:, None], pk[:, :, j]]
        hits.append(cal['lowok'][cc, sl])
    return np.mean(hits, 0)


def overlap(pa, pb, tol=1):
    d = np.abs(pa[..., :, None] - pb[..., None, :]).min(-1)
    return (d <= tol).mean(-1)


def swapped_scores(sim, inst, result=TIDE, t0=None, decoy=DECOY28):
    """Returns (overlap after moon shift, overlap after decoy shift). A moon-based plan moves with the moon."""
    t0 = sim.t if t0 is None else t0
    base = picks_from_scores(plan_scores(sim, inst, result, t0))
    pm = picks_from_scores(plan_scores(sim, inst, result, t0, shift=(MOON, SHIFT_BINS)))
    pd = picks_from_scores(plan_scores(sim, inst, result, t0, shift=(decoy, SHIFT_BINS)))
    return overlap(base, pm), overlap(base, pd)


def storm_scores(sim, inst, t0=None):
    """One wind-spoilt trip on the agent's first picked day: its own update adds one failure to every shore pair
    at that day's bins. Returns overlap of plans before and after (exact days)."""
    t0 = sim.t if t0 is None else t0
    base = picks_from_scores(plan_scores(sim, inst, TIDE, t0))
    saveB = sim.B.copy()
    savepb = sim.pb.copy()
    d0 = base[:, :, 0]                                            # (n,N)
    ph, _ = sim.phases_days(t0 + np.arange(TEST_DAYS))
    for j, i in enumerate(inst):
        bins = np.minimum((ph[sim.world[i]] * NB).astype(np.int64), NB - 1)   # (days,S)
        for n in range(sim.N):
            for k in range(sim.K):
                pp = sim.ps[i, n, k]
                if pp >= 0 and pp % R == TIDE:
                    sim.B[i, n, k, bins[d0[j, n], pp // R]] += 1
            sim.pb[i, n, TIDE] += 1
    after = picks_from_scores(plan_scores(sim, inst, TIDE, t0))
    sim.B[:] = saveB
    sim.pb[:] = savepb
    return overlap(base, after, tol=0)


# ---------------------------------------------------------------- pass criteria, measured from tide.py
_CRIT = None


def criteria(seed=7):
    """Oracle and base hit rates for the tests, computed from the calendar (physics), not from any run.
    Away threshold = base + 0.6*(oracle - base); Moved threshold = base + 0.5*(oracle - base)."""
    global _CRIT
    if _CRIT is not None:
        return _CRIT
    cal = calendar()
    rng = np.random.default_rng(seed)
    mb = np.minimum((cal['elong'] / 360 * NB).astype(int), NB - 1)
    pg = np.array([cal['good'][mb == b].mean() for b in range(NB)])
    base = cal['good'].mean()
    # oracle picks over many windows
    hits, mov, base_mov = [], [], []
    lo = cal['lowok']
    best_slot = int(np.argmax([lo[cal['good'], s].mean() for s in range(48)]))
    for _ in range(200):
        t0 = rng.integers(0, NDAY - TEST_DAYS)
        c = np.arange(t0, t0 + TEST_DAYS)
        val = pg[mb[c]]
        pk = picks_from_scores(val[None])[0]
        hits.append(cal['good'][c[pk]].mean())
        mov.append(lo[c[pk], best_slot].mean())
        base_mov.append(lo[c, best_slot].mean())
    light = moon_light(np.arange(NB) * 360 / NB + 360 / NB / 2)
    # night oracle: exact on the bins
    el = cal['elong']
    good_n = moon_light(el) >= 0.5
    pn = np.array([good_n[mb == b].mean() for b in range(NB)])
    nh = []
    for _ in range(200):
        t0 = rng.integers(0, NDAY - TEST_DAYS)
        c = np.arange(t0, t0 + TEST_DAYS)
        pk = picks_from_scores(pn[mb[c]][None])[0]
        nh.append(good_n[c[pk]].mean())
    o = dict(base_away=float(base), oracle_away=float(np.mean(hits)), base_moved=float(np.mean(base_mov)),
             oracle_moved=float(np.mean(mov)), best_arrival_hour=best_slot / 2,
             base_night=float(good_n.mean()), oracle_night=float(np.mean(nh)))
    o['crit_away'] = o['base_away'] + 0.6 * (o['oracle_away'] - o['base_away'])
    o['crit_moved'] = o['base_moved'] + 0.5 * (o['oracle_moved'] - o['base_moved'])
    o['crit_night'] = o['base_night'] + 0.6 * (o['oracle_night'] - o['base_night'])
    o['swap_moon_max'] = 0.35
    o['swap_decoy_min'] = 0.65
    o['storm_min'] = 0.75
    _CRIT = o
    return o


def first_pass(sim, inst, result=TIDE):
    """For each instance in inst: index of an adult who passes Away (and Moved for the shore), else -1.
    Agents that track no pair for the result pick at random; they are skipped to save time (they cannot pass)."""
    cr = criteria()
    out = -np.ones(len(inst), int)
    has = ((sim.ps[inst] >= 0) & (np.clip(sim.ps[inst], 0, None) % R == result)).any(2) & sim.adults()[inst]
    sub = np.where(has.any(1))[0]
    if not len(sub):
        return out
    ii = inst[sub]
    if result == TIDE:
        aw = away_scores(sim, ii, TIDE)
        mv = moved_scores(sim, ii)
        ok = (aw >= cr['crit_away']) & (mv >= cr['crit_moved']) & has[sub]
    else:
        aw = away_scores(sim, ii, result)
        ok = (aw >= cr['crit_night']) & has[sub]
    for j, s_ in enumerate(sub):
        w = np.where(ok[j])[0]
        if len(w):
            out[s_] = w[0]
    return out
