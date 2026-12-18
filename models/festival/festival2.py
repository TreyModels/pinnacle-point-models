"""Festival v2: mixed coast, finding the date, status and inheritance.

Builds on models/festival/toy.py (unchanged). Food is earned from tides only.
Nothing pays for meeting as such. No learning multipliers. All numbers are
assumptions unless marked [M] (measured from the tide harmonics).

World. B bands of N people on one coast. R rich reefs (hosts own them); every
other band has a poor reef or lives inland (guest). The largest rich reef is the
festival site. Concentration s = share of total rich-reef width held by the
site reef; the other rich reefs split the rest.

The gathering. Once a year, on the deepest daylight spring window ("the big
tide", 3 days). The site reef has a lower shore zone that only the deepest
springs expose (z0 = -0.85), so the big tide pays most there. Food on a reef is
shared among the people standing on it (as in toy.py). A band walks `walk` days
each way and pays that time in food. Bands go if the festival paid at least
what staying paid, else they retry with prob 0.2 (as in toy.py).

Finding the date. One keeper per band holds a level:
  1 read the moon's shape only: can only find full-moon springs. Takes the
    full-moon spring nearest the season cue. Misses dark-moon windows and does
    not know which spring is the big one.
  2 count days across the dark moon: finds new- and full-moon springs, still
    picks the spring nearest the season cue (season cue sd `sig_s` days).
  3 keep a tally of moons to the big annual gathering: picks the right spring
    unless a moon is miscounted.
Counting error: each day counted is off by one with prob q; each moon counted is
miscounted with prob em. A tally object divides both by 4. Counting costs
`cost2`/`cost3` days of foraging for the band whose keeper counts.

Bands may follow another band's date. After each year a band copies the date of
a random festival attender that earned more food (copy prob kappa). A band
that follows does not count (no cost) and its own keeper's skill rusts.

Skills (levels) are copied and lost: succession at keeper death (child or best
of K learners; skill in a person, with a sudden-death loss, or in an object that
survives the keeper), co-present bands pool levels at the gathering (tau_f per
year), chance contact between pairs (c per year), innovation (inv per year),
rust when unpracticed.

Status. Followers (bands whose date comes from this band) = prestige. Host
status = owning a rich reef. Reefs pass to an heir band with prob h_inh each
generation (25 years), otherwise to the guest that earned most.
"""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import toy
from toy import ZDAY, YEARS_TIDE, food_on_reef

# ---- tide tables ([M] from toy.py harmonics) -------------------------------
ELONG0 = 218.3165 - 280.4661
ELONG_RATE = 13.17639648 - 0.98564736


def _year_table(k):
    base = k * 365
    z = ZDAY[base:base + 365]
    w = np.convolve(-z, np.ones(3), 'valid')            # window starting day i
    pk = [i for i in range(1, len(w) - 1) if w[i] >= w[i - 1] and w[i] > w[i + 1] and w[i] > np.percentile(w, 55)]
    pk = np.array(pk)
    elong = np.radians((ELONG0 + ELONG_RATE * (base + pk + 1.5)) % 360)
    full = np.cos(elong) < 0                             # full moon if elongation near 180
    big = int(np.argmax(w[pk]))
    return dict(z=z, pk=pk, full=full, big=big, w=w)


TABLES = [_year_table(k) for k in range(YEARS_TIDE)]
Z0_HOME, Z0_SITE = -0.55, -0.85


def depths(tb, start):
    s = int(min(max(start, 0), 360))
    return tb['z'][s:s + 3]


DEFAULT = dict(B=12, N=25, R=3, W_tot=12.0, s=0.75, Y=400, burn=100, gen=25,
               walk=1.0, r_in=0.25, q=0.01, em=0.01, sig_s=12.0, obj_err=0.25,
               cost2=1.0, cost3=2.0, kappa=0.25, tau_f=0.3, c=0.02, inv=0.004,
               rust_idle=0.01, rust_use=0.002, a2=0.6, a3=0.5, sudden=0.25,
               a_obj=0.85, obj_loss=0.03, K=4, h_inh=0.8, tenure=25.0,
               festival=True, cap=3, start=3, rule='child', mode='person')


def run(seed=0, **kw):
    P = dict(DEFAULT); P.update(kw)
    B, N, R = P['B'], P['N'], P['R']
    rng = np.random.default_rng(10_000 + seed)
    off = seed % YEARS_TIDE                              # shared tide years across arms
    widths = [P['s'] * P['W_tot']] + [(1 - P['s']) * P['W_tot'] / (R - 1)] * (R - 1)
    owner = list(range(R))                               # band i owns reef i
    lvl = np.full(B, min(P['start'], P['cap'])); obj = np.zeros(B, bool)
    if P['mode'] == 'object':
        obj = lvl >= 2
    src = np.arange(B)
    go = np.ones(B, bool)
    ten_n = np.zeros(B); ten_f = np.zeros(B); prev_ten = np.full(B, np.nan); ten_host = np.zeros(B, bool)
    pairs = []                                           # (host_at_start, prev_mean, this_mean)
    fol_blocks, food_blocks, host_blocks = [], [], []
    fol_acc = np.zeros(B); food_acc = np.zeros(B); host_acc = np.zeros(B)
    rec = dict(food=[], att=[], right=[], l2=[], l3=[], fol=[], host_food=[], guest_food=[],
               host_att=[], guest_att=[], nfol_max=[])
    host_stay = []

    def is_host(b):
        return b in owner

    def width_of(b):
        return widths[owner.index(b)] if b in owner else 0.0

    def err_scale(b):
        return P['obj_err'] if obj[b] else 1.0

    def arrival(b, tb):
        """Day a band with keeper b arrives, and whether it is on the big tide."""
        pk, full = tb['pk'], tb['full']
        sc = pk[tb['big']] + rng.normal(0, P['sig_s'])
        L = lvl[b]
        if L == 1:
            idx = np.where(full)[0]
            j = idx[np.argmin(np.abs(pk[idx] - sc))]
            e = int(round(rng.normal(0, 0.7)))
        else:
            j = int(np.argmin(np.abs(pk - sc)))
            sc_e = err_scale(b)
            if L == 3:
                if rng.random() > (1 - P['em'] * sc_e) ** 12:
                    j = int(np.clip(tb['big'] + rng.choice([-1, 1]), 0, len(pk) - 1))
                else:
                    j = tb['big']
            nerr = rng.binomial(5, min(1.0, P['q'] * sc_e))
            e = int(sum(rng.choice([-1, 1]) for _ in range(nerr)))
        return j, e

    for yr in range(P['Y']):
        tb = TABLES[(yr + off) % YEARS_TIDE]
        pk = tb['pk']; bigd = pk[tb['big']]
        site = owner[0]
        # --- dates for root bands
        att = go.copy(); att[site] = True
        arr = {}
        for b in range(B):
            if src[b] == b:
                arr[b] = arrival(b, tb)
        food = np.zeros(B); home = np.zeros(B); right = np.zeros(B, bool); grp = {}
        for b in range(B):
            wd = width_of(b)
            home[b] = max(food_on_reef(depths(tb, bigd), wd, N), P['r_in'] * 3) if b in owner else P['r_in'] * 3
        if P['festival']:
            for b in range(B):
                if b == site or not att[b]:
                    continue
                j, e = arr[src[b]]
                key = ('s', j) if abs(e) <= 1 else ('x', b)
                grp.setdefault(key, []).append(b)
            # site owner is present at the largest group (or alone)
            if grp:
                modal = max(grp, key=lambda k: len(grp[k])); grp[modal].append(site)
            gfood = {}
            for key, mem in grp.items():
                st = pk[key[1]] if key[0] == 's' else int(np.clip(pk[arr[src[mem[0]]][0]] + arr[src[mem[0]]][1], 0, 360))
                npeople = N * len(mem)
                f = food_on_reef(depths(tb, st), widths[0], npeople, z0=Z0_SITE)
                gfood[key] = f
                for b in mem:
                    food[b] = f - (0.0 if b == site else P['walk'] * P['r_in'] * 2)
                    right[b] = (key[0] == 's' and key[1] == tb['big'])
            for b in range(B):
                if b not in sum(grp.values(), []):
                    food[b] = home[b]
            # counting cost on root attenders
            for b in range(B):
                if att[b] and b != site and src[b] == b:
                    food[b] -= P['r_in'] * (P['cost2'] if lvl[b] == 2 else P['cost3'] if lvl[b] == 3 else 0.0)
            attended = np.zeros(B, bool)
            for mem in grp.values():
                for b in mem: attended[b] = True
            # willingness update (toy rule: go if festival paid at least home)
            if attended.any():
                new_go = np.where(attended, food >= home, go | (rng.random(B) < 0.2))
                go = new_go
            else:
                go = rng.random(B) < 0.2
            # horizontal pooling inside groups
            for mem in grp.values():
                if len(mem) > 1:
                    Lm = max(lvl[b] for b in mem)
                    for b in mem:
                        if lvl[b] < Lm and rng.random() < P['tau_f']:
                            lvl[b] = min(lvl[b] + 1, P['cap'])
                            if P['mode'] == 'object' and lvl[b] >= 2: obj[b] = True
            # copying dates
            for b in range(B):
                if b != site and rng.random() < P['kappa']:
                    cands = [j for j in range(B) if attended[j] and j != b and j != site and food[j] > food[b] + 0.1]
                    if cands:
                        src[b] = src[rng.choice(cands)]
                elif src[b] != b and rng.random() < 0.02:
                    src[b] = b
            # resolve chains to roots (break cycles)
            for b in range(B):
                seen, x = [], b
                while src[x] != x and x not in seen:
                    seen.append(x); x = src[x]
                src[b] = x if src[x] == x else b
        else:
            food = home.copy(); attended = np.zeros(B, bool)
        # chance contact
        for i in range(B):
            for j in range(i + 1, B):
                if rng.random() < P['c']:
                    lo, hi = (i, j) if lvl[i] < lvl[j] else (j, i)
                    if lvl[lo] < lvl[hi] and rng.random() < P['tau_f']:
                        lvl[lo] = min(lvl[lo] + 1, P['cap'])
                        if P['mode'] == 'object' and lvl[lo] >= 2: obj[lo] = True
        # innovation and rust
        for b in range(B):
            practicing = bool(attended[b] and src[b] == b and lvl[b] >= 2)
            if lvl[b] < P['cap'] and rng.random() < P['inv']:
                lvl[b] += 1
                if P['mode'] == 'object' and lvl[b] >= 2: obj[b] = True
            if lvl[b] > 1 and rng.random() < (P['rust_use'] if practicing else P['rust_idle']):
                lvl[b] -= 1
                if lvl[b] < 2: obj[b] = False
        # status measures
        nfol = np.array([(src == b).sum() - (1 if src[b] == b else 0) for b in range(B)])
        ten_n += 1; ten_f += nfol
        # keeper succession
        for b in range(B):
            if rng.random() < 1.0 / P['tenure']:
                if ten_n[b] >= 5:
                    m = ten_f[b] / ten_n[b]
                    if not np.isnan(prev_ten[b]): pairs.append((int(ten_host[b]), prev_ten[b], m))
                    prev_ten[b] = m
                ten_n[b] = 0; ten_f[b] = 0; ten_host[b] = is_host(b)
                L = lvl[b]; keep_obj = bool(obj[b]) and rng.random() > P['obj_loss']
                sud = rng.random() < P['sudden']
                def learn():
                    l = 1
                    if L >= 2:
                        if keep_obj: a = P['a_obj']
                        else: a = 0.0 if sud else P['a2']
                        if rng.random() < a:
                            l = 2
                            if L >= 3:
                                if keep_obj: a = P['a_obj']
                                else: a = 0.0 if sud else P['a3']
                                if rng.random() < a: l = 3
                    return l
                kk = 1 if P['rule'] == 'child' else P['K']
                lvl[b] = max(learn() for _ in range(kk))
                obj[b] = keep_obj and lvl[b] >= 2 and P['mode'] == 'object'
        # blocks and reef inheritance
        fol_acc += nfol; food_acc += food; host_acc += np.array([is_host(b) for b in range(B)])
        if (yr + 1) % P['gen'] == 0:
            if yr + 1 > P['burn']:
                fol_blocks.append(fol_acc / P['gen']); food_blocks.append(food_acc / P['gen']); host_blocks.append(host_acc / P['gen'] > 0.5)
            fb = food_acc / P['gen']
            for r in range(R):
                if rng.random() > P['h_inh']:
                    guests = [b for b in range(B) if b not in owner]
                    nw = max(guests, key=lambda b: fb[b]); owner[r] = nw
            if yr + 1 > P['burn']:
                host_stay.append(np.mean([b in owner for b in fb_prev_owner]) if 'fb_prev_owner' in dir() else np.nan)
            fol_acc[:] = 0; food_acc[:] = 0; host_acc[:] = 0
        fb_prev_owner = list(owner)
        if yr >= P['burn']:
            hosts = np.array([is_host(b) for b in range(B)])
            rec['food'].append(food.mean())
            hns = hosts.copy(); hns[site] = False
            rec['host_food'].append(food[hosts].mean()); rec['guest_food'].append(food[~hosts].mean())
            rec['host_att'].append(attended[hns].mean()); rec['guest_att'].append(attended[~hosts].mean())
            rec['att'].append(attended.mean())
            rec['right'].append(right[attended].mean() if attended.any() else np.nan)
            rec['l2'].append((lvl >= 2).mean()); rec['l3'].append((lvl >= 3).mean())
            rec['fol'].append(nfol.max())
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        out = {k: float(np.nanmean(v)) for k, v in rec.items()}
    # last-100-year level share
    out['l2_end'] = float(np.mean(rec['l2'][-100:])); out['l3_end'] = float(np.mean(rec['l3'][-100:]))
    # intergenerational: host persistence = P(host in block g stays host in g+1); wealth/status correlations
    hb = np.array(host_blocks); fb_ = np.array(food_blocks); lb = np.array(fol_blocks)
    stay = []
    for g in range(len(hb) - 1):
        if hb[g].any(): stay.append(hb[g + 1][hb[g]].mean())
    out['host_stay'] = float(np.mean(stay)) if stay else float('nan')
    # raw pairs for pooled correlations across seeds (centred within world-block)
    def cpairs(M, mask=None):
        xs, ys = [], []
        for g in range(len(M) - 1):
            a, b2 = M[g] - M[g].mean(), M[g + 1] - M[g + 1].mean()
            sel = np.ones(B, bool) if mask is None else mask[g]
            xs += list(a[sel]); ys += list(b2[sel])
        return xs, ys
    out['food_pairs_host'] = cpairs(fb_, hb); out['food_pairs_guest'] = cpairs(fb_, ~hb)
    out['fol_pairs_host'] = cpairs(lb, hb); out['fol_pairs_guest'] = cpairs(lb, ~hb)
    out['keeper_pairs'] = pairs
    return out


if __name__ == '__main__':
    import time
    t = time.time(); r = run(1); print({k: v for k, v in r.items() if 'pairs' not in k}, time.time() - t)
