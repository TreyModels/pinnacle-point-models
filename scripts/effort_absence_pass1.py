"""Effort-conditioned absence, pass 1. Numbers come from cases in
results/effort_absence/cases.json; each carries its source.

Volume cases (finds per m3): rate r ~ Gamma(k + 0.5, E1) (Jeffreys).
Finds in effort f*E2 are then negative binomial with size k + 0.5 and
p = E1 / (E1 + f*E2). We report P(X <= observed) for f = 1, 0.5, 0.25.

Fragment cases (engraved / total fragments): share q ~ Beta(k + .5, n - k + .5).
Engraved count in m fragments is beta-binomial. Report P(X <= observed).
"""
import json, math, sys

def lgamma(x): return math.lgamma(x)

def nb_cdf(x, size, p):
    # P(X <= x), X ~ NB(size, p): pmf = G(x+s)/(G(s) x!) p^s (1-p)^x
    return sum(math.exp(lgamma(j + size) - lgamma(size) - lgamma(j + 1)
                        + size * math.log(p) + j * math.log1p(-p)) for j in range(x + 1))

def bb_cdf(x, m, a, b):
    def lb(u, v): return lgamma(u) + lgamma(v) - lgamma(u + v)
    return sum(math.exp(lgamma(m + 1) - lgamma(j + 1) - lgamma(m - j + 1)
                        + lb(j + a, m - j + b) - lb(a, b)) for j in range(x + 1))

def vol_row(c):
    k, e1, e2, obs = c['k'], c['e1'], c['e2'], c['obs']
    ps = [nb_cdf(obs, k + 0.5, e1 / (e1 + f * e2)) for f in (1, 0.5, 0.25)]
    return k / e1 * e2, ps

def frag_row(c):
    k, n, m, obs = c['k'], c['n'], c['m'], c['obs']
    return k / n * m, bb_cdf(obs, m, k + 0.5, n - k + 0.5)

def threshold_volume(k, e1, f, alpha=0.05):
    # absent-layer volume at which P(0) falls to alpha
    return e1 * (alpha ** (-1 / (k + 0.5)) - 1) / f

if __name__ == '__main__':
    cases = json.load(open(sys.argv[1]))
    print('### Volume cases\n')
    print('| case | present: finds / m3 | test layer(s): m3 | observed | expected | P(<=obs), f=1 | f=0.5 | f=0.25 |')
    print('|---|---|---|---|---|---|---|---|')
    for c in cases['volume']:
        ex, ps = vol_row(c)
        print(f"| {c['name']} | {c['k']} / {c['e1']:g} | {c['e2']:g} | {c['obs']} | {ex:.1f} | "
              + ' | '.join(f'{p:.3f}' for p in ps) + ' |')
    print('\n### Volume a beadless layer would need for P(0) < 0.05\n')
    print('| rate source | m3 needed, f=1 | f=0.5 | f=0.25 |')
    print('|---|---|---|---|')
    for t in cases['threshold']:
        print(f"| {t['name']} | " + ' | '.join(f"{threshold_volume(t['k'], t['e1'], f):.2f}" for f in (1, 0.5, 0.25)) + ' |')
    print('\n### Fragment cases\n')
    print('| case | present: engraved / total | test unit: total | observed | expected | P(<=obs) |')
    print('|---|---|---|---|---|---|')
    for c in cases['fragment']:
        ex, p = frag_row(c)
        print(f"| {c['name']} | {c['k']} / {c['n']} | {c['m']} | {c['obs']} | {ex:.1f} | {p:.2g} |")
