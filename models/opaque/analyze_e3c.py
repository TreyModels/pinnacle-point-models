"""E3c analysis. Usage: python analyze_e3c.py WORLDS.jsonl OUTDIR"""
import sys, json, math, collections
import numpy as np

rs = np.random.default_rng(2026)

def wilson(x, n, z=1.96):
    if n == 0: return (float('nan'),) * 3
    p = x / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return p, c - h, c + h

def boot(a, b=None, nb=2000, paired=False):
    a = np.asarray(a, float)
    if b is None: est = a.mean(); f = lambda i, j: a[i].mean()
    else:
        b = np.asarray(b, float)
        if paired:
            d = a - b; est = d.mean(); f = lambda i, j: d[i].mean()
        else: est = a.mean() - b.mean(); f = lambda i, j: a[i].mean() - b[j].mean()
    n = len(a); m = len(b) if (b is not None and not paired) else n
    v = [f(rs.integers(0, n, n), rs.integers(0, m, m)) for _ in range(nb)]
    return est, float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))

def fb(t): return f'{t[0]:+.2f} ({t[1]:+.2f} to {t[2]:+.2f})'
def fm(t): return f'{t[0]:.2f} ({t[1]:.2f} to {t[2]:.2f})'

def cross(xs, sh, lvl=0.5):
    if sh[0] >= lvl: return xs[0]
    for i in range(1, len(xs)):
        if sh[i] >= lvl:
            a, b = sh[i - 1], sh[i]; w = (lvl - a) / (b - a) if b > a else 1.0
            return xs[i - 1] + w * (xs[i] - xs[i - 1])
    return None

def fs(x, lo=None): return 'none up to the top of the grid' if x is None else ('0' if x <= 0 else f'{x:.2f}')

def main(path, outdir):
    W = collections.defaultdict(dict)       # (tag,m,s) -> seed -> r
    for l in open(path):
        o = json.loads(l); t = o['t']; W[(t['tag'], t['m'], t['s'])][t['seed']] = o['r']
    out = []; summ = {}
    def kept(tag, m, s): return [r['kept'] for _, r in sorted(W[(tag, m, s)].items())]
    def seeds(tag, m, s, n=None): return sorted(W[(tag, m, s)])
    MS = sorted({k[1] for k in W if k[0] == 'main'}); SS = sorted({k[2] for k in W if k[0] == 'main'})
    # 1 main table
    out.append('## 1. Longest chain kept (mean K_kept, 60 worlds per cell). Rows m, columns trace strength s\n')
    out.append('| m \\ s | ' + ' | '.join(f'{s:g}' for s in SS) + ' |'); out.append('|---|' + '---|' * len(SS))
    for m in MS: out.append(f'| {m:g} | ' + ' | '.join(f'{np.mean(kept("main", m, s)):.2f}' for s in SS) + ' |')
    out.append('\n## 2. Share of worlds with K_kept >= 6 (Wilson 95%)\n')
    out.append('| m \\ s | ' + ' | '.join(f'{s:g}' for s in SS) + ' |'); out.append('|---|' + '---|' * len(SS))
    for m in MS:
        row = []
        for s in SS:
            k = kept('main', m, s); q = wilson(sum(x >= 6 for x in k), len(k)); row.append(f'{q[0]:.2f} ({q[1]:.2f}-{q[2]:.2f})')
        out.append(f'| {m:g} | ' + ' | '.join(row) + ' |')
    # 3 break-even
    def R_(m, s): return W.get(('main', m, s)) or W.get(('fine', m, s))
    def sgrid(m): return sorted({k[2] for k in W if k[0] in ('main', 'fine') and k[1] == m})
    out.append('\n## 3. Break-even trace strength s* (half of worlds keep K >= 6), pre-registered measure K_kept\n')
    out.append('Grid for m = 2, 3, 3.3 includes the post hoc fine points 0.32 to 0.38 (60 more worlds each). Other m use the main grid (steps of 0.1 or more), so read s* to about 0.05.\n')
    out.append('| m | s* (K_kept >= 6) | interval (Wilson) | s* (plateau K_half >= 6, post hoc) | interval | mean K_kept at s = 0 |'); out.append('|---|---|---|---|---|---|')
    for m in sorted({k[1] for k in W if k[0] in ('main', 'fine')}):
        g = sgrid(m)
        def curve(fn):
            sh = []; lo = []; hi = []
            for s in g:
                R = list(R_(m, s).values()); x = sum(fn(r) for r in R); q = wilson(x, len(R)); sh.append(q[0]); lo.append(q[1]); hi.append(q[2])
            return cross(g, sh), cross(g, hi), cross(g, lo), sh
        a = curve(lambda r: r['kept'] >= 6); b = curve(lambda r: r['kh_late'] >= 6)
        summ[f'sstar|m={m:g}'] = dict(kept=a[:3], plateau=b[:3], kept_shares=a[3], plateau_shares=b[3], grid=g)
        z = np.mean([r['kept'] for r in R_(m, 0.0).values()]) if R_(m, 0.0) else float('nan')
        out.append(f'| {m:g} | {fs(a[0])} | {fs(a[1])} to {fs(a[2])} | {fs(b[0])} | {fs(b[1])} to {fs(b[2])} | {z:.2f} |')
    out.append('\nShare of worlds whose plateau K_half (years 1,801-2,000) is at least 6, main grid:\n')
    out.append('| m \\ s | ' + ' | '.join(f'{s:g}' for s in SS) + ' |'); out.append('|---|' + '---|' * len(SS))
    for m in MS:
        out.append(f'| {m:g} | ' + ' | '.join(f'{np.mean([r["kh_late"] >= 6 for r in W[("main", m, s)].values()]):.2f}' for s in SS) + ' |')
    out.append('\nMean plateau K_half (years 1,801-2,000), main grid:\n')
    out.append('| m \\ s | ' + ' | '.join(f'{s:g}' for s in SS) + ' |'); out.append('|---|' + '---|' * len(SS))
    for m in MS:
        out.append(f'| {m:g} | ' + ' | '.join(f'{np.mean([r["kh_late"] for r in W[("main", m, s)].values()]):.2f}' for s in SS) + ' |')
    # 4 niche effect
    out.append('\n## 4. Niche effect: mean K_kept at s minus mean K_kept at s = 0 (bootstrap 95%)\n')
    ss4 = [0.3, 0.5, 0.8, 1.0]
    out.append('| m | ' + ' | '.join(f's = {s:g}' for s in ss4) + ' |'); out.append('|---|' + '---|' * len(ss4))
    for m in MS:
        out.append(f'| {m:g} | ' + ' | '.join(fb(boot(kept('main', m, s), kept('main', m, 0.0))) for s in ss4) + ' |')
    # 5 ratchet
    out.append('\n## 5. Ratchet or ceiling: plateau (years 1,801-2,000) and growth (mean K_half 1,501-2,000 minus 501-1,000), per world, bootstrap 95%\n')
    out.append('| m | s | plateau K_half | growth | K_half by 250-year bin |'); out.append('|---|---|---|---|---|')
    for m in (1.0, 2.0, 3.0, 5.0):
        for s in (0.0, 0.3, 0.5, 0.8, 1.0):
            R = list(W[('main', m, s)].values())
            pl = [r['kh_late'] for r in R]
            gr = [np.mean(r['kh_dec'][150:200]) - np.mean(r['kh_dec'][50:100]) for r in R]
            bins = np.mean([r['kh_bins'] for r in R], axis=0)
            summ[f'ratchet|m={m:g}|s={s:g}'] = dict(plateau=boot(pl), growth=boot(gr))
            out.append(f'| {m:g} | {s:g} | {fm(boot(pl))} | {fb(boot(gr))} | ' + ' / '.join(f'{b:.1f}' for b in bins) + ' |')
    # 6 decay and noise
    for kind, vals in (('decay', (0.0, 0.02, 'main', 0.2, 0.5, 1.0)), ('noise', ('main', 0.1, 0.25, 0.5))):
        out.append(f'\n## 6{"a" if kind == "decay" else "b"}. {"Trace decay rate d (a year; main = 0.05)" if kind == "decay" else "Share of traces that name the wrong step (main = 0)"}: share with K_kept >= 6 / mean K_kept (40 worlds)\n')
        for m in (2.0, 3.0):
            out.append(f'\nm = {m:g}\n'); out.append('| ' + kind + ' | s = 0.3 | s = 0.5 | s = 0.8 |'); out.append('|---|---|---|---|')
            for v in vals:
                row = []
                for s in (0.3, 0.5, 0.8):
                    if v == 'main': tag = 'main'; sd = [x for x in sorted(W[('main', m, s)]) if x <= 40]; k = [W[('main', m, s)][x]['kept'] for x in sd]
                    else: tag = f'{kind}{v:g}'; k = kept(tag, m, s)
                    q = wilson(sum(x >= 6 for x in k), len(k)); row.append(f'{q[0]:.2f} ({q[1]:.2f}-{q[2]:.2f}) / {np.mean(k):.2f}')
                out.append(f'| {"0.05 (main)" if v == "main" and kind == "decay" else "0 (main)" if v == "main" else v} | ' + ' | '.join(row) + ' |')
    # 7 shocks
    out.append('\n## 7. Shocks at year 1,000 (40 worlds per cell; control = the same seeds without a shock)\n')
    out.append('pre = mean K_half years 901-1,000; low = lowest decade mean K_half in 1,001-1,300; end = years 1,901-2,000; end vs control = paired difference with bootstrap 95%; collapse = end at least 2 below pre.\n')
    out.append('| shock | m | s | pre | low | end | end vs control | collapse share | control collapse share |'); out.append('|---|---|---|---|---|---|---|---|---|')
    def sm(r): d = r['kh_dec']; return np.mean(d[90:100]), min(d[100:130]), np.mean(d[190:200])
    for name in ('crash50', 'crash80', 'crash90', 'wipe', 'both'):
        for m in (2.0, 3.0):
            for s in (0.0, 0.3, 0.5, 0.8):
                sk = W[(name, m, s)]; sds = sorted(sk)
                ctl = {x: W[('main', m, s)][x] for x in sds if x in W[('main', m, s)]}
                A = np.array([sm(sk[x]) for x in sds]); C = np.array([sm(ctl[x]) for x in sds])
                col = int(sum(a[2] <= a[0] - 2 for a in A)); colc = int(sum(c[2] <= c[0] - 2 for c in C))
                qs = wilson(col, len(sds)); qc = wilson(colc, len(sds))
                d = boot(A[:, 2], C[:, 2], paired=True)
                summ[f'shock|{name}|m={m:g}|s={s:g}'] = dict(pre=A[:, 0].mean(), low=A[:, 1].mean(), end=A[:, 2].mean(), end_vs_ctl=d, collapse=qs, ctl_collapse=qc)
                out.append(f'| {name} | {m:g} | {s:g} | {A[:,0].mean():.2f} | {A[:,1].mean():.2f} | {A[:,2].mean():.2f} | {fb(d)} | {qs[0]:.2f} ({qs[1]:.2f}-{qs[2]:.2f}) | {qc[0]:.2f} ({qc[1]:.2f}-{qc[2]:.2f}) |')
    # 8 net food
    out.append('\n## 8. Earned net food per person per year (inland days, whole 2,000 years; trace cost rescaled after the run)\n')
    out.append('| m | s | c_trace = 0 | c_trace = 2 | c_trace = 10 | traces made per world |'); out.append('|---|---|---|---|---|---|')
    for m in (2.0, 3.0):
        for s in (0.0, 0.3, 0.5, 0.8, 1.0):
            R = list(W[('main', m, s)].values())
            nets = {c: np.mean([r['net_all'] + (2.0 - c) * r['traces_made'] / (25 * 2000) for r in R]) for c in (0, 2, 10)}
            out.append(f'| {m:g} | {s:g} | {nets[0]:.2f} | {nets[2]:.2f} | {nets[10]:.2f} | {np.mean([r["traces_made"] for r in R]):.0f} |')
    # 9 sensitivity
    out.append('\n## 9. Sensitivity (40 worlds): mean K_kept at s = 0 and s = 0.5, and the difference (bootstrap 95%)\n')
    out.append('| variant | m | K_kept s = 0 | K_kept s = 0.5 | niche effect |'); out.append('|---|---|---|---|---|')
    sd40 = lambda m, s: [W[('main', m, s)][x]['kept'] for x in range(1, 41)]
    out.append('')
    for m in (2.0, 3.0):
        out.append(f'| main | {m:g} | {np.mean(sd40(m,0.0)):.2f} | {np.mean(sd40(m,0.5)):.2f} | {fb(boot(sd40(m,0.5), sd40(m,0.0)))} |')
    for tag in sorted({k[0] for k in W if k[0].startswith('sens_')}):
        for m in (2.0, 3.0):
            a, b = kept(tag, m, 0.0), kept(tag, m, 0.5)
            out.append(f'| {tag[5:]} | {m:g} | {np.mean(a):.2f} | {np.mean(b):.2f} | {fb(boot(b, a))} |')
    open(outdir + '/tables.md', 'w').write('\n'.join(out) + '\n')
    json.dump(summ, open(outdir + '/summary.json', 'w'), indent=1, default=lambda x: None)
    print('\n'.join(out))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
