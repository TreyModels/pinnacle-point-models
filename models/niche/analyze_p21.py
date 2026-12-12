"""P21 analysis: scores the pre-registered rules (docs/prereg/p21_niche.md) from results/p21/p21_worlds.jsonl.
Writes results/p21/tables.md and results/p21/summary.json.
Usage: python analyze_p21.py [IN.jsonl] [OUTDIR]"""
import sys, os, json, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p21

IN = sys.argv[1] if len(sys.argv) > 1 else 'results/p21/p21_worlds.jsonl'
OUT = sys.argv[2] if len(sys.argv) > 2 else 'results/p21'
ARMS = p21.ARMS
LS = (1, 3, 7, 14); MS = (64, 1024, 16384); GS = (0.0, 1.0, 3.0); SLOTS = ('priced', 'fixed')
CENS = 301
NB = 2000
rng = np.random.default_rng(12345)

rows = [json.loads(l) for l in open(IN)]
rows = [r for r in rows if 'error' not in r]
main = {}; qp = {}; long_ = {}
for r in rows:
    t = r['task']; k = t['kind']
    key = (t['arm'], t['slots'], t['L'], t['M'], t['G_meet'], t['seed'])
    if k == 'break': main[key] = r
    elif k == 'qpoint1': qp[key] = r
    else: long_[(t['arm'], t['slots'], t['seed'])] = r


def rel(r, f='relight'):
    v = r[f]; return CENS if v is None else v


def cell(D, sl, L, M, G, arms=ARMS):
    """Seeds complete for all given arms in a cell; returns dict arm -> list of rows in seed order."""
    seeds = None
    for a in arms:
        s = {k[5] for k in D if k[:5] == (a, sl, L, M, G)}
        seeds = s if seeds is None else seeds & s
    seeds = sorted(seeds or [])
    return seeds, {a: [D[(a, sl, L, M, G, s)] for s in seeds] for a in arms}


def boot_ratio(x, y, stat):
    """Paired bootstrap 95% interval of stat(x)/stat(y) over seeds."""
    x = np.asarray(x, float); y = np.asarray(y, float); n = len(x)
    if n == 0: return (np.nan, np.nan, np.nan)
    f = np.median if stat == 'median' else np.mean
    den = f(y); pt = f(x) / den if den else np.inf
    idx = rng.integers(0, n, (NB, n))
    num = f(x[idx], axis=1); dd = f(y[idx], axis=1)
    with np.errstate(divide='ignore', invalid='ignore'):
        rr = np.where(dd > 0, num / np.where(dd > 0, dd, 1), np.inf)
    return (float(pt), float(np.percentile(rr, 2.5)), float(np.percentile(rr, 97.5)))


def wilson(k, n, z=1.96):
    if n == 0: return (np.nan, np.nan)
    p = k / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def realistic(M, G): return M in (64, 1024) and G in (0.0, 1.0)


cells = {}
for sl in SLOTS:
    for L in LS:
        for M in MS:
            for G in GS:
                seeds, A = cell(main, sl, L, M, G)
                if not seeds: continue
                R = {a: np.array([rel(r) for r in A[a]], float) for a in ARMS}
                SH = {a: np.array([r['shared_ss'] for r in A[a]], float) for a in ARMS}
                FO = {a: np.array([r['food_ss'] for r in A[a]], float) for a in ARMS}
                c = dict(n=len(seeds),
                         med={a: float(np.median(R[a])) for a in ARMS},
                         cens={a: int((R[a] >= CENS).sum()) for a in ARMS},
                         sh={a: float(SH[a].mean()) for a in ARMS},
                         fo={a: float(FO[a].mean()) for a in ARMS},
                         first={a: float(np.median([CENS if r['t_first'] is None else r['t_first'] for r in A[a]])) for a in ARMS},
                         free_ret={a: float(np.mean([r['free_ret'] for r in A[a]])) for a in ARMS},
                         free_break={a: float(np.mean([r['free_break'] for r in A[a]])) for a in ARMS},
                         lit_pre={a: float(np.mean([r['lit_pre'] for r in A[a]])) for a in ARMS})
                c['r_trace'] = boot_ratio(R['trace'], R['baseline'], 'median')
                c['r_decoy'] = boot_ratio(R['decoy'], R['baseline'], 'median')
                c['r_place'] = boot_ratio(R['place'], R['baseline'], 'median')
                c['r_lore'] = boot_ratio(R['lore'], R['baseline'], 'median')
                c['r_trace_decoy'] = boot_ratio(R['trace'], R['decoy'], 'median')
                c['r_lore_trace'] = boot_ratio(R['lore'], R['trace'], 'median')
                c['r_lore_place'] = boot_ratio(R['lore'], R['place'], 'median')
                c['s_moon'] = boot_ratio(SH['moon'], SH['baseline'], 'mean')
                c['s_scr'] = boot_ratio(SH['scrambled'], SH['baseline'], 'mean')
                c['f_moon'] = boot_ratio(FO['moon'], FO['baseline'], 'mean')
                # rules
                c['rule1'] = c['r_trace'][0] <= 0.5 and c['r_decoy'][0] > 0.5
                c['rule2_nofaster'] = c['r_trace_decoy'][2] >= 1.0   # upper 95% bound reaches 1: not shown faster
                c['rule3'] = c['s_moon'][0] >= 2 and c['s_scr'][0] < 2
                best_rel = min(c['med'].values()); best_sh = max(c['sh'].values()); best_fo = max(c['fo'].values())
                c['within25'] = dict(rel=c['med']['baseline'] <= 1.25 * best_rel,
                                     sh=c['sh']['baseline'] >= best_sh / 1.25,
                                     fo=c['fo']['baseline'] >= best_fo / 1.25 if best_fo > 0 else True)
                c['best_rel_arm'] = min(c['med'], key=c['med'].get)
                c['best_sh_arm'] = max(c['sh'], key=c['sh'].get); c['best_fo_arm'] = max(c['fo'], key=c['fo'].get)
                c['rule4_cell'] = all(c['within25'].values())
                c['reverse'] = c['r_lore_trace'][0] < 1 and c['r_lore_trace'][2] < 1
                c['realistic'] = realistic(M, G)
                cells[(sl, L, M, G)] = c

MAINC = ('priced', 3, 1024, 1.0)
out = []
P = lambda s='': out.append(s)
f2 = lambda x: '%.2f' % x if x == x and x != np.inf else ('inf' if x == np.inf else 'nan')
ci = lambda t: '%s (%s-%s)' % (f2(t[0]), f2(t[1]), f2(t[2]))

P('# P21 tables (made by models/niche/analyze_p21.py)')
P()
ns = sorted({c['n'] for c in cells.values()})
P('Worlds: %d main, %d sensitivity, %d dig runs. Seeds per cell: %s. Relighting censored at 300 years (counted as 301).'
  % (len(main), len(qp), len(long_), ns))
P()
# ---- main cell
c = cells.get(MAINC)
if c:
    P('## Main cell (priced slots, L = 3, M = 1,024, G_meet = 1), n = %d' % c['n'])
    P()
    P('| arm | median relight (years) | censored | median first discovery | shared days/yr | food/person/yr | free slots after return | free slots in break |')
    P('|---|---|---|---|---|---|---|---|')
    for a in ARMS:
        P('| %s | %.1f | %d | %.1f | %.1f | %.1f | %.2f | %.2f |' % (a, c['med'][a], c['cens'][a], c['first'][a], c['sh'][a], c['fo'][a], c['free_ret'][a], c['free_break'][a]))
    P()
    P('Ratios (95%% paired bootstrap): trace/baseline relight %s; decoy/baseline %s; place/baseline %s; lore/baseline %s; trace/decoy %s; moon/baseline shared days %s; scrambled/baseline %s.'
      % (ci(c['r_trace']), ci(c['r_decoy']), ci(c['r_place']), ci(c['r_lore']), ci(c['r_trace_decoy']), ci(c['s_moon']), ci(c['s_scr'])))
    P()

# ---- rule counts
def count(rule, sel):
    ks = [k for k, c in cells.items() if sel(k, c)]
    return sum(1 for k in ks if rule(cells[k])), len(ks)
P('## Rules: cells where each holds')
P()
P('| rule | realistic cells | high cells | main cell |')
P('|---|---|---|---|')
R_ = [('1. trace <= half baseline and decoy not', lambda c: c['rule1']),
      ('2. trace no faster than decoy (CI of ratio reaches 1)', lambda c: c['rule2_nofaster']),
      ('3. moon >= 2x shared days and scrambled not', lambda c: c['rule3']),
      ('4. baseline within 25% of best arm on all three outcomes', lambda c: c['rule4_cell']),
      ('reverse: lore faster than trace (CI below 1)', lambda c: c['reverse'])]
summ = {}
for name, f in R_:
    a = count(f, lambda k, c: c['realistic']); b = count(f, lambda k, c: not c['realistic'])
    m = f(cells[MAINC]) if MAINC in cells else None
    P('| %s | %d of %d | %d of %d | %s |' % (name, a[0], a[1], b[0], b[1], m)); summ[name] = dict(realistic=a, high=b, main=m)
P()
rv = count(lambda c: c['reverse'], lambda k, c: k[0] == 'priced' and k[2] == 16384)
rvp = count(lambda c: c['r_lore_place'][0] < 1 and c['r_lore_place'][2] < 1, lambda k, c: k[0] == 'priced' and k[2] == 16384)
P('Reverse check as pre-registered (priced slots, M = 16,384): lore faster than trace in %d of %d cells; lore faster than place marks in %d of %d.' % (rv + rvp))
summ['reverse_check'] = dict(vs_trace=rv, vs_place=rvp)
rvf = count(lambda c: c['reverse'], lambda k, c: k[0] == 'fixed' and k[2] == 16384)
P()
P('Post hoc (not pre-registered): the same check with fixed slots: lore faster than trace in %d of %d cells.' % rvf)
summ['posthoc_reverse_fixed'] = rvf
import collections
P()
for nm, key in (('relight', 'best_rel_arm'), ('shared days', 'best_sh_arm'), ('food', 'best_fo_arm')):
    cc = collections.Counter(c[key] for c in cells.values() if c['realistic'])
    P('Best arm on %s across the 32 realistic cells (ties go to the first arm listed): %s.' % (nm, ', '.join('%s %d' % kv for kv in cc.most_common())))
r4 = [k for k, c in cells.items() if c['realistic'] and not c['rule4_cell']]
P()
P('Rule 4 fails in %d realistic cells. Which outcome breaks it (count of realistic cells where baseline is NOT within 25%%): relight %d, shared days %d, food %d.'
  % (len(r4), sum(1 for k in r4 if not cells[k]['within25']['rel']), sum(1 for k in r4 if not cells[k]['within25']['sh']),
     sum(1 for k in r4 if not cells[k]['within25']['fo'])))
P()
# ---- relight table
for sl in SLOTS:
    P('## Median relighting time after a 100-year break, %s slots (years; G_meet = 1)' % sl)
    P()
    P('| L | M | ' + ' | '.join(ARMS) + ' | trace/base | decoy/base | lore/base |')
    P('|---|---|' + '---|' * (len(ARMS) + 3))
    for L in LS:
        for M in MS:
            c = cells.get((sl, L, M, 1.0))
            if not c: continue
            P('| %d | %d | ' % (L, M) + ' | '.join('%.0f%s' % (c['med'][a], '*' if c['cens'][a] > c['n'] / 2 else '') for a in ARMS)
              + ' | %s | %s | %s |' % (ci(c['r_trace']), ci(c['r_decoy']), ci(c['r_lore'])))
    P()
P('`*`: more than half the worlds censored at 300 years.')
P()
# ---- G effect on relight (summary over G)
P('## Rule 1 by meeting gain and search difficulty (cells passing, out of 8 = 4 lead times x 2 slot modes)')
P()
P('| M | G 0 | G 1 | G 3 |'); P('|---|---|---|---|')
for M in MS:
    P('| %d | ' % M + ' | '.join('%d' % sum(1 for sl in SLOTS for L in LS if cells.get((sl, L, M, G), {}).get('rule1')) for G in GS) + ' |')
P()
# ---- shared days
P('## Shared-presence days a year (years 200-399), priced slots')
P()
P('| L | G | M | baseline | moon | scrambled | trace | moon/base | scrambled/base |')
P('|---|---|---|---|---|---|---|---|---|')
for L in LS:
    for G in GS:
        for M in (1024,):
            c = cells.get(('priced', L, M, G))
            if not c: continue
            P('| %d | %g | %d | %.1f | %.1f | %.1f | %.1f | %s | %s |' % (L, G, M, c['sh']['baseline'], c['sh']['moon'], c['sh']['scrambled'], c['sh']['trace'], ci(c['s_moon']), ci(c['s_scr'])))
P()
mx = max(cells.values(), key=lambda c: c['s_moon'][0])
P('Largest moon/baseline shared-days ratio in any cell: %s.' % ci(mx['s_moon']))
P()
# ---- food
P('## Food per person per year (inland days, years 200-399), priced slots, M = 1,024')
P()
P('| L | G | ' + ' | '.join(ARMS) + ' | best arm |'); P('|---|---|' + '---|' * (len(ARMS) + 1))
for L in LS:
    for G in GS:
        c = cells.get(('priced', L, 1024, G))
        if not c: continue
        P('| %d | %g | ' % (L, G) + ' | '.join('%.1f' % c['fo'][a] for a in ARMS) + ' | %s |' % c['best_fo_arm'])
P()
# ---- diagnostics: free slots and lore survival
P('## Attention and lore survival (L = 3, G_meet = 1)')
P()
P('| slots | M | lore free slots before break | lore free slots in break | baseline free in break | lore tide stories alive at return (mean) | lore median relight | baseline median relight |')
P('|---|---|---|---|---|---|---|---|')
for sl in SLOTS:
    for M in MS:
        seeds, A = cell(main, sl, 3, M, 1.0)
        if not seeds: continue
        lo = A['lore']; ba = A['baseline']
        P('| %s | %d | %.2f | %.2f | %.2f | %.0f | %.0f | %.0f |' % (sl, M, np.mean([r['free_ss'] for r in lo]), np.mean([r['free_break'] for r in lo]),
          np.mean([r['free_break'] for r in ba]), np.mean([r['tstory_ret'] for r in lo]), np.median([rel(r) for r in lo]), np.median([rel(r) for r in ba])))
P()
# ---- sensitivity q_point = 1
P('## Sensitivity: q_point = 1 (every search follows a story or mark if one exists), L = 3, G_meet = 1')
P()
P('| slots | M | n | ' + ' | '.join(('baseline', 'lore', 'trace', 'decoy', 'place')) + ' | worlds lit before break (trace, decoy) |')
P('|---|---|---|' + '---|' * 6)
qarms = ('baseline', 'lore', 'trace', 'decoy', 'place')
for sl in SLOTS:
    for M in MS:
        seeds, A = cell(qp, sl, 3, M, 1.0, qarms)
        if not seeds: continue
        P('| %s | %d | %d | ' % (sl, M, len(seeds)) + ' | '.join('%.0f' % np.median([rel(r) for r in A[a]]) for a in qarms)
          + ' | %d, %d |' % (sum(r['lit_pre'] for r in A['trace']), sum(r['lit_pre'] for r in A['decoy'])))
P()


# ---- dig filter
def unrle(x): return np.concatenate([np.full(k, v, np.int8) for v, k in x])
P('## Dig filter (20,000-year histories, L = 3, M = 1,024, G_meet = 1)')
P()
dig = {}
drng = np.random.default_rng(777)
for (a, sl, s), r in long_.items():
    need = unrle(r['need']); prac = unrle(r['prac'])
    for nl in (10, 30, 100):
        res = [p21.dig(prac, need, nl, drng) for _ in range(500)]
        dig[(a, sl, s, nl)] = (np.array([x[0] for x in res]), np.array([x[1] for x in res]), float(prac[need == 1].mean()))
lseeds = sorted({k[2] for k in long_})
if dig:
    P('| slots | layers | arm | n | share of shore years with the practice | P(at least one 5,000+ yr gap) | mean share of layers holding it | power to tell from baseline (10 sites, share) | power (gap count) |')
    P('|---|---|---|---|---|---|---|---|---|')
    for sl in SLOTS:
        for nl in (10, 30, 100):
            base = [dig[k] for k in sorted(dig) if k[0] == 'baseline' and k[1] == sl and k[3] == nl]
            for a in ARMS:
                D = [dig[k] for k in sorted(dig) if k[0] == a and k[1] == sl and k[3] == nl]
                if not D: continue
                pg = np.mean([np.mean(d[0] > 0) for d in D]); sh = np.mean([d[1].mean() for d in D]); tru = np.mean([d[2] for d in D])
                pw = pwg = np.nan
                if a != 'baseline' and base:
                    hits = hg = 0
                    for _ in range(1000):
                        x = np.array([d[1][drng.integers(500)] for d in D]); yb = np.array([d[1][drng.integers(500)] for d in base])
                        xg = np.array([d[0][drng.integers(500)] for d in D]); yg = np.array([d[0][drng.integers(500)] for d in base])
                        for u, v, which in ((x, yb, 0), (xg, yg, 1)):
                            se = math.sqrt(u.var(ddof=1) / len(u) + v.var(ddof=1) / len(v))
                            if se == 0: sig = u.mean() != v.mean()
                            else: sig = abs(u.mean() - v.mean()) / se > 2.1   # t at about 18 df, two-sided 0.05
                            if which == 0: hits += sig
                            else: hg += sig
                    pw = hits / 1000; pwg = hg / 1000
                P('| %s | %d | %s | %d | %.3f | %.2f | %.3f | %s | %s |' % (sl, nl, a, len(D), tru, pg, sh, f2(pw), f2(pwg)))
    P()

open(os.path.join(OUT, 'tables.md'), 'w').write('\n'.join(out) + '\n')


def js(c):
    return {k: (v if not isinstance(v, (np.bool_,)) else bool(v)) for k, v in c.items()}
json.dump(dict(rules=summ, cells={'|'.join(map(str, k)): js(c) for k, c in cells.items()}), open(os.path.join(OUT, 'summary.json'), 'w'),
          default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))
print('\n'.join(out))
