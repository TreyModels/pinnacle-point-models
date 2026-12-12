"""E3 analysis. Usage: python analyze_e3.py WORLDS.jsonl OUTDIR"""
import sys, json, math, collections
import numpy as np

def wilson(x, n, z=1.96):
    if n == 0: return (float('nan'),) * 3
    p = x / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h

def crossing(ms, share):
    """smallest m at which share >= 0.5, log-linear between grid points; None if never; ms[0] if already there."""
    if share[0] >= 0.5: return ms[0]
    for i in range(1, len(ms)):
        if share[i] >= 0.5:
            a, b = share[i - 1], share[i]
            w = (0.5 - a) / (b - a) if b > a else 1.0
            return math.exp(math.log(ms[i - 1]) + w * (math.log(ms[i]) - math.log(ms[i - 1])))
    return None

def fmt(x):
    if x is None: return '>1000'
    return '<=1' if x <= 1.0001 else f'{x:.2f}' if x < 10 else f'{x:.0f}'

def main(path, outdir):
    cells = collections.defaultdict(lambda: [0, 0])      # (tag,arm,k,m,f) -> [persist, n]
    extra = collections.defaultdict(list)
    for l in open(path):
        o = json.loads(l); t = o['t']; r = o['r']
        key = (t['tag'], t['arm'], t['k'], t['m'], t['f'])
        cells[key][0] += int(r['persist']); cells[key][1] += 1
        extra[key].append((r['share_late'], r['net_late'], r['alive_frac']))
    V0, A0, B0, c0, W0 = 5, 12.0, 20.0, 0.1, 5.0
    sens = {'main': dict(V=5, A=12.0, W=5.0), 'V4': dict(V=4, A=12.0, W=5.0), 'V6': dict(V=6, A=12.0, W=5.0),
            'W2': dict(V=5, A=12.0, W=2.0), 'W10': dict(V=5, A=12.0, W=10.0), 'A6': dict(V=5, A=6.0, W=5.0),
            'A24': dict(V=5, A=24.0, W=5.0)}
    out = []; summ = {}
    tags = sorted({k[0] for k in cells}, key=lambda s: (s != 'main', s))
    for tag in tags:
        p = sens[tag]
        for f in sorted({k[4] for k in cells if k[0] == tag}):
            ms = sorted({k[3] for k in cells if k[0] == tag and k[1] == 'teach' and k[4] == f})
            out.append(f'\n### {tag}, failure cost f = {f:g}  (V={p["V"]}, A={p["A"]:g}, W={p["W"]:g})\n')
            out.append('Persist share = share of worlds where the chain was never lost in 1,000 years and 50% or more of adults held it in years 501-1000. '
                       'Break-even m is where the teaching share first reaches 0.5 (log-linear between grid points); the interval uses the Wilson 95% bounds of each share.\n')
            out.append('| k | solo years (median) | cost cap, attempts | solo persist | observe (m=1.2) | break-even m | 95% interval | persist at m=2 | persist at m=3 |')
            out.append('|---|---|---|---|---|---|---|---|---|')
            for k in sorted({c[2] for c in cells if c[0] == tag}):
                S = float(p['V']) ** k
                yrs = (S + 1) / 2 / p['A']
                cap = p['W'] * B0 / (p['A'] * k * c0 * (1 + f) / p['A']) if k else 0
                so = cells.get((tag, 'solo', k, 1.0, f)); ob = cells.get((tag, 'observe', k, 1.2, f))
                def ws(c):
                    if not c: return 'n/a'
                    q = wilson(*c); return f'{q[0]:.2f} ({q[1]:.2f}-{q[2]:.2f})'
                sh = [wilson(*cells[(tag, 'teach', k, m, f)]) for m in ms if (tag, 'teach', k, m, f) in cells]
                if not sh: continue
                mp, lo, hi = [s[0] for s in sh], [s[1] for s in sh], [s[2] for s in sh]
                m_pt = crossing(ms, mp); m_lo = crossing(ms, hi); m_hi = crossing(ms, lo)
                at = lambda m: ws(cells.get((tag, 'teach', k, float(m), f)))
                out.append(f'| {k} | {yrs:,.1f} | {cap:,.0f} | {ws(so)} | {ws(ob)} | {fmt(m_pt)} | {fmt(m_lo)} to {fmt(m_hi)} | {at(2)} | {at(3)} |')
                summ[f'{tag}|f={f:g}|k={k}'] = dict(solo_years=yrs, m_star=m_pt, m_lo=m_lo, m_hi=m_hi,
                    solo=wilson(*so) if so else None, observe=wilson(*ob) if ob else None,
                    at2=wilson(*cells[(tag, 'teach', k, 2.0, f)]), at3=wilson(*cells[(tag, 'teach', k, 3.0, f)]))
    open(outdir + '/tables.md', 'w').write('\n'.join(out) + '\n')
    json.dump(summ, open(outdir + '/summary.json', 'w'), indent=1, default=lambda x: None)
    print('\n'.join(out))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
