"""Tables for Festival v2. Usage: python analyze_festival2.py raw.jsonl tables.md"""
import sys, json, collections
import numpy as np
rng = np.random.default_rng(1)
R = collections.defaultdict(dict)
for line in open(sys.argv[1]):
    d = json.loads(line); R[d['cell']][d['seed']] = d
NB = 2000


def vec(cell, key):
    return {s: r[key] for s, r in R[cell].items()}


def ci(x):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 2: return float('nan'), float('nan'), float('nan')
    b = rng.choice(x, (NB, len(x))).mean(1)
    return x.mean(), *np.percentile(b, [2.5, 97.5])


def fmt(t, d=2): return f'{t[0]:.{d}f} [{t[1]:.{d}f}, {t[2]:.{d}f}]'


def pdiff(c1, c0, key):
    a, b = vec(c1, key), vec(c0, key)
    ks = sorted(set(a) & set(b))
    return ci([a[k] - b[k] for k in ks])


def pcorr(cells, key, boot=NB):
    """Pooled correlation of (x, y) pairs over seeds; bootstrap over seeds."""
    per = []
    for c in cells:
        for s, r in R[c].items():
            p = r[key]
            if key == 'keeper_pairs':
                per.append(np.array([[x[1], x[2]] for x in p], float).reshape(-1, 2))
            else:
                per.append(np.array(list(zip(*p)), float).reshape(-1, 2))
    per = [p for p in per if len(p)]
    def corr(ps):
        a = np.vstack(ps)
        if len(a) < 5 or a[:, 0].std() == 0 or a[:, 1].std() == 0: return np.nan
        return np.corrcoef(a[:, 0], a[:, 1])[0, 1]
    est = corr(per)
    bs = [corr([per[i] for i in rng.integers(0, len(per), len(per))]) for _ in range(boot // 4)]
    return est, *np.nanpercentile(bs, [2.5, 97.5]), sum(len(p) for p in per)


def kcorr(cells, host):
    per = []
    for c in cells:
        for s, r in R[c].items():
            a = np.array([[x[1], x[2]] for x in r['keeper_pairs'] if x[0] == host], float).reshape(-1, 2)
            if len(a): per.append(a)
    def corr(ps):
        a = np.vstack(ps)
        if len(a) < 5 or a[:, 0].std() == 0 or a[:, 1].std() == 0: return np.nan
        return np.corrcoef(a[:, 0], a[:, 1])[0, 1]
    if not per: return (np.nan,) * 3 + (0,)
    est = corr(per); bs = [corr([per[i] for i in rng.integers(0, len(per), len(per))]) for _ in range(NB // 4)]
    return est, *np.nanpercentile(bs, [2.5, 97.5]), sum(len(p) for p in per)


def cdiff(cellsA, cellsB, fn):
    """Difference of pooled correlations (A - B), bootstrap over seeds (independent seed sets)."""
    return None


S = [0.34, 0.5, 0.75, 0.9]; RULES = ['child', 'best']; MODES = ['person', 'object']
out = []
P = out.append
P('# Festival v2 tables (made by analyze_festival2.py)\n')
P('Means over seeds with 95% bootstrap intervals over seeds. Food is per band-year in the gathering window, net of walking and counting time.\n')

P('## 1. Who attends and what they earn (festival on, start level 3, all rules pooled)\n')
P('| Site share | Guest attendance | Non-site host attendance | Right-tide share | Food guests | Food hosts | Food, festival off (all) |')
P('|---|---|---|---|---|---|---|')
for s in S:
    on = [f'main|s{s}|{r}|{m}|fest1' for r in RULES for m in MODES]
    off = [f'main|s{s}|{r}|{m}|fest0' for r in RULES for m in MODES]
    def pooled(cells, key):
        return ci([v for c in cells for v in vec(c, key).values()])
    P(f'| {s} | {fmt(pooled(on,"guest_att"))} | {fmt(pooled(on,"host_att"))} | {fmt(pooled(on,"right"))} | {fmt(pooled(on,"guest_food"))} | {fmt(pooled(on,"host_food"))} | {fmt(pooled(off,"food"))} |')

P('\n## 2. Does counting pay? Food gain per band-year, festival on (paired by seed)\n')
P('| Site share | cap1 food | cap2 minus cap1 | cap3 minus cap1: child, person | child, object | best, person | best, object |')
P('|---|---|---|---|---|---|---|')
for s in S:
    c1 = f'cap1|s{s}'
    row = [fmt(ci(list(vec(c1, 'food').values())))]
    row.append(fmt(pdiff(f'cap2|s{s}', c1, 'food'), 3))
    for r in RULES:
        for m in MODES:
            row.append(fmt(pdiff(f'main|s{s}|{r}|{m}|fest1', c1, 'food'), 3))
    P(f'| {s} | ' + ' | '.join(row) + ' |')
P('\nGuests only (cap3 minus cap1, child/person and best/object):\n')
P('| Site share | child, person | best, object |'); P('|---|---|---|')
for s in S:
    c1 = f'cap1|s{s}'
    P(f'| {s} | {fmt(pdiff(f"main|s{s}|child|person|fest1", c1, "guest_food"), 3)} | {fmt(pdiff(f"main|s{s}|best|object|fest1", c1, "guest_food"), 3)} |')
P('\nRight-tide share, cap1 / cap2 / cap3 (child, person) / cap3 (best, object):\n')
P('| Site share | cap1 | cap2 | cap3 child person | cap3 best object |'); P('|---|---|---|---|---|')
for s in S:
    P(f'| {s} | ' + ' | '.join(fmt(ci(list(vec(c, 'right').values()))) for c in [f'cap1|s{s}', f'cap2|s{s}', f'main|s{s}|child|person|fest1', f'main|s{s}|best|object|fest1']) + ' |')

P('\n## 3. Does counting persist? Share of bands with level 3 / level 2 or more in the last 100 years\n')
P('Start level 3. Festival on versus off (the P20-style control: counting has no job).\n')
P('| Site share | Rule, mode | Level 3, festival on | Level 3, festival off | Level 2+, festival on | Level 2+, festival off |'); P('|---|---|---|---|---|---|')
for s in S:
    for r in RULES:
        for m in MODES:
            on, off = f'main|s{s}|{r}|{m}|fest1', f'main|s{s}|{r}|{m}|fest0'
            P(f'| {s} | {r}, {m} | {fmt(ci(list(vec(on,"l3_end").values())))} | {fmt(ci(list(vec(off,"l3_end").values())))} | {fmt(ci(list(vec(on,"l2_end").values())))} | {fmt(ci(list(vec(off,"l2_end").values())))} |')
P('\nEmergence from level 1 (s = 0.75, cap 3), level 3 share in the last 100 years:\n')
P('| Rule, mode | Festival on | Festival off |'); P('|---|---|---|')
for r in RULES:
    for m in MODES:
        P(f'| {r}, {m} | {fmt(ci(list(vec(f"emerge|s0.75|{r}|{m}|fest1","l3_end").values())))} | {fmt(ci(list(vec(f"emerge|s0.75|{r}|{m}|fest0","l3_end").values())))} |')

P('\n## 4. Status across generations\n')
P('Correlation between a keeper\'s mean followers and the next keeper\'s in the same band (festival on). Pooled over site shares 0.5, 0.75, 0.9 and over seeds; n = keeper pairs.\n')
P('| Rule, mode | Hosts r [95%] (n) | Guests r [95%] (n) |'); P('|---|---|---|')
for r in RULES:
    for m in MODES:
        cs = [f'main|s{s}|{r}|{m}|fest1' for s in S[1:]]
        h, g = kcorr(cs, 1), kcorr(cs, 0)
        P(f'| {r}, {m} | {h[0]:.2f} [{h[1]:.2f}, {h[2]:.2f}] ({h[3]}) | {g[0]:.2f} [{g[1]:.2f}, {g[2]:.2f}] ({g[3]}) |')
P('\nPooled by rule only and by mode only (guests; hosts have few pairs):\n')
P('| Pool | Hosts r (n) | Guests r (n) |'); P('|---|---|---|')
for label, cs in [('child', [f'main|s{s}|child|{m}|fest1' for s in S[1:] for m in MODES]), ('best learner', [f'main|s{s}|best|{m}|fest1' for s in S[1:] for m in MODES]),
                  ('person', [f'main|s{s}|{r}|person|fest1' for s in S[1:] for r in RULES]), ('object', [f'main|s{s}|{r}|object|fest1' for s in S[1:] for r in RULES])]:
    h, g = kcorr(cs, 1), kcorr(cs, 0)
    P(f'| {label} | {h[0]:.2f} [{h[1]:.2f}, {h[2]:.2f}] ({h[3]}) | {g[0]:.2f} [{g[1]:.2f}, {g[2]:.2f}] ({g[3]}) |')
P('\n25-year block correlations (centered within world and block), festival on, all rules and site shares 0.5 to 0.9 pooled:\n')
P('| Quantity | Hosts r [95%] (n) | Guests r [95%] (n) |'); P('|---|---|---|')
allc = [f'main|s{s}|{r}|{m}|fest1' for s in S[1:] for r in RULES for m in MODES]
for label, kh, kg in [('Food (host status, emergent)', 'food_pairs_host', 'food_pairs_guest'), ('Followers (keeper status)', 'fol_pairs_host', 'fol_pairs_guest')]:
    h, g = pcorr(allc, kh), pcorr(allc, kg)
    P(f'| {label} | {h[0]:.2f} [{h[1]:.2f}, {h[2]:.2f}] ({h[3]}) | {g[0]:.2f} [{g[1]:.2f}, {g[2]:.2f}] ({g[3]}) |')
P('\nHost-to-host persistence per generation (typed in by reef inheritance 0.8; sensitivity 0.5 and 0.95):\n')
P('| h_inh | child, person | best, object |'); P('|---|---|---|')
P('| 0.8 (main, s 0.75) | ' + ' | '.join(fmt(ci(list(vec(f'main|s0.75|{a}|{b}|fest1', 'host_stay').values()))) for a, b in [('child', 'person'), ('best', 'object')]) + ' |')
for h in ['0.5', '0.95']:
    P(f'| {h} | ' + ' | '.join(fmt(ci(list(vec(f'sens|h{h}|{a}|{b}|cap3', 'host_stay').values()))) for a, b in [('child', 'person'), ('best', 'object')]) + ' |')
P('\nBlock food correlation by inheritance rate (hosts, child/person):\n')
for h in ['0.5', '0.95']:
    r = pcorr([f'sens|h{h}|child|person|cap3'], 'food_pairs_host'); P(f'- h_inh {h}: r = {r[0]:.2f} [{r[1]:.2f}, {r[2]:.2f}] (n {r[3]})')

P('\nMean followers held by the top band (prestige concentration), festival on, s = 0.75:\n')
P('| Rule, mode | Max followers (mean over years) |'); P('|---|---|')
for r in RULES:
    for m in MODES:
        P(f'| {r}, {m} | {fmt(ci(list(vec(f"main|s0.75|{r}|{m}|fest1","fol").values())))} |')

P('\n## 5. Sensitivity (s = 0.75): cap3 minus cap1 food, and level 3 share at the end\n')
P('| Change | child, person: gain | child, person: level 3 | best, object: gain | best, object: level 3 |'); P('|---|---|---|---|---|')
names = sorted({c.split('|')[1] for c in R if c.startswith('sens|')})
for n in names:
    c1 = f'sens|{n}|cap1'; row = []
    for a, b in [('child', 'person'), ('best', 'object')]:
        c = f'sens|{n}|{a}|{b}|cap3'
        row += [fmt(pdiff(c, c1, 'food'), 3), fmt(ci(list(vec(c, 'l3_end').values())))]
    P(f'| {n} | ' + ' | '.join(row) + ' |')
base = 'main|s0.75|child|person|fest1'; base2 = 'main|s0.75|best|object|fest1'; b1 = 'cap1|s0.75'
P(f'| main (reference) | {fmt(pdiff(base,b1,"food"),3)} | {fmt(ci(list(vec(base,"l3_end").values())))} | {fmt(pdiff(base2,b1,"food"),3)} | {fmt(ci(list(vec(base2,"l3_end").values())))} |')
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
