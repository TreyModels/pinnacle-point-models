"""Effort-conditioned absence: chance of zero finds in an excavated unit,
given the find rate seen where the trait is present.

Model. Finds are Poisson in effort E (m3 of sediment, or number of lithics).
Rate r is learned from the 'present' units: k finds in effort E1.
With a Jeffreys prior, r ~ Gamma(k + 0.5, E1).
The chance of zero finds in effort E2 is then the negative-binomial
predictive P0 = (E1 / (E1 + E2)) ** (k + 0.5).
We also report the plug-in Poisson value exp(-k/E1 * E2).
A preservation factor f (0..1) scales effort in the absent unit: E2 -> f*E2.
P0 small (below 0.05 at f = 0.5) means the gap is unlikely to be chance.
Usage: edit CASES below; every number must come from a cited table.
"""
import math, json, sys

def p_zero(k, e1, e2, f=1.0):
    e2 = e2 * f
    pred = (e1 / (e1 + e2)) ** (k + 0.5)
    plug = math.exp(-(k / e1) * e2) if e1 > 0 else float('nan')
    return pred, plug

def expected_absent_finds(k, e1, e2):
    return k / e1 * e2

if __name__ == '__main__':
    cases = json.load(open(sys.argv[1]))
    print('| case | effort unit | present: finds / effort | absent: effort | expected finds | P(0), f=1 | P(0), f=0.5 | P(0), f=0.25 |')
    print('|---|---|---|---|---|---|---|---|')
    for c in cases:
        k, e1, e2 = c['k'], c['e1'], c['e2']
        row = [p_zero(k, e1, e2, f)[0] for f in (1, 0.5, 0.25)]
        print(f"| {c['name']} | {c['unit']} | {k} / {e1:g} | {e2:g} | {expected_absent_finds(k,e1,e2):.1f} | "
              + ' | '.join(f'{p:.2g}' for p in row) + ' |')
