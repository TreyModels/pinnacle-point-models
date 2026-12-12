"""Shell-tide pass 1 and effort-conditioned absence.

Reads the CSVs in results/shell_tide and results/effort_absence, prints the
numbers used in RESULTS_shell_tide_pass1.md and RESULTS_effort_absence.md,
and writes them to results/*/pass1_numbers.json. Pure Python, no packages.
"""
import csv, json, math, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ST = os.path.join(ROOT, "results", "shell_tide")
EA = os.path.join(ROOT, "results", "effort_absence")


def wilson(k, n, z=1.96):
    if n == 0:
        return (float("nan"),) * 3
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)


# ---------------- Task 1: low-shore shares ----------------
levels = {r["taxon"]: r for r in csv.DictReader(open(os.path.join(ST, "shore_levels.csv")))}
rows = list(csv.DictReader(open(os.path.join(ST, "layer_counts.csv"))))
layers = {}
for r in rows:
    key = (r["site"], r["layer"])
    lv = levels[r["taxon"]]
    d = layers.setdefault(key, {"den": 0, "strict": 0, "broad": 0, "turbo": 0, "sandy": 0})
    m = int(r["mni"])
    if lv["class_primary"] == "SANDY":
        d["sandy"] += m
        continue
    d["den"] += m
    d["strict"] += m * int(lv["in_strict"])
    d["broad"] += m * int(lv["in_broad"])
    if r["taxon"] == "Turbo sarmaticus":
        d["turbo"] += m

out1 = {}
print("TASK 1: low-shore share by layer (MNI; Wilson 95% interval)")
for (site, layer), d in layers.items():
    s = wilson(d["strict"], d["den"])
    b = wilson(d["broad"], d["den"])
    nt = wilson(d["strict"] - d["turbo"], d["den"] - d["turbo"])
    out1[f"{site} {layer}"] = {
        "rocky_mni": d["den"], "sandy_mni_excluded": d["sandy"],
        "strict": [d["strict"], *s], "broad": [d["broad"], *b],
        "strict_no_turbo": [d["strict"] - d["turbo"], *nt],
    }
    print(f"  {site} {layer}: n={d['den']}  strict {d['strict']} = {s[0]:.1%} [{s[1]:.1%}, {s[2]:.1%}]"
          f"  broad {b[0]:.1%} [{b[1]:.1%}, {b[2]:.1%}]  strict w/o Turbo {nt[0]:.1%} [{nt[1]:.1%}, {nt[2]:.1%}]")
print("  Layers with both counts and a numeric coast distance: 0. Regression on distance not possible.")

# ---------------- Task 2: effort-conditioned absence ----------------
def p_zero_gamma(k_obs, e_obs, e_new):
    """Posterior predictive P(0 finds in effort e_new), rate ~ Gamma(k+0.5, e_obs) (Jeffreys)."""
    a, b = k_obs + 0.5, e_obs
    return (b / (b + e_new)) ** a


def breakeven_volume(k_obs, e_obs, alpha=0.05):
    a, b = k_obs + 0.5, e_obs
    return b * (alpha ** (-1 / a) - 1)


def lbeta(a, b):
    return math.lgamma(a) + math.lgamma(b) - math.lgamma(a + b)


def betabinom_cdf(x, n, a, b):
    """P(X <= x) for X ~ BetaBinomial(n, a, b)."""
    tot = 0.0
    for k in range(0, x + 1):
        tot += math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                        + lbeta(k + a, n - k + b) - lbeta(a, b))
    return tot


def p_at_most(x_new, n_new, k_ref, n_ref):
    """P(<= x_new engraved among n_new fragments) if the rate equals the reference
    unit's rate, with Jeffreys Beta(k+0.5, n-k+0.5) uncertainty on that rate."""
    return betabinom_cdf(x_new, n_new, k_ref + 0.5, n_ref - k_ref + 0.5)


out2 = {}
print("\nTASK 2a: Panga ya Saidi, zero finds in Layers 17-19 (volume not published)")
refs = {
    "beads, Layers 15-16 rate (1 in 1.29 m3)": (1, 0.79 + 0.5),
    "beads, Layers 8-11 rate (48 in 7.77 m3)": (48, 1.38 + 2.03 + 2.3 + 2.06),
    "any marine shell, Layers 15-16 rate (4 NISP in 1.29 m3)": (4, 0.79 + 0.5),
}
for name, (k, e) in refs.items():
    be = breakeven_volume(k, e)
    pz = {v: p_zero_gamma(k, e, v) for v in (0.5, 1.0, 2.0, 4.0)}
    out2[name] = {"k": k, "m3": e, "rate_per_m3": k / e, "breakeven_m3_p05": be,
                  "p_zero_at_m3": pz}
    print(f"  {name}: rate {k/e:.2f}/m3; zero is significant (p<0.05) only if >= {be:.2f} m3 dug;"
          + "  P(0) at 0.5/1/2/4 m3 = " + ", ".join(f"{p:.3f}" for p in pz.values()))

print("\nTASK 2b: engraved ostrich eggshell, low counts given OES fragments")
tests = [
    ("Apollo 11 HP vs Diepkloof Late HP", 2, 4081, 112, 10539),
    ("Apollo 11 HP vs Klipdrift all HP", 2, 4081, 95, 2490),
    ("Diepkloof Early HP vs Diepkloof Late HP", 4, 1359, 112, 10539),
    ("Klipdrift PCA vs Klipdrift layers above (PBE to PAY)", 1, 282, 94, 2208),
]
for name, x, n, kr, nr in tests:
    p = p_at_most(x, n, kr, nr)
    out2[name] = {"observed": x, "fragments": n, "ref_k": kr, "ref_n": nr,
                  "expected": n * kr / nr, "p_at_most_observed": p}
    print(f"  {name}: observed {x} of {n}; expected {n*kr/nr:.1f}; P(<= {x}) = {p:.2e}")

# break-even fragment counts for a zero after the HP
for name, kr, nr in [("Diepkloof Late HP rate", 112, 10539), ("Diepkloof Early HP rate", 4, 1359),
                     ("Klipdrift PCA rate", 1, 282)]:
    n = 1
    while p_at_most(0, n, kr, nr) > 0.05 and n < 10 ** 6:
        n = int(n * 1.05) + 1
    lo, hi = max(1, int(n / 1.05) - 2), n
    for m in range(lo, hi + 1):
        if p_at_most(0, m, kr, nr) <= 0.05:
            n = m
            break
    out2[f"post-HP zero needs >= N OES fragments ({name})"] = n
    print(f"  A post-HP layer with zero engraved pieces is a real gap (p<0.05) at the {name} only if it has >= {n} OES fragments")

json.dump({"shell_tide": out1}, open(os.path.join(ST, "pass1_numbers.json"), "w"), indent=1, default=str)
json.dump({"effort_absence": out2}, open(os.path.join(EA, "pass1_numbers.json"), "w"), indent=1, default=str)
