"""Analysis for P19: prints markdown tables and the pre-registered verdicts."""
import json, os, sys, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'results')
rng = np.random.default_rng(0)

def load(fn):
    p = os.path.join(OUT, fn)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []

def wilson(x, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    ph = x / n; d = 1 + z * z / n; c = (ph + z * z / (2 * n)) / d; h = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))

def mci(v):
    v = np.asarray(v, float); m = v.mean(); b = [rng.choice(v, len(v)).mean() for _ in range(1000)]
    return m, np.percentile(b, 2.5), np.percentile(b, 97.5)

def ratio_ci(a, b):
    """bootstrap ratio of means a/b, paired by seed order (same seeds)."""
    a = np.asarray(a, float); b = np.asarray(b, float); n = len(a)
    r = []
    for _ in range(2000):
        i = rng.integers(0, n, n); den = b[i].mean()
        r.append(a[i].mean() / den if den > 0 else np.inf)
    den = b.mean(); pt = a.mean() / den if den > 0 else (np.inf if a.mean() > 0 else np.nan)
    return pt, np.percentile(r, 2.5), np.percentile(r, 97.5)

def sel(rows, **kw):
    out = [r for r in rows if all(r.get(k) == v for k, v in kw.items())]
    return sorted(out, key=lambda r: r['seed'])

def col(rs, k): return [r[k] for r in rs]

def fmt_share(rs, k='held90'):
    x = sum(col(rs, k)); n = len(rs); lo, hi = wilson(x, n)
    return '%.2f [%.2f, %.2f]' % (x / n, lo, hi) if n else 'n/a'

def fmt_mean(rs, k):
    if not rs: return 'n/a'
    v = [x for x in col(rs, k) if x == x]
    if not v: return 'n/a'
    m, lo, hi = mci(v); return '%.3f [%.3f, %.3f]' % (m, lo, hi)

def fr(t): return '%.2f [%.2f, %.2f]' % t

ARMS = ['none', 'contact', 'empty', 'empty_endog', 'tide', 'tide_nomarks']

def main_tables(M):
    print('## Main grid (60 worlds per cell)\n')
    print('| sigma | switches | arm | M1 held >=90% of final 1,000 yrs | held any year | M2 band-years with forecaster | coastal band-years | false-rule band-years | wrong lock-in share | cult bands (of 40) | hollow share of cult band-years | true story slots |')
    print('|---|---|---|---|---|---|---|---|---|---|---|---|')
    for sig in (0.1, 0.3, 0.6):
        for secret in (False, True):
            for must in (True, False):
                sw = ('secret' if secret else 'open') + ', ' + ('must-learn' if must else 'interest-only')
                for arm in ARMS:
                    rs = sel(M, sigma=sig, arm=arm) if arm == 'none' else sel(M, sigma=sig, arm=arm, secret=secret, must=must)
                    if arm == 'none' and (secret or not must): continue
                    print('| %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s | %s |' % (sig, '-' if arm == 'none' else sw, arm,
                          fmt_share(rs), fmt_share(rs, 'held_any'), fmt_mean(rs, 'bandfc'), fmt_mean(rs, 'bandfc_coast'),
                          fmt_mean(rs, 'false_by'), fmt_share(rs, 'wrong_lock'), fmt_mean(rs, 'cult_bands'), fmt_mean(rs, 'hollow_share'), fmt_mean(rs, 'story_true')))
    print()

def rules(M, sig=0.3, secret=False, must=True, verbose=True):
    g = lambda arm: sel(M, sigma=sig, arm=arm, secret=secret, must=must)
    T, C, E, NM = g('tide'), g('contact'), g('empty'), g('tide_nomarks')
    out = {}
    for k in ('held90', 'bandfc'):
        out[k] = dict(tc=ratio_ci(col(T, k), col(C, k)), te=ratio_ci(col(T, k), col(E, k)), nm=ratio_ci(col(NM, k), col(T, k)),
                      T=np.mean(col(T, k)), C=np.mean(col(C, k)), E=np.mean(col(E, k)), NM=np.mean(col(NM, k)))
    o = out['held90']
    def passr(r, thr):
        return (r >= thr) if np.isfinite(r) else (r == np.inf)
    r1 = passr(o['tc'][0], 1.5) and passr(o['te'][0], 1.5)
    if o['T'] == 0: r1 = False
    r2 = o['C'] >= 0.8 * o['T']
    r3 = o['NM'] <= 0.75 * o['T']
    return out, r1, r2, r3

def secrecy(M):
    print('## Rule 4: secret minus open, M1 (tide cult)\n')
    print('| sigma | teaching | open M1 | secret M1 | difference [95%] | open M2 | secret M2 |')
    print('|---|---|---|---|---|---|---|')
    for sig in (0.1, 0.3, 0.6):
        for must in (True, False):
            o = sel(M, sigma=sig, arm='tide', secret=False, must=must); s = sel(M, sigma=sig, arm='tide', secret=True, must=must)
            a = np.array(col(s, 'held90')) - np.array(col(o, 'held90'))
            b = [a[rng.integers(0, len(a), len(a))].mean() for _ in range(2000)]
            print('| %s | %s | %.2f | %.2f | %+.2f [%+.2f, %+.2f] | %.3f | %.3f |' % (sig, 'must-learn' if must else 'interest-only',
                  np.mean(col(o, 'held90')), np.mean(col(s, 'held90')), a.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5),
                  np.mean(col(o, 'bandfc')), np.mean(col(s, 'bandfc'))))
    print()

def thresh(Th):
    if not Th: return
    print('## Threshold grid (open, must-learn, sigma 0.3; 40 worlds per cell)\n')
    print('| bands | contact x | none M1 | contact-only M1 | tide M1 | none M2 | contact-only M2 | tide M2 |')
    print('|---|---|---|---|---|---|---|---|')
    for B in (10, 20, 40, 80):
        for cm in (0.25, 1.0, 4.0):
            r = {a: sel(Th, B=B, contact_mult=cm, arm=a) for a in ('none', 'contact', 'tide')}
            print('| %d | %s | %s | %s | %s | %s | %s | %s |' % (B, cm, fmt_share(r['none']), fmt_share(r['contact']), fmt_share(r['tide']),
                  fmt_mean(r['none'], 'bandfc'), fmt_mean(r['contact'], 'bandfc'), fmt_mean(r['tide'], 'bandfc')))
    print()
    for a in ('none', 'contact', 'tide'):
        for cm in (0.25, 1.0, 4.0):
            hit = [B for B in (10, 20, 40, 80) if np.mean(col(sel(Th, B=B, contact_mult=cm, arm=a), 'held90') or [0]) >= 0.8]
            print('- %s, contact x%s: smallest band count with M1 >= 0.8: %s' % (a, cm, hit[0] if hit else 'none reached'))
        for B in (10, 20, 40, 80):
            hit = [cm for cm in (0.25, 1.0, 4.0) if np.mean(col(sel(Th, B=B, contact_mult=cm, arm=a), 'held90') or [0]) >= 0.8]
            print('- %s, %d bands: smallest contact multiplier with M1 >= 0.8: %s' % (a, B, hit[0] if hit else 'none reached'))
    print()

def robust(Rb):
    if not Rb: return
    print('## Robustness: number of distractor signs (open, must-learn, sigma 0.3; 40 worlds)\n')
    print('| N_D multiplier | arm | M1 | M2 | false-rule band-years | wrong lock-in |')
    print('|---|---|---|---|---|---|')
    for m in (0.25, 4):
        for a in ('none', 'contact', 'empty', 'tide'):
            rs = sel(Rb, nd_mult=m, arm=a)
            print('| x%s | %s | %s | %s | %s | %s |' % (m, a, fmt_share(rs), fmt_mean(rs, 'bandfc'), fmt_mean(rs, 'false_by'), fmt_share(rs, 'wrong_lock')))
    print()

if __name__ == '__main__':
    M = load('p19_main.jsonl'); Th = load('p19_thresh.jsonl'); Rb = load('p19_robust.jsonl')
    print('Runs loaded: main %d, thresh %d, robust %d\n' % (len(M), len(Th), len(Rb)))
    if M:
        out, r1, r2, r3 = rules(M)
        print('## Primary cell verdicts (open, must-learn, sigma 0.3)\n')
        for k in ('held90', 'bandfc'):
            o = out[k]
            print('- %s: tide %.3f, contact %.3f, empty %.3f, tide without marks %.3f' % (k, o['T'], o['C'], o['E'], o['NM']))
            print('  - tide/contact %s; tide/empty %s; nomarks/tide %s' % (fr(o['tc']), fr(o['te']), fr(o['nm'])))
        print('- Rule 1 (content, M1 ratios >= 1.5 vs both): %s' % ('PASS' if r1 else 'FAIL'))
        print('- Rule 2 (kill: contact >= 0.8 x tide): %s' % ('DECORATION' if r2 else 'not triggered'))
        print('- Rule 3 (marks: nomarks <= 0.75 x tide): %s\n' % ('PASS' if r3 else 'FAIL'))
        print('## Rules 1 to 3 in every cell\n')
        print('| sigma | switches | tide M1 | contact M1 | empty M1 | nomarks M1 | rule 1 | rule 2 | rule 3 | tide M2 | contact M2 | empty M2 | nomarks M2 |')
        print('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
        for sig in (0.1, 0.3, 0.6):
            for secret in (False, True):
                for must in (True, False):
                    out, a, b, c = rules(M, sig, secret, must)
                    o, q = out['held90'], out['bandfc']
                    print('| %s | %s, %s | %.2f | %.2f | %.2f | %.2f | %s | %s | %s | %.3f | %.3f | %.3f | %.3f |' % (sig, 'secret' if secret else 'open',
                          'must' if must else 'interest', o['T'], o['C'], o['E'], o['NM'], 'pass' if a else 'fail', 'decoration' if b else '-',
                          'pass' if c else 'fail', q['T'], q['C'], q['E'], q['NM']))
        print()
        secrecy(M)
        main_tables(M)
    thresh(Th); robust(Rb)
