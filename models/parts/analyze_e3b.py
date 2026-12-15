"""E3b analysis. Usage: python analyze_e3b.py WORLDS.jsonl OUTDIR   (written before any outcome was read)"""
import sys, json, math, collections
import numpy as np

def wilson(x, n, z=1.96):
    if n == 0: return (float('nan'),) * 3
    p = x / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, max(0.0, c - h), min(1.0, c + h)

def newcombe(x1, n1, x2, n2):
    """95% interval for p1 - p2 (Newcombe hybrid score)."""
    p1, l1, u1 = wilson(x1, n1); p2, l2, u2 = wilson(x2, n2)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)

def crossing(ms, share):
    if share[0] >= 0.5: return ms[0]
    for i in range(1, len(ms)):
        if share[i] >= 0.5:
            a, b = share[i - 1], share[i]
            w = (0.5 - a) / (b - a) if b > a else 1.0
            return math.exp(math.log(ms[i - 1]) + w * (math.log(ms[i]) - math.log(ms[i - 1])))
    return None

def fmt(x):
    if x is None: return '>100'
    return '<=1' if x <= 1.0001 else f'{x:.2f}' if x < 10 else f'{x:.0f}'

def verdict(pt, hi):
    if pt is None: return 'out of range'
    if pt <= 2.0: return 'clearly enough' if (hi is not None and hi <= 2.0) else 'near-miss at 2.0'
    if pt <= 3.3: return 'upper bar only'
    return 'not enough' if pt <= 10 else 'out of range (>10)'

def load(path):
    cells = collections.defaultdict(lambda: [0, 0]); casc = collections.defaultdict(list); order = collections.defaultdict(list)
    for l in open(path):
        o = json.loads(l); t = o['t']; r = o['r']
        if t['tag'] in ('main', 'fsens'):
            c = cells[(t['tag'], t['f'], t['kb'], t['n'], t['b'], t['m'])]; c[0] += r['p']; c[1] += 1
        elif t['tag'] == 'cascade':
            casc[(t['kb'], t['b'], t['m'], t['drop'])].append((t['seed'], r))
        else:
            order[(t['kb'], t['b'], t['m'])].append(r)
    return cells, casc, order

def mstar(cells, tag, f, kb, n, b):
    ms = sorted({k[5] for k in cells if k[:5] == (tag, f, kb, n, b)})
    if not ms: return None
    sh = [wilson(*cells[(tag, f, kb, n, b, m)]) for m in ms]
    pt = crossing(ms, [s[0] for s in sh]); lo = crossing(ms, [s[2] for s in sh]); hi = crossing(ms, [s[1] for s in sh])
    return dict(pt=pt, lo=lo, hi=hi, ms=ms, sh=sh)

def main(path, outdir):
    cells, casc, order = load(path)
    out = []; summ = {}
    for tag, f in sorted({(k[0], k[1]) for k in cells}, key=lambda z: (z[0] != 'main', z[1])):
        bs = sorted({k[4] for k in cells if k[:2] == (tag, f)})
        out.append(f'\n## Break-even m for the bow, failure cost f = {f:g}\n')
        out.append('Cells show the point value with its 95% interval (Wilson bounds on each share). Rows: number of other products sharing parts. '
                   'Columns: standalone payoff of each component, days a year (product pays 20).\n')
        for kb in sorted({k[2] for k in cells if k[:2] == (tag, f)}):
            out.append(f'\n### Bow chain length k = {kb} (tag {tag}, f = {f:g})\n')
            out.append('| other products | ' + ' | '.join(f'b = {b:g}' for b in bs) + ' |')
            out.append('|---|' + '---|' * len(bs))
            for n in sorted({k[3] for k in cells if k[:3] == (tag, f, kb)}):
                row = []
                for b in bs:
                    r = mstar(cells, tag, f, kb, n, b)
                    if r is None: row.append('n/a'); continue
                    row.append(f'{fmt(r["pt"])} ({fmt(r["lo"])} to {fmt(r["hi"])})')
                    summ[f'{tag}|f={f:g}|k={kb}|n={n}|b={b:g}'] = dict(pt=r['pt'], lo=r['lo'], hi=r['hi'], verdict=verdict(r['pt'], r['hi']))
                out.append(f'| {n} | ' + ' | '.join(row) + ' |')
    # persistence at the measured bars
    out.append('\n## Persistence share at the measured lifts (f = 1)\n')
    out.append('Share of persisting worlds (95% Wilson) at m = 2 and m = 3.3, bow.\n')
    out.append('| k | other products | b | m = 1 (solo) | m = 2 | m = 3.3 |'); out.append('|---|---|---|---|---|---|')
    for kb in sorted({k[2] for k in cells if k[0] == 'main'}):
        for n in (0, 1, 2, 3):
            for b in sorted({k[4] for k in cells if k[0] == 'main'}):
                def w(m):
                    c = cells.get(('main', 1.0, kb, n, b, m)); 
                    if not c: return 'n/a'
                    q = wilson(*c); return f'{q[0]:.2f} ({q[1]:.2f}-{q[2]:.2f})'
                out.append(f'| {kb} | {n} | {b:g} | {w(1.0)} | {w(2.0)} | {w(3.3)} |')
    # reuse effect against the no-reuse corner
    out.append('\n## Effect of reuse on the bow (f = 1): break-even m without reuse over m with reuse\n')
    out.append('Without reuse is n = 0, b = 0 (E3 chain). Ratio interval = lowest and highest ends of the two intervals, wide on purpose. '
               '">" means the no-reuse value is above the grid top (100) so the ratio is a lower bound.\n')
    out.append('| k | other products | b | m* without | m* with | ratio | ratio interval | verdict (with reuse) |'); out.append('|---|---|---|---|---|---|---|---|')
    for kb in sorted({k[2] for k in cells if k[0] == 'main'}):
        base = mstar(cells, 'main', 1.0, kb, 0, 0.0)
        if base is None: continue
        for n in (0, 1, 2, 3):
            for b in sorted({k[4] for k in cells if k[0] == 'main'}):
                if n == 0 and b == 0: continue
                r = mstar(cells, 'main', 1.0, kb, n, b)
                if r is None: continue
                bp = base['pt'] if base['pt'] is not None else 100.0
                wp = r['pt'] if r['pt'] is not None else 100.0
                bl = base['lo'] if base['lo'] is not None else 100.0
                bh = base['hi'] if base['hi'] is not None else 100.0
                wl = r['lo'] if r['lo'] is not None else 100.0
                wh = r['hi'] if r['hi'] is not None else 100.0
                lowb = '>' if base['pt'] is None else ''
                out.append(f'| {kb} | {n} | {b:g} | {lowb}{fmt(bp)} | {fmt(r["pt"])} | {lowb}{bp / max(wp, 1.0):.1f}x | {max(bl, 1.0) / max(wh, 1.0):.1f} to {max(bh, 1.0) / max(wl, 1.0):.1f}x | {verdict(r["pt"], r["hi"])} |')
    # smallest b at which m* <= 2
    out.append('\n## Smallest standalone payoff b at which the bow needs m <= 2.0 (f = 1)\n')
    out.append('| k | other products | smallest b with point m* <= 2 | smallest b with point m* <= 3.3 |'); out.append('|---|---|---|---|')
    for kb in sorted({k[2] for k in cells if k[0] == 'main'}):
        for n in (0, 1, 2, 3):
            res = []
            for bar in (2.0, 3.3):
                ok = [b for b in sorted({k[4] for k in cells if k[0] == 'main'})
                      if (mstar(cells, 'main', 1.0, kb, n, b) or {}).get('pt') is not None and mstar(cells, 'main', 1.0, kb, n, b)['pt'] <= bar]
                res.append(f'{min(ok):g}' if ok else 'none in grid')
            out.append(f'| {kb} | {n} | {res[0]} | {res[1]} |')
    # cascade
    out.append('\n## Cascade loss: one product removed at year 300 (100 worlds, same seeds)\n')
    out.append('Persist share in years 501 to 1000 under the E3 rule. Difference = removed minus control, Newcombe 95% interval. '
               'Cascade flag: bow share falls by 0.25 or more with interval below 0.\n')
    out.append('| k | b | m | removed | bow persists | bow change vs control | flag | net | snare | spear (persist share) |'); out.append('|---|---|---|---|---|---|---|---|---|---|')
    for (kb, b, m) in sorted({k[:3] for k in casc}):
        ctl = casc.get((kb, b, m, None), [])
        if not ctl: continue
        nc = len(ctl); xc = sum(r['p'] for _, r in ctl)
        for drop in (None, 'net', 'snare', 'spear'):
            rs = casc.get((kb, b, m, drop), [])
            if not rs: continue
            nn = len(rs); xx = sum(r['p'] for _, r in rs)
            d, lo, hi = newcombe(xx, nn, xc, nc)
            flag = 'cascade' if (drop and d <= -0.25 and hi < 0) else ''
            oth = []
            for p in ('net', 'snare', 'spear'):
                v = [r['o'][p][0] for _, r in rs]
                oth.append(f'{np.mean(v):.2f}')
            q = wilson(xx, nn)
            out.append(f'| {kb} | {b:g} | {m:g} | {drop or "none (control)"} | {q[0]:.2f} ({q[1]:.2f}-{q[2]:.2f}) | {d:+.2f} ({lo:+.2f} to {hi:+.2f}) | {flag} | ' + ' | '.join(oth) + ' |')
    # order
    out.append('\n## Order of appearance (everyone starts with nothing; 100 worlds)\n')
    out.append('Median first year any person holds the product / median first year half the band holds it, among worlds where it happens. '
               'Share = worlds where it ever appears (any) / persists in years 501 to 1000.\n')
    out.append('| k | b | m | product | appears in (share) | median first year | median year half hold it | half-band held late (share) |'); out.append('|---|---|---|---|---|---|---|---|')
    for (kb, b, m) in sorted(order):
        rs = order[(kb, b, m)]
        for p in ('net', 'snare', 'spear', 'bow'):
            fa = [r['o'][p][2] for r in rs if r['o'][p][2] >= 0]; fh = [r['o'][p][3] for r in rs if r['o'][p][3] >= 0]
            ps = np.mean([r['o'][p][1] >= 0.5 for r in rs])   # emergence runs: held by half the band on average in years 501-1000 (the every-year rule cannot apply from an empty start)
            out.append(f'| {kb} | {b:g} | {m:g} | {p} | {len(fa) / len(rs):.2f} | {np.median(fa) if fa else float("nan"):.0f} | {np.median(fh) if fh else float("nan"):.0f} | {ps:.2f} |')
    open(outdir + '/tables.md', 'w').write('\n'.join(out) + '\n')
    json.dump(summ, open(outdir + '/summary.json', 'w'), indent=1, default=lambda x: None)
    print('\n'.join(out))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
