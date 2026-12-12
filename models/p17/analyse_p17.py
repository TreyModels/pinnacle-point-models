"""Summarise P17 raw output into tables and verdicts (rules fixed in docs/prereg/p17_question_outlives_answer.md).
Usage: python3 analyse_p17.py > ../../results/p17/tables.md"""
import os, json, glob
import numpy as np

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
RAW = os.path.join(ROOT, 'results', 'p17', 'raw')
CAP = 200.0
BOOT = 2000
rng = np.random.default_rng(0)


def load(prefix):
    rows = []
    for f in sorted(glob.glob(os.path.join(RAW, prefix + '*.json'))):
        rows += json.load(open(f))['rows']
    return rows


def tval(r):
    return CAP if r['T'] is None else r['T']


def med_ci(x):
    x = np.asarray(x, float)
    b = np.median(x[rng.integers(0, len(x), (BOOT, len(x)))], 1)
    return np.median(x), np.percentile(x, 25), np.percentile(x, 75), np.percentile(b, 2.5), np.percentile(b, 97.5)


def ratio_ci(own, other):
    """Paired bootstrap over worlds of median(own)/median(other)."""
    own = np.asarray(own, float); other = np.asarray(other, float)
    idx = rng.integers(0, len(own), (BOOT, len(own)))
    mo = np.median(own[idx], 1); mt = np.median(other[idx], 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        rr = np.where(mt > 0, mo / mt, np.where(mo > 0, np.inf, np.nan))
    rr = rr[~np.isnan(rr)]
    m_o, m_t = np.median(own), np.median(other)
    point = (m_o / m_t) if m_t > 0 else (np.inf if m_o > 0 else np.nan)
    if len(rr) == 0:
        return point, np.nan, np.nan
    return point, np.percentile(rr, 2.5), np.percentile(rr, 97.5)


def verdict_A(mo, mn, ms, cens_own, cens_n, cens_s):
    if max(cens_own, cens_n, cens_s) > 0.5:
        return 'unresolved (over half censored)'
    if mo == 0 and (mn == 0 or ms == 0):
        return 'unresolved (no break effect: relit at first test)'
    if mo > mn:
        return 'SERIOUS FAIL (lore is a trap)'
    if mo > 0.75 * mn or mo > 0.75 * ms:
        return 'FAIL A'
    if mo <= mn / 3 and mo <= ms / 3:
        return 'PASS A'
    return 'unresolved'


def fmt(x, d=2):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return 'n/a'
    if np.isinf(x):
        return 'inf'
    return ('%.' + str(d) + 'f') % x


def table_A(rows, tag, out):
    cells = sorted({(r['K'], r['cult'], r['L']) for r in rows if r['tag'] == tag})
    if not cells:
        return
    print('\n### Test A, %s: years from need returning to first adult passing Away and Moved (censored at %d counted as %d)\n' % (tag, CAP, CAP))
    print('| K | telling | break (yr) | arm | n | median [95% CI] | IQR | censored | relit at first test | burn-in solved |')
    print('|---|---|---|---|---|---|---|---|---|---|')
    verd = []
    for (K, cult, L) in cells:
        sub = [r for r in rows if r['tag'] == tag and r['K'] == K and r['cult'] == cult and r['L'] == L]
        by = {}
        for a in ('nothing', 'own', 'scrambled', 'scrsign', 'full'):
            ra = sorted([r for r in sub if r['arm'] == a], key=lambda r: (r['batch'], r['world']))
            if not ra:
                continue
            t = [tval(r) for r in ra]
            m, q1, q3, lo, hi = med_ci(t)
            cens = np.mean([r['T'] is None for r in ra])
            z = np.mean([r['T'] == 0 for r in ra])
            bs = np.mean([r['burn_T'] is not None for r in ra])
            by[a] = dict(t=t, m=m, cens=cens)
            print('| %d | %s | %d | %s | %d | %s [%s, %s] | %s-%s | %.2f | %.2f | %.2f |' % (
                K, 'cult' if cult else 'open', L, a, len(t), fmt(m), fmt(lo), fmt(hi), fmt(q1), fmt(q3), cens, z, bs))
        o, n_, s_ = by['own'], by['nothing'], by['scrambled']
        rn = ratio_ci(o['t'], n_['t']); rs = ratio_ci(o['t'], s_['t'])
        v = verdict_A(o['m'], n_['m'], s_['m'], o['cens'], n_['cens'], s_['cens'])
        # story survival at return (own arm)
        own_rows = [r for r in sub if r['arm'] == 'own']
        st_true = np.mean([r['st_true'] for r in own_rows])
        st_false = np.mean([r['st_tide_false'] for r in own_rows])
        any_true = np.mean([r['st_true'] > 0 for r in own_rows])
        verd.append(dict(tag=tag, K=K, cult=cult, L=L, own=o['m'], nothing=n_['m'], scrambled=s_['m'],
                         full=by['full']['m'], scrsign=by.get('scrsign', {}).get('m', np.nan),
                         r_n=rn, r_s=rs, verdict=v, st_true=st_true, st_false=st_false, any_true=any_true))
    print('\n#### Verdicts, %s (Own vs Nothing and vs Scrambled; ratio = median Own / median other, paired bootstrap 95%% CI)\n' % tag)
    print('| K | telling | break | Own | Nothing | Scrambled | Sign-scr. | Full | Own/Nothing | Own/Scrambled | verdict | worlds with a true story at return | share holding true story | share holding a false shore story |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|---|---|')
    for v in verd:
        print('| %d | %s | %d | %s | %s | %s | %s | %s | %s [%s, %s] | %s [%s, %s] | %s | %.2f | %.2f | %.2f |' % (
            v['K'], 'cult' if v['cult'] else 'open', v['L'], fmt(v['own']), fmt(v['nothing']), fmt(v['scrambled']), fmt(v['scrsign']),
            fmt(v['full']), fmt(v['r_n'][0]), fmt(v['r_n'][1]), fmt(v['r_n'][2]), fmt(v['r_s'][0]), fmt(v['r_s'][1]), fmt(v['r_s'][2]),
            v['verdict'], v['any_true'], v['st_true'], v['st_false']))
    out += verd


def concept_checks(rows, tag):
    sub = [r for r in rows if r['tag'] == tag and r['T'] is not None and r['swap_moon'] is not None]
    if not sub:
        return
    print('\n### Secondary concept checks on the first passer (%s, all cells pooled by arm)\n' % tag)
    print('| arm | passers | Swapped pass (moon moves plan, decoy does not) | Storm pass |')
    print('|---|---|---|---|')
    for a in ('nothing', 'own', 'scrambled', 'scrsign', 'full'):
        ra = [r for r in sub if r['arm'] == a]
        if not ra:
            continue
        sw = np.mean([(r['swap_moon'] <= 0.35) and (r['swap_decoy'] >= 0.65) for r in ra])
        stp = np.mean([(r['storm'] is not None) and (r['storm'] >= 0.75) for r in ra])
        print('| %s | %d | %.2f | %.2f |' % (a, len(ra), sw, stp))


def burnin(rows):
    print('\n### Burn-in (150 years with the need on), main grid: median years to first solve, by arm and K (open and cult pooled, L=25 rows only)\n')
    print('| K | nothing | own | scrambled | scrsign | full |')
    print('|---|---|---|---|---|---|')
    for K in sorted({r['K'] for r in rows if r['tag'] == 'main'}):
        cells = []
        for a in ('nothing', 'own', 'scrambled', 'scrsign', 'full'):
            t = [CAP if r['burn_T'] is None else r['burn_T'] for r in rows if r['tag'] == 'main' and r['K'] == K and r['L'] == 25 and r['arm'] == a]
            cells.append(fmt(np.median(t)) if t else 'n/a')
        print('| %d | %s |' % (K, ' | '.join(cells)))


def table_B(rows, out):
    if not rows:
        return
    print('\n### Test B: years to first adult passing night Away (censored at %d counted as %d)\n' % (CAP, CAP))
    print('| K | gamma | world | arm | naive median [95% CI] | after-shore median [95% CI] | speed-up naive/after [95% CI] | censored naive / after | shore solved (after) |')
    print('|---|---|---|---|---|---|---|---|---|')
    res = {}
    for K, g in sorted({(r['K'], r['gamma']) for r in rows}):
        for tw in (False, True):
            for a in ('nothing', 'own'):
                nv = [tval(r) for r in rows if r['K'] == K and r['gamma'] == g and r['twin'] == tw and r['arm'] == a and r['cond'] == 'naive']
                af_r = [r for r in rows if r['K'] == K and r['gamma'] == g and r['twin'] == tw and r['arm'] == a and r['cond'] == 'after']
                af = [tval(r) for r in af_r]
                if not nv or not af:
                    continue
                mn = med_ci(nv); ma = med_ci(af)
                nvA = np.asarray(nv); afA = np.asarray(af)
                bs = np.median(nvA[rng.integers(0, len(nvA), (BOOT, len(nvA)))], 1) / np.maximum(np.median(afA[rng.integers(0, len(afA), (BOOT, len(afA)))], 1), 1e-9)
                sp = mn[0] / ma[0] if ma[0] > 0 else np.inf
                res[(K, g, tw, a)] = dict(sp=sp, lo=np.percentile(bs, 2.5), hi=np.percentile(bs, 97.5), naive=mn[0], after=ma[0])
                print('| %d | %g | %s | %s | %s [%s, %s] | %s [%s, %s] | %s [%s, %s] | %.2f / %.2f | %.2f |' % (
                    K, g, 'twin' if tw else 'real', a, fmt(mn[0]), fmt(mn[3]), fmt(mn[4]), fmt(ma[0]), fmt(ma[3]), fmt(ma[4]),
                    fmt(sp), fmt(np.percentile(bs, 2.5)), fmt(np.percentile(bs, 97.5)),
                    np.mean([r['T'] is None for r in rows if r['K'] == K and r['gamma'] == g and r['twin'] == tw and r['arm'] == a and r['cond'] == 'naive']),
                    np.mean([r['T'] is None for r in af_r]), np.mean([r['T_tide'] is not None for r in af_r])))
    print('\n#### Verdicts B (speed-up real >= 2 and twin < 2: pass; real <= twin: fail)\n')
    print('| K | gamma | arm | speed-up real | speed-up twin | verdict |')
    print('|---|---|---|---|---|---|')
    for (K, g, tw, a), v in sorted(res.items()):
        if tw:
            continue
        t = res.get((K, g, True, a))
        if t is None:
            continue
        if v['sp'] >= 2 and t['sp'] < 2:
            vd = 'PASS B'
        elif v['sp'] <= t['sp']:
            vd = 'FAIL B'
        else:
            vd = 'unresolved'
        print('| %d | %g | %s | %s | %s | %s |' % (K, g, a, fmt(v['sp']), fmt(t['sp']), vd))
        out.append(dict(K=K, gamma=g, arm=a, real=v, twin=t, verdict=vd))


if __name__ == '__main__':
    A = load('A_')
    B = load('B_')
    verdA, verdB = [], []
    print('# P17 tables (generated by models/p17/analyse_p17.py; all numbers are model results)')
    for tag in ('main', 'pairs400', 'plow0.3', 'forget0.03', 'qstory0.2'):
        table_A(A, tag, verdA)
    burnin(A)
    for tag in ('main', 'pairs400'):
        concept_checks(A, tag)
    table_B(B, verdB)

    def clean(o):
        if isinstance(o, dict):
            return {str(k): clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [clean(v) for v in o]
        if isinstance(o, (np.floating, float)):
            return None if (np.isnan(o) or np.isinf(o)) else float(o)
        if isinstance(o, np.bool_):
            return bool(o)
        return o
    json.dump(clean(dict(A=verdA, B=verdB)), open(os.path.join(ROOT, 'results', 'p17', 'summary.json'), 'w'), indent=1)
