"""P21: a carnivore-baseline null against a constructed niche (mechanism review, section 8.2).

Food comes only from the tide of models/tide_abm/tide.py (same constituents, amplitudes and
Doodson arguments). Nobody is paid a typed-in share of a perfect forecast.

Agents are bands. Each band has the carnivore baseline and nothing more:
  * it learns that one visible sign predicts a hidden good later: a rule is (stream, state),
    "when the stream looks like that tonight, be at the shore L days later";
  * it follows others: it can copy a rule it sees a better-fed band use;
  * it makes a few blind trips to the shore each year.
No words, no counts, no teaching. All learning is earned from shore days actually lived.

Arms add one thing each (see docs/prereg/p21_niche.md): in-head lore, an external trace,
a decoy trace, a moon convention, a scrambled moon convention. No arm gets a learning
multiplier: every arm tests candidates with the same rate, the same trial count and the same
keep rule. A pointer (story, trace, followed band) only changes WHICH candidate is tested.
"""
import math
import numpy as np

# ---------------------------------------------------------------- tide (from tide.py)
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'tide_abm'))
import tide as T  # noqa: E402

D2R = math.pi / 180
NST = 8              # states per visible stream
YEARDAYS = 365


def tide_days(years=19, thr=-0.75, spring_low_hour=9.0, lat=-34.2, step=0.5, reach=1.0):
    """Daily series from tide.py's harmonic tide.
    low[d]: a daylight low below thr inside the hours reachable from a camp `reach` hours inland
    (sunrise+reach to sunset-reach). moon[d]: moon shape, 8 states of 45 degrees of elongation
    (0 = new). season[d]: 0..5 (two-month bins, tide.py's convention)."""
    t = np.arange(0, years * 365.25 * 24, step)
    D = t / 24.0
    s = 218.3165 + 13.17639648 * D
    h = 280.4661 + 0.98564736 * D
    p = 83.3535 + 0.11140353 * D
    Tt = (t % 24) * 15.0
    V = {'M2': 2*Tt + 2*h - 2*s, 'S2': 2*Tt, 'N2': 2*Tt + 2*h - 3*s + p, 'K2': 2*Tt + 2*h,
         'K1': Tt + h + 90, 'O1': Tt + h - 2*s - 90, 'P1': Tt - h - 90, 'Sa': h}
    gS2 = 30 * spring_low_hour - 180
    g = {'M2': gS2 - 37, 'S2': gS2, 'N2': gS2 - 57, 'K2': gS2, 'K1': 0, 'O1': 0, 'P1': 0, 'Sa': 0}
    z = sum(T.AMP[k] * np.cos((V[k] - g[k]) * D2R) for k in T.AMP)
    per = int(round(24 / step))
    nd = len(t) // per
    z = z[:nd * per].reshape(nd, per)
    hr = np.arange(per) * step
    hd = h[::per][:nd]
    sd = s[::per][:nd]
    dec = np.arcsin(math.sin(23.44 * D2R) * np.sin(hd * D2R))
    cH = np.clip(-math.tan(lat * D2R) * np.tan(dec), -1, 1)
    H = np.arccos(cH) / D2R / 15
    ok = (hr[None, :] >= 12 - H[:, None] + reach) & (hr[None, :] <= 12 + H[:, None] - reach)
    low = np.where(ok, z, 9).min(1) < thr
    el = (sd - hd) % 360
    moon = ((el + 22.5) // 45).astype(int) % NST
    season = (((hd - 280) % 360) // 60).astype(int)
    return low, moon, season


_TIDE_CACHE = {}


def tide_cached():
    if 'x' not in _TIDE_CACHE:
        _TIDE_CACHE['x'] = tide_days()
    return _TIDE_CACHE['x']


# ---------------------------------------------------------------- world
class World:
    """One world: weather, visible streams and the true value of every candidate rule.
    Streams: 0 moon; 1 decoy 28-day cycle (drifts against the moon); 2.. noise streams.
    The last candidate is the 'own visit' sign: I went today and the beds were open
    (seen only by those who went)."""

    def __init__(self, seed, years, n_noise, L):
        rng = np.random.default_rng(10_000 + seed)
        low19, moon19, season19 = tide_cached()
        n19 = len(low19)
        nd = years * YEARDAYS + 40
        off = rng.integers(0, n19)
        idx = (off + np.arange(nd)) % n19
        self.low = low19[idx]
        self.season = season19[idx]
        calm = rng.random(nd) < T.CALM[self.season]
        self.open = self.low & calm
        self.moon = moon19[idx]
        # visibility: new moon never; crescents (1, 7) half the time; cloud hides with 0.15+0.35(1-calm)
        cloud = rng.random(nd) < 0.15 + 0.35 * (1 - T.CALM[self.season])
        crescent_ok = rng.random(nd) < 0.5
        mvis = (self.moon != 0) & ~cloud & (((self.moon != 1) & (self.moon != 7)) | crescent_ok)
        ph = rng.integers(0, 28)
        decoy = (((np.arange(nd) + ph) % 28) // 3.5).astype(int)
        S = [self.moon, decoy]
        Vis = [mvis, rng.random(nd) < 0.9]
        ch = rng.random((n_noise, nd)) < 0.3
        ch[:, 0] = True
        val = rng.integers(0, NST, (n_noise, nd))
        last = np.maximum.accumulate(np.where(ch, np.arange(nd)[None, :], 0), axis=1)
        noise = np.take_along_axis(val, last, 1)
        for j in range(n_noise):
            S.append(noise[j])
            Vis.append(rng.random(nd) < 0.9)
        self.S = np.array(S)          # streams x days
        self.Vis = np.array(Vis)
        self.n_streams = len(S)
        self.n_cand = self.n_streams * NST + 1
        self.OWN = self.n_cand - 1
        self.L = L
        self.nd = nd
        # firing matrix for stream candidates: fire[c, d] True if candidate c fires on night d
        self.true_prec = np.zeros(self.n_cand)
        self.true_fire = np.zeros(self.n_cand)
        op = self.open
        for c in range(self.OWN):
            s, k = divmod(c, NST)
            f = (self.S[s] == k) & self.Vis[s]
            f[-L:] = False
            tgt = np.roll(op, -L)
            n = f.sum()
            self.true_prec[c] = tgt[f].mean() if n else 0.0
            self.true_fire[c] = n / (nd / YEARDAYS)
        f = op.copy(); f[-L:] = False
        self.true_prec[self.OWN] = np.roll(op, -L)[f].mean()
        self.true_fire[self.OWN] = np.nan
        self.base_rate = op.mean()
        # reference value of the best stream rule: net inland days per year (shore open = +2, closed = -1)
        net = self.true_fire[:self.OWN] * (3 * self.true_prec[:self.OWN] - 1)
        self.V0 = max(float(net.max()), 1.0)

    def fires(self, c, d0, d1):
        """Boolean array over nights d0..d1-1 for stream candidate c."""
        s, k = divmod(c, NST)
        return (self.S[s, d0:d1] == k) & self.Vis[s, d0:d1]


# ---------------------------------------------------------------- params
DEFAULTS = dict(
    B=6,               # bands sharing one shore
    K=3,               # attention slots per band
    Y_burn=300, Y_break=100, Y_after=150,
    explore=6,         # blind shore trips a year
    p_search=0.8,      # chance a free slot starts a test in a year
    p_test_day=0.5,    # a candidate is acted on for half its firing nights
    min_n=5,           # trials needed before a candidate can be kept
    fade=0.8,          # running record of a kept rule
    p_follow=0.3,      # chance a year a band watches another band
    f_rule_break=0.05, # yearly loss of an unused rule during the break
    # lore
    r_lore=0.3, m_lore=0.5, f_lore=0.05, f_story=0.05, story_after=5, story_mem=0.95,
    # traces
    p_lay=0.05, T_trace=1000.0, trace_cap=3000,
    # convention
    p_conv_invent=0.1, p_conv_copy=0.3,
    working_prec=0.40,
)

ARMS = {
    'base':       dict(lore=False, trace=0, conv=0),
    'lore':       dict(lore=True,  trace=0, conv=0),
    'trace':      dict(lore=False, trace=1, conv=0),
    'decoy':      dict(lore=False, trace=2, conv=0),
    'trace_lore': dict(lore=True,  trace=1, conv=0),
    'moon':       dict(lore=False, trace=0, conv=1),
    'scrambled':  dict(lore=False, trace=0, conv=2),
}


# ---------------------------------------------------------------- one run
def run(seed, arm, L=3, gmeet=0.0, n_noise=8, priced=False, world=None, record=False, **kw):
    P = dict(DEFAULTS); P.update(kw)
    A = ARMS[arm]
    B, K = P['B'], P['K']
    Y = P['Y_burn'] + P['Y_break'] + P['Y_after']
    W = world if world is not None else World(seed, Y, n_noise, L)
    rng = np.random.default_rng(seed * 7919 + 17)   # same arm stream in every arm (paired)
    # arm randomness must not change the world; the world has its own generator
    price = 0.5 * W.V0 if priced else 0.0
    NC = W.n_cand

    kept = [dict() for _ in range(B)]      # cand -> running mean payoff per trip
    keptyrs = [dict() for _ in range(B)]   # cand -> years held while working
    tests = [list() for _ in range(B)]     # cands under test this year
    lore = [list() for _ in range(B)]      # values (inland days / yr)
    story = [dict() for _ in range(B)]     # cand -> remembered value
    conv = -np.ones(B, int)                # convention state, -1 none
    conv_inc = np.zeros(B)
    pointer = [list() for _ in range(B)]   # candidate suggestions for the next free slot
    saw_trace = np.zeros(B, bool)
    tr_c = np.zeros(0, int); tr_age = np.zeros(0)
    last_inc = np.zeros(B)

    conv_stream = 0 if A['conv'] == 1 else 1
    out = dict(seed=seed, arm=arm, L=L, gmeet=gmeet, n_noise=n_noise, priced=priced,
               V0=W.V0, base_rate=float(W.base_rate),
               best_prec=float(W.true_prec[:W.OWN].max()),
               own_prec=float(W.true_prec[W.OWN]))
    yr_inc = np.zeros((Y, B)); yr_shared = np.zeros(Y); yr_work = np.zeros((Y, B)); yr_visits = np.zeros((Y, B))
    yr_free = np.zeros((Y, B)); yr_lore = np.zeros((Y, B))

    def used(b):
        return len(kept[b]) + len(tests[b]) + len(lore[b]) + len(story[b])

    def draw_candidate(b):
        held = set(kept[b]) | set(tests[b])
        for c in story[b]:
            if c not in held:
                return c
        while pointer[b]:
            c = pointer[b].pop(0)
            if c not in held:
                return c
        if A['trace'] and saw_trace[b] and len(tr_c):
            c = int(tr_c[rng.integers(len(tr_c))])
            if c not in held:
                return c
        for _ in range(20):
            c = int(rng.integers(NC))
            if c not in held:
                return c
        return None

    yb0, yb1 = P['Y_burn'], P['Y_burn'] + P['Y_break']
    for y in range(Y):
        in_break = yb0 <= y < yb1
        # ------------------------------------------------ lore (in-head, other problems)
        if A['lore']:
            for b in range(B):
                lore[b] = [v for v in lore[b] if rng.random() > P['f_lore'] and v >= price]
                if rng.random() < P['r_lore']:
                    v = rng.exponential(P['m_lore'] * W.V0)
                    if v >= price:
                        if used(b) < K:
                            lore[b].append(v)
                        elif priced and lore[b] and min(lore[b]) < v:
                            lore[b].remove(min(lore[b])); lore[b].append(v)
                # stories: remembered value decays; dropped by fade or by price
                for c in list(story[b]):
                    story[b][c] *= P['story_mem'] if c not in kept[b] else 1.0
                    if rng.random() < P['f_story'] or (priced and story[b][c] < price):
                        del story[b][c]
        if in_break:
            for b in range(B):
                tests[b] = []
                for c in list(kept[b]):
                    if rng.random() < P['f_rule_break']:
                        del kept[b][c]
                if conv[b] >= 0 and rng.random() < P['f_rule_break']:
                    conv[b] = -1
            if A['trace'] and len(tr_c):
                surv = rng.random(len(tr_c)) < math.exp(-1 / P['T_trace'])
                tr_c, tr_age = tr_c[surv], tr_age[surv] + 1
            for b in range(B):
                yr_free[y, b] = K - used(b); yr_lore[y, b] = len(lore[b])
                yr_work[y, b] = any(W.true_prec[c] >= P['working_prec'] for c in kept[b])
            saw_trace[:] = False
            continue
        # ------------------------------------------------ start tests in free slots
        for b in range(B):
            free = K - used(b)
            for _ in range(max(0, free)):
                if rng.random() < P['p_search']:
                    c = draw_candidate(b)
                    if c is not None:
                        tests[b].append(c)
        # ------------------------------------------------ the year's trips
        d0 = y * YEARDAYS
        nights = np.arange(d0 - W.L, d0 + YEARDAYS - W.L)   # night of decision for each day
        nights = np.maximum(nights, 0)
        go = np.zeros((B, YEARDAYS), bool)
        why = [dict() for _ in range(B)]   # cand -> bool array of days it sent the band
        for b in range(B):
            for c in list(kept[b]) + tests[b]:
                if c == W.OWN:
                    continue
                s, k = divmod(c, NST)
                f = (W.S[s, nights] == k) & W.Vis[s, nights]
                if c in tests[b] and c not in kept[b]:
                    f = f & (rng.random(YEARDAYS) < P['p_test_day'])
                why[b][c] = f
                go[b] |= f
            if conv[b] >= 0:
                f = (W.S[conv_stream, nights] == conv[b]) & W.Vis[conv_stream, nights]
                why[b]['conv'] = f
                go[b] |= f
            ex = np.zeros(YEARDAYS, bool); ex[rng.choice(YEARDAYS, P['explore'], replace=False)] = True
            why[b]['explore'] = ex
            go[b] |= ex
        opn = W.open[d0:d0 + YEARDAYS]
        own_b = [b for b in range(B) if W.OWN in kept[b] or W.OWN in tests[b]]
        if own_b:
            ownf = {b: np.zeros(YEARDAYS, bool) for b in own_b}
            test_mask = {b: (W.OWN in tests[b] and W.OWN not in kept[b]) for b in own_b}
            rnd = rng.random((len(own_b), YEARDAYS))
            for d in range(YEARDAYS - W.L):
                for i, b in enumerate(own_b):
                    if go[b, d] and opn[d] and (not test_mask[b] or rnd[i, d] < P['p_test_day']):
                        go[b, d + W.L] = True
                        ownf[b][d + W.L] = True
            for b in own_b:
                why[b][W.OWN] = ownf[b]
        npres = go.sum(0)
        pay_day = np.where(opn, 2.0, -1.0)[None, :] + gmeet * (npres >= 2)[None, :]
        pay = np.where(go, pay_day, 0.0)
        inc = pay.sum(1)
        yr_inc[y] = inc; yr_shared[y] = (npres >= 2).sum(); yr_visits[y] = go.sum(1)
        # ------------------------------------------------ learning from the year
        for b in range(B):
            for c in list(kept[b]):
                f = why[b].get(c)
                if f is None or not f.any():
                    continue
                m = pay_day[0, f].mean()
                kept[b][c] = P['fade'] * kept[b][c] + (1 - P['fade']) * m
                if kept[b][c] < 0:
                    del kept[b][c]; keptyrs[b].pop(c, None)
                else:
                    keptyrs[b][c] = keptyrs[b].get(c, 0) + 1
            for c in tests[b]:
                f = why[b].get(c)
                if f is None:
                    continue
                x = pay_day[0, f]
                n = len(x)
                if n >= P['min_n']:
                    lb = x.mean() - 1.96 * x.std(ddof=1) / math.sqrt(n) if n > 1 else -1
                    if lb > 0 and used(b) <= K:
                        kept[b][c] = x.mean()
            tests[b] = []
            # stories: a rule that worked for story_after years is put into a story (needs a slot)
            if A['lore']:
                for c, yrs in keptyrs[b].items():
                    if yrs >= P['story_after'] and c in kept[b] and c not in story[b]:
                        val = kept[b][c] * (W.true_fire[c] if c != W.OWN else 20)
                        if used(b) < K and val >= price:
                            story[b][c] = max(val, 1e-6)
                        elif priced and lore[b] and min(lore[b]) < val:
                            lore[b].remove(min(lore[b])); story[b][c] = val
                for c in story[b]:
                    if c in kept[b]:
                        story[b][c] = max(story[b][c], 1e-6)
            saw_trace[b] = go[b].any()
        # convention: invent and copy (payoff-biased)
        if A['conv']:
            for b in range(B):
                f = why[b].get('conv')
                conv_inc[b] = pay_day[0, f].sum() if f is not None else 0.0
            for b in range(B):
                if conv[b] < 0 and rng.random() < P['p_conv_invent']:
                    conv[b] = rng.integers(NST)
                if rng.random() < P['p_conv_copy']:
                    o = rng.integers(B)
                    if o != b and conv[o] >= 0 and (conv[b] < 0 or conv_inc[o] > conv_inc[b]):
                        conv[b] = conv[o]
        # following: watch a better-fed band and test one of its rules
        for b in range(B):
            if rng.random() < P['p_follow']:
                o = int(rng.integers(B))
                if o != b and kept[o] and inc[o] > inc[b]:
                    c = list(kept[o])[rng.integers(len(kept[o]))]
                    if c not in kept[b]:
                        pointer[b].append(c)
            pointer[b] = pointer[b][:4]
        # traces: laid on successful trips sent by a kept rule
        if A['trace']:
            new = []
            for b in range(B):
                for c in kept[b]:
                    f = why[b].get(c)
                    if f is None:
                        continue
                    nsucc = int((f & opn).sum())
                    nlay = rng.binomial(nsucc, P['p_lay'])
                    if nlay:
                        new += [c] * nlay
            if new:
                new = np.array(new, int)
                if A['trace'] == 2:     # decoy: same number, same time, random pair from the pool
                    new = rng.integers(0, NC, len(new))
                tr_c = np.concatenate([tr_c, new]); tr_age = np.concatenate([tr_age, np.zeros(len(new))])
            if len(tr_c):
                surv = rng.random(len(tr_c)) < math.exp(-1 / P['T_trace'])
                tr_c, tr_age = tr_c[surv], tr_age[surv] + 1
                if len(tr_c) > P['trace_cap']:
                    tr_c, tr_age = tr_c[-P['trace_cap']:], tr_age[-P['trace_cap']:]
        for b in range(B):
            yr_free[y, b] = K - used(b); yr_lore[y, b] = len(lore[b])
            yr_work[y, b] = any(W.true_prec[c] >= P['working_prec'] for c in kept[b])
        last_inc = inc

    # ------------------------------------------------ measures
    pre = slice(max(0, yb0 - 50), yb0)
    post = slice(yb1, Y)
    frac_work = yr_work.mean(1)
    out['pre_work'] = float(frac_work[pre].mean())
    out['pre_inc'] = float(yr_inc[pre].mean())
    out['pre_shared'] = float(yr_shared[pre].mean())
    out['pre_visits'] = float(yr_visits[pre].mean())
    out['pre_free'] = float(yr_free[pre].mean())
    out['post_inc'] = float(yr_inc[post].mean())
    out['post50_inc'] = float(yr_inc[yb1:yb1 + 50].mean())
    out['post_shared'] = float(yr_shared[post].mean())
    out['post_free5'] = float(yr_free[yb1:yb1 + 5].mean())
    out['break_end_free'] = float(yr_free[yb1 - 1].mean())
    out['break_end_work'] = float(frac_work[yb1 - 1])
    out['traces_at_return'] = int(len(tr_c)) if A['trace'] else 0
    fw = frac_work[yb1:]
    hit = np.where(fw >= 0.5)[0]
    out['relight'] = int(hit[0] + 1) if len(hit) else None    # years after return; None = censored
    out['relight_cens'] = int(P['Y_after'])
    hit1 = np.where(fw > 0)[0]
    out['relight_first'] = int(hit1[0] + 1) if len(hit1) else None
    # visit intensity curve after the return (for the dig filter): mean trips per band-year
    vis = yr_visits.mean(1)
    out['vis_pre'] = float(vis[pre].mean())
    out['vis_curve'] = [round(float(v), 2) for v in vis[yb1:yb1 + 60]]
    if record:
        out['series'] = dict(inc=yr_inc.mean(1).tolist(), work=frac_work.tolist(), shared=yr_shared.tolist())
    return out
