"""E1 analysis. Usage: python analyze_e1.py IN.jsonl  -> markdown tables on stdout."""
import sys, json, math
import numpy as np
import e1

LS, FB, OVER, KAPS = e1.LS, e1.FB, e1.OVER, e1.KAPS
NL = len(LS)
VAR = ('main', 'mild', 'capped')
BAR = 0.01


def load(path):
    return [json.loads(l) for l in open(path)]


def surv(d, v, arm):
    return np.array([int(c) for c in d['alive'][v][arm]], float)


def diff_surv(d, v, ib, il, io):
    """bundle minus best comparator (null, persist, solo, unbundled), survival. Returns (adv, lo, hi, best_name, gain_over_unbundled)."""
    b = surv(d, v, 4 + io * len(FB) * NL + ib * NL + il)
    comp = {'null': surv(d, v, 0), 'persist': surv(d, v, 1), 'solo': surv(d, v, 3),
            'unbundled': surv(d, v, 4 + 0 * len(FB) * NL + ib * NL + 0)}
    return stats(b, comp)


def diff_food(d, ib, il, io):
    j = ib * NL + il
    inst = np.array(d['inst'])
    b = inst[:, j] - KAPS[io]
    comp = {'null': np.zeros(len(b)), 'persist': np.array(d['persist']), 'solo': np.array(d['solo']),
            'unbundled': inst[:, ib * NL] - KAPS[0]}
    return stats(b, comp)


def stats(b, comp):
    best = max(comp, key=lambda k: comp[k].mean())
    x = b - comp[best]
    m = x.mean(); se = x.std(ddof=1) / math.sqrt(len(x))
    g = b - comp['unbundled']
    return m, m - 1.96 * se, m + 1.96 * se, best, g.mean()


def win(r):
    return r[0] >= BAR and r[1] > 0


def lstar(fun):
    """break-even link: smallest grid L>0 with a win; log-L interpolation of the lower bound against the previous grid L (L>0)."""
    rs = [fun(il) for il in range(1, NL)]
    for k, r in enumerate(rs):
        if win(r):
            if k == 0:
                return LS[1], 'at or below'
            lo0, lo1 = rs[k - 1][1], r[1]
            l0, l1 = math.log(LS[k]), math.log(LS[k + 1])
            t = (0 - lo0) / (lo1 - lo0) if lo1 != lo0 else 1.0
            t = min(max(t, 0.0), 1.0)
            return math.exp(l0 + t * (l1 - l0)), ''
    return None, 'none'


def fmt(ls):
    v, tag = ls
    return 'none' if v is None else (f'<={v:g}' if tag else f'{v:.3g}')


def cell(cells, R, S, tau):
    for d in cells:
        if d['R'] == R and d['S'] == S and d['tau'] == tau:
            return d


def table_lstar(cells, ib, io, v, tau, score):
    Rs = sorted({d['R'] for d in cells}); Ss = sorted({d['S'] for d in cells})
    out = [f'| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |', '|---|' + '---|' * len(Ss)]
    cnt = 0
    for R in Rs:
        row = []
        for S in Ss:
            d = cell(cells, R, S, tau)
            if d is None:
                row.append('-'); continue
            f = (lambda il: diff_surv(d, v, ib, il, io)) if score == 'surv' else (lambda il: diff_food(d, ib, il, io))
            row.append(fmt(lstar(f)))
        out.append(f'| {R} | ' + ' | '.join(row) + ' |')
    return '\n'.join(out)


def table_graded(cells, ib, io, v, tau, il, score):
    Rs = sorted({d['R'] for d in cells}); Ss = sorted({d['S'] for d in cells})
    out = [f'| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |', '|---|' + '---|' * len(Ss)]
    for R in Rs:
        row = []
        for S in Ss:
            d = cell(cells, R, S, tau)
            r = diff_surv(d, v, ib, il, io) if score == 'surv' else diff_food(d, ib, il, io)
            row.append(f'{r[0]:+.3f} [{r[1]:+.3f},{r[2]:+.3f}] {r[3][:4]}')
        out.append(f'| {R} | ' + ' | '.join(row) + ' |')
    return '\n'.join(out)


def verdict(cells, ib, io, v, tau, score):
    wins = []
    for d in cells:
        if d['tau'] != tau or d['R'] < 45:
            continue
        f = (lambda il: diff_surv(d, v, ib, il, io)) if score == 'surv' else (lambda il: diff_food(d, ib, il, io))
        ls = lstar(f)
        if ls[0] is not None:
            wins.append((d['R'], d['S'], ls))
    if not wins:
        return 'REJECTED', wins
    return ('SUPPORTED' if min(w[2][0] for w in wins) <= 0.1 else 'WEAK'), wins


def near_misses(cells, ib, io, v, tau, score):
    out = []
    for d in cells:
        if d['tau'] != tau:
            continue
        for il in range(1, NL):
            r = diff_surv(d, v, ib, il, io) if score == 'surv' else diff_food(d, ib, il, io)
            if r[0] > 0 and not win(r) and (r[1] > 0 or r[2] > 0):
                out.append((d['R'], d['S'], LS[il], r))
    return out


if __name__ == '__main__':
    cells = load(sys.argv[1])
    ib9, io5 = FB.index(0.9), OVER.index(0.05)
    print('## Verdict at the main setting (f 0.9, overhead 0.05, tau 2, R >= 45)\n')
    for score in ('surv', 'food'):
        for v in (range(3) if score == 'surv' else [0]):
            vd, w = verdict(cells, ib9, io5, v, 2.0, score)
            print(f'- {score} {VAR[v] if score == "surv" else ""}: **{vd}**; cells with a win: {len(w)}; ' +
                  '; '.join(f'R{a} S{b} L*={fmt(c)}' for a, b, c in sorted(w)[:12]))
    print()
    for v in range(3):
        print(f'### Survival, break-even L*, main setting, severity {VAR[v]}\n')
        print(table_lstar(cells, ib9, io5, v, 2.0, 'surv') + '\n')
    print('### Food, break-even L*, main setting\n')
    print(table_lstar(cells, ib9, io5, 0, 2.0, 'food') + '\n')
    for il in (3, 4, 6):
        print(f'### Graded survival advantage, main severity, L = {LS[il]}, advantage [95% CI] best comparator\n')
        print(table_graded(cells, ib9, io5, 0, 2.0, il, 'surv') + '\n')
    print('### Graded survival advantage, capped severity, L = 0.1\n')
    print(table_graded(cells, ib9, io5, 2, 2.0, 4, 'surv') + '\n')
    print('### Graded food advantage, L = 1\n')
    print(table_graded(cells, ib9, io5, 0, 2.0, 6, 'food') + '\n')
    print('## Variants: verdict and number of cells with a win (R >= 45), survival main severity unless noted\n')
    print('| variant | surv verdict | surv win cells | food verdict | min L* surv |\n|---|---|---|---|---|')
    for name, ib, io, v, tau in [('main', ib9, io5, 0, 2.0)] + \
            [(f'f=0.8', FB.index(0.8), io5, 0, 2.0)] + \
            [(f'overhead {OVER[i]}', ib9, i, 0, 2.0) for i in range(len(OVER)) if i != io5] + \
            [(f'tau {t}', ib9, io5, 0, t) for t in (0.5, 8.0)] + \
            [(f'severity {VAR[k]}', ib9, io5, k, 2.0) for k in (1, 2)]:
        vs, ws = verdict(cells, ib, io, v, tau, 'surv'); vf, _ = verdict(cells, ib, io, 0, tau, 'food') if True else ('', 0)
        print(f'| {name} | {vs} | {len(ws)} | {vf} | ' + (fmt(min((w[2] for w in ws), key=lambda z: z[0])) if ws else 'none') + ' |')
    print('\n## Near-misses at the main setting (positive advantage, not a win; first 30)\n')
    for score in ('surv', 'food'):
        nm = near_misses(cells, ib9, io5, 0, 2.0, score)
        print(f'{score}: {len(nm)} cells. ' + '; '.join(f'R{a} S{b} L{c}: {r[0]:+.3f} [{r[1]:+.3f},{r[2]:+.3f}]' for a, b, c, r in nm[:30]))
        print()
