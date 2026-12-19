"""E3c: epistemic niche ratchet, an option layer on E3 (e3.py).
With ratchet=False and s=0 (the defaults) run() reproduces e3.run() exactly: same random draws in the same order.
With ratchet=True a band starts at a 1-step recipe and can add steps. Level L is a recipe with L steps (V settings each,
one right, all must be right, no signal which step failed). A person holds a level. The band's top level is the
highest level any person holds. Novices learn the band's top recipe from scratch (opaque search, V^h attempts for h
hidden steps). A person who holds level L only needs to search the steps above L. Traces: when someone holds a step,
the band can leave a trace of it. A right trace makes that step count (1 - s) of a hidden step for a learner, a wrong
trace counts (1 + s). Traces decay unless a learner is using them. Costs and payoffs are in inland days, as in E3.
"""
import numpy as np

HAZ = 1.0 - np.exp(-1.0 / 45.0)


def _kept(kh, win=100):
    if len(kh) < win: return int(kh.min())
    return int(np.lib.stride_tricks.sliding_window_view(kh, win).min(axis=1).max())


def run(arm='teach', k=3, m=1.0, f=1.0, V=5, A=12.0, B=20.0, c_step=0.1, W=5.0, N=25, years=1000,
        cap=3, m_obs=1.2, seed=1,
        ratchet=False, Kmax=10, s=0.0, noise=0.0, decay=0.05, p_make=0.5, c_trace=2.0, g=0.2, r_inn=0.002,
        fallback=None, ladder=False, shock=None, shock_year=1000, crash=0.8, revive=0.1,
        trace_sites=1, dwell_years=1, portable_traces=False):
    if fallback is None: fallback = ratchet
    if not ratchet: g = 0.0
    rng = np.random.default_rng(seed); rng2 = np.random.default_rng([seed, 7])
    rng3 = np.random.default_rng([seed, 11]); rngs = np.random.default_rng([seed, 13])
    age = 15 + rng.exponential(45.0, N)
    u = rng.random(N)
    used_u = np.zeros(N, bool)
    L = np.full(N, 1 if ratchet else k, dtype=int)
    T = np.zeros(N, dtype=int); ban = np.full(N, Kmax + 1, dtype=int)
    active = np.ones(N, bool)
    effort = np.zeros(N); cost = np.zeros(N); quit_ = np.zeros(N, bool)
    need = np.zeros(N); Sprev = np.ones(N)
    if trace_sites < 1 or dwell_years < 1:
        raise ValueError("trace_sites and dwell_years must be positive")
    trace_on = ratchet and s > 0
    # Material traces can be attached to a campsite rather than to its visitors.
    # One site (the default) and portable traces retain the original RNG path.
    nsites = trace_sites if trace_on and not portable_traces else 1
    present_sites = np.zeros((nsites, Kmax + 2), bool)
    wrong_sites = np.zeros_like(present_sites)
    rng_site = np.random.default_rng([seed, 17])
    sk_hist = np.zeros(years); net_hist = np.zeros(years); kh = np.zeros(years, int); kt = np.zeros(years, int)
    nact = np.zeros(years, int)
    made = 0
    for y in range(years):
        site = (y // dwell_years) % nsites
        present = present_sites[site]
        wrong = wrong_sites[site]
        if shock and y == shock_year:
            if shock in ('crash', 'both'):
                ids = np.flatnonzero(active); nk = int(round(crash * len(ids)))
                if nk: active[rngs.choice(ids, nk, replace=False)] = False
            if shock in ('wipe', 'both'):
                present_sites[:] = False
        if (~active).any():
            rv = ~active & (rngs.random(N) < revive)
            nr = int(rv.sum())
            if nr:
                active[rv] = True; age[rv] = 15; L[rv] = 0; T[rv] = 0; ban[rv] = Kmax + 1
                effort[rv] = 0; cost[rv] = 0; quit_[rv] = False; u[rv] = rngs.random(nr); used_u[rv] = False
        ltop = int(L[active].max()) if active.any() else 0
        Kav = max(ltop, 1) if ratchet else k
        ns = int((L[active] >= (1 if ratchet else k)).sum())
        # episodes
        tdes = np.minimum(Kav, ban - 1)
        inval = active & ~quit_ & ((T == 0) | (T > Kav) | (T >= ban) | (T <= L))
        st = inval & (tdes > L)
        idle = inval & ~st
        T[idle] = 0
        if st.any():
            T[st] = tdes[st]; effort[st] = 0; cost[st] = 0
            redo = st & used_u
            nr_ = int(redo.sum())
            if nr_: u[redo] = rng3.random(nr_)
            used_u[st] = True
        learners = np.flatnonzero(active & ~quit_ & (T > 0) & (L < T))
        # trace weights
        w = np.ones(Kmax + 1)
        if trace_on:
            idx = np.flatnonzero(present[1:Kmax + 1]) + 1
            w[idx] = np.where(wrong[idx], 1.0 + s, 1.0 - s)
        cw = np.concatenate(([0.0], np.cumsum(w[1:])))
        mult = np.ones(len(learners)); spent = np.zeros(N)
        used = np.zeros(Kmax + 2, bool)
        if len(learners):
            Tl = T[learners]; Ll = L[learners]
            h = cw[Tl] - cw[Ll]
            if ladder: h = np.minimum(h, 1.0)
            S = np.power(float(V), h)
            fresh = Sprev[learners] == 1.0
            nu = np.floor(u[learners] * S) + 1
            need[learners] = np.where(fresh | (need[learners] == 0), nu, need[learners])
            sp = Sprev[learners]
            chg = (~fresh) & (S != sp)
            if chg.any():
                sc = S[chg] / sp[chg]
                lc = learners[chg]; effort[lc] *= sc; need[lc] *= sc
            Sprev[learners] = S
            cov = np.zeros(Kmax + 3, int)
            np.add.at(cov, Ll + 1, 1); np.add.at(cov, Tl + 1, -1)
            used = np.cumsum(cov)[:Kmax + 2] > 0
            if ns > 0:
                if arm == 'observe':
                    mult[:] = m_obs
                elif arm == 'teach':
                    nge = np.bincount(L[active], minlength=Kmax + 2)[::-1].cumsum()[::-1]
                    usedr = 0
                    for lev in range(int(Tl.max()), 0, -1):
                        ii = np.flatnonzero(Tl == lev)
                        if not len(ii): continue
                        room = cap * int(nge[lev]) - usedr
                        if room <= 0: continue
                        if len(ii) <= room:
                            mult[ii] = m; usedr += len(ii)
                        else:
                            pick = rng2.choice(len(ii), room, replace=False); mult[ii[pick]] = m; usedr += room
            effort[learners] += A * mult
            cT = Tl * c_step * (1.0 + f)
            cost[learners] += A * cT; spent[learners] = A * cT
            win = learners[effort[learners] >= need[learners]]
            L[win] = T[win]; T[win] = 0; Sprev[win] = 1.0; need[win] = 0
            los = learners[(effort[learners] < need[learners]) &
                           (cost[learners] > W * (B * (1 + g * (T[learners] - 1.0))))]
            if len(los):
                if fallback: ban[los] = T[los]
                else: quit_[los] = True
                T[los] = 0; Sprev[los] = 1.0; need[los] = 0
        extra = 0.0
        if ratchet:
            ltop = int(L[active].max()) if active.any() else 0
            if 1 <= ltop < Kmax:
                tops = np.flatnonzero(active & (L == ltop))
                d = np.flatnonzero(rng3.random(len(tops)) < r_inn)
                if len(d):
                    L[tops[d[0]]] = ltop + 1
                    extra += (V + 1) / 2.0 * (ltop + 1) * c_step * (1.0 + f)
                    ltop += 1
            if trace_on and ltop >= 1:
                js = np.arange(1, ltop + 1); cand = js[~present[js]]
                dr = rng3.random(len(cand)) < p_make; wr = rng3.random(len(cand)) < noise
                mk = cand[dr]
                if len(mk):
                    present[mk] = True; wrong[mk] = wr[dr]; made += len(mk); extra += c_trace * len(mk)
            if trace_on:
                dd = present & ~used & (rng3.random(Kmax + 2) < decay)
                present[dd] = False
                if nsites > 1:
                    # Unoccupied sites receive no maintenance or use this year.
                    decay_elsewhere = rng_site.random(present_sites.shape) < decay
                    decay_elsewhere[site] = False
                    present_sites[decay_elsewhere] = False
        Bv = np.where(L > 0, B * (1 + g * (L - 1.0)), 0.0)
        na = int(active.sum())
        pay = (Bv - spent)[active]
        net_hist[y] = (pay.mean() - extra / na) if na else 0.0
        sk_hist[y] = (L >= (1 if ratchet else k))[active].mean() if na else 0.0
        if ratchet:
            cnt = np.bincount(L[active], minlength=Kmax + 2)[::-1].cumsum()[::-1]
            ok = np.flatnonzero(cnt[1:Kmax + 1] >= 0.5 * na) + 1
            kh[y] = int(ok.max()) if len(ok) and na else 0
            kt[y] = int(L[active].max()) if na else 0
            nact[y] = na
        age += 1
        dead = (rng.random(N) < HAZ) & active
        nd = int(dead.sum())
        if nd:
            age[dead] = 15; L[dead] = 0; T[dead] = 0; ban[dead] = Kmax + 1; effort[dead] = 0; cost[dead] = 0
            quit_[dead] = False; Sprev[dead] = 1.0; need[dead] = 0
            u[dead] = rng.random(nd); used_u[dead] = False
    h2 = years // 2
    if not ratchet:
        return dict(alive_all=bool((sk_hist > 0).all()), alive_frac=float((sk_hist > 0).mean()),
                    share_late=float(sk_hist[h2:].mean()), net_late=float(net_hist[h2:].mean()),
                    persist=bool((sk_hist > 0).all() and sk_hist[h2:].mean() >= 0.5),
                    quit_end=int(quit_.sum()))
    nb = years // 250
    out = dict(kept=_kept(kh), kh_late=float(kh[-200:].mean()), kh_bins=[round(float(kh[i*250:(i+1)*250].mean()), 2) for i in range(nb)],
               ktop_max=int(kt.max()), net_late=float(net_hist[h2:].mean()), net_all=float(net_hist.mean()),
               traces_made=made, kh_dec=[round(float(kh[i*10:(i+1)*10].mean()), 1) for i in range(years // 10)],
               min_active=int(nact.min()))
    if shock:
        t = shock_year
        out.update(kh_pre=float(kh[t-100:t].mean()), kh_p50=float(kh[t+40:t+60].mean()), kh_p200=float(kh[t+190:t+210].mean()),
                   kh_end=float(kh[-100:].mean()), kh_postmin=float(np.convolve(kh[t:t+300], np.ones(10)/10, 'valid').min()))
    return out
