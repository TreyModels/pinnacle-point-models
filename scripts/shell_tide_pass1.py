"""Shell-tide pass 1: low-shore-only share of MNI per layer, scored with the
coding rule frozen in results/shell_tide/shore_levels_frozen.md.
Counts: results/shell_tide/counts.json (each layer carries its source).
Intervals: Jeffreys 95% (Beta(k+.5, n-k+.5)), Monte Carlo.
MNI are not independent draws (clustered collecting), so intervals are too narrow.
"""
import json, random, sys
random.seed(1)
STRICT = {"Turbo sarmaticus", "Scutellastra cochlear", "Scutellastra argenvillei",
          "Haliotis midae", "Dinoplax gigas", "Parechinus angulosus", "Nucella squamosa"}
BROAD_ADD = {"Scutellastra tabularis", "Scutellastra barbara", "Cymbula miniata",
             "Cymbula compressa", "Oxystele sinensis", "Haliotis spadicea", "Fissurella",
             "Striostrea margaritacea", "Argobuccinum pustulosum"}

def jeffreys(k, n, draws=200000):
    xs = sorted(random.betavariate(k + .5, n - k + .5) for _ in range(draws))
    return xs[int(.025 * draws)], xs[int(.975 * draws)]

def score(taxa, low):
    n = sum(taxa.values())
    k = sum(v for t, v in taxa.items() if t in low)
    return k, n

if __name__ == '__main__':
    d = json.load(open(sys.argv[1]))
    print('| site | layer | age (ka) | coast distance | low-only MNI (strict) / total | share | 95% interval | broad share | broad + Choromytilus |')
    print('|---|---|---|---|---|---|---|---|---|')
    for L in d['layers']:
        k, n = score(L['taxa'], STRICT)
        lo, hi = jeffreys(k, n)
        kb, _ = score(L['taxa'], STRICT | BROAD_ADD)
        kc, _ = score(L['taxa'], STRICT | BROAD_ADD | {"Choromytilus meridionalis"})
        print(f"| {L['site']} | {L['layer']} | {L['age']} | {L['coast']} | {k} / {n} | {k/n:.1%} | {lo:.1%} to {hi:.1%} | {kb/n:.1%} | {kc/n:.1%} |")
