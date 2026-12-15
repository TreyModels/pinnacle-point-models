"""E3b: reusable parts. E3's opaque chain, extended to a small network of components and products.
Default (net=None) is one product with a k-step hidden chain and reproduces E3 exactly (same random draws).
Nodes: a component (d hidden steps, standalone payoff b) or a product (a assembly steps plus required components).
A skill with payoff > 0 can be learned on its own, so it is not hidden. A component with payoff 0 can only be learned
inside a product that needs it (a pure hidden step). Holding a product means holding its components.
A learner picks, among skills it can learn, the one with the smallest remaining search space (V^steps not yet held).
"""
import numpy as np

HAZ = 1.0 - np.exp(-1.0 / 45.0)

COMPONENTS = [('cord', 2), ('shaft', 1), ('stave', 1), ('point', 1), ('adhesive', 2), ('heated_stone', 1)]
BOW_PREFIX = {3: 1, 4: 2, 5: 3, 6: 4, 8: 5, 9: 6}     # bow chain length -> number of components (taken in list order)
OTHERS = [('net', ['cord']), ('snare', ['cord', 'stave']), ('spear', ['shaft', 'point', 'adhesive'])]


def make_network(k_bow=5, n_other=3, b_c=0.0, B=20.0, others=None):
    """Illustrative network. Bow needs the first (k_bow - 1) hidden steps of the component list plus 1 assembly step.
    Other products are added in the order net, snare, spear. Components only appear if some product needs them."""
    comp_names = [c for c, _ in COMPONENTS][:BOW_PREFIX[k_bow]]
    prods = [('bow', comp_names, 1)]
    for name, req in (others or OTHERS)[:n_other]:
        prods.append((name, req, 1))
    used = {c for _, req, _ in prods for c in req}
    dmap = dict(COMPONENTS)
    nodes = [dict(name=c, kind='comp', d=dmap[c], pay=float(b_c), req=[]) for c, _ in COMPONENTS if c in used]
    for name, req, a in prods:
        nodes.append(dict(name=name, kind='prod', d=a, pay=float(B), req=list(req)))
    return nodes


def single(k, B=20.0):
    return [dict(name='chain', kind='prod', d=k, pay=float(B), req=[])]


def run(arm='solo', k=3, m=1.0, f=1.0, V=5, A=12.0, B=20.0, c_step=0.1, W=5.0, N=25, years=1000, cap=3,
        m_obs=1.2, seed=1, net=None, start='all', carry=None, drop=None, drop_year=300, focus=None, early_stop=False):
    nodes = net if net is not None else single(k, B)
    if carry is None: carry = net is not None
    nS = len(nodes); names = [n['name'] for n in nodes]; ix = {n: i for i, n in enumerate(names)}
    comp_ids = [i for i, n in enumerate(nodes) if n['kind'] == 'comp']
    prod_ids = [i for i, n in enumerate(nodes) if n['kind'] == 'prod']
    pay = np.array([n['pay'] for n in nodes]); isprod = np.array([n['kind'] == 'prod' for n in nodes])
    D = np.zeros((len(comp_ids), nS))                       # extra hidden steps per product from each missing component
    reqmat = np.zeros((nS, nS), bool)                       # reqmat[p, c]: product p holds component c on success
    ktot = np.zeros(nS); base = np.zeros(nS)
    for i, n in enumerate(nodes):
        base[i] = n['d']; ktot[i] = n['d']
        for c in n['req']:
            j = ix[c]; reqmat[i, j] = True; ktot[i] += nodes[j]['d']
            D[comp_ids.index(j), i] = nodes[j]['d']
    cands_kind = isprod | (pay > 0)                         # skills a learner can aim at
    if focus is None: focus = names.index('bow') if 'bow' in names else prod_ids[0]
    elif isinstance(focus, str): focus = ix[focus]
    c_att_s = ktot * c_step * (1.0 + f)
    budget_s = W * pay
    active = np.ones(nS, bool)
    rng = np.random.default_rng(seed); rng2 = np.random.default_rng([seed, 7]); rng3 = np.random.default_rng([seed, 11])
    age = 15 + rng.exponential(45.0, N)
    held = np.ones((N, nS), bool) if start == 'all' else np.zeros((N, nS), bool)
    giveup = np.zeros((N, nS), bool)
    tgt = -np.ones(N, int); effort = np.zeros(N); cost = np.zeros(N); need = np.zeros(N)
    u0 = rng.random(N)

    def select(idx, u):
        if len(idx) == 0: return
        h = held[idx]
        S = np.full((len(idx), nS), np.inf)
        steps = base[None, :] + (~h[:, comp_ids]).astype(float) @ D if comp_ids else np.tile(base, (len(idx), 1))
        steps[:, [i for i in range(nS) if not isprod[i]]] = base[[i for i in range(nS) if not isprod[i]]]
        Sall = float(V) ** steps
        ok = (~h) & (~giveup[idx]) & active[None, :] & cands_kind[None, :]
        S[ok] = Sall[ok]
        sc = S - 1e-9 * pay[None, :]
        j = np.argmin(sc, axis=1)
        has = np.isfinite(S[np.arange(len(idx)), j])
        tgt[idx] = np.where(has, j, -1)
        effort[idx] = 0.0; cost[idx] = 0.0
        sel = idx[has]
        need[sel] = np.floor(u[has] * S[np.arange(len(idx)), j][has]) + 1

    if start != 'all': select(np.arange(N), u0)
    sk_hist = np.zeros((years, nS)); net_hist = np.zeros(years)
    for y in range(years):
        if drop is not None and y == drop_year:
            d_i = ix[drop]; active[d_i] = False; held[:, d_i] = False
            re = np.flatnonzero(tgt == d_i); select(re, rng3.random(len(re)))
        spent = np.zeros(N)
        att_left = np.full(N, float(A))
        mult_y = np.full(N, np.nan); assigned = np.zeros(N, bool); tg_seen = -np.ones(N, int)
        for rnd in range(1 if not carry else 8):
            L = np.flatnonzero((tgt >= 0) & (att_left > 1e-9))
            if len(L) == 0: break
            ch = tg_seen[L] != tgt[L]                       # new target this year: its teaching slot is not yet assigned
            assigned[L[ch]] = False; mult_y[L[ch]] = 1.0; tg_seen[L[ch]] = tgt[L[ch]]
            if arm != 'solo':
                ns_s = held.sum(0)
                for s in np.unique(tgt[L]):
                    ls = L[tgt[L] == s]; nsv = ns_s[s]
                    if nsv <= 0: continue
                    if arm == 'observe': mult_y[ls] = m_obs; continue
                    todo = ls[~assigned[ls]]
                    room = cap * nsv - int(((tgt == s) & assigned & (mult_y > 1.0)).sum())
                    if room <= 0: assigned[todo] = True; continue
                    if len(todo) <= room: mult_y[todo] = m
                    else:
                        pick = rng2.choice(len(todo), room, replace=False); mult_y[todo[pick]] = m
                    assigned[todo] = True
            mult = mult_y[L]; ts = tgt[L]
            if not carry:
                effort[L] += A * mult; cost[L] += A * c_att_s[ts]; spent[L] = A * c_att_s[ts]
                win = L[effort[L] >= need[L]]
                lose = L[(effort[L] < need[L]) & (cost[L] > budget_s[ts])]
                att_left[L] = 0.0
            else:
                na = (need[L] - effort[L]) / mult
                w = na <= att_left[L] + 1e-9
                used = np.where(w, na, att_left[L])
                effort[L] += used * mult; cost[L] += used * c_att_s[ts]; spent[L] += used * c_att_s[ts]
                att_left[L] -= used
                win = L[w]; lose = L[(~w) & (cost[L] > budget_s[ts])]
                att_left[lose] = 0.0
            if len(win):
                tw = tgt[win]; held[win, tw] = True
                for r_i in range(len(win)):
                    held[win[r_i]] |= reqmat[tw[r_i]]
                tgt[win] = -1
            if len(lose):
                giveup[lose, tgt[lose]] = True; tgt[lose] = -1
            ren = np.concatenate([win, lose]).astype(int)
            if len(ren): select(ren, rng3.random(len(ren)))
        hm = held.mean(0) * active
        sk_hist[y] = hm
        net_hist[y] = ((held * (pay * active)[None, :]).sum(1) - spent).mean()
        age += 1
        dead = rng.random(N) < HAZ
        nd = int(dead.sum())
        if nd:
            didx = np.flatnonzero(dead)
            age[dead] = 15; held[dead] = False; giveup[dead] = False; effort[dead] = 0; cost[dead] = 0; tgt[dead] = -1
            select(didx, rng.random(nd))
        if early_stop and sk_hist[y, focus] == 0: break
    yy = y + 1; h2 = years // 2
    out = {}
    for p in prod_ids:
        col = sk_hist[:, p]
        out[names[p]] = dict(persist=bool((col > 0).all() and yy == years and col[h2:].mean() >= 0.5),
                             share_late=float(col[h2:].mean()) if yy == years else float(col[:yy].mean()),
                             first_any=int(np.argmax(col > 0)) if (col > 0).any() else -1,
                             first_half=int(np.argmax(col >= 0.5)) if (col >= 0.5).any() else -1)
    col = sk_hist[:, focus]
    res = dict(alive_all=bool((col[:yy] > 0).all() and yy == years), alive_frac=float((col > 0).mean()) if yy == years else float((col[:yy] > 0).sum() / years),
               share_late=float(col[h2:].mean()), net_late=float(net_hist[h2:].mean()),
               persist=bool((col > 0).all() and col[h2:].mean() >= 0.5) if yy == years else False,
               quit_end=int(giveup.any(1).sum()))
    if net is not None:
        res['prod'] = out
        res['comp'] = {names[c]: float(sk_hist[h2:, c].mean()) for c in comp_ids} if yy == years else {}
    return res
