"""P16: does the medium of teaching decide whether a band can say when to come back for the spring tides?
Rungs: '0' body only, '1' talk, '1s' talk plus exact small numbers, '2' counting, '2t' counting in teaching only,
'3' marks, '3b' marks lost when their maker dies, '4' proof. There is no copy-fidelity setting: errors come from how coarsely
a medium carries a number, from slips (same rate for every medium), and from people's own correction at the shore.
Every number marked [A] is an assumption fixed in docs/superpowers/plans/2026-12-11-p16-medium.md before the runs.
"""
import numpy as np
import medium_tide as mt

RANGE = np.array([14.77, 7, 12, 2, 4])                       # centre, half-width, leave time, shift, season
_T = np.array([3.7, 3.5, 3, 1, 2]); _C = np.array([1, 1, 1, 0.25, 1]); _P = np.array([0.1, 0.1, 0.1, 0.01, 0.1])   # [A]
GRAINS = {'1': _T, '1s': _T, '2': _C, '2t': _C, '3': _C, '3b': _C, '4': _P}
DISC = np.array([0.02, 0.002, 0.03, 0.03, 0.002]); OWN = np.array([1.5, 1.5, 1.0, 0.25, 1.0])                      # [A]
NEED = np.array([[0]*5, [1, 0, 0, 0, 0], [0]*5, [0]*5, [1, 1, 0, 0, 0]], bool)   # width needs centre; season needs both
DEFAULT = np.array([0, 3.7, 12, 0, 0.0])                     # what a holder of the centre assumes for pieces not yet held [A]

def _reread(p): return 3 * p * p - 2 * p ** 3                # two of three readings wrong

def transmit(vals, rung, grains, slip, rng):
    """What arrives when numbers are passed on through a medium."""
    r = str(rung)
    if r == '4': return np.array(vals, float)
    g = np.array(grains, float)
    if r == '1s' and len(g) == 5:                            # up to three needs no number words; the sun can be pointed at
        small = np.abs(np.rint(vals)) <= 3
        g = np.where(small & np.array([1, 1, 0, 0, 1], bool), 1.0, g); g[2] = 1.0
    out = np.rint(np.asarray(vals) / g) * g
    return out + (rng.random(len(g)) < slip) * rng.choice([-2, -1, 1, 2], len(g)) * g

def use_sd(rung, eye, slip):
    """Error (days) in placing today in the moon's cycle. Counting lets earlier looks be combined, at the cost of slips."""
    if str(rung) in ('0', '1', '1s', '2t'): return eye
    m = np.arange(1, 30); return float(np.sqrt(eye ** 2 / m + slip * (m - 1) / 2).min())

def bits(rung, slip):
    """Information that survives one passing-on, in bits per item."""
    r = str(rung)
    if r == '0': return 0.0
    n = np.log2(RANGE / GRAINS[r])
    if r == '4': return float(n.mean())
    p = _reread(slip) if r[0] == '3' else slip
    loss = -p * np.log2(p) - (1 - p) * np.log2(1 - p) + 2 * p if 0 < p < 1 else 0.0
    return float(np.maximum(n - loss, 0).mean())

def run(rung, d, s, skill='tide', seed=1, Y=3000, B=10, K0=25, eye=1.0, slip=0.05, own=0.1, demo=5.0, k_teach=3, adult_rate=0.5,
        mark_loss=0.02, mark_cost=0.01, tribute=0.3, beta=40.0, noise=0.01, tol=0.3, nobody_reads=False, disc_all=None, lesson_p=1.0, sd_rule='medium'):
    # disc_all, lesson_p: added after stage 1 for the follow-up checks; the defaults change nothing
    # Review reruns (12 Dec): sd_rule='eye' gives every medium the same moon-reading error (counting no longer cuts it);
    # skill='herd2' is an animal control with the tide task's structure whose pay-off depends on reading error (see worth);
    # extra outputs fc_<cut> (forecaster share at other cut-offs) and fc_used (working forecaster whose calendar is in use).
    rung = str(rung); rng = np.random.default_rng(seed); T = mt.build(d, s); marks = rung[0] == '3'; tide = skill == 'tide'; h2 = skill == 'herd2'
    target = float(T.best.mean()); live, yest = T.live.mean(1), T.yesterday.mean(1); fb0, fb1 = live.mean(), max(live.mean(), yest.mean())
    needed = bool(target > max(fb1, 0.002))
    if tide: truth, J, disc, osd, need, gr = T.qstar, 5, DISC, OWN, NEED, GRAINS.get(rung)
    elif h2:   # same five slots, discovery rates, prerequisites, own-correction noise and grains as the tide; no periodic number
        J = 5; truth = np.random.default_rng(7).random(5) * RANGE; disc, osd, need, gr = DISC, OWN, NEED, GRAINS.get(rung)
    else:
        J = 20; truth = np.random.default_rng(7).random(J); disc = np.full(J, 0.03); osd = np.full(J, 0.15); need = np.zeros((J, J), bool)
        gr = np.full(J, np.exp(np.mean(np.log(GRAINS[rung] / RANGE)))) if rung != '0' else None
    if disc_all is not None: disc = np.full(J, disc_all)
    sd = use_sd(rung, eye, slip) if sd_rule == 'medium' else eye; n = B * K0; CUTS = (0.3, 0.4, 0.5, 0.6, 0.7, 0.8)
    band = np.repeat(np.arange(B), K0); age = rng.integers(0, 50, n).astype(float); Q = np.full((n, J), np.nan)
    st = np.zeros(n); cal = np.full(n, np.nan); lit = np.zeros(n, bool); ids = np.arange(n); nxt = n
    rec = np.full((B, J), np.nan); maker = -np.ones(B, int)
    tot = dict(fc_used=0, **{'fc_%g' % c: 0 for c in CUTS}, years=0, fc=0, share=0.0, lessons=0, reads=0, refounds=0, gain=0.0, pop=0.0, hold=0.0, err=[], marked=0); blank = True

    def worth(P, y):
        if h2:   # closeness to the true numbers; the first number is read with error sd every day; wrong pays a loss
            Pf = np.where(np.isnan(P), DEFAULT, P); e = rng.standard_normal((len(P), 365)) * sd
            dd = ((Pf[:, :1] + e - truth[0]) / osd[0]) ** 2 + (((Pf[:, 1:] - truth[1:]) / osd[1:]) ** 2).sum(1)[:, None]
            return target * (2 * np.exp(-dd) - 1).mean(1)
        if not tide:
            return target * np.where(np.isnan(P), 0.0, np.exp(-((np.nan_to_num(P) - truth) / tol) ** 2)).mean(1)
        return mt.score(T, np.where(np.isnan(P), DEFAULT, P), y, rng.standard_normal((len(P), 365)) * sd)

    for t in range(Y):
        y = int(rng.integers(mt.NY)); adult = age >= 18; inuse = np.zeros(len(age), bool)
        # 1. every calendar is checked against the tide; a losing one is dropped for watching or repeating yesterday
        has = np.flatnonzero((age >= 15) & (~np.isnan(Q[:, 0]) if tide else ~np.isnan(Q).all(1)))
        knows = ~np.isnan(Q[:, 3]) & (fb1 > fb0) if tide else np.zeros(len(age), bool)
        base = np.where(knows, yest[y] if tide and yest.mean() > live.mean() else live[y], live[y]) if tide else np.zeros(len(age))
        g = base.copy()
        if len(has):
            c = worth(Q[has], y); old = cal[has]; cal[has] = np.where(np.isnan(old), c, 0.8 * old + 0.2 * c) 
            on = cal[has] > np.where(knows[has], fb1, fb0) if tide else (cal[has] > 0 if h2 else np.ones(len(has), bool))
            inuse = np.zeros(len(age), bool); inuse[has[on]] = True
            g[has[on]] = c[on]
        st = 0.8 * st + 0.2 * (g + rng.normal(0, noise, len(age)))
        # 2. the band follows its best-regarded adult
        bonus = np.zeros(len(age)); gb = np.zeros(B); lead = -np.ones(B, int)
        for b in range(B):
            mb = np.flatnonzero((band == b) & adult)
            if len(mb) == 0: continue
            l = lead[b] = mb[np.argmax(st[mb])]; gb[b] = g[l] - (mark_cost if marks and not np.isnan(rec[b]).all() else 0)
            if g[l] > 0: bonus[l] = tribute * g[l] * (band == b).sum()
        if t >= Y // 4:
            L = lead[lead >= 0]; tot['years'] += len(L); ok = ~np.isnan(Q[L, 0]) if tide else np.ones(len(L), bool)
            if needed or not tide:
                if target > 0 and ok.any():
                    P = Q[L[ok]]; v = np.mean([worth(P, k) for k in range(mt.NY)], 0) if tide else worth(P, 0)
                    tot['fc'] += int((v >= 0.5 * target).sum()); tot['share'] += float(np.clip(v / target, 0, 1).sum())
                    for c in CUTS: tot['fc_%g' % c] += int((v >= c * target).sum())
                    tot['fc_used'] += int(((v >= 0.5 * target) & inuse[L[ok]]).sum())
            tot['gain'] += gb.mean(); tot['pop'] += len(age) / B
            a = Q[adult]; tot['hold'] += (~np.isnan(a)).mean() if len(a) else 0
            if len(a) and (~np.isnan(a[:, 0])).any(): tot['err'].append(float(np.nanmean(np.abs(a[:, 0] - truth[0]))))
            tot['marked'] += float((~np.isnan(rec).all(1)).mean())
        # 3. marks: the leader keeps the band's record
        if marks:
            rec[rng.random(B) < mark_loss] = np.nan
            for b in range(B):
                if rung == '3b' and maker[b] >= 0 and not (ids == maker[b]).any(): rec[b] = np.nan; maker[b] = -1
                l = lead[b]
                if l < 0 or np.isnan(Q[l]).all(): continue
                if np.isnan(rec[b]).all() or (maker[b] != ids[l] and (~np.isnan(Q[l])).sum() > (~np.isnan(rec[b])).sum()):
                    rec[b] = transmit(Q[l], rung, gr, slip, rng); maker[b] = ids[l]; lit[l] = True
        if nobody_reads: lit[:] = False
        # 4. births and deaths, as in prophet.py
        cnt = np.bincount(band, minlength=B); K = K0 * (1 + np.maximum(gb, -0.5)); wom = (age >= 16) & (age < 45)
        pb = np.clip(0.16 * (1 + bonus) * np.clip(1 - cnt[band] / (1.2 * K[band]), 0, None) * wom, 0, 0.9)
        par = np.flatnonzero(rng.random(len(age)) < pb); k = len(par)
        dead = (rng.random(len(age)) < np.where(age < 5, 0.06, np.where(age < 45, 0.015, 0.06))) | (age > 70); keep = np.r_[~dead, np.ones(k, bool)]
        band = np.r_[band, band[par]][keep]; age = np.r_[age, np.zeros(k)][keep] + 1; Q = np.vstack([Q, np.full((k, J), np.nan)])[keep]
        st = np.r_[st, np.zeros(k)][keep]; cal = np.r_[cal, np.full(k, np.nan)][keep]; lit = np.r_[lit, np.zeros(k, bool)][keep]
        ids = np.r_[ids, np.arange(nxt, nxt + k)][keep]; nxt += k; n = len(age)
        # 5. own experience at the shore: discovery (easier beside someone who knows) and correction. Never copies a number.
        held = ~np.isnan(Q); shown = np.zeros((B, J), bool)
        for b in range(B): shown[b] = held[(band == b) & (age >= 18)].any(0)
        can = ~(need[None] & ~held[:, None, :]).any(2) & ~held & (age >= 15)[:, None]
        obs = truth + rng.standard_normal((n, J)) * osd
        new = can & (rng.random((n, J)) < disc * np.where(shown[band], demo, 1.0))
        fix = held & (age >= 15)[:, None]
        Q = np.where(new, obs, np.where(fix, Q + own * (obs - Q), Q))
        if tide: Q[:, 1] = np.where(np.isnan(Q[:, 1]), np.nan, np.maximum(Q[:, 1], 0.5))
        # 6. lessons
        if rung != '0':
            held = ~np.isnan(Q); want_l = (age >= 8) & (~held.all(1)) & (rng.random(n) < lesson_p * np.where(age < 25, 1.0, adult_rate))
            for b in range(B):
                who = np.flatnonzero((band == b) & want_l); mb = np.flatnonzero((band == b) & (age >= 18))
                if len(who) == 0 or len(mb) == 0: continue
                load = np.zeros(len(mb), int); w = np.exp(beta * (st[mb] - st[mb].max())); rng.shuffle(who); rec_has = ~np.isnan(rec[b])
                for i in who:
                    miss = np.isnan(Q[i]) & ~(need & np.isnan(Q[i])[None]).any(1)
                    if marks and (miss & rec_has).any():
                        if lit[i]:
                            j = rng.choice(np.flatnonzero(miss & rec_has))
                            Q[i, j] = transmit(np.nan_to_num(rec[b]), rung, gr, _reread(slip), rng)[j]; tot['reads'] += 1; continue
                        ok = lit[mb] & (load < k_teach) & (mb != i)
                        if ok.any(): load[np.flatnonzero(ok)[np.argmax(w[ok])]] += 1; lit[i] = True; continue
                    ok = (~np.isnan(Q[mb]) & miss).any(1) & (load < k_teach) & (mb != i)
                    if not ok.any(): continue
                    h = rng.choice(len(mb), p=w * ok / (w * ok).sum()); load[h] += 1; tot['lessons'] += 1; src = Q[mb[h]]
                    got = transmit(np.nan_to_num(src), rung, gr, slip, rng)
                    if rung == '4': js = np.flatnonzero(np.isnan(Q[i]) & ~np.isnan(src))
                    else: js = [rng.choice(np.flatnonzero(miss & ~np.isnan(src)))]
                    Q[i, js] = got[js]
        # 7. bands that die out are refounded from the largest one; its marks stay behind
        cnt = np.bincount(band, minlength=B)
        for b in np.flatnonzero(cnt < 3):
            tot['refounds'] += 1; mv = np.flatnonzero(band == np.argmax(cnt)); band[mv[rng.random(len(mv)) < 0.5]] = b
            rec[b] = np.nan; maker[b] = -1; blank &= bool(np.isnan(rec[b]).all()); cnt = np.bincount(band, minlength=B)
    N = max(1, tot['years']); M = Y - Y // 4
    return dict(forecaster=tot['fc'] / N, share=tot['share'] / N, holders=tot['hold'] / M, err_centre=float(np.mean(tot['err'])) if tot['err'] else -1.0,
                gain=tot['gain'] / M, pop=tot['pop'] / M, marked=tot['marked'] / M, refounds=tot['refounds'], refound_marks_blank=blank,
                lessons=tot['lessons'], reads=tot['reads'], best_gain=target, needed=needed, use_sd=sd,
                fc_used=tot['fc_used'] / N, **{'fc_%g' % c: tot['fc_%g' % c] / N for c in CUTS})
