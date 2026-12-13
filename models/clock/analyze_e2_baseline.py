"""Analyse run_e2_baseline.py output. Usage: python analyze_e2_baseline.py <runs.jsonl> <p19_thresh.jsonl>"""
import sys, json, numpy as np
rng = np.random.default_rng(11)
R = [json.loads(l) for l in open(sys.argv[1])]
P = [json.loads(l) for l in open(sys.argv[2])]
TS = [15, 30, 60, 120, 240, 480, 960, 1920]
def sel(**kw): return {r['seed']: r for r in R if all(r[k] == v for k, v in kw.items())}
def ci(x, n=2000):
    x = np.asarray(x, float); idx = rng.integers(0, len(x), (n, len(x))); v = x[idx].mean(1)
    return x.mean(), np.percentile(v, 2.5), np.percentile(v, 97.5)
def rci(a, b, n=2000):
    a, b = np.asarray(a, float), np.asarray(b, float); idx = rng.integers(0, len(a), (n, len(a)))
    v = a[idx].mean(1) / b[idx].mean(1); return a.mean() / b.mean(), np.percentile(v, 2.5), np.percentile(v, 97.5)
f = lambda t, p=2: '%.*f [%.*f, %.*f]' % (p, t[0], p, t[1], p, t[2])
out = []
p19 = sel(regime='p19'); pt = {r['seed']: r['held90'] for r in P if r['arm'] == 'none' and r['B'] == 10 and r['contact_mult'] == 0.25}
common = sorted(set(p19) & set(pt))
same = sum(p19[s]['held90'] == pt[s] for s in common)
out.append('P19 code path (sched=None) vs stored P19 thresh results, seeds 1-%d: identical on %d of %d seeds.' % (max(common), same, len(common)))
out.append('M1 (no clock, P19 path): seeds 1-40: %.3f; seeds 1-24: %.3f; all %d seeds: %s' % (
    np.mean([p19[s]['held90'] for s in common]), np.mean([p19[s]['held90'] for s in range(1, 25)]), len(p19), f(ci([p19[s]['held90'] for s in sorted(p19)]), 3)))
nn = sel(regime='none', T=60)
out.append('M1 (E2 no-clock arm, no buffer): seeds 1-24: %.3f; all %d seeds: %s' % (np.mean([nn[s]['held90'] for s in range(1, 25)]), len(nn), f(ci([nn[s]['held90'] for s in sorted(nn)]), 3)))
out.append('')
out.append('| T | enc_rv none | local | moon | moon / local enc [95%] | M1 none | M1 local | M1 moon | M1 moon - local [95%] | M2 none | M2 local | M2 moon | M2 moon - local [95%] |')
out.append('|---|---|---|---|---|---|---|---|---|---|---|---|---|')
for T in TS:
    n, l, m = sel(regime='none', T=T), sel(regime='local', T=T), sel(regime='moon', T=T)
    s = sorted(set(n) & set(l) & set(m)); g = lambda d, k: np.array([d[i][k] for i in s])
    out.append('| %d | %.3f | %.3f | %.3f | %s | %.2f | %.2f | %.2f | %s | %.2f | %.2f | %.2f | %s |' % (
        T, g(n, 'enc_rv').mean(), g(l, 'enc_rv').mean(), g(m, 'enc_rv').mean(), f(rci(g(m, 'enc_rv'), g(l, 'enc_rv'))),
        g(n, 'held90').mean(), g(l, 'held90').mean(), g(m, 'held90').mean(), f(ci(g(m, 'held90') - g(l, 'held90'))),
        g(n, 'bandfc').mean(), g(l, 'bandfc').mean(), g(m, 'bandfc').mean(), f(ci(g(m, 'bandfc') - g(l, 'bandfc')))))
print('\n'.join(out))
