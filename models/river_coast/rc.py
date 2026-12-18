"""River vs Coast: E3c's opaque chain with learning (and ratchet) on a network of bands.
Same people, deaths, costs, giving-up rule, teaching rule and marks (traces) as E3c, but B bands of S people.
Teaching boost m works inside a band's 'pool': the band plus the bands it meets this year.
Regimes differ ONLY in who meets whom:
  river: bands on a line; each neighbour edge is active with chance c_riv each year.
  coast: each pair meets with a small chance (c_low = expected meetings a band has per year);
         Poisson(g_freq) gatherings a year, each pulling G random bands into one pool.
  both : isolation shocks (chance shock_rate a year to start; all contact cut for iso_len years).
Food is held equal by construction: river bands get a flood windfall F days a person a year; coast bands that go to a
gathering get windfall R (sized so the mean is also F) minus a walk cost. Food never changes learning, so contact is
the only difference. Marks are per band. A method is a lineage tag copied from the best band in the pool.
Model years are not calibrated.
"""
import numpy as np

HAZ = 1.0 - np.exp(-1.0 / 45.0)
K2 = 1 << 20


def run(regime='river', B=10, S=10, m=2.0, s=0.0, inv=1.0, c_riv=0.6, c_low=0.2, g_freq=0.5, G=5,
        shock_rate=0.0, iso_len=20, years=1500, crash_year=1000, crash=0.8, revive=0.1, seed=1,
        V=5, A=12.0, Bpay=20.0, c_step=0.1, f=1.0, W=5.0, cap=3, Kmax=10, g=0.2, r_inn=0.0005, c_inv=0.2,
        decay=0.05, p_make=0.5, c_trace=2.0, Fbar=2.0, walk=3.0, neighbor_only=False,
        flood_sd=0.0, flood_rho=0.3, flood_corr=0.9, kappa=0.6, fish_share=0.6, eff=1.0, cue_cost=0.0, c_pulse=0.0, food_floor=0.5,
        rule='top', pbeta=0.5, gap_base=0.6, ladder=False, start_level=1,
        dry_start=None, dry_len=300, dry_loss=0.0, dry_food=0.0, dry_var=1.0, dry_contact=0.9,
        wave_year=None, wave_level=4, r_ind=0.0, p_attr=0.5, style_keep=0.9, n_pieces=60, p_buried=0.1, track=False):
    N = B * S
    rng = np.random.default_rng(seed); rng2 = np.random.default_rng([seed, 7])
    rng3 = np.random.default_rng([seed, 11]); rngs = np.random.default_rng([seed, 13]); rngc = np.random.default_rng([seed, 17])
    band = np.repeat(np.arange(B), S)
    age = 15 + rng.exponential(45.0, N)
    u = rng.random(N); used_u = np.zeros(N, bool)
    L = np.full(N, int(start_level)); tg = np.zeros(N, int)
    T = np.zeros(N, int); ban = np.full(N, Kmax + 1, int)
    active = np.ones(N, bool)
    effort = np.zeros(N); cost = np.zeros(N); quit_ = np.zeros(N, bool); need = np.zeros(N); Sprev = np.ones(N)
    present = np.zeros((B, Kmax + 2), bool)
    marks_on = s > 0
    eye = np.eye(B, dtype=bool)
    levs = np.arange(Kmax + 2)
    maxtag = years * B * 2 + 10
    first = np.full(maxtag, -1); last = np.full(maxtag, -1); ntag = 1
    sty = np.zeros(maxtag, bool); sty[0] = True; root = np.zeros(maxtag, int)
    rngd = np.random.default_rng([seed, 23]); rnga = np.random.default_rng([seed, 29])
    napop = np.zeros(years, int); oldcnt = np.zeros(years, int); oldmax = np.zeros(years, int)
    hold2 = np.zeros(years, int); liveN = np.zeros(years, int); nN = np.zeros(years, int); tag0live = np.zeros(years, bool)
    oldmask = np.zeros(maxtag, bool); nh = B; arrived = False; old_pre = 0
    kh = np.zeros(years, int); kt = np.zeros(years, int); nm = np.zeros(years, int); net = np.zeros(years)
    iso_left = 0; iso_years = 0
    rngf = np.random.default_rng([seed, 19]); zc = 0.0; bad_years = 0
    if flood_sd > 0:   # normalisers so mean fish and tuber supply are 1
        zz = np.random.default_rng(99).standard_normal(200000) * flood_sd; Hz = np.exp(zz - flood_sd ** 2 / 2)
        nf_fish = (Hz ** 1.5).mean(); nf_tub = (Hz ** 0.3).mean()
    for y in range(years):
        a = 0.0
        if dry_start is not None and y >= dry_start: a = min(1.0, (y - dry_start) / max(1, dry_len))
        if wave_year is not None and y >= wave_year: a_loss = 0.0
        else: a_loss = dry_loss * a
        nh = B - int(round(a_loss * B))
        if dry_start is not None and y == dry_start:
            sel0 = active & (L >= 2)
            if sel0.any():
                c0 = np.bincount(tg[sel0], minlength=ntag); oldmask[:ntag][c0 >= 3] = True
        if dry_start is not None and nh < B:
            gone = active & (band >= nh)
            if gone.any(): active[gone] = False; L[gone] = 0; T[gone] = 0
        if wave_year is not None and y == wave_year and not arrived:
            arrived = True
            emp = np.flatnonzero(~active & (band >= B - int(round(dry_loss * B))))
            if len(emp):
                active[emp] = True; L[emp] = wave_level; tg[emp] = ntag; sty[ntag] = False; root[ntag] = ntag; ntag += 1; age[emp] = 15 + rng.exponential(45.0, len(emp))
                T[emp] = 0; effort[emp] = 0; cost[emp] = 0; quit_[emp] = False; Sprev[emp] = 1.0; need[emp] = 0; ban[emp] = Kmax + 1
        if y == crash_year and crash > 0:
            ids = np.flatnonzero(active); nk = int(round(crash * len(ids)))
            if nk: active[rngs.choice(ids, nk, replace=False)] = False
        if (~active).any() and active.any():   # a world with nobody left stays empty
            rv = ~active & (rngs.random(N) < revive) & (band < nh); nr = int(rv.sum())
            if nr:
                active[rv] = True; age[rv] = 15; L[rv] = 0; T[rv] = 0; ban[rv] = Kmax + 1; tg[rv] = 0
                effort[rv] = 0; cost[rv] = 0; quit_[rv] = False; Sprev[rv] = 1.0; need[rv] = 0
                u[rv] = rngs.random(nr); used_u[rv] = False
        foodb = np.ones(B)
        if flood_sd > 0:
            zc = flood_rho * zc + np.sqrt(1 - flood_rho ** 2) * rngf.standard_normal()
            zb = np.sqrt(flood_corr) * zc + np.sqrt(1 - flood_corr) * rngf.standard_normal(B)
            fsd = flood_sd * (1 + dry_var * a)
            Hb = np.exp(fsd * zb - fsd ** 2 / 2)
            fish = Hb ** 1.5 / nf_fish * eff; tub = Hb ** 0.3 / nf_tub
            foodb = (fish_share * fish + (1 - fish_share) * tub) * (1 - dry_food * a)
            defi = np.maximum(0.0, food_floor - foodb) / food_floor
            if kappa > 0 and defi.any():
                dk = active & (rngf.random(N) < kappa * defi[band])
                if dk.any():
                    active[dk] = False; L[dk] = 0; T[dk] = 0; tg[dk] = 0; effort[dk] = 0; cost[dk] = 0
                    quit_[dk] = False; Sprev[dk] = 1.0; need[dk] = 0
            bad_years += int(defi.mean() > 0.05)
        # contact
        if iso_left > 0: iso_left -= 1; iso_years += 1
        elif shock_rate > 0 and rngc.random() < shock_rate: iso_left = iso_len
        P = eye.copy(); attend = np.zeros(B, bool)
        if iso_left == 0:
            if regime == 'river':
                ce = c_riv * (1 - dry_contact * a)
                if c_pulse > 0 and flood_sd > 0: ce = np.clip(ce * (1 + c_pulse * (0.5 * (foodb[:-1] + foodb[1:]) - 1)), 0, 1)
                e = rngc.random(B - 1) < ce
                for i in np.flatnonzero(e): P[i, i + 1] = P[i + 1, i] = True
            else:
                pp = c_low * (1 - dry_contact * a) / (B - 1)
                iu = np.triu_indices(B, 1); hit = rngc.random(len(iu[0])) < pp
                P[iu[0][hit], iu[1][hit]] = True; P[iu[1][hit], iu[0][hit]] = True
                for _ in range(rngc.poisson(g_freq * (1 - dry_contact * a))):
                    at = rngc.choice(nh, min(G, nh), replace=False); attend[at] = True
                    P[np.ix_(at, at)] = True
        Lact = np.where(active, L, 0)
        Lm = Lact.reshape(B, S)
        ltop = Lm.max(1)
        Kpool = np.where(P, ltop[None, :], 0).max(1)
        Kglob = int(ltop.max())
        nge_b = (Lm[:, :, None] >= levs[None, None, :]).sum(1)
        pool_nge = P.astype(int) @ nge_b
        score = np.where(P, ltop[None, :] * 2 + eye, -1)
        bestb = score.argmax(1)
        key = np.where(active, L * K2 + tg, -1).reshape(B, S).max(1)
        btag = np.where(key >= 0, key % K2, 0)
        Kav = Kpool[band]
        tdes = np.minimum(Kav, ban - 1)
        if rule == 'prestige':
            cnt_b = np.stack([(Lm == lv).sum(1) for lv in range(Kmax + 1)], axis=1).astype(float)   # band x level (0..Kmax)
            wgt = P.astype(float) @ cnt_b; wgt[:, 0] = 0.0
            wgt = wgt * np.exp(pbeta * np.arange(Kmax + 1))[None, :]
            cs = np.cumsum(wgt, axis=1); tot = cs[:, -1]
            uu = rngd.random(N) * tot[band]
            drawn = (cs[band] < uu[:, None]).sum(1)
            tdes = np.minimum(np.where(tot[band] > 0, drawn, 0), ban - 1)
        inval = active & ~quit_ & ((T == 0) | (T > Kglob) | (T >= ban) | (T <= L))
        st = inval & (tdes > L); idle = inval & ~st
        T[idle] = 0
        if st.any():
            T[st] = tdes[st]; effort[st] = 0; cost[st] = 0
            redo = st & used_u; nr_ = int(redo.sum())
            if nr_: u[redo] = rng3.random(nr_)
            used_u[st] = True
        learners = np.flatnonzero(active & ~quit_ & (T > 0) & (L < T))
        spent = np.zeros(N); used = np.zeros((B, Kmax + 2), bool); extra = 0.0
        if marks_on:
            w = np.where(present, 1.0 - s, 1.0); w[:, 0] = 0.0
            cw = np.cumsum(w, axis=1)
        if len(learners):
            Tl = T[learners]; Ll = L[learners]; bl = band[learners]
            if marks_on: h = cw[bl, Tl] - cw[bl, Ll]
            else: h = (Tl - Ll).astype(float)
            if ladder: h = np.minimum(h, 1.0)
            Sx = np.power(float(V), h)
            fresh = Sprev[learners] == 1.0
            nu = np.floor(u[learners] * Sx) + 1
            need[learners] = np.where(fresh | (need[learners] == 0), nu, need[learners])
            sp = Sprev[learners]; chg = (~fresh) & (Sx != sp)
            if chg.any():
                sc = Sx[chg] / sp[chg]; lc = learners[chg]; effort[lc] *= sc; need[lc] *= sc
            Sprev[learners] = Sx
            if marks_on:
                for j in range(len(learners)):
                    used[bl[j], Ll[j] + 1:Tl[j] + 1] = True
            mult = np.ones(len(learners))
            room = cap * pool_nge.astype(float)           # room[b, lev]
            usedr = np.zeros(B)
            for lev in range(int(Tl.max()), 0, -1):
                ii = np.flatnonzero(Tl == lev)
                if not len(ii): continue
                bi = bl[ii]
                rem = np.maximum(room[:, lev] - usedr, 0)  # whole-pool room for this level, minus used by higher levels
                rem = np.minimum(rem, room[:, lev])
                order = np.lexsort((rng2.random(len(ii)), bi))
                bs = bi[order]
                start = np.r_[0, np.flatnonzero(np.diff(bs)) + 1]
                rank = np.arange(len(bs)) - np.repeat(start, np.diff(np.r_[start, len(bs)]))
                ok = rank < rem[bs]
                if rule == 'gap':
                    meff = 1.0 + (m - 1.0) * gap_base ** np.maximum(lev - Ll[ii[order[ok]]] - 1, 0)
                    mult[ii[order[ok]]] = meff
                else: mult[ii[order[ok]]] = m
                cnt = np.bincount(bs[ok], minlength=B); usedr += cnt
            effort[learners] += A * mult
            cT = Tl * c_step * (1.0 + f)
            cost[learners] += A * cT; spent[learners] = A * cT
            win = learners[effort[learners] >= need[learners]]
            if len(win):
                L[win] = T[win]; T[win] = 0; Sprev[win] = 1.0; need[win] = 0
                tg[win] = btag[bestb[band[win]]]
            los = learners[(effort[learners] < need[learners]) &
                           (cost[learners] > W * (Bpay * (1 + g * (T[learners] - 1.0))))]
            if len(los):
                ban[los] = T[los]; T[los] = 0; Sprev[los] = 1.0; need[los] = 0
        # innovation (invest = inv)
        Lact2 = np.where(active, L, 0)
        cand = active & (L >= 1) & (L < Kmax) & (L == Kpool[band]) & (L == Lact2.reshape(B, S).max(1)[band])
        extra += c_inv * inv * float(cand.sum())
        d = cand & (rng3.random(N) < min(1.0, r_inn * inv))
        if d.any():
            dm = d.reshape(B, S)
            for b in np.flatnonzero(dm.any(1)):
                i = b * S + int(np.argmax(dm[b]))
                par = tg[i]; L[i] += 1; tg[i] = ntag
                if style_keep < 1.0 or p_attr != 0.5: sty[ntag] = sty[par] if rnga.random() < style_keep else (rnga.random() < p_attr)
                else: sty[ntag] = sty[par]
                root[ntag] = root[par]; ntag += 1
                extra += (V + 1) / 2.0 * L[i] * c_step * (1.0 + f)
        if r_ind > 0:
            for b in range(nh):
                if rnga.random() < r_ind:
                    ids = np.flatnonzero(active & (band == b) & (L < start_level))
                    if len(ids):
                        i = int(rnga.choice(ids)); L[i] = start_level; tg[i] = ntag; sty[ntag] = rnga.random() < p_attr; root[ntag] = ntag; ntag += 1
        if marks_on:
            Lm2 = np.where(active, L, 0).reshape(B, S); lt = Lm2.max(1)
            cand_m = (levs[None, :] >= 1) & (levs[None, :] <= lt[:, None]) & ~present
            dr = rng3.random(cand_m.shape) < p_make
            mk = cand_m & dr
            present |= mk; extra += c_trace * float(mk.sum())
            dd = present & ~used & (rng3.random(present.shape) < decay)
            present[dd] = False
        Bv = np.where(L > 0, Bpay * (1 + g * (L - 1.0)), 0.0)
        na = int(active.sum())
        # food accounting
        # Windfall is booked at its expected value (Fbar per person per year) in both regimes, so food is equal by construction.
        # Coast gatherings would pay R - walk per visit, sized so the mean is Fbar. Food does not change learning.
        flood = Fbar * na * (foodb[band][active].mean() if flood_sd > 0 and na else 1.0)
        extra += cue_cost * na
        net[y] = ((Bv - spent)[active].sum() + flood - extra) / na if na else 0.0
        # metrics
        if na:
            cnt = np.bincount(L[active], minlength=Kmax + 2)[::-1].cumsum()[::-1]
            ok = np.flatnonzero(cnt[1:Kmax + 1] >= 0.5 * na) + 1
            kh[y] = int(ok.max()) if len(ok) else 0
            kt[y] = int(L[active].max())
            sel = active & (L >= 2)
            if sel.any():
                c = np.bincount(tg[sel], minlength=ntag)
                live = np.flatnonzero(c >= 3)
                nm[y] = len(live)
                if len(live):
                    nf = live[first[live] < 0]; first[nf] = y; last[live] = y
        napop[y] = na
        if track and na:
            selt = active & (L >= 2)
            if selt.any():
                ct = np.bincount(tg[selt], minlength=ntag); hold2[y] = int(selt.sum())
                stn = sty[:ntag]
                nN[y] = int(ct[stn].sum()); liveN[y] = int(((ct >= 3) & stn).sum()); tag0live[y] = bool(((ct >= 3) & stn & (root[:ntag] == 0)).any())
                if dry_start is not None and y >= dry_start:
                    om = oldmask[:ntag]; oldcnt[y] = int(ct[om].sum())
                    if oldcnt[y]:
                        oldmax[y] = int(L[selt & oldmask[tg]].max())
        age += 1
        dead = (rng.random(N) < HAZ) & active; nd = int(dead.sum())
        if nd:
            age[dead] = 15; L[dead] = 0; T[dead] = 0; ban[dead] = Kmax + 1; tg[dead] = 0
            effort[dead] = 0; cost[dead] = 0; quit_[dead] = False; Sprev[dead] = 1.0; need[dead] = 0
            u[dead] = rng.random(nd); used_u[dead] = False
    res = summarize(kh, kt, nm, net, first, last, ntag, years, crash_year if crash > 0 else None, iso_years, bad_years)
    if track:
        res['pop_end'] = int(napop[-1]); res['pop_min'] = int(napop.min())
        res['kh_end200'] = float(kh[-200:].mean()); res['kt_end200'] = float(kt[-200:].mean())
        res['kept_end'] = _kept(kh[-300:])
        if dry_start is not None:
            res['pop_survives'] = bool(napop[-1] > 0)
            res['method_pre'] = bool(oldmask.any())
            res['method_end'] = bool(oldcnt[-1] >= 3)
            after = np.flatnonzero(oldcnt[dry_start:] < 3)
            res['t_method_loss'] = int(after[0]) if len(after) and oldmask.any() else -1
            res['new_lineage'] = bool(napop[-1] > 0 and oldcnt[-1] < 3 and nm[-1] >= 1)
            if wave_year is not None and wave_year + 200 < years:
                i0 = wave_year + 200
                res['old_share_w200'] = float(oldcnt[i0] / max(1, hold2[i0]))
                res['old_top_ratio_w200'] = float(oldmax[i0] / max(1, oldmax[wave_year - 1]))
                res['old_top_pre_wave'] = int(oldmax[wave_year - 1])
        if start_level > 1 or r_ind > 0:
            liv = liveN > 0
            ny = int(liv.sum())
            res['styleN_years'] = ny / years
            res['unbroken_share'] = float((liv & tag0live).sum() / ny) if ny else float('nan')
            res['reinvent_share'] = float((liv & ~tag0live).sum() / ny) if ny else float('nan')
            sm = np.convolve(kh, np.ones(10) / 10, 'valid'); lo = np.flatnonzero(sm[200:] < start_level) + 200 if len(sm) > 200 else np.array([], int)
            res['first_below'] = int(lo[0]) if len(lo) else -1
            res['held_end'] = bool(kh[-100:].mean() >= start_level)
            res['lineages_N'] = int(sum(1 for k in range(1, ntag) if sty[k] and first[k] >= 0))
            res['lineages_all'] = int((first[:ntag] >= 0).sum())
            if nN.sum() > 0:
                nb = int(rnga.binomial(n_pieces, p_buried))
                yrs = rnga.choice(years, size=nb, p=nN / nN.sum()) if nb else np.array([], int)
                res['buried'] = sorted(int(v) for v in yrs)
                res['surface_n'] = n_pieces - nb
            else:
                res['buried'] = []; res['surface_n'] = 0
    return res


def _kept(kh, win=100):
    if len(kh) < win: return int(kh.min())
    return int(np.lib.stride_tricks.sliding_window_view(kh, win).min(axis=1).max())


def summarize(kh, kt, nm, net, first, last, ntag, years, cy, iso_years, bad_years=0):
    pre = slice(300, cy if cy else years)
    seg_t = kt[pre]; seg_h = kh[pre]
    out = dict(kept=_kept(kh[:cy] if cy else kh), peak=int(kt[:cy if cy else years].max()),
               sd_kt=float(seg_t.std()), sd_kh=float(seg_h.std()),
               drops=float((np.diff(seg_t) < 0).sum() / len(seg_t) * 1000), mean_kh=float(seg_h.mean()),
               mean_kt=float(seg_t.mean()), meth_mean=float(nm[pre].mean()), meth_max=int(nm[pre].max()),
               iso_frac=iso_years / years, bad_flood_frac=bad_years / years, net=float(net[300:].mean()), net_pre=float(net[pre].mean()))
    ever = np.flatnonzero((first[:ntag] >= 0))
    ever = ever[ever > 0]
    life = (last[ever] - first[ever] + 1) if len(ever) else np.array([0])
    out.update(meth_ever=int(len(ever)), meth_per_1000=float(len(ever) / (cy if cy else years) * 1000),
               meth_life_med=float(np.median(life)), meth_life_max=int(life.max()),
               orig_last=int(last[0]) if first[0] >= 0 else -1)
    k5 = kt[:cy if cy else years]
    pk = int(k5.argmax()); mn = int(k5[pk:].min())
    out.update(loss_pre=bool(k5.max() >= 4 and mn < 2), kt_min_after_peak=mn)
    out['kh_dec'] = [round(float(kh[i * 20:(i + 1) * 20].mean()), 1) for i in range(years // 20)]
    out['kt_dec'] = [int(kt[i * 20:(i + 1) * 20].max()) for i in range(years // 20)]
    if cy:
        pre_lvl = float(kh[cy - 100:cy].mean())
        out['kh_pre_shock'] = pre_lvl; out['kt_pre_shock'] = float(kt[cy - 100:cy].mean())
        sm = np.convolve(kh[cy:], np.ones(10) / 10, 'valid')
        out['kh_postmin'] = float(sm.min()); out['kh_end'] = float(kh[-100:].mean()); out['kt_end'] = float(kt[-100:].mean())
        rec = np.flatnonzero(sm >= 0.9 * pre_lvl) if pre_lvl >= 1 else []
        out['recov'] = int(rec[0]) if len(rec) else -1       # -1 = never within the run
        out['recov_def'] = bool(pre_lvl >= 1)
        out['loss_post'] = bool(kt[cy:].min() < 2)
        out['loss_end'] = bool(kt[-100:].mean() < 2)
    return out
