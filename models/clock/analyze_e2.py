"""Analyse E2 outputs. python analyze_e2.py <results/e2 dir>. Writes tables.md and summary.json."""
import sys, os, json, numpy as np
D = sys.argv[1] if len(sys.argv) > 1 else '../../results/e2'
rng = np.random.default_rng(7)
def load(f):
    p = os.path.join(D, f)
    return [json.loads(l) for l in open(p)] if os.path.exists(p) else []
A, B, C = load('stageA.jsonl'), load('stageB.jsonl'), load('stageC.jsonl')
TS = [15, 30, 60, 120, 240, 480, 960, 1920]
QS = [0.0005, 0.002, 0.008]; DS = [0.0002, 0.001, 0.004]; QM, DM = 0.002, 0.001

def boot(x, f=np.mean, n=2000):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) == 0: return (np.nan,) * 3
    idx = rng.integers(0, len(x), (n, len(x)))
    v = np.array([f(x[i]) for i in idx])
    return float(f(x)), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
def ratio_boot(a, b, n=2000):
    a, b = np.asarray(a, float), np.asarray(b, float)
    idx = rng.integers(0, len(a), (n, len(a)))
    v = a[idx].mean(1) / np.maximum(b[idx].mean(1), 1e-12)
    return float(a.mean() / max(b.mean(), 1e-12)), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))
def fmt(t, p=3): return '%.*f [%.*f, %.*f]' % (p, t[0], p, t[1], p, t[2])
def sel(rows, **kw): return [r for r in rows if all(r.get(k) == v for k, v in kw.items())]
def byseed(rows, m):
    return {r['seed']: r[m] for r in rows}
def paired(rows1, rows2, m):
    a, b = byseed(rows1, m), byseed(rows2, m); s = sorted(set(a) & set(b))
    return np.array([a[i] for i in s]), np.array([b[i] for i in s])
out = []; summ = {}
def P(s=''): out.append(s)

# ---------- Stage A ----------
if A:
    P('## Stage A: encounters over the whole error grid (clock only, 600 years, 20 seeds)\n')
    P('E = rendezvous meeting days per band per year. hit = share of arrivals that found someone.\n')
    P('### Main error level (q = %g, d = %g)\n' % (QM, DM))
    P('| T (days) | none E | perfect E | local E | moon E | local / perfect | moon / local [95%] | local hit | moon hit |')
    P('|---|---|---|---|---|---|---|---|---|')
    tfail = None; tpull = None; rows_main = []
    for T in TS:
        rn = sel(A, regime='none', T=T); rp = sel(A, regime='perfect', T=T)
        rl = sel(A, regime='local', T=T, q=QM, d=DM); rm = sel(A, regime='moon', T=T, q=QM, d=DM)
        if not rl: continue
        e = lambda r, m='enc_rv': np.mean([x[m] for x in r])
        l, m_ = paired(rl, rm, 'enc_rv')
        rr = ratio_boot(m_, l); dd = boot(m_ - l)
        lp = e(rl) / e(rp)
        if tfail is None and lp <= 0.75: tfail = T
        if tpull is None and rr[0] >= 1.25 and dd[1] > 0: tpull = T
        P('| %d | %.3f | %.3f | %.3f | %.3f | %.2f | %s | %.2f | %.2f |' % (T, e(rn, 'enc'), e(rp), e(rl), e(rm), lp, fmt(rr, 2), e(rl, 'hit'), e(rm, 'hit')))
    summ['A_main'] = dict(T_fail_local=tfail, T_pull_moon_encounters=tpull)
    P('\nLocal fails (E <= 0.75 of perfect) at T = %s days. Moon pulls ahead on encounters (ratio >= 1.25, interval above 0) at T = %s days.\n' % (tfail, tpull))
    P('### Threshold by error level\n')
    P('First T where local E <= 0.75 of perfect (Tfail), first T where moon E / local E >= 1.25 with interval above 0 (Tpull). "-" = not within 1,920 days.\n')
    P('| q per unit | d | Tfail | Tpull | moon / local at 240 d | moon / local at 960 d |')
    P('|---|---|---|---|---|---|')
    grid = {}
    for q in QS:
        for d in DS:
            tf = tp = None; r240 = r960 = ''
            for T in TS:
                rp = sel(A, regime='perfect', T=T); rl = sel(A, regime='local', T=T, q=q, d=d); rm = sel(A, regime='moon', T=T, q=q, d=d)
                if not rl or not rp: continue
                if tf is None and np.mean([x['enc_rv'] for x in rl]) <= 0.75 * np.mean([x['enc_rv'] for x in rp]): tf = T
                l, m_ = paired(rl, rm, 'enc_rv'); rr = ratio_boot(m_, l); dd = boot(m_ - l)
                if tp is None and rr[0] >= 1.25 and dd[1] > 0: tp = T
                if T == 240: r240 = fmt(rr, 2)
                if T == 960: r960 = fmt(rr, 2)
            grid['q%g_d%g' % (q, d)] = dict(Tfail=tf, Tpull=tp)
            P('| %g | %g | %s | %s | %s | %s |' % (q, d, tf or '-', tp or '-', r240, r960))
    summ['A_grid'] = grid

# ---------- Stage B ----------
def stageB(arm, rows, label):
    P('\n## %s\n' % label)
    P('Seeds paired. Entries are mean [95% bootstrap]. M2 = share of band-years with a forecaster. S40 = 40-year adult survival.\n')
    for m, nm, pr in (('enc_rv', 'rendezvous meeting days per band-year (E)', 2), ('cover', 'share of band-years with any meeting', 3), ('bandfc', 'M2: band-years with a forecaster', 3), ('surv40', 'S40: 40-year adult survival', 3), ('held90', 'M1: forecast held in 90%+ of last 1,000 years', 2)):
        regs = ('none', 'local', 'moon') + (('perfect',) if arm == 'none' else ())
        P('### %s\n' % nm)
        P('| T | ' + ' | '.join(regs) + ' | moon - local | moon - none | local - none |')
        P('|---|' + '---|' * (len(regs) + 3))
        for T in TS:
            cells = {r: sel(rows, arm=arm, regime=r, T=T) for r in regs}
            if not cells['local']: continue
            ln = [fmt(boot([x[m] for x in cells[r]]), pr) for r in regs]
            def dif(a, b):
                x, y = paired(cells[a], cells[b], m); return fmt(boot(x - y), pr)
            P('| %d | %s | %s | %s | %s |' % (T, ' | '.join(ln), dif('moon', 'local'), dif('moon', 'none'), dif('local', 'none')))
        P()
    # rules
    res = {}
    t_enc = t_dn = None; near = []; rev = []
    for T in TS:
        cl = sel(rows, arm=arm, regime='local', T=T); cm = sel(rows, arm=arm, regime='moon', T=T)
        if not cl: continue
        l, m_ = paired(cl, cm, 'enc_rv'); rr = ratio_boot(m_, l); dd = boot(m_ - l)
        enc_ok = rr[0] >= 1.25 and dd[1] > 0
        if enc_ok and t_enc is None: t_enc = T
        f_l, f_m = paired(cl, cm, 'bandfc'); s_l, s_m = paired(cl, cm, 'surv40')
        d2 = boot(f_m - f_l); d40 = boot(s_m - s_l)
        ok2 = d2[1] > 0 and d2[0] >= 0.05; ok40 = d40[1] > 0 and d40[0] >= 0.02
        if (ok2 or ok40) and t_dn is None: t_dn = T
        for nm_, d_, thr in (('M2', d2, 0.05), ('S40', d40, 0.02)):
            ci_pos = d_[1] > 0; big = d_[0] >= thr
            if ci_pos != big and (ci_pos or d_[0] >= 0.8 * thr):
                near.append('T=%d %s diff %s: %s' % (T, nm_, fmt(d_), 'interval above 0 but below size threshold %g' % thr if ci_pos else 'size ok-ish but interval includes 0'))
            if d_[2] < 0 and abs(d_[0]) >= thr: rev.append('T=%d %s moon below local %s' % (T, nm_, fmt(d_)))
        res[T] = dict(enc_ratio=rr, enc_diff=dd, M2_diff=d2, S40_diff=d40)
    P('### Rules (arm %s)\n' % arm)
    P('- Moon pulls ahead on encounters (rule 2): T = %s days.' % t_enc)
    P('- Moon pulls ahead downstream (rule 3: M2 diff >= 0.05 or S40 diff >= 0.02, interval above 0): T = %s days.' % t_dn)
    P('- Near-misses: %s' % ('; '.join(near) if near else 'none'))
    P('- Reverse (moon below local): %s' % ('; '.join(rev) if rev else 'none'))
    verdict = 'SUPPORTED' if (t_enc and t_dn) else ('PARTIAL (encounters only)' if t_enc else 'NOT SUPPORTED')
    P('- Verdict: **%s**\n' % verdict)
    summ['B_' + arm] = dict(T_enc=t_enc, T_down=t_dn, verdict=verdict, near=near, rev=rev, by_T=res)
if B:
    stageB('none', B, 'Stage B, arm none (no story): the clock effect alone, main error level')
    stageB('tide', B, 'Stage B, arm tide (story): the P19 low-contact cell where stories kept the forecast')
    P('\n### Ceiling check at the smallest separation (arm none)\n')
    cells = ['%s %.2f' % (r, np.mean([x['bandfc'] for x in sel(B, arm='none', regime=r, T=15)])) for r in ('none', 'local', 'moon', 'perfect') if sel(B, arm='none', regime=r, T=15)]
    P('M2 at T = 15: ' + ', '.join(cells))
# ---------- Stage C ----------
if C:
    P('\n## Stage C: sensitivity (arm none, 12 seeds; C0 = no mortality buffer, 24 seeds)\n')
    P('| stage | T | q | d | local M2 | moon M2 | moon - local M2 | moon - local S40 | moon - local E |')
    P('|---|---|---|---|---|---|---|---|---|')
    keys = sorted({(r['stage'], r['T'], r['q'], r['d']) for r in C if r['regime'] == 'local'})
    for (st, T, q, d) in keys:
        rl = sel(C, stage=st, regime='local', T=T, q=q, d=d)
        rm = sel(C, stage=st, regime='moon', T=T, q=q)
        if not rm: continue
        a, b = paired(rl, rm, 'bandfc'); s1, s2 = paired(rl, rm, 'surv40'); e1, e2 = paired(rl, rm, 'enc_rv')
        P('| %s | %d | %g | %g | %.3f | %.3f | %s | %s | %s |' % (st, T, q, d, a.mean(), b.mean(), fmt(boot(b - a)), fmt(boot(s2 - s1), 4), fmt(boot(e2 - e1), 2)))
    P('\nC0 (s_buf = 0): moon - local on S40 is zero by construction. Its M2 shows the contact route alone.')
open(os.path.join(D, 'tables.md'), 'w').write('\n'.join(out))
json.dump(summ, open(os.path.join(D, 'summary.json'), 'w'), indent=1, default=float)
print('\n'.join(out))
