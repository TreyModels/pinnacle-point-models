"""P22 analysis. Usage: python analyze_p22.py CELLS.jsonl OUTDIR. Writes tables.md, summary.json, phase_map.png.
Rules are those in docs/prereg/p22_return_cycle.md (and Amendment 1). Thresholds are descriptive conventions."""
import sys, os, json
import numpy as np

MAIN = dict(f=0.9, kappa=0.05, tau=2.0, la=15)
BAR = 0.01
FS_ALL = [0.5, 0.7, 0.8, 0.9, 0.95, 0.99]
POINTS = [('tides (fortnight, moon read)', 0.04, 3), ('seasonal migration', 1, 3), ('El Nino / multi-year drought', 5, 0.75),
          ('decadal flood', 25, 1), ('great tsunami / quake', 100, 2), ('large volcanic event', 300, 1)]


def load(path):
    C = {}
    for ln in open(path):
        d = json.loads(ln)
        for k in ('null', 'persist', 'oracle', 'solo', 'solo35'):
            d[k] = np.array(d[k])
        d['inst'] = np.array(d['inst'])
        C[(d['R'], d['S'], d['tau'], d['la'])] = d
    return C


def ci(diff):
    m = diff.mean(); se = diff.std(ddof=1) / np.sqrt(len(diff))
    return m, m - 1.96 * se, m + 1.96 * se


def food_adv(c, f, kappa):
    fi = c['fs'].index(f)
    inst = c['inst'][:, fi] - kappa
    arms = {'null': c['null'], 'persist': c['persist'], 'solo': c['solo']}
    best = max(arms, key=lambda k: arms[k].mean())
    m, lo, hi = ci(inst - arms[best])
    return dict(adv=m, lo=lo, hi=hi, best=best, inst=inst.mean(), bestv=arms[best].mean())


def label(a):
    if a['lo'] > 0 and a['adv'] >= BAR: return 'W'      # win
    if a['lo'] > 0: return 's'                          # real but under the bar
    if a['adv'] > 0 and a['lo'] <= 0 <= a['hi'] and a['adv'] >= BAR: return 'p'   # positive, interval includes 0
    if a['hi'] < 0: return '-'                          # institution clearly worse
    return '.'


def solo_ratio(c):
    o = c['oracle'].mean()
    return c['solo35'].mean() / o if o > 1e-9 else float('nan')


def surv_adv(c, vi, kappa, f):
    names = c['surv_names']
    al = np.array([[[int(ch) for ch in s] for s in row] for row in c['alive'][vi:vi + 1]])[0]   # (arm, rep)
    nm = {n: i for i, n in enumerate(names)}
    arms = {k: al[nm[k]].astype(float) for k in ('null', 'persist', 'solo')}
    best = max(arms, key=lambda k: arms[k].mean())
    inst = al[nm[f'inst_k{kappa}_f{f}']].astype(float)
    m, lo, hi = ci(inst - arms[best])
    return dict(adv=m, lo=lo, hi=hi, best=best, inst=inst.mean(), bestv=arms[best].mean())


def grid_axes(C, tau, la):
    Rs = sorted({k[0] for k in C if k[2] == tau and k[3] == la})
    Ss = sorted({k[1] for k in C if k[2] == tau and k[3] == la})
    return Rs, Ss


def boundary(adv_fn, C, Rs, Ss, tau, la):
    """R*(S): first win in R, interpolated in log R on the lower bound. Returns dict S -> (value or None, note)."""
    out = {}
    for S in Ss:
        prev = None; res = (None, 'no win')
        for R in Rs:
            c = C.get((R, S, tau, la))
            if c is None: continue
            a = adv_fn(c)
            w = a['lo'] > 0 and a['adv'] >= BAR
            if w:
                if prev is None: res = (R, 'censored (win at smallest R)')
                else:
                    R0, l0 = prev; l1 = a['lo']
                    t = (0 - l0) / (l1 - l0) if l1 != l0 else 1.0
                    t = min(max(t, 0), 1)
                    res = (float(np.exp(np.log(R0) + t * (np.log(R) - np.log(R0)))), 'interpolated')
                break
            prev = (R, a['lo'])
        out[S] = res
    return out


def win_cells(adv_fn, C, Rs, Ss, tau, la):
    W = []
    for R in Rs:
        for S in Ss:
            c = C.get((R, S, tau, la))
            if c is None: continue
            a = adv_fn(c)
            if a['lo'] > 0 and a['adv'] >= BAR: W.append((R, S))
    return W


def verdict(W, C, tau, la):
    notes = []
    if not W: return 'REJECTED (no win anywhere)', notes
    tide = (0.04, 3) in W
    short = [(R, S) for R, S in W if R <= 3 and S >= 3]
    other = [(R, S) for R, S in W if R < 45 and not (solo_ratio(C[(R, S, tau, la)]) < 0.8)]
    if tide: return 'REJECTED (win at the tide point)', notes
    if short: return 'REJECTED (win at short R with high S: %s)' % short, notes
    if other: return 'MIXED (wins at R < 45 where solo learners reach 80%%: %s)' % other, other
    return 'SUPPORTED', notes


def fmt(a, nd=3):
    return f"{a['adv']:+.{nd}f} [{a['lo']:+.{nd}f}, {a['hi']:+.{nd}f}] {a['best'][0]}"


def main():
    path, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    C = load(path)
    T = []; J = {}
    Rs, Ss = grid_axes(C, MAIN['tau'], MAIN['la'])
    tau, la = MAIN['tau'], MAIN['la']
    n_cells = len(C)
    T.append(f'# P22 tables (made by analyze_p22.py from {n_cells} cells)\n')
    T.append('Entries: advantage of the institution over the best non-institutional arm, in V per person-year (a perfect '
             'forecaster earns 1), with 95% interval and the best arm (n null, p persistence, s solo). Main setting unless stated.\n')

    # --- 1. gross arms at main setting
    T.append('## 1. Net pay-off of each arm (main setting: f 0.9, kappa 0.05, tau 2, learn from 15). Rows R, columns S.\n')
    for arm in ('persist', 'solo', 'inst', 'oracle'):
        T.append(f'### {arm} (mean, V per person-year)\n')
        T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
        for R in Rs:
            row = []
            for S in Ss:
                c = C.get((R, S, tau, la))
                if c is None: row.append(''); continue
                if arm == 'inst': v = c['inst'][:, c['fs'].index(MAIN['f'])].mean() - MAIN['kappa']
                else: v = c[arm].mean()
                row.append(f'{v:.3f}')
            T.append(f'| {R} | ' + ' | '.join(row) + ' |')
        T.append('')

    # --- 2. graded phase map
    adv_main = lambda c: food_adv(c, MAIN['f'], MAIN['kappa'])
    T.append('## 2. Graded phase map, mean food (advantage [95% interval] best arm)\n')
    T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
    lab = {}
    for R in Rs:
        row = []
        for S in Ss:
            c = C.get((R, S, tau, la))
            if c is None: row.append(''); continue
            a = adv_main(c); lab[(R, S)] = label(a); row.append(fmt(a) + ' ' + lab[(R, S)])
        T.append(f'| {R} | ' + ' | '.join(row) + ' |')
    T.append('\nLabels: W = win (advantage at least 0.01 and lower bound above 0); s = real but under the bar (lower bound above 0, '
             'advantage under 0.01); p = positive, advantage at least 0.01, interval includes 0; - = institution clearly worse '
             '(upper bound below 0); . = no clear difference or negative.\n')
    T.append('### Symbol map (food), with solo-hard cells marked *\n')
    T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
    for R in Rs:
        row = []
        for S in Ss:
            c = C.get((R, S, tau, la))
            if c is None: row.append(''); continue
            sh = '*' if solo_ratio(c) < 0.8 else ''
            row.append(lab[(R, S)] + sh)
        T.append(f'| {R} | ' + ' | '.join(row) + ' |')
    T.append('\n(* = solo learners aged 33 to 37 earn under 80% of the oracle.) Solo/oracle ratio at age 35:\n')
    T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
    for R in Rs:
        T.append(f'| {R} | ' + ' | '.join(f"{solo_ratio(C[(R, S, tau, la)]):.2f}" for S in Ss) + ' |')
    T.append('')

    W = win_cells(adv_main, C, Rs, Ss, tau, la)
    v, other = verdict(W, C, tau, la)
    J['verdict_food'] = v; J['win_cells'] = W; J['mixed_cells'] = other
    T.append(f'## 3. Verdict (food, main setting): {v}\n')
    T.append(f'Win cells: {len(W)} of {len(Rs) * len(Ss)}.\n')
    sub = [(R, S, fmt(adv_main(C[(R, S, tau, la)]))) for R in Rs for S in Ss if lab.get((R, S)) in ('s', 'p')]
    T.append('### Real or possible advantage that falls short of the pre-set bar (food)\n')
    T.append('| R | S | advantage [95%] best | label |'); T.append('|---|---|---|---|')
    for R in Rs:
        for S in Ss:
            if lab.get((R, S)) in ('s', 'p'):
                T.append(f'| {R} | {S} | {fmt(adv_main(C[(R, S, tau, la)]))} | {lab[(R, S)]} |')
    T.append('')

    # --- 4. boundary and robustness
    T.append('## 4. Boundary R*(S) and robustness\n')
    variants = [('main', MAIN['tau'], MAIN['la'], MAIN['f'], MAIN['kappa']), ('kappa 0.025', tau, la, 0.9, 0.025),
                ('kappa 0.10', tau, la, 0.9, 0.10), ('f 0.8', tau, la, 0.8, 0.05), ('f 0.99', tau, la, 0.99, 0.05),
                ('tau 0.5', 0.5, 15, 0.9, 0.05), ('tau 8', 8.0, 15, 0.9, 0.05), ('learn from 5', 2.0, 5, 0.9, 0.05)]
    B = {}; VV = {}
    for name, tu, l, f, k in variants:
        if not any(key[2] == tu and key[3] == l for key in C): continue
        Rv, Sv = grid_axes(C, tu, l)
        fn = (lambda c, f=f, k=k: food_adv(c, f, k))
        B[name] = boundary(fn, C, Rv, Sv, tu, l)
        Wv = win_cells(fn, C, Rv, Sv, tu, l)
        VV[name] = (verdict(Wv, C, tu, l)[0], len(Wv))
    T.append('| S | ' + ' | '.join(B.keys()) + ' |'); T.append('|---|' + '---|' * len(B))
    for S in Ss:
        row = []
        for nme in B:
            val, note = B[nme].get(S, (None, ''))
            row.append('none' if val is None else (f'<= {val:g}' if 'censored' in note else f'{val:.3g}'))
        T.append(f'| {S} | ' + ' | '.join(row) + ' |')
    T.append('\nVerdict and number of win cells by variant:\n')
    for nme, (vv, nw) in VV.items(): T.append(f'- {nme}: {vv}; {nw} win cells')
    moved = {}
    for nme in B:
        if nme == 'main': continue
        cnt = 0; tot = 0; detail = []
        for S in Ss:
            m0 = B['main'][S][0]
            if m0 is None: continue
            tot += 1
            m1 = B[nme].get(S, (None, ''))[0]
            if m1 is None or m1 / m0 > 2 or m1 / m0 < 0.5: cnt += 1; detail.append(S)
        moved[nme] = (cnt, tot, detail)
    T.append('\nRows of S (with a main-setting win) where R*(S) moves by more than a factor of 2, or a win appears or disappears:\n')
    for nme, (cnt, tot, det) in moved.items(): T.append(f'- {nme}: {cnt} of {tot} rows; S = {det}')
    # also S where variant has a win but main has none
    for nme in B:
        if nme == 'main': continue
        new = [S for S in Ss if B['main'][S][0] is None and B[nme].get(S, (None,))[0] is not None]
        if new: T.append(f'- {nme}: win appears at S = {new} (no win in main)')
    J['moved'] = {k: [v[0], v[1], v[2]] for k, v in moved.items()}
    J['verdicts'] = {k: v[0] for k, v in VV.items()}
    J['boundary_main'] = {str(S): B['main'][S][0] for S in Ss}

    # --- 5. fidelity and cost slices
    T.append('\n## 5. Advantage by fidelity and cost at selected cells (food)\n')
    for (R, S) in [(0.04, 3), (1, 3), (5, 0.75), (10, 1), (25, 1), (100, 2), (300, 1), (1000, 2)]:
        c = C.get((R, S, tau, la))
        if c is None: continue
        T.append(f'### R = {R}, S = {S}\n')
        T.append('| f \\ kappa | ' + ' | '.join(str(k) for k in (0.01, 0.025, 0.05, 0.1, 0.2)) + ' |'); T.append('|---|---|---|---|---|---|')
        for f in FS_ALL:
            T.append(f'| {f} | ' + ' | '.join(fmt(food_adv(c, f, k)) for k in (0.01, 0.025, 0.05, 0.1, 0.2)) + ' |')
        T.append('')

    # --- 6. literature points
    T.append('## 6. Labelled points (R from the literature; S is a judgement [A])\n')
    T.append('| point | R | S | persist | solo | institution (f 0.9, kappa 0.05) | advantage food [95%] | survival adv (main severity) [95%] |')
    T.append('|---|---|---|---|---|---|---|---|')
    J['points'] = {}
    for nm, R, S in POINTS:
        c = C.get((R, S, tau, la))
        if c is None: continue
        a = adv_main(c)
        sa = surv_adv(c, 0, 0.05, 0.9) if 'alive' in c else None
        T.append(f"| {nm} | {R} | {S} | {c['persist'].mean():+.3f} | {c['solo'].mean():+.3f} | {c['inst'][:, c['fs'].index(0.9)].mean() - 0.05:+.3f} | {fmt(a)} {label(a)} | " + (fmt(sa) if sa else '') + ' |')
        J['points'][nm] = dict(R=R, S=S, adv=a['adv'], lo=a['lo'], hi=a['hi'], best=a['best'])

    # --- 7. survival
    T.append('\n## 7. Survival (band food stock, last 1,000 years, 400 replicates)\n')
    vnames = ['main (ell_ann 0.10)', 'mild (ell_ann 0.03)', 'capped (event loss at most 1.0)']
    for vi, vn in enumerate(vnames):
        adv_s = lambda c, vi=vi: surv_adv(c, vi, 0.05, 0.9)
        cells = {(R, S): adv_s(C[(R, S, tau, la)]) for R in Rs for S in Ss if (R, S, tau, la) in C and 'alive' in C[(R, S, tau, la)]}
        T.append(f'### Survival advantage, {vn}: institution (f 0.9, kappa 0.05) minus best non-institutional arm\n')
        T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
        for R in Rs:
            T.append(f'| {R} | ' + ' | '.join((fmt(cells[(R, S)], 2) + ' ' + label(cells[(R, S)])) if (R, S) in cells else '' for S in Ss) + ' |')
        Ws = [k for k, a in cells.items() if a['lo'] > 0 and a['adv'] >= BAR]
        # verdict by the same rules
        tide = (0.04, 3) in Ws; short = [k for k in Ws if k[0] <= 3 and k[1] >= 3]
        oth = [k for k in Ws if k[0] < 45 and not solo_ratio(C[(k[0], k[1], tau, la)]) < 0.8]
        vs = 'REJECTED (no win)' if not Ws else 'REJECTED (tide point)' if tide else 'REJECTED (short R, high S)' if short else ('MIXED' if oth else 'SUPPORTED')
        T.append(f'\nSurvival verdict ({vn}): {vs}; {len(Ws)} win cells. Wins at R < 45 outside solo-hard cells: {oth}\n')
        J[f'verdict_surv_{vi}'] = vs
        if vi == 0:
            T.append('Survival probability of each arm at S = 1 and S = 3 (main severity), and the institution (f 0.9, kappa 0.05):\n')
            T.append('| R | S | null | persist | solo | oracle | inst |'); T.append('|---|---|---|---|---|---|---|')
            for R in Rs:
                for S in (1, 3):
                    c = C.get((R, S, tau, la))
                    if c is None or 'alive' not in c: continue
                    nmx = {n: i for i, n in enumerate(c['surv_names'])}
                    al = lambda n: np.mean([int(ch) for ch in c['alive'][0][nmx[n]]])
                    T.append(f"| {R} | {S} | {al('null'):.2f} | {al('persist'):.2f} | {al('solo'):.2f} | {al('oracle'):.2f} | {al('inst_k0.05_f0.9'):.2f} |")
            T.append('')
    # growth advantage
    T.append('### Geometric growth rate (mean ln change per year, main severity): institution (f 0.9, kappa 0.05) minus best non-institutional arm\n')
    T.append('| R \\ S | ' + ' | '.join(str(s) for s in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
    for R in Rs:
        row = []
        for S in Ss:
            c = C.get((R, S, tau, la))
            if c is None or 'growth_main' not in c: row.append(''); continue
            g = np.array(c['growth_main']); nmx = {n: i for i, n in enumerate(c['surv_names'])}   # (arm, rep)
            best = max(('null', 'persist', 'solo'), key=lambda k: g[nmx[k]].mean())
            m, lo, hi = ci(g[nmx['inst_k0.05_f0.9']] - g[nmx[best]])
            row.append(f'{m:+.4f} [{lo:+.4f}, {hi:+.4f}] {best[0]}')
        T.append(f'| {R} | ' + ' | '.join(row) + ' |')

    # --- 8. ceiling
    T.append('\n## 8. Ceiling at very long R: ledger gross pay-off as a share of the oracle, and advantage (food)\n')
    long_R = [R for R in Rs if R >= 70]
    for S in (1, 2, 3):
        T.append(f'### S = {S}: ledger gross / oracle (and food advantage over best non-institutional arm at kappa 0.05)\n')
        T.append('| f \\ R | ' + ' | '.join(str(R) for R in long_R) + ' |'); T.append('|---|' + '---|' * len(long_R))
        for f in FS_ALL:
            row = []
            for R in long_R:
                c = C.get((R, S, tau, la))
                if c is None: row.append(''); continue
                o = c['oracle'].mean(); g = c['inst'][:, c['fs'].index(f)].mean()
                a = food_adv(c, f, 0.05)
                row.append(f"{g / o:.2f} ({a['adv']:+.2f}{label(a) if label(a) in 'Ws' else ''})" if o > 1e-9 else '')
            T.append(f'| {f} | ' + ' | '.join(row) + ' |')
        T.append('')
    # peak R of advantage per f
    pk = {}
    for f in FS_ALL:
        for S in Ss:
            best = None
            for R in Rs:
                c = C.get((R, S, tau, la))
                if c is None: continue
                a = food_adv(c, f, 0.05)
                if a['lo'] > 0 and (best is None or a['adv'] > best[1]): best = (R, a['adv'])
            pk[(f, S)] = best
    T.append('Peak-advantage R (food, kappa 0.05) and last R with a positive lower bound, by f and S:\n')
    T.append('| f | ' + ' | '.join(f'S={S}' for S in Ss) + ' |'); T.append('|---|' + '---|' * len(Ss))
    for f in FS_ALL:
        row = []
        for S in Ss:
            pos = [R for R in Rs if (R, S, tau, la) in C and food_adv(C[(R, S, tau, la)], f, 0.05)['lo'] > 0]
            row.append(f"peak {pk[(f, S)][0]} ({pk[(f, S)][1]:+.2f}); range {min(pos)}-{max(pos)}" if pos else 'none')
        T.append(f'| {f} | ' + ' | '.join(row) + ' |')
    open(os.path.join(outdir, 'tables.md'), 'w').write('\n'.join(T) + '\n')
    json.dump(J, open(os.path.join(outdir, 'summary.json'), 'w'), indent=1, default=str)

    # --- PNG
    try:
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        from matplotlib.colors import ListedColormap
        col = {'W': 3, 's': 2, 'p': 1, '.': 0, '-': -1}
        fig, axs = plt.subplots(1, 2, figsize=(12, 5.5))
        ax = axs[0]
        Z = np.array([[col[lab[(R, S)]] if (R, S) in lab else np.nan for R in Rs] for S in Ss])
        ax.imshow(Z, origin='lower', cmap=ListedColormap(['#d9a5a5', '#eeeeee', '#fff0b3', '#f4c06a', '#2f7d4f']), vmin=-1, vmax=3, aspect='auto')
        for i, S in enumerate(Ss):
            for j, R in enumerate(Rs):
                if solo_ratio(C[(R, S, tau, la)]) < 0.8: ax.text(j, i, '*', ha='center', va='center', fontsize=8)
        ax.set_xticks(range(len(Rs))); ax.set_xticklabels([str(R) for R in Rs], rotation=60, fontsize=7)
        ax.set_yticks(range(len(Ss))); ax.set_yticklabels([str(S) for S in Ss]); ax.set_xlabel('return period R (years)'); ax.set_ylabel('cue S (d-prime)')
        ax.set_title('Mean food: green win, orange real but under bar,\nyellow positive unclear, grey none, red worse; * solo-hard', fontsize=9)
        for nm, R, S in POINTS:
            if R in Rs and S in Ss: ax.plot(Rs.index(R), Ss.index(S), 'k^', ms=5)
        ax = axs[1]
        cells = {(R, S): surv_adv(C[(R, S, tau, la)], 0, 0.05, 0.9) for R in Rs for S in Ss if (R, S, tau, la) in C and 'alive' in C[(R, S, tau, la)]}
        Z = np.array([[col[label(cells[(R, S)])] if (R, S) in cells else np.nan for R in Rs] for S in Ss])
        ax.imshow(Z, origin='lower', cmap=ListedColormap(['#d9a5a5', '#eeeeee', '#fff0b3', '#f4c06a', '#2f7d4f']), vmin=-1, vmax=3, aspect='auto')
        ax.set_xticks(range(len(Rs))); ax.set_xticklabels([str(R) for R in Rs], rotation=60, fontsize=7)
        ax.set_yticks(range(len(Ss))); ax.set_yticklabels([str(S) for S in Ss]); ax.set_xlabel('return period R (years)')
        ax.set_title('Survival over 1,000 years (main severity), same colours', fontsize=9)
        plt.tight_layout(); plt.savefig(os.path.join(outdir, 'phase_map.png'), dpi=130)
    except Exception as e:
        print('png failed', e)


if __name__ == '__main__':
    main()
