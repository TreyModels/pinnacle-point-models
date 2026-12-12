"""P21b analysis (docs/prereg/p21b_marks.md). Usage: python analyze_p21b.py [IN] [BASE] [OUTDIR]"""
import sys, os, json
import numpy as np
IN = sys.argv[1] if len(sys.argv) > 1 else 'results/p21b/p21b_worlds.jsonl'
BASE = sys.argv[2] if len(sys.argv) > 2 else 'results/p21/p21_worlds.jsonl'
OUT = sys.argv[3] if len(sys.argv) > 3 else 'results/p21b'
CENS = 301; NB = 2000
rng = np.random.default_rng(12345)
rel = lambda r: CENS if r['relight'] is None else r['relight']

base = {}
for l in open(BASE):
    d = json.loads(l); t = d['task']
    if 'error' in d or t['kind'] != 'break' or t['arm'] != 'baseline' or t['slots'] != 'priced' or t['L'] != 3 or t['G_meet'] != 1.0: continue
    base[(t['M'], t['seed'])] = d
W = {}
for l in open(IN):
    d = json.loads(l)
    if 'error' in d: continue
    t = d['task']; W[(t['M'], t['q_name'], t['mark_noise'], t['q_point'], t['seed'])] = d
cellkeys = sorted({k[:4] for k in W})
QS = sorted({k[1] for k in cellkeys})


def boot(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float); n = len(x)
    pt = np.median(x) / np.median(y)
    idx = rng.integers(0, n, (NB, n)); num = np.median(x[idx], 1); den = np.median(y[idx], 1)
    rr = num / den
    return pt, float(np.percentile(rr, 2.5)), float(np.percentile(rr, 97.5))


C = {}
for ck in cellkeys:
    M = ck[0]
    seeds = [s for s in range(1, 26) if (*ck, s) in W and (M, s) in base]
    if len(seeds) < 25: continue
    x = [rel(W[(*ck, s)]) for s in seeds]; y = [rel(base[(M, s)]) for s in seeds]
    pt, lo, hi = boot(x, y)
    C[ck] = dict(n=len(seeds), med=float(np.median(x)), bmed=float(np.median(y)), ratio=pt, lo=lo, hi=hi,
                 never=float(np.mean([v == CENS for v in x])), nolit=float(np.mean([not W[(*ck, s)]['lit_pre'] for s in seeds])),
                 bnever=float(np.mean([v == CENS for v in y])), bnolit=float(np.mean([not base[(M, s)]['lit_pre'] for s in seeds])))


def column(M, nz, pt):
    """Cells of a (M, noise, pointer) column over q. q = 0 is shared by all columns of an M (noise and pointer do not act)."""
    out = {}
    for q in QS:
        k = (M, q, 0.0, 0.5) if q == 0 else (M, q, nz, pt)
        if k in C: out[q] = C[k]
    return out


def qstar(col):
    qs = sorted(col)
    for i, q in enumerate(qs):
        if all(col[r]['hi'] < 0.5 for r in qs[i:]): return q
    return None


def fmt(v): return 'none' if v is None else ('%g' % v)


L = []; P = L.append
S = {}
P('# P21b tables (made by analyze_p21b.py)\n')
P('Ratio = median relight(trace) / median relight(baseline), paired bootstrap 95%% interval over %d seeds; baseline from P21.\n' % 25)
# q* table
for M in (1024, 16384, 64):
    pts = (0.25, 0.5, 0.75, 1.0) if M != 64 else (0.5,)
    nzs = (0.0, 0.1, 0.2, 0.35, 0.5) if M != 64 else (0.0, 0.2)
    P('\n## q* by noise (rows) and pointer use (columns), M = %d\n' % M)
    P('| noise | ' + ' | '.join('pointer %g' % p for p in pts) + ' |'); P('|---|' + '---|' * len(pts))
    for nz in nzs:
        row = []
        for p in pts:
            col = column(M, nz, p); q = qstar(col); row.append(fmt(q)); S['qstar_M%d_n%g_p%g' % (M, nz, p)] = q
        P('| %g | ' % nz + ' | '.join(row) + ' |')
    # place-only first column
    k0 = (M, 0.0, 0.0, 0.5)
    if k0 in C: P('\nq = 0 (all marks say "ate here"): ratio %.2f (%.2f-%.2f), median %g vs baseline %g.' % (C[k0]['ratio'], C[k0]['lo'], C[k0]['hi'], C[k0]['med'], C[k0]['bmed']))
# main cell dose curve
P('\n## Main cell dose curve (M = 1,024, pointer 0.5): ratio (95% interval), median relight years, share never relit\n')
nzs = (0.0, 0.1, 0.2, 0.35, 0.5)
P('| q | ' + ' | '.join('noise %g' % n for n in nzs) + ' |'); P('|---|' + '---|' * len(nzs))
for q in QS:
    row = []
    for nz in nzs:
        k = (1024, q, 0.0, 0.5) if q == 0 else (1024, q, nz, 0.5); c = C.get(k)
        row.append('n/a' if not c else '%.2f (%.2f-%.2f) med %g never %.2f' % (c['ratio'], c['lo'], c['hi'], c['med'], c['never']))
    P('| %g | ' % q + ' | '.join(row) + ' |')
c = C[(1024, 1.0, 0.0, 0.5)]; P('\nBaseline at M = 1,024: median relight %g, share never relit %.2f, share not lit before break %.2f.' % (c['bmed'], c['bnever'], c['bnolit']))
# headline
heads = [qstar(column(1024, nz, 0.5)) for nz in (0.0, 0.1, 0.2)]
S['headline_by_noise'] = heads
if any(h is None for h in heads): head = None
else: head = max(heads)
S['headline_qstar'] = head
if head is None or head >= 0.75: verdict = 'fragile'
elif head <= 0.25: verdict = 'robust'
else: verdict = 'in between'
S['verdict'] = verdict
P('\n## Verdict\n\nq* at noise 0, 0.1, 0.2 (M = 1,024, pointer 0.5): %s. Headline q* = %s. **Verdict: %s.**' % (', '.join(fmt(h) for h in heads), fmt(head), verdict))
# worse than baseline
P('\n## Cells where marks are worse than baseline (lower 95%% limit of ratio above 1)\n')
worse = [(k, c) for k, c in C.items() if c['lo'] > 1.0]
S['n_cells'] = len(C); S['n_worse'] = len(worse)
P('%d of %d cells.\n' % (len(worse), len(C)))
if worse:
    P('| M | q | noise | pointer | ratio (95%) | trace median | baseline median | trace never relit | baseline never relit |'); P('|---|---|---|---|---|---|---|---|---|')
    for k, c in sorted(worse): P('| %d | %g | %g | %g | %.2f (%.2f-%.2f) | %g | %g | %.2f | %.2f |' % (k[0], k[1], k[2], k[3], c['ratio'], c['lo'], c['hi'], c['med'], c['bmed'], c['never'], c['bnever']))
P('\nCells where the point ratio is above 1 (any interval): %d.' % sum(c['ratio'] > 1 for c in C.values()))
# pointer table at main noise
P('\n## Pointer use and false marks: ratio at q = 1 and q = 0.5, by noise and pointer (M = 1,024 and 16,384)\n')
for M in (1024, 16384):
    for q in (0.5, 1.0):
        P('\nM = %d, q = %g\n' % (M, q)); P('| noise | ' + ' | '.join('pointer %g' % p for p in (0.25, 0.5, 0.75, 1.0)) + ' |'); P('|---|---|---|---|---|')
        for nz in nzs:
            row = []
            for p in (0.25, 0.5, 0.75, 1.0):
                c = C.get((M, q, nz, p)); row.append('n/a' if not c else '%.2f (%.2f-%.2f) never %.2f' % (c['ratio'], c['lo'], c['hi'], c['never']))
            P('| %g | ' % nz + ' | '.join(row) + ' |')
open(os.path.join(OUT, 'tables.md'), 'w').write('\n'.join(L) + '\n')
json.dump(dict(summary=S, cells={'|'.join(map(str, k)): v for k, v in C.items()}), open(os.path.join(OUT, 'summary.json'), 'w'), indent=1)
print('\n'.join(L[-40:]) if False else 'cells', len(C), 'verdict', verdict, 'headline', head)
