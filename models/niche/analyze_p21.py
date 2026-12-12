"""P21 analysis: applies the pre-registered rules (docs/prereg/p21_niche.md) cell by cell.
Usage: python analyze_p21.py results/p21/p21_runs.jsonl.gz > results/p21/tables.md"""
import json, os, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import dig_p21

LEADS = (1, 3, 7, 14); NOISE = (0, 8, 32, 128); GMEET = (0.0, 0.5, 1.0, 2.0)
CENS = 150
VARIANTS = ['base', 'lore_fixed', 'lore_priced', 'trace', 'decoy', 'trace_lore_fixed', 'trace_lore_priced',
            'moon', 'scrambled']
RNG = np.random.default_rng(2021)
NB = 2000


def realistic(g, nn):
    return g in (0.0, 0.5) and nn in (0, 8, 32)


def vname(r):
    if r['arm'] in ('lore', 'trace_lore'):
        return r['arm'] + ('_priced' if r['priced'] else '_fixed')
    return r['arm']


def load(path):
    import gzip
    fh = gzip.open(path, "rt") if path.endswith(".gz") else open(path)
    rows = [json.loads(l) for l in fh]
    D = defaultdict(dict)    # (L,g,nn) -> variant -> seed -> row
    for r in rows:
        D[(r['L'], r['gmeet'], r['n_noise'])].setdefault(vname(r), {})[r['seed']] = r
    seeds = sorted({r['seed'] for r in rows})
    complete = [s for s in seeds if all(s in D[(L, g, nn)].get(v, {})
                                        for L in LEADS for g in GMEET for nn in NOISE for v in VARIANTS)]
    return D, complete


def rel(r):
    return CENS if r['relight'] is None else r['relight']


def med_ci(x):
    x = np.asarray(x, float); n = len(x)
    idx = RNG.integers(0, n, (NB, n))
    b = np.median(x[idx], 1)
    return float(np.median(x)), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def ratio_med_ci(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); n = len(a)
    idx = RNG.integers(0, n, (NB, n))
    r = np.median(a[idx], 1) / np.maximum(np.median(b[idx], 1), 1e-9)
    return float(np.median(a) / max(np.median(b), 1e-9)), float(np.percentile(r, 2.5)), float(np.percentile(r, 97.5))


def mean_ci(x):
    x = np.asarray(x, float); n = len(x)
    idx = RNG.integers(0, n, (NB, n))
    b = x[idx].mean(1)
    return float(x.mean()), float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def ratio_mean_ci(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float); n = len(a)
    idx = RNG.integers(0, n, (NB, n))
    r = a[idx].mean(1) / np.where(np.abs(b[idx].mean(1)) < 1e-9, np.nan, b[idx].mean(1))
    return float(a.mean() / b.mean()) if abs(b.mean()) > 1e-9 else float('inf'), \
        float(np.nanpercentile(r, 2.5)), float(np.nanpercentile(r, 97.5))


def fmt(t, d=1):
    return f'{t[0]:.{d}f} ({t[1]:.{d}f}-{t[2]:.{d}f})'


def fmed(t):
    s = fmt(t, 0)
    return ('>150' if t[0] >= CENS else s)


def overall(cells):
    """cells: list of (realistic?, judged?, holds?)"""
    j = [(re, h) for re, jd, h in cells if jd]
    r = [h for re, h in j if re]; hi = [h for re, h in j if not re]
    if r and all(r):
        return 'holds in every realistic cell'
    if any(r):
        return f'holds in some realistic cells ({sum(r)} of {len(r)})'
    if any(hi):
        return f'holds only in high cells ({sum(hi)} of {len(hi)})'
    return 'holds nowhere'


def main():
    D, S = load(sys.argv[1])
    P = print
    P('# P21 tables\n')
    P(f'Complete seeds used: {len(S)} (paired across every cell). Worlds per cell: {len(S)}.\n')
    get = lambda c, v, k: [D[c][v][s][k] for s in S]
    getrel = lambda c, v: [rel(D[c][v][s]) for s in S]

    # ---------------------------------------------------------------- relight table
    P('## Relight after a 100-year break (median years; censored at 150; 95% bootstrap CI)\n')
    P('| L | g | n_noise | base pre-break working share | base | lore fixed | lore priced | trace | decoy | trace+lore fixed | trace+lore priced | moon | scrambled | share censored (base / trace / decoy) |')
    P('|' + '---|' * 14)
    niche_cells, stim_cells, rev_cells = [], [], []
    niche_rows = []
    for nn in NOISE:
        for g in GMEET:
            for L in LEADS:
                c = (L, g, nn)
                pw = np.array(get(c, 'base', 'pre_work'))
                judged = (pw >= 0.5).mean() >= 0.5
                med = {v: med_ci(getrel(c, v)) for v in VARIANTS}
                cens = [np.mean(np.array(getrel(c, v)) >= CENS) for v in ('base', 'trace', 'decoy')]
                P(f'| {L} | {g} | {nn} | {pw.mean():.2f} | ' + ' | '.join(fmed(med[v]) for v in VARIANTS) +
                  f' | {cens[0]:.2f} / {cens[1]:.2f} / {cens[2]:.2f} |')
                mb, mt, md = med['base'][0], med['trace'][0], med['decoy'][0]
                holds = (mt <= 0.5 * mb) and (md > 0.5 * mb)
                niche_cells.append((realistic(g, nn), judged, holds))
                rt = ratio_med_ci(getrel(c, 'trace'), getrel(c, 'decoy'))
                stim_cells.append((realistic(g, nn), judged, rt[2] >= 1.0))
                niche_rows.append((c, judged, holds, mt / max(mb, 1e-9), md / max(mb, 1e-9), rt))
                if nn in (32, 128):
                    rl = ratio_med_ci(getrel(c, 'lore_priced'), getrel(c, 'trace'))
                    rev_cells.append((c, med['lore_priced'][0] < mt and rl[2] < 1.0, rl))
    P()
    # ---------------------------------------------------------------- niche
    P('## Rule: niche beats lore (trace relight <= 0.5 x base, decoy not)\n')
    P('| L | g | n_noise | judged | trace / base | decoy / base | trace / decoy (95% CI) | cell passes |')
    P('|---|---|---|---|---|---|---|---|')
    for c, jd, h, a, b, rt in niche_rows:
        P(f'| {c[0]} | {c[1]} | {c[2]} | {"yes" if jd else "no"} | {a:.2f} | {b:.2f} | {fmt(rt, 2)} | {"PASS" if (h and jd) else ("-" if not jd else "no")} |')
    P(f'\n**Niche rule overall: {overall(niche_cells)}.**\n')
    nst = [h for re, jd, h in stim_cells if jd]
    P(f'**Stimulus rule: trace no faster than decoy in {sum(nst)} of {len(nst)} judged cells** '
      f'({"stimulus enhancement only" if nst and all(nst) else "not in every cell"}).\n')

    # ---------------------------------------------------------------- coordination
    P('## Rule: coordination (shared-presence days a year, last 50 burn-in years)\n')
    P('| L | g | n_noise | base | moon | scrambled | moon / base (95% CI) | scrambled / base (95% CI) | cell passes |')
    P('|---|---|---|---|---|---|---|---|---|')
    coord_cells = []
    for nn in NOISE:
        for g in GMEET:
            for L in LEADS:
                c = (L, g, nn)
                b, m, s_ = (get(c, v, 'pre_shared') for v in ('base', 'moon', 'scrambled'))
                rm, rs = ratio_mean_ci(m, b), ratio_mean_ci(s_, b)
                h = rm[0] >= 2 and rs[0] < 2
                coord_cells.append((realistic(g, nn), True, h))
                P(f'| {L} | {g} | {nn} | {np.mean(b):.1f} | {np.mean(m):.1f} | {np.mean(s_):.1f} | {fmt(rm, 2)} | {fmt(rs, 2)} | {"PASS" if h else "no"} |')
    P(f'\n**Coordination rule overall: {overall(coord_cells)}.**\n')

    # ---------------------------------------------------------------- whole theory
    P('## Rule: baseline within 25% of the best arm (tide income per band-year, 150 years after the return)\n')
    P('| L | g | n_noise | realistic | base | best arm | best | base / best | within 25% |')
    P('|---|---|---|---|---|---|---|---|---|')
    whole_real, gain_cells = [], []
    for nn in NOISE:
        for g in GMEET:
            for L in LEADS:
                c = (L, g, nn)
                inc = {v: np.mean(get(c, v, 'post_inc')) for v in VARIANTS}
                bv = max(inc, key=inc.get); best = inc[bv]; base = inc['base']
                if base > 0:
                    w = base >= 0.75 * best
                else:
                    w = (best - base) <= 0.25 * abs(best)
                if realistic(g, nn):
                    whole_real.append(w)
                gain_cells.append((realistic(g, nn), True, not w))
                ci = ratio_mean_ci(get(c, 'base', 'post_inc'), get(c, bv, 'post_inc'))
                P(f'| {L} | {g} | {nn} | {"yes" if realistic(g, nn) else "no"} | {base:.1f} | {bv} | {best:.1f} | {fmt(ci, 2)} | {"yes" if w else "NO"} |')
    P(f'\n**Whole-theory rule: baseline within 25% of the best arm in {sum(whole_real)} of {len(whole_real)} realistic cells'
      f' ({"PASS: the tide problem needed nothing new" if all(whole_real) else "does not hold everywhere realistic"}).**\n')
    P(f'**Best arm beats base by more than 25%: {overall(gain_cells)}.**\n')

    # ---------------------------------------------------------------- reverse
    P('## Reverse check: priced lore against trace, hard search (n_noise 32 and 128)\n')
    P('| L | g | n_noise | lore priced / trace, median relight (95% CI) | lore beats trace |')
    P('|---|---|---|---|---|')
    for c, h, rl in rev_cells:
        P(f'| {c[0]} | {c[1]} | {c[2]} | {fmt(rl, 2)} | {"YES" if h else "no"} |')
    nrev = sum(h for _, h, _ in rev_cells)
    P(f'\n**Reverse check: lore beats trace in {nrev} of {len(rev_cells)} cells '
      f'({"P17 crowding an artefact: lore ratchet back in play" if nrev > len(rev_cells) / 2 else "lore ratchet not back in play"}).**\n')

    # ---------------------------------------------------------------- diagnostics
    P('## Diagnostics (pooled over L and g; means)\n')
    P('| n_noise | variant | pre-break working share | free slots pre-break | free slots at break end | traces at return | tide income pre-break | tide income after return |')
    P('|---|---|---|---|---|---|---|---|')
    for nn in NOISE:
        for v in VARIANTS:
            cs = [(L, g, nn) for L in LEADS for g in GMEET]
            m = lambda k: np.mean([np.mean(get(c, v, k)) for c in cs])
            P(f'| {nn} | {v} | {m("pre_work"):.2f} | {m("pre_free"):.2f} | {m("break_end_free"):.2f} | {m("traces_at_return"):.0f} | {m("pre_inc"):.1f} | {m("post_inc"):.1f} |')
    P()
    P('## P17 replication (descriptive): fixed lore against base, median relight ratio, pooled over g\n')
    P('| n_noise | L=1 | L=3 | L=7 | L=14 |')
    P('|---|---|---|---|---|')
    for nn in NOISE:
        cells = []
        for L in LEADS:
            a = sum((getrel((L, g, nn), 'lore_fixed') for g in GMEET), [])
            b = sum((getrel((L, g, nn), 'base') for g in GMEET), [])
            cells.append(fmt(ratio_med_ci(a, b), 2))
        P(f'| {nn} | ' + ' | '.join(cells) + ' |')
    P()

    # ---------------------------------------------------------------- dig filter
    P('## Dig filter (g = 0, fixed pricing, pooled over L)\n')
    P('AUC against base: 0.5 = a digger cannot tell; above 0.6 or below 0.4 = could tell.\n')
    P('| n_noise | arm | layers | mean gaps of 5,000+ y | share of sites with 2+ gaps | positive-layer share | AUC gaps | AUC positive share | could tell |')
    P('|---|---|---|---|---|---|---|---|---|')
    tell_any = []
    for nn in NOISE:
        curves = {}
        for v in VARIANTS:
            cs = [(L, 0.0, nn) for L in LEADS]
            cv = np.mean([D[c][v][s]['vis_curve'] for c in cs for s in S], 0)
            st = np.mean([D[c][v][s]['vis_pre'] for c in cs for s in S])
            curves[v] = (cv.tolist(), float(st))
        for r in dig_p21.compare(curves, seed=nn):
            tell = (r['auc_gaps'] > 0.6 or r['auc_gaps'] < 0.4 or r['auc_pos'] > 0.6 or r['auc_pos'] < 0.4)
            if r['arm'] != 'base':
                tell_any.append((nn, r['arm'], r['layers'], tell))
            P(f"| {nn} | {r['arm']} | {r['layers']} | {r['mean_gaps']:.2f} | {r['share_2plus']:.2f} | {r['pos_share']:.2f} | {r['auc_gaps']:.2f} | {r['auc_pos']:.2f} | {'yes' if tell and r['arm'] != 'base' else '-'} |")
    n_tell = sum(t for *_, t in tell_any)
    P(f'\n**Dig filter: a digger could tell an arm from base in {n_tell} of {len(tell_any)} arm x layer x n_noise comparisons.**')
    if n_tell:
        P('Distinguishable: ' + '; '.join(f'{a} (n_noise {n}, {l} layers)' for n, a, l, t in tell_any if t))


if __name__ == '__main__':
    main()
