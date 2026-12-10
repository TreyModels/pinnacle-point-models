"""Build the data files for the public page (site/data/*.json) from the repository's result files.

Every number the page shows comes from here: results/RESULTS_*.md tables, results/*_mc.json,
models/provisioning/prov_results.json, results/band_history.json (scripts/run_band_history.py) and the tide
model itself (models/provisioning/prov.py tides()). Nothing is typed in by hand except the published
archaeological dates for the opening timeline (LITERATURE below, with sources).

Usage (from the repository root):  python3 scripts/build_data.py
"""
import inspect, json, math, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES = os.path.join(ROOT, 'results')
OUT = os.path.join(ROOT, 'site', 'data')
sys.path.insert(0, os.path.join(ROOT, 'models', 'provisioning'))


# ---------------------------------------------------------------- helpers
def md_table(name, which=0):
    """Return the `which`-th markdown table in results/<name> as a list of dicts (raw strings)."""
    lines = open(os.path.join(RES, name)).read().splitlines()
    tables, cur = [], []
    for ln in lines:
        if ln.startswith('|'):
            cur.append(ln)
        elif cur:
            tables.append(cur); cur = []
    if cur:
        tables.append(cur)
    t = tables[which]
    head = [c.strip() for c in t[0].strip('|').split('|')]
    rows = []
    for ln in t[2:]:
        cells = [c.strip() for c in ln.strip('|').split('|')]
        rows.append(dict(zip(head, cells)))
    return rows


NUM = r'[-+]?(?:\d+\.?\d*|nan)'


def num(s):
    """'11.9 (+0.24 [+0.07,+0.41])' -> 11.9 ; '+0.39' -> 0.39"""
    m = re.match(NUM, s.strip())
    v = float(m.group(0))
    return None if math.isnan(v) else v


def diff_ci(s):
    """'11.9 (+0.24 [+0.07,+0.41])' -> (value, diff, lo, hi); '+0.39 [+0.22,+0.56]' -> (None, diff, lo, hi)"""
    m = re.match(r'\s*(?:(%s)\s*\()?\s*(%s)\s*\[(%s),\s*(%s)\]' % (NUM, NUM, NUM, NUM), s)
    v = float(m.group(1)) if m.group(1) else None
    return v, float(m.group(2)), float(m.group(3)), float(m.group(4))


def pick(rows, **kw):
    out = [r for r in rows if all(r[k] == v for k, v in kw.items())]
    assert len(out) == 1, (kw, len(out))
    return out[0]


def dump(name, obj):
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, name + '.json'), 'w') as f:
        json.dump(obj, f, separators=(',', ':'))
    print('wrote site/data/%s.json' % name)


# ---------------------------------------------------------------- 0. timeline (published dates, not model output)
LITERATURE = [
    dict(kind='body', label='Oldest Homo sapiens fossils (Jebel Irhoud, Morocco)', ka=315, lo=None, hi=None,
         src='Hublin et al. 2017, Nature 546; Richter et al. 2017, Nature 546'),
    dict(kind='flicker', label='Pinnacle Point 13B: shellfish and red ochre', ka=164, lo=None, hi=None,
         src='Marean et al. 2007, Nature 449'),
    dict(kind='flicker', label='Shell beads (Bizmoune Cave, Morocco)', ka=142, lo=None, hi=None,
         src='Sehasseh et al. 2021, Science Advances 7'),
    dict(kind='flicker', label='Blombos Cave: engraved ochre', ka=None, lo=100, hi=75,
         src='Henshilwood et al. 2002, Science 295; Henshilwood et al. 2009, J Hum Evol 57'),
    dict(kind='flicker', label='Still Bay tools', ka=None, lo=72, hi=71,
         src='Jacobs et al. 2008, Science 322'),
    dict(kind='flicker', label='Howiesons Poort tools', ka=None, lo=65, hi=60,
         src='Jacobs et al. 2008, Science 322'),
    dict(kind='sticks', label='Lasting spread out of Africa', ka=None, lo=60, hi=50,
         src='Bergstr\u00f6m et al. 2021, Nature 590'),
    dict(kind='sticks', label='People reach Australia (65 ka is debated; 50 ka is secure)', ka=None, lo=65, hi=50,
         src='Clarkson et al. 2017, Nature 547; O\'Connell et al. 2018, PNAS 115'),
]


def timeline():
    dump('timeline', dict(events=LITERATURE, range=[320, 40],
                          note='Published dates (ka = thousand years ago). Not model output.'))


# ---------------------------------------------------------------- 1. one month of Mossel Bay tide
def tide_month():
    import numpy as np
    import prov
    thr = inspect.signature(prov.run).parameters['thr'].default        # shellfish bed exposure level (m)
    z, hr, rise, sett, lunar, season, step = prov.tides(years=2)
    day = (hr[None, :] >= rise[:, None]) & (hr[None, :] <= sett[:, None])
    exp_day = ((z < thr) & day).any(1)
    starts = np.flatnonzero((lunar == 0) & (np.r_[1, lunar[:-1]] != 0))[:14]   # new-moon days, first 13 lunar months
    counts = [int(exp_day[a:b].sum()) for a, b in zip(starts[:-1], starts[1:])]
    med = sorted(counts)[len(counts) // 2]
    k = counts.index(med)                                               # first lunar month with the median count
    days = []
    for i in range(starts[k], starts[k + 1]):
        exposed = (z[i] < thr) & day[i]
        days.append(dict(lunar=int(lunar[i]), rise=round(float(rise[i]), 3), set=round(float(sett[i]), 3),
                         z=[round(float(v), 3) for v in z[i]], exposed_hours=round(float(exposed.sum() * step), 2)))
    dump('tide_month', dict(step_h=step, threshold_m=thr, days=days, good_days=med, month_index=k,
                            good_days_by_month=counts, min_good=min(counts), max_good=max(counts),
                            source='models/provisioning/prov.py tides(years=2); threshold = run() default thr; '
                                   'month shown = first lunar month with the median count of days with a daylight exposure',
                            note='Tide alone (weather not shown). Lunar day 0 = new moon in the model\'s astronomical scheme.'))


# ---------------------------------------------------------------- 2. shellfish alone (P14)
def p14():
    rows = md_table('RESULTS_p14.md')
    out = []
    for s in ('1.5', '3.0'):
        r = pick(rows, **{'shellfish ratio': s, 'I': '1.00', 'sd': '0.0'})
        base = num(r['inland only'])
        nc = diff_ci(r['shore, no calendar']); wc = diff_ci(r['shore + calendar'])
        out.append(dict(ratio=float(s), inland_only=base,
                        no_calendar=dict(size=nc[0], diff=nc[1], lo=nc[2], hi=nc[3]),
                        calendar=dict(size=wc[0], diff=wc[1], lo=wc[2], hi=wc[3])))
    dump('p14', dict(rows=out, source='results/RESULTS_p14.md (I = 1.00 normal inland, sd = 0.0)',
                     setting='10 seeds, 1,500 years; shore camping costs 10% of inland food'))


# ---------------------------------------------------------------- 3. wrong turn: the free 60% windfall (P1/P3)
def windfall():
    pr = json.load(open(os.path.join(ROOT, 'models', 'provisioning', 'prov_results.json')))
    sub = pr['s3.0_thr-0.75_d0.0']['subsidy']['mean']
    earned = []
    for s in ('1.5', '3.0'):
        for d in ('0.0', '0.5', '1.0'):
            earned.append(dict(ratio=float(s), walk_h=float(d), gain=pr['s%s_thr-0.75_d%s' % (s, d)]['perfect']['mean']))
    best = max(e['gain'] for e in earned)
    dump('windfall', dict(subsidy=sub, earned=earned, ratio_subsidy_to_best=sub / best,
                          units='extra food per day over staying inland, in inland foraging hours (a day = 8)',
                          source='models/provisioning/prov_results.json (subsidy vs perfect forecaster, bed -0.75 m)'))


# ---------------------------------------------------------------- 4-5. nets (P5)
def p5():
    rows = md_table('RESULTS_p5.md')
    arms = [('none', None), ('net1.00_d0.0', 1.0), ('net1.25_d0.0', 1.25), ('net1.50_d0.0', 1.5), ('net2.00_d0.0', 2.0)]
    out = []
    base = pick(rows, arm='none')
    for arm, x in arms:
        r = pick(rows, arm=arm)
        row = dict(arm=arm, net=x)
        for k in ('lev_coast', 'pop_coast', 'skills_pp_coast'):
            v, d, lo, hi = diff_ci(r[k]); row[k] = dict(median=v, diff=d, lo=lo, hi=hi)
        out.append(row)
    shell = pick(rows, arm='shellfish_s1.5_shore')
    sh = {k: dict(zip(('median', 'diff', 'lo', 'hi'), diff_ci(shell[k]))) for k in ('lev_coast', 'pop_coast', 'skills_pp_coast')}
    walk = {a: {k: dict(zip(('median', 'diff', 'lo', 'hi'), diff_ci(pick(rows, arm=a)[k]))) for k in ('lev_coast', 'pop_coast')}
            for a in ('net1.25_d0.5', 'net1.50_d0.5')}
    dump('p5', dict(rows=out, shellfish_1p5=sh, walk_half_hour=walk,
                    base_pop=num(base['pop_coast']), base_skills_pp=num(base['skills_pp_coast']),
                    source='results/RESULTS_p5.md (32 draws, 1,500 years; diff = mean paired difference vs no coastal food [95%])'))


# ---------------------------------------------------------------- 6. Hidalgo: the four-piece ladder (prophet.py, P9)
def ladder():
    src = open(os.path.join(ROOT, 'models', 'prophet', 'prophet.py')).read()
    m = re.search(r'PRE=np\.array\((\[\[.*?\]\])', src)
    pre = json.loads(m.group(1))
    names = ['moon-day count', 'daily ~50-minute shift of the low', 'seasonal / daylight shift', 'which lows go deep enough']
    rows = md_table('RESULTS_p9.md')
    arms = []
    for arm, label in (('none_d0.00', 'no rite, no lore'), ('secret_d0.02', 'secret rite, mild deference'),
                       ('secret+weaklore_d0.02', 'secret rite + weak lore, mild deference')):
        r = pick(rows, ratio='3.0', **{'copy fidelity': '0.05', 'rare discovery': '0.002', 'arm': arm})
        arms.append(dict(arm=arm, label=label, full_holders=float(r['full_holders']), prophet_share=float(r['prophet_share'])))
    dump('ladder', dict(pieces=names, prerequisites=pre, arms=arms,
                        source='models/prophet/prophet.py (PRE matrix); results/RESULTS_p9.md (3x, fidelity 0.05, discovery 0.002)'))


# ---------------------------------------------------------------- 7. band history (new run)
def history():
    h = json.load(open(os.path.join(RES, 'band_history.json')))
    yrs = h['years']
    r = pick(md_table('RESULTS_p9.md'), ratio='3.0', **{'copy fidelity': '0.05', 'rare discovery': '0.002',
                                                         'arm': 'secret+weaklore_d0.02'})
    p9 = {k: float(r[k]) for k in ('prophet_share', 'tenure', 'office_tenure', 'stuck', 'pop')}
    dump('history', dict(settings=h['settings'], summary=h['summary'], p9_mean_12_worlds=p9,
                         full=[[(-1 if v is None else int(v)) for v in y['leader_full']] for y in yrs],
                         pieces=[[(-1 if v is None else v) for v in y['leader_pieces']] for y in yrs],
                         lore=[[round(v, 3) for v in y['lore']] for y in yrs],
                         pop=[y['pop'] for y in yrs],
                         source='results/band_history.json from scripts/run_band_history.py (one world, seed 1)'))


# ---------------------------------------------------------------- 8. lore (P8)
def p8():
    rows = md_table('RESULTS_p8.md')
    out = []
    for s in ('3.0', '4.5'):
        for arm, label in (('none', 'no lore'), ('none+weaklore', 'weak lore'), ('none+lore', 'lore')):
            r = pick(rows, ratio=s, **{'copy fidelity': '0.05', 'rare discovery': '0.0005', 'arm': arm})
            out.append(dict(ratio=float(s), arm=arm, label=label, origins=float(r['origins']),
                            prophet_share=float(r['prophet_share'])))
    dump('p8', dict(rows=out, source='results/RESULTS_p8.md (12 worlds per arm, 2,000 years, rare discovery 0.0005)'))


# ---------------------------------------------------------------- 9. office or trap (P10 draws; P9 fallback)
def regimes():
    """Regime rules copied from models/prophet/mc_prophet.py (same thresholds)."""
    path = os.path.join(RES, 'p10_mc.json')
    R = json.load(open(path))
    pts = []
    for i, q, o in R:
        ps, ot, te, st, fh = o['prophet_share'], o['office_tenure'], o['tenure'], o['stuck'], o['full_holders']
        st = 0.0 if st is None else st
        if st > 0.2: reg = 'entrenched'
        elif ps > 0.5 and ot > 12 and st < 0.1: reg = 'lasting office'
        elif fh > 0.2 and ot < 6: reg = 'common lore'
        elif 0.05 <= ps < 0.3 and te > 8: reg = 'lone prophet'
        elif ps < 0.05: reg = 'no forecasting'
        else: reg = 'other'
        pts.append(dict(f0=q['f0'], delta=q['delta'], regime=reg, prophet_share=ps, food_gain=o['food_gain'],
                        stuck=st, office_tenure=ot))
    rows = md_table('RESULTS_p9.md')
    p9 = []
    for d in ('0.00', '0.02', '0.05'):
        r = pick(rows, ratio='3.0', **{'copy fidelity': '0.05', 'rare discovery': '0.0005', 'arm': 'secret+weaklore_d' + d})
        p9.append(dict(delta=float(d), office_tenure=float(r['office_tenure']), stuck=float(r['stuck']),
                       prophet_share=float(r['prophet_share'])))
    dump('p10', dict(points=pts, n=len(pts), p9_rare=p9,
                     note='Each draw is assigned one regime, checked in this order: entrenched, lasting office, common lore, lone prophet, no forecasting (mc_prophet.py lets a draw fall in several).',
                     source='results/p10_mc.json (models/prophet/mc_prophet.py); results/RESULTS_p9.md'))


# ---------------------------------------------------------------- 10. master variable (P10 Spearman)
def spearman():
    rows = md_table('RESULTS_p10.md')
    out = [dict(assumption=r['assumption'], prophet_share=float(r['prophet_share']), food_gain=float(r['food_gain']))
           for r in rows]
    txt = open(os.path.join(RES, 'RESULTS_p10.md')).read()
    n = int(re.search(r'(\d+) draws', txt).group(1))
    dump('spearman', dict(rows=out, draws=n, source='results/RESULTS_p10.md'))


# ---------------------------------------------------------------- 11. adolescence wall (P11 vs P12)
def window():
    p11 = md_table('RESULTS_p11.md', 1); p12 = md_table('RESULTS_p12.md', 1)
    out = []
    for W in ('6', '10', '14', '20'):
        a = pick(p11, ratio='3.0', **{'copy fidelity': '0.1', 'youth labour cost': '0.3', 'W': W})
        b = pick(p12, ratio='3.0', **{'copy fidelity': '0.1', 'youth labour cost': '0.3', 'W': W})
        out.append(dict(W=int(W), p11_prophet=float(a['prophet years']), p12_prophet=float(b['prophet years']),
                        p12_size=float(b['band size']), p12_gain=float(b['size gain vs no calendar'])))
    dump('window', dict(rows=out, source='results/RESULTS_p11.md, RESULTS_p12.md (fixed windows; 3x, fidelity 0.1, youth labour cost 0.3; 12 seeds, 3,000 years)'))


# ---------------------------------------------------------------- 12. residence (P13)
def p13():
    rows = md_table('RESULTS_p13.md')
    out = []
    for q in ('0.00', '0.05', '0.10', '0.15', '0.20', '0.30'):
        L = pick(rows, ratio='3.0', q=q, a='0.00', calendar='learnable')
        N = pick(rows, ratio='3.0', q=q, a='0.00', calendar='not')
        out.append(dict(q=float(q), spring=float(L['shore at spring']), neap=float(L['shore at neap']),
                        weeks_cal=float(L['weeks on shore']), weeks_nocal=float(N['weeks on shore']),
                        moves_cal=float(L['moves/yr'])))
    dump('p13', dict(rows=out, source='results/RESULTS_p13.md (3x, no inland seasonality a = 0; 10 seeds, 1,500 years)'))


# ---------------------------------------------------------------- 13. shocks (P15)
def p15():
    rows = md_table('RESULTS_p15.md')
    out = []
    for sh in ('none', 'gap1500_dur200_cut30', 'gap1500_dur200_cut50', 'gap1500_dur1300_cut30', 'gap1500_dur1300_cut50'):
        m = re.match(r'gap(\d+)_dur(\d+)_cut(\d+)', sh)
        row = dict(shock=sh, gap=int(m.group(1)) if m else None, dur=int(m.group(2)) if m else None,
                   cut=int(m.group(3)) if m else None)
        for arm in ('inland_only', 'shore_no_calendar', 'shore_calendar'):
            r = pick(rows, teaching='0.05', shocks=sh, arm=arm)
            row[arm] = dict(dieoffs=float(r['band die-offs']), lost=num(r['lost >100 yrs after shock']))
        out.append(row)
    dump('p15', dict(rows=out, source='results/RESULTS_p15.md (teaching 0.05; 8 seeds x 6,000 years; 3x shellfish; shore camping costs 10%)'))


if __name__ == '__main__':
    timeline(); tide_month(); p14(); windfall(); p5(); ladder(); history(); p8(); regimes(); spearman(); window(); p13(); p15()

    # keep page asset links in step with the data and code (see stamp_site.py)
    import subprocess, sys
    subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stamp_site.py')], check=True)
