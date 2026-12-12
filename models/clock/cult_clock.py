"""rev P19: can a cult that lives BETWEEN bands keep tide knowledge alive in a network?

Environment (measured from tide.py): success probability of a shore trip for every (sign, two-hour slot) pair.
Signs: 4 moon quarters, 6 two-month seasons, N_D distractor signs (bird calls, winds, star risings) that carry no
information about the sea. Results: 6 two-hour daylight slots. A rule "when sign s, go at slot t" pays the tide.py
probability p(s,t) on the days the sign is present, against an inland fallback r_in. Nobody is told which sign matters:
people search over candidate pairs (most false) with limited attention, and test them on their own trips.

A cult is four parts that spread and are lost separately:
  marks  (band practice)  strangers who both carry marks trust and teach each other at full rate, else at T0
  rite   (band practice)  brings rite bands to yearly gatherings, slows forgetting, sets conformity; costs food
  story  (individual)     K remembered sign-result pairs; very faithful, travels without trust; directs which pairs
                          a carrier tests; a rule is learned from a teacher much faster if the learner's story names it
  lore   (individual)     the held rules themselves; need a living teacher; can be wrong
No part has a typed-in food value. Food comes only from the rules people hold, through the tide physics.
All numbers in DEFAULTS are assumptions [A] unless marked as measured.
"""
import numpy as np, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tide_abm'))
import tide

NSLOT = 6
_PCACHE = {}

def pair_table(n_d, thr=-0.75, slh=9.0):
    """Measured from tide.py: p[pair], freq[pair] (share of days the sign is present). pair = sign*6+slot."""
    key = (n_d, thr, slh)
    if key in _PCACHE: return _PCACHE[key]
    P = tide.tide_table(thr, slh) * tide.CALM[None, :, None]          # [moon day 30, season 6, slot 6]
    QB = tide.QB
    rows, fr = [], []
    for q in range(4):
        rows.append(P[QB == q].mean((0, 1))); fr.append(np.mean(QB == q))
    for s in range(6):
        rows.append(P[:, s, :].mean(0)); fr.append(1 / 6)
    base = P.mean((0, 1))
    for _ in range(n_d):
        rows.append(base); fr.append(0.25)          # distractor: independent of the sea, present 1 day in 4 [A]
    p = np.array(rows).ravel(); freq = np.repeat(np.array(fr), NSLOT)
    _PCACHE[key] = (p, freq)
    return p, freq

DEFAULTS = dict(
    B=40, N=25, coast_share=0.4, Y=3000, n_d=None,             # n_d set by the pre-registered calibration
    r_in=0.25, work_margin=0.10,                                # working pair: p - r_in >= 0.10
    a_inland=0.3,                                               # inland shore access
    sigma=0.3,                                                  # shellfish surplus: extra food from a perfect forecast
    md=0.03, maxage=70, adult=15, learn_lo=10, learn_hi=19,
    M=3, K=4,                                                   # rule slots (attention), story slots
    c_test=0.15, n_test=6, T_test=4, acc_margin=0.10,           # search: start prob, trials/yr, years, acceptance
    n_use=6, lam=0.9, drop_min=5,                               # checking held rules
    forget_coast=0.02, forget_inland=0.04, rite_forget=0.5, secret_forget=0.5, story_loss=0.005,
    f_plain=0.10, u_story=0.50, u_secret=0.65, adult_rate=0.5, story_take=0.5, story_fid=0.95,
    story_pref=0.8, compose=0.10,
    conform=0.7,                                                # rite bands: drop-on-failure prob scaled by (1-conform)
    interest=0.3, beta=3.0, p_init=0.4, h_init=0.05,
    T0=0.4,                                                     # trust between strangers without shared marks
    mig=0.02, visit=0.2, n_visit=5, contact_mult=1.0,
    gather_R=3.2, n_gather=2, c_rite=0.03,
    q_copy=0.1, copy_noise=0.02, prac_loss=0.002, prac_gain=0.0002, n_seed=3,
)

def layout(B, coast_share):
    nc = max(1, int(round(B * coast_share))); ni = B - nc
    xs = list(np.arange(nc, dtype=float)); ys = [0.0] * nc
    if ni:
        r1 = (ni + 1) // 2; r2 = ni - r1
        for r, cnt in ((1, r1), (2, r2)):
            if cnt: xs += list(np.linspace(0, max(nc - 1, 0), cnt)); ys += [float(r)] * cnt
    xy = np.c_[xs, ys]; coastal = np.arange(B) < nc
    D = np.sqrt(((xy[:, None] - xy[None]) ** 2).sum(-1))
    return xy, coastal, D

def components(nodes, D, R):
    """Connected components of nodes with edges where distance <= R."""
    nodes = list(nodes); par = {u: u for u in nodes}
    def f(u):
        while par[u] != u: par[u] = par[par[u]]; u = par[u]
        return u
    for a in range(len(nodes)):
        for b in range(a + 1, len(nodes)):
            if D[nodes[a], nodes[b]] <= R: par[f(nodes[a])] = f(nodes[b])
    g = {}
    for u in nodes: g.setdefault(f(u), []).append(u)
    return [v for v in g.values() if len(v) > 1]


class World:
    def __init__(self, arm='tide', seed=1, secret=False, must=True, marks=True, replay=None, sched=None, s_buf=0.3, m_ref=2.0, pair_cap=4, **kw):
        """arm: 'none', 'contact', 'empty', 'tide'. replay: band schedule (R,M per year) from a paired tide run."""
        self.p = dict(DEFAULTS); self.p.update(kw); p = self.p
        assert p['n_d'] is not None
        self.arm, self.secret, self.must, self.marks_on, self.replay = arm, secret, must, marks, replay
        self.sched, self.s_buf, self.m_ref, self.pair_cap = sched, s_buf, m_ref, pair_cap
        self.rng = np.random.default_rng(seed)
        self.pp, self.freq = pair_table(p['n_d'])
        self.NP = len(self.pp)
        self.work = (self.pp - p['r_in']) >= p['work_margin']
        gain = self.freq * (self.pp - p['r_in'])
        self.gain = gain; self.gmax = gain[gain > 0].sum() if (gain > 0).any() else 1.0
        self.gmax = gain[self.work].sum()
        B, N = p['B'], p['N']; self.B = B; self.n = n = B * N
        self.xy, self.coastal, self.D = layout(B, p['coast_share'])
        self.nbr = [np.where((self.D[b] <= 1.6) & (np.arange(B) != b))[0] for b in range(B)]
        self.access = np.where(self.coastal, 1.0, p['a_inland'])
        rng = self.rng
        self.band = np.repeat(np.arange(B), N); self.age = rng.integers(0, 60, n)
        self.R = -np.ones((n, p['M']), int); self.Ra = np.zeros((n, p['M'])); self.Rb = np.zeros((n, p['M']))
        self.S = -np.ones((n, p['K']), int)           # story: -1 empty, -2 meaningless token, >=0 pool pair
        self.Tc = -np.ones(n, int); self.Ta = np.zeros(n); self.Tb = np.zeros(n); self.Ty = np.zeros(n, int)
        self.Trej = -np.ones(n, int); self.init = np.zeros(n, bool)
        self.Rb_band = np.zeros(B, bool); self.Mb_band = np.zeros(B, bool)
        self.food = np.ones(B)
        if arm in ('tide', 'empty') and replay is None:
            seedb = rng.choice(np.where(self.coastal)[0], min(p['n_seed'], self.coastal.sum()), replace=False)
            self.Rb_band[seedb] = True; self.Mb_band[seedb] = marks
            for b in seedb:
                idx = np.where((self.band == b) & (self.age >= p['adult']))[0]
                self.S[idx] = self.rng.integers(0, self.NP, (len(idx), p['K'])) if arm == 'tide' else -2
                if secret: self.init[idx] = True
        if replay is not None:
            self.Rb_band[:] = replay['R'][0]; self.Mb_band[:] = replay['M'][0] & marks
            if arm in ('tide', 'empty'):
                for b in np.where(self.Rb_band)[0]:
                    idx = np.where((self.band == b) & (self.age >= p['adult']))[0]
                    self.S[idx] = self.rng.integers(0, self.NP, (len(idx), p['K'])) if arm == 'tide' else -2
                    if secret: self.init[idx] = True
        if not p.get('seed_rite', True):          # exploratory story-only arm: story seeded, rite and marks never exist
            self.Rb_band[:] = False; self.Mb_band[:] = False
        self.t = 0
        self.log = dict(md=[], net=[], bandfc=[], cult=[], hollow=[], falseband=[], R=[], M=[], wrong=[], story_true=[])

    # ---------- helpers ----------
    def cultish(self):
        """Does this arm have cult content mechanics (story, conformity, must-learn, rite memory)?"""
        return self.arm in ('tide', 'empty')

    def has_rule(self, idx, r):
        return (self.R[idx] == r[:, None]).any(1)

    def free_slot(self, idx):
        e = self.R[idx] < 0
        return e.any(1), e.argmax(1)

    def transfer(self, L, T, rate, trust):
        """Learners L acquire each of teachers' T rules (and story). Vectorised; duplicates processed in rounds."""
        p, rng = self.p, self.rng
        if len(L) == 0: return
        order = rng.permutation(len(L)); L, T, rate, trust = L[order], T[order], rate[order], trust[order]
        while len(L):
            _, first = np.unique(L, return_index=True)
            m = np.zeros(len(L), bool); m[first] = True
            self._transfer_once(L[m], T[m], rate[m], trust[m])
            L, T, rate, trust = L[~m], T[~m], rate[~m], trust[~m]

    def _transfer_once(self, L, T, rate, trust):
        p, rng = self.p, self.rng
        gated = np.zeros(len(L), bool)
        if self.secret and self.cultish():
            gated = self.init[T] & ~self.init[L]         # initiates do not teach lore or story to outsiders
        cultb = self.Rb_band[self.band[L]] if self.cultish() else np.zeros(len(L), bool)
        both_init = self.init[T] & self.init[L]
        for m in range(p['M']):
            r = self.R[T, m]
            ok = (r >= 0) & ~gated
            if not ok.any(): continue
            have = (self.R[L] == r[:, None]).any(1)
            free, slot = self.free_slot(L)
            ok &= ~have & free
            instory = (self.S[L] == r[:, None]).any(1)
            u = np.where(instory, np.where(self.secret & both_init & cultb, p['u_secret'], p['u_story']), p['f_plain'])
            got = ok & (rng.random(len(L)) < u * rate * trust)
            if got.any():
                li, sl, ti = L[got], slot[got], T[got]
                self.R[li, sl] = r[got]; self.Ra[li, sl] = 0.5 * self.Ra[ti, m]; self.Rb[li, sl] = 0.5 * self.Rb[ti, m]
        # story: travels without trust (but not out of a secret society)
        if self.arm in ('tide', 'empty'):
            hasT = (self.S[T] != -1).any(1); noL = (self.S[L] == -1).all(1)
            take = hasT & noL & ~gated & (rng.random(len(L)) < p['story_take'])
            if take.any():
                li, ti = L[take], T[take]
                st = self.S[ti].copy()
                mut = (rng.random(st.shape) < 1 - p['story_fid']) & (st != -1)
                if self.arm == 'tide': st[mut] = rng.integers(0, self.NP, mut.sum())
                self.S[li] = st

    def choose_in_band(self, learners, cand, w):
        """For each learner pick an agent of the same band among cand (bool) with weights w; -1 if none."""
        out = -np.ones(len(learners), int)
        if len(learners) == 0: return out
        ci = np.where(cand)[0]
        if len(ci) == 0: return out
        o = ci[np.argsort(self.band[ci], kind='stable')]; bo = self.band[o]; wo = w[o]
        cs = np.cumsum(wo); starts = np.searchsorted(bo, np.arange(self.B)); ends = np.searchsorted(bo, np.arange(self.B), 'right')
        lb = self.band[learners]; s, e = starts[lb], ends[lb]
        okk = e > s
        base = np.where(s > 0, cs[np.maximum(s - 1, 0)], 0.0); tot = cs[np.maximum(e - 1, 0)] - base
        u = base + self.rng.random(len(learners)) * tot
        k = np.searchsorted(cs, u, 'right'); k = np.clip(k, s, np.maximum(e - 1, s))
        out[okk] = o[np.minimum(k[okk], len(o) - 1)]
        return out

    # ---------- one year ----------
    def step(self):
        p, rng, n, B = self.p, self.rng, self.n, self.B
        if self.replay is not None:
            self.Rb_band[:] = self.replay['R'][self.t]; self.Mb_band[:] = self.replay['M'][self.t] & self.marks_on
        cm = p['contact_mult']
        # demography: fixed population, deaths replaced by births in the same band
        self.age += 1
        if self.sched is None:
            mdb = np.full(B, p['md'])
        else:   # E2: a meeting day buffers adult mortality (assumed, s_buf; zero when s_buf = 0)
            mdb = p['md'] * (1 - self.s_buf * np.minimum(1.0, self.sched['nmeet'][self.t] / self.m_ref))
        self.log['md'].append(mdb)
        die = (rng.random(n) < np.where(self.age >= p['adult'], mdb[self.band], 0.01)) | (self.age > p['maxage'])
        if die.any():
            d = np.where(die)[0]
            self.age[d] = 0; self.R[d] = -1; self.Ra[d] = 0; self.Rb[d] = 0; self.S[d] = -1
            self.Tc[d] = -1; self.Ta[d] = 0; self.Tb[d] = 0; self.Ty[d] = 0; self.Trej[d] = -1; self.init[d] = False
        adult = self.age >= p['adult']; acc = self.access[self.band]
        rite_ind = self.Rb_band[self.band] & self.cultish()
        # ---- search: test one candidate pair at a time, only with free attention ----
        nrule = (self.R >= 0).sum(1)
        start = adult & (self.Tc < 0) & (nrule < p['M']) & (rng.random(n) < p['c_test'])
        si = np.where(start)[0]
        if len(si):
            cand = rng.integers(0, self.NP, len(si))
            if self.arm == 'tide':
                st = self.S[si]
                held = (st[:, :, None] == self.R[si][:, None, :]).any(2)
                usable = (st >= 0) & ~held & (st != self.Trej[si][:, None])
                if self.secret: usable &= True
                has = usable.any(1) & (rng.random(len(si)) < p['story_pref'])
                if has.any():
                    pick = np.array([rng.choice(np.where(r)[0]) for r in usable[has]])
                    cand[has] = st[has][np.arange(has.sum()), pick]
            already = self.has_rule(si, cand)
            si, cand = si[~already], cand[~already]
            self.Tc[si] = cand; self.Ta[si] = 0; self.Tb[si] = 0; self.Ty[si] = 0
        ti = np.where(adult & (self.Tc >= 0))[0]
        if len(ti):
            k = rng.poisson(p['n_test'] * acc[ti]); s = rng.binomial(k, self.pp[self.Tc[ti]])
            self.Ta[ti] += s; self.Tb[ti] += k - s; self.Ty[ti] += 1
            done = ti[self.Ty[ti] >= p['T_test']]
            if len(done):
                post = (self.Ta[done] + 1) / (self.Ta[done] + self.Tb[done] + 2)
                okk = post >= p['r_in'] + p['acc_margin']
                free, slot = self.free_slot(done)
                a = done[okk & free]; sl = slot[okk & free]
                self.R[a, sl] = self.Tc[a]; self.Ra[a, sl] = self.Ta[a]; self.Rb[a, sl] = self.Tb[a]
                rej = done[~okk]; self.Trej[rej] = self.Tc[rej]
                self.Tc[done] = -1
        # ---- use and check held rules ----
        hr = self.R >= 0
        k = rng.poisson(p['n_use'] * acc[:, None] * np.ones((1, p['M']))) * hr * adult[:, None]
        s = rng.binomial(k, self.pp[np.maximum(self.R, 0)])
        self.Ra = p['lam'] * self.Ra + s; self.Rb = p['lam'] * self.Rb + (k - s)
        post = (self.Ra + 1) / (self.Ra + self.Rb + 2)
        fail = hr & ((self.Ra + self.Rb) >= p['drop_min']) & (post < p['r_in'])
        dprob = np.where(rite_ind, 1 - p['conform'], 1.0)[:, None]
        drop = fail & (rng.random(fail.shape) < dprob)
        # forgetting
        fg = np.where(self.coastal[self.band], p['forget_coast'], p['forget_inland'])
        fg = fg * np.where(rite_ind, p['rite_forget'], 1.0) * np.where(rite_ind & self.init & self.secret, p['secret_forget'], 1.0)
        drop |= hr & (rng.random(fail.shape) < fg[:, None])
        self.R[drop] = -1; self.Ra[drop] = 0; self.Rb[drop] = 0
        sl = (self.S != -1) & (rng.random(self.S.shape) < p['story_loss']); self.S[sl] = -1
        # ---- food (expected, from tide physics only) ----
        g = np.where(self.R >= 0, self.gain[np.maximum(self.R, 0)], 0).sum(1) / self.gmax
        g = np.where(adult, g * acc, 0)
        na = np.bincount(self.band, adult, B); gb = np.bincount(self.band, g, B) / np.maximum(na, 1)
        cost = p['c_rite'] * self.Rb_band if self.arm != 'none' else 0
        self.food = 1 + p['sigma'] * gb - cost
        # ---- story composing (tide cult only): carriers put their rules into the story ----
        if self.arm == 'tide':
            ci = np.where(adult & (self.S != -1).any(1) & (self.R >= 0).any(1) & (rng.random(n) < p['compose']))[0]
            for i in ci:
                rs = self.R[i][self.R[i] >= 0]; r = rs[rng.integers(len(rs))]
                if (self.S[i] == r).any(): continue
                self.S[i, rng.integers(p['K'])] = r
        # ---- initiation (secret) ----
        if self.secret and self.cultish():
            ni = (self.age == p['adult']) & self.Rb_band[self.band] & (self.food[self.band] >= 1 + p['h_init']) & (rng.random(n) < p['p_init'])
            self.init |= ni
        # ---- within-band teaching of youths ----
        lr = np.where((self.age >= p['learn_lo']) & (self.age <= p['learn_hi']))[0]
        if len(lr):
            gobs = g + rng.normal(0, 0.1, n)
            w = np.exp(p['beta'] * (gobs - gobs.max()))
            tch = self.choose_in_band(lr, adult, w)
            if self.cultish():
                assign = self.Rb_band[self.band[lr]] & ((rng.random(len(lr)) < p['interest']) | self.must)
                if self.secret: assign &= self.init[lr] | (self.age[lr] < p['adult'])
                if assign.any():
                    nr = (self.R >= 0).sum(1).astype(float)
                    cand = adult.copy()
                    if self.secret: pass
                    w2 = np.exp(5.0 * nr) * (nr > 0) + 1e-9
                    t2 = self.choose_in_band(lr[assign], cand, w2)
                    tch[assign] = np.where(t2 >= 0, t2, tch[assign])
            ok = tch >= 0
            self.transfer(lr[ok], tch[ok], np.ones(ok.sum()), np.ones(ok.sum()))
        # ---- marriage moves (carry everything) ----
        mv = np.where(adult & (rng.random(n) < p['mig'] * cm))[0]
        for i in mv:
            nb = self.nbr[self.band[i]]
            if len(nb) == 0: continue
            b2 = nb[rng.integers(len(nb))]; c = np.where((self.band == b2) & adult)[0]
            if len(c): j = c[rng.integers(len(c))]; self.band[i], self.band[j] = self.band[j], self.band[i]
        # ---- visits between neighbours and cult gatherings ----
        Ls, Ts = [], []
        adult_idx = [np.where((self.band == b) & adult)[0] for b in range(B)]
        if self.sched is None:
          for b in range(B):
            for b2 in self.nbr[b]:
                if b2 <= b or rng.random() >= p['visit'] * cm: continue
                A1, A2 = adult_idx[b], adult_idx[b2]
                if len(A1) == 0 or len(A2) == 0: continue
                x = A1[rng.integers(len(A1), size=p['n_visit'])]; y = A2[rng.integers(len(A2), size=p['n_visit'])]
                Ls += [x, y]; Ts += [y, x]
        else:   # E2: meetings come from the clock layer (models/clock/clock.py)
          for (b, b2), c in self.sched['pairs'][self.t].items():
                A1, A2 = adult_idx[b], adult_idx[b2]
                if len(A1) == 0 or len(A2) == 0: continue
                m = p['n_visit'] * min(c, self.pair_cap)
                x = A1[rng.integers(len(A1), size=m)]; y = A2[rng.integers(len(A2), size=m)]
                Ls += [x, y]; Ts += [y, x]
        if self.arm != 'none':
            for comp in components(np.where(self.Rb_band)[0], self.D, p['gather_R']):
                pool = np.concatenate([adult_idx[b] for b in comp])
                if len(pool) < 2: continue
                x = np.repeat(pool, p['n_gather']); y = pool[rng.integers(len(pool), size=len(x))]
                okk = self.band[x] != self.band[y]
                Ls += [x[okk], y[okk]]; Ts += [y[okk], x[okk]]
        if Ls:
            L = np.concatenate(Ls); T = np.concatenate(Ts)
            if self.arm in ('tide', 'empty'):
                mk = self.Mb_band[self.band[L]] & self.Mb_band[self.band[T]]
                if self.secret: mk &= self.init[L] & self.init[T]
            else:
                mk = np.zeros(len(L), bool)
            trust = np.where(mk, 1.0, p['T0'])
            self.transfer(L, T, np.full(len(L), p['adult_rate']), trust)
        # ---- band practices: copy better-fed neighbours, drift (endogenous mode) ----
        if self.replay is None and self.arm in ('tide', 'empty'):
            for b in np.where(rng.random(B) < p['q_copy'])[0]:
                nb = self.nbr[b]
                if len(nb) == 0: continue
                o = nb[rng.integers(len(nb))]
                if self.food[o] + rng.normal(0, p['copy_noise']) > self.food[b] + rng.normal(0, p['copy_noise']):
                    if self.Rb_band[o] != self.Rb_band[b] and rng.random() < 0.5: self.Rb_band[b] = self.Rb_band[o]
                    if self.marks_on and self.Mb_band[o] != self.Mb_band[b] and rng.random() < 0.5: self.Mb_band[b] = self.Mb_band[o]
            self.Rb_band &= ~(rng.random(B) < p['prac_loss']); self.Mb_band &= ~(rng.random(B) < p['prac_loss'])
            nbR = np.array([self.Rb_band[nb].any() for nb in self.nbr]); nbM = np.array([self.Mb_band[nb].any() for nb in self.nbr])
            self.Rb_band |= nbR & (rng.random(B) < p['prac_gain'])
            if self.marks_on: self.Mb_band |= nbM & (rng.random(B) < p['prac_gain'])
        # ---- records ----
        wk = self.work[np.maximum(self.R, 0)] & (self.R >= 0)
        holder = adult & wk.any(1)
        bandfc = np.bincount(self.band, holder, B) > 0
        fal = (self.R >= 0) & (self.pp[np.maximum(self.R, 0)] < self.p['r_in'])
        fshare = np.bincount(self.band, adult & fal.any(1), B) / np.maximum(na, 1)
        storyc = np.bincount(self.band, adult & (self.S != -1).any(1), B) > 0
        self.log['net'].append(bool(holder.any())); self.log['bandfc'].append(bandfc)
        self.log['falseband'].append(fshare); self.log['R'].append(self.Rb_band.copy()); self.log['M'].append(self.Mb_band.copy())
        self.log['hollow'].append(self.Rb_band & storyc & ~bandfc)
        st = self.S[adult]; self.log['story_true'].append(float(np.mean(self.work[np.maximum(st, 0)] & (st >= 0)) if st.size else 0))
        self.t += 1

    def run(self):
        for _ in range(self.p['Y']): self.step()
        return self.summary()

    def summary(self):
        Y = self.p['Y']; last = slice(Y - 1000, Y) if Y >= 1000 else slice(0, Y)
        net = np.array(self.log['net']); bandfc = np.array(self.log['bandfc'])
        fb = np.array(self.log['falseband']); R = np.array(self.log['R']); H = np.array(self.log['hollow'])
        # wrong lock: some band with >=25% of adults holding a false rule for >=200 consecutive years
        lockb = fb >= 0.25; run_ = np.zeros(self.B, int); mx = 0
        for row in lockb:
            run_ = np.where(row, run_ + 1, 0); mx = max(mx, run_.max())
        cy = R[last].sum()
        md = np.array(self.log['md'])[last]
        return dict(
            md_mean=float(md.mean()), surv40=float(np.mean((1 - md) ** 40)),
            held90=float(net[last].mean() >= 0.9), held_any=float(net[last].any()), held_frac=float(net[last].mean()),
            bandfc=float(bandfc[last].mean()), bandfc_coast=float(bandfc[last][:, self.coastal].mean()),
            false_by=float((fb[last] >= 0.25).mean()), wrong_lock=float(mx >= 200), wrong_lock_len=int(mx),
            cult_bands=float(R[last].sum(1).mean()), cult_alive=float(R[-1].any()),
            hollow_share=float(H[last].sum() / cy) if cy else float('nan'),
            story_true=float(np.mean(self.log['story_true'][last])),
        )

    def schedule(self):
        return dict(R=np.array(self.log['R']), M=np.array(self.log['M']))


def run_cell(args):
    """args: dict with arm, seed, and params. For replay arms the paired tide-cult schedule is rebuilt by seed."""
    a = dict(args); arm = a.pop('arm'); seed = a.pop('seed'); rep = a.pop('replay_of', None)
    replay = None
    if rep is not None:
        w0 = World(arm='tide', seed=seed, **{**a, **rep}); w0.run(); replay = w0.schedule()
        a.pop('marks', None)
    w = World(arm=arm, seed=seed, replay=replay, **a)
    return w.run()

if __name__ == '__main__':
    import time
    t = time.time(); o = World(arm='tide', seed=1, n_d=400, Y=int(sys.argv[1]) if len(sys.argv) > 1 else 200).run()
    print('secs', round(time.time() - t, 2)); print(o)
