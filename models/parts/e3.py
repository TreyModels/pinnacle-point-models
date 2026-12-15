"""E3: opaque production chain (silcrete heat treatment, compound adhesive).
A band of N people. A k-step chain; each step has V candidate settings, one right. Nothing pays unless all k are right
at once, and a failed attempt does not say which step was wrong (opaque). Attempts to first success for a person
are drawn once: U{1..V^k} (trial without repeats). Learning arms scale the progress made per attempt by a multiplier.
"""
import numpy as np

HAZ = 1.0 - np.exp(-1.0 / 45.0)      # adult death hazard; adults from 15, mean life 60
ARMS = ('solo', 'observe', 'teach')


def run(arm='solo', k=3, m=1.0, f=1.0, V=5, A=12.0, B=20.0, c_step=0.1, W=5.0, N=25, years=1000,
        cap=3, m_obs=1.2, seed=1):
    rng = np.random.default_rng(seed); rng2 = np.random.default_rng([seed, 7])
    S = float(V) ** k
    age = 15 + rng.exponential(45.0, N)
    skilled = np.ones(N, bool)
    effort = np.zeros(N); cost = np.zeros(N); quit_ = np.zeros(N, bool)
    need = np.floor(rng.random(N) * S) + 1
    c_att = k * c_step * (1.0 + f)           # days per attempt: k steps of fuel/time, failed run pays f extra
    budget = W * B
    sk_hist = np.zeros(years); net_hist = np.zeros(years)
    for y in range(years):
        ns = int(skilled.sum())
        learners = np.flatnonzero(~skilled & ~quit_)
        mult = np.ones(len(learners))
        if ns > 0 and len(learners):
            if arm == 'observe':
                mult[:] = m_obs
            elif arm == 'teach':
                room = cap * ns
                if len(learners) <= room:
                    mult[:] = m
                else:
                    pick = rng2.choice(len(learners), room, replace=False); mult[pick] = m
        spent = np.zeros(N)
        if len(learners):
            effort[learners] += A * mult
            cost[learners] += A * c_att; spent[learners] = A * c_att
            win = learners[effort[learners] >= need[learners]]
            skilled[win] = True
            lose = learners[(effort[learners] < need[learners]) & (cost[learners] > budget)]
            quit_[lose] = True
        sk_hist[y] = skilled.mean()
        net_hist[y] = (B * skilled - spent).mean()
        age += 1
        dead = rng.random(N) < HAZ
        nd = int(dead.sum())
        if nd:
            age[dead] = 15; skilled[dead] = False; effort[dead] = 0; cost[dead] = 0; quit_[dead] = False
            need[dead] = np.floor(rng.random(nd) * S) + 1
    h = years // 2
    return dict(alive_all=bool((sk_hist > 0).all()), alive_frac=float((sk_hist > 0).mean()),
                share_late=float(sk_hist[h:].mean()), net_late=float(net_hist[h:].mean()),
                persist=bool((sk_hist > 0).all() and sk_hist[h:].mean() >= 0.5),
                quit_end=int(quit_.sum()))
