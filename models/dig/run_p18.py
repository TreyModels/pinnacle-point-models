"""P18 Monte Carlo. Usage: python3 run_p18.py [scale]   (scale<1 for a quick smoke run)"""
import json, os, sys, time
import numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import dig as D

SCALE = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'results', 'p18_mc.json')
MID_EFFORT = {k: D.PARAM_SPACE[k][2] for k in D.EFFORT}


def job(args):
    kinds, mode, fixed, seed, n = args
    rng = np.random.default_rng(seed)
    out = []
    for i in range(n):
        kind = kinds[i % len(kinds)]
        p = D.mid_params() if mode == 'mid' else D.draw_params(rng)
        if fixed:
            p.update(fixed)
        r = D.run_one(kind, p, rng)
        r['params'] = p
        out.append(r)
    return out


SEED = [1000]


def batch(pool, kinds, mode, fixed, n, chunk=200):
    tasks = []
    left = int(n)
    while left > 0:
        m = min(chunk, left)
        SEED[0] += 1
        tasks.append((kinds, mode, fixed, SEED[0], m))
        left -= m
    res = []
    for r in pool.map(job, tasks):
        res.extend(r)
    return res


def p2(rs, key='n_gap_p'):
    return float(np.mean([r[key] >= 2 for r in rs])) if rs else float('nan')


def date_bias(rs):
    out = {}
    for d in ('possible', 'first_seen', 'last_gap', 'common'):
        tk = 'true_onset' if d in ('possible', 'first_seen') else 'true_' + d
        b = np.array([r['obs_' + d] - r[tk] for r in rs], float)
        ok = ~np.isnan(b)
        out[d] = dict(mean=float(np.mean(b[ok])) if ok.any() else None,
                      median=float(np.median(b[ok])) if ok.any() else None,
                      p10=float(np.percentile(b[ok], 10)) if ok.any() else None,
                      p90=float(np.percentile(b[ok], 90)) if ok.any() else None,
                      defined=float(ok.mean()))
    return out


def summarize(rs):
    ng = np.array([r['n_gap_p'] for r in rs])
    return dict(n=len(rs), P2=p2(rs), P1=float(np.mean(ng >= 1)), P2_s1=p2(rs, 'n_gap_s1'), P2_s2=p2(rs, 'n_gap_s2'),
                mean_gaps=float(ng.mean()),
                mean_gap_len=float(np.mean([r['max_gap_p'] for r in rs if r['n_gap_p'] > 0] or [np.nan])),
                no_find=float(np.mean([r['n_pos_layers'] == 0 for r in rs])),
                layers=float(np.mean([r['n_layers'] for r in rs])),
                pos_layers=float(np.mean([r['n_pos_layers'] for r in rs])),
                dates=date_bias(rs))


# ---------------------------------------------------------------- classifier
def fit_logit(X, y, lam=1e-2, it=30):
    w = np.zeros(X.shape[1] + 1)
    Xb = np.hstack([X, np.ones((X.shape[0], 1))])
    for _ in range(it):
        z = np.clip(Xb @ w, -30, 30)
        pr = 1 / (1 + np.exp(-z))
        g = Xb.T @ (pr - y) + lam * np.r_[w[:-1], 0]
        H = (Xb * (pr * (1 - pr))[:, None]).T @ Xb + lam * np.eye(len(w))
        w -= np.linalg.solve(H, g)
    return w


def feats(rs):
    return np.array([[r[f] for f in D.FEATURES] for r in rs], float)


def discriminate(train, test):
    def xy(rs):
        return feats(rs), np.array([r['kind'] == 'c' for r in rs], float)
    Xtr, ytr = xy(train); Xte, yte = xy(test)
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9
    w = fit_logit((Xtr - mu) / sd, ytr)
    z = np.hstack([(Xte - mu) / sd, np.ones((len(Xte), 1))]) @ w
    pred = z > 0
    acc_c = float(np.mean(pred[yte == 1])); acc_n = float(np.mean(~pred[yte == 0]))
    # AUC
    order = np.argsort(z); ranks = np.empty(len(z)); ranks[order] = np.arange(1, len(z) + 1)
    n1 = yte.sum(); n0 = len(yte) - n1
    auc = float((ranks[yte == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))
    # simple rule for comparison: call flicker if >=2 primary gaps
    rule = Xte[:, D.FEATURES.index('n_gap_p')] >= 2
    rule_acc = float(0.5 * (np.mean(rule[yte == 1]) + np.mean(~rule[yte == 0])))
    # secondary (added after smoke run): logistic on features plus pairwise products
    i, j = np.triu_indices(Xtr.shape[1])
    q = lambda X: np.hstack([X, X[:, i] * X[:, j]])
    A = q((Xtr - mu) / sd); B = q((Xte - mu) / sd)
    m2, s2 = A.mean(0), A.std(0) + 1e-9
    w2 = fit_logit((A - m2) / s2, ytr, lam=1.0)
    pq = np.hstack([(B - m2) / s2, np.ones((len(B), 1))]) @ w2 > 0
    quad_acc = float(0.5 * (np.mean(pq[yte == 1]) + np.mean(~pq[yte == 0])))
    # by continuous sub-type
    acc_a = float(np.mean(~pred[np.array([r['kind'] == 'a' for r in test])]))
    acc_b = float(np.mean(~pred[np.array([r['kind'] == 'b' for r in test])]))
    return dict(bal_acc=0.5 * (acc_c + acc_n), hit_flicker=acc_c, hit_continuous=acc_n, hit_a=acc_a, hit_b=acc_b,
                auc=auc, quad_bal_acc=quad_acc,
                rule2gaps_bal_acc=rule_acc, weights=dict(zip(D.FEATURES, map(float, w[:-1]))))


def disc_cell(pool, fixed, n):
    tr = batch(pool, ['a', 'c', 'b', 'c'], 'prior', fixed, 2 * n)
    te = batch(pool, ['a', 'c', 'b', 'c'], 'prior', fixed, 2 * n)
    d = discriminate(tr, te)
    cont = [r for r in tr + te if r['kind'] != 'c']
    d['P2_a'] = p2([r for r in cont if r['kind'] == 'a'])
    d['P2_b'] = p2([r for r in cont if r['kind'] == 'b'])
    fl = [r for r in tr + te if r['kind'] == 'c']
    d['P2_c'] = p2(fl)
    # accuracy for long true gaps only
    return d


# ---------------------------------------------------------------- main
def main():
    t0 = time.time()
    res = {'scale': SCALE, 'mid_effort': MID_EFFORT}
    N = lambda n: max(40, int(n * SCALE))
    with Pool(os.cpu_count()) as pool:
        # 1. verdict: mid effort, nuisance drawn
        res['verdict'] = {}
        res['baseline'] = {}
        prim = {}
        for k in 'abcd':
            rs = batch(pool, [k], 'prior', MID_EFFORT, N(4000))
            prim[k] = rs
            res['verdict'][k] = summarize(rs)
            res['baseline'][k] = summarize(batch(pool, [k], 'mid', None, N(4000)))
            print('verdict', k, res['verdict'][k]['P2'], 'baseline', res['baseline'][k]['P2'], flush=True)
        # flicker detail by true gap length / count
        c = prim['c']
        res['c_by_K'] = {str(K): dict(n=len(x), P2=p2(x), P1=float(np.mean([r['n_gap_p'] >= 1 for r in x])))
                         for K in range(1, 5) for x in [[r for r in c if r['K'] == K]] if x}
        res['c_by_len'] = {f'{lo}-{hi}': dict(n=len(x), P2=p2(x),
                                              mean_obs_gaps=float(np.mean([r['n_gap_p'] for r in x])))
                           for lo, hi in [(2, 5), (5, 10), (10, 15)]
                           for x in [[r for r in c if lo <= r['gap_len'] < hi]] if x}
        res['b_P2_by_base'] = {}
        print('verdict done', time.time() - t0, flush=True)

        # 2. one at a time
        res['oat'] = {}
        for name in D.PARAM_SPACE:
            row = []
            for q in (0, 0.25, 0.5, 0.75, 1.0):
                v = D.level(name, q)
                ra = batch(pool, ['a'], 'mid', {name: v}, N(600))
                rb = batch(pool, ['b'], 'mid', {name: v}, N(600))
                row.append(dict(value=v, P2_a=p2(ra), P2_b=p2(rb)))
            res['oat'][name] = row
            print('oat', name, [(round(r['value'], 3), round(r['P2_a'], 2), round(r['P2_b'], 2)) for r in row],
                  flush=True)

        # 3. global
        res['global'] = {}
        for k in 'ab':
            rs = batch(pool, [k], 'prior', None, N(20000))
            y = np.array([r['n_gap_p'] >= 2 for r in rs], float)
            vy = y.var()
            idx = {}
            for name in D.PARAM_SPACE:
                x = np.array([r['params'][name] for r in rs], float)
                if D.PARAM_SPACE[name][3] == 'int' and len(np.unique(x)) <= 10:
                    bins = np.unique(x, return_inverse=True)[1]
                else:
                    edges = np.quantile(x, np.linspace(0, 1, 11)[1:-1])
                    bins = np.searchsorted(edges, x)
                means = np.array([y[bins == b].mean() for b in np.unique(bins)])
                wts = np.array([(bins == b).mean() for b in np.unique(bins)])
                idx[name] = dict(S1=float(np.sum(wts * (means - y.mean()) ** 2) / vy) if vy > 0 else 0.0,
                                 low_bin=float(means[0]), high_bin=float(means[-1]))
            res['global'][k] = dict(P2=float(y.mean()), n=len(rs), index=idx)
            print('global', k, y.mean(), sorted(((v['S1'], n) for n, v in idx.items()), reverse=True)[:5],
                  flush=True)

        # 4. discrimination grid
        res['grid'] = []
        for ns in (5, 10, 17, 30, 50, 80):
            for vm in (0.25, 1, 4, 16):
                fixed = dict(MID_EFFORT, n_sites=ns, vol_med=MID_EFFORT['vol_med'] * vm)
                d = disc_cell(pool, fixed, N(1500))
                d.update(n_sites=ns, vol_mult=vm)
                res['grid'].append(d)
                print('grid', ns, vm, round(d['bal_acc'], 3), round(d['quad_bal_acc'], 3), round(d['P2_a'], 3), round(d['P2_b'], 3), flush=True)
        # layers axis and dating-error slice at mid effort
        res['layers_axis'] = []
        for L in (5, 14, 40, 100):
            d = disc_cell(pool, dict(MID_EFFORT, layers_med=L), N(1500)); d.update(layers_med=L)
            res['layers_axis'].append(d)
            print('layers', L, round(d['bal_acc'], 3), round(d['P2_a'], 3), round(d['P2_b'], 3), flush=True)
        res['date_axis'] = []
        for e in (0.02, 0.05, 0.10, 0.20):
            d = disc_cell(pool, dict(MID_EFFORT, date_err=e), N(1500)); d.update(date_err=e)
            res['date_axis'].append(d)
            print('date', e, round(d['bal_acc'], 3), round(d['P2_a'], 3), round(d['P2_b'], 3), flush=True)
        # extreme cells (added after smoke run): is 80 percent reachable at all?
        res['extreme'] = []
        for ns, vm, L, e in [(80, 16, 100, 0.10), (80, 16, 100, 0.02), (30, 4, 40, 0.02), (80, 16, 400, 0.02),
                             (17, 1, 14, 0.01)]:
            fx = dict(n_sites=ns, vol_med=MID_EFFORT['vol_med'] * vm, layers_med=L, date_err=e)
            d = disc_cell(pool, fx, N(1500)); d.update(n_sites=ns, vol_mult=vm, layers_med=L, date_err=e)
            res['extreme'].append(d)
            print('extreme', ns, vm, L, e, round(d['bal_acc'], 3), round(d['quad_bal_acc'], 3),
                  round(d['P2_a'], 3), round(d['P2_b'], 3), round(d['P2_c'], 3), flush=True)
        res['elapsed_s'] = time.time() - t0
    for d in res['grid'] + res['layers_axis'] + res['date_axis']:
        d.pop('weights_full', None)
    with open(OUT, 'w') as f:
        json.dump(res, f, indent=1, default=float)
    print('done', time.time() - t0)


if __name__ == '__main__':
    main()
