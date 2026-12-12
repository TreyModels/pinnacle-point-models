"""Tables for results/RESULTS_review_reruns.md from results/review/reruns.jsonl and the published JSON files.
Usage (from models/prophet): python3 review_tables.py > ../../results/review/tables.md"""
import json, os, collections
import numpy as np

RESD = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'results')
PUB = {}
for n in ('p7', 'p8', 'p9', 'p11', 'p12', 'p13', 'p14', 'p15'):
    PUB[n] = [(json.dumps(k), o) for k, o in json.load(open(os.path.join(RESD, n + '_mc.json')))]
P10 = {i: o for i, q, o in json.load(open(os.path.join(RESD, 'p10_mc.json')))}
RR = collections.defaultdict(list); SEEN = set()
for l in open(os.path.join(RESD, 'review', 'reruns.jsonl')):
    r = json.loads(l); k = (r['tag'], r['mode'], json.dumps(r['key']))
    if k in SEEN: continue           # a job finished twice (queue restarted) counts once
    SEEN.add(k); RR[(r['tag'], r['mode'])].append((r['key'], r['out']))


def rows(tag, mode, pre):
    if mode == 'pub': src = [(json.loads(k), o) for k, o in PUB[tag]]
    else: src = RR[(tag, mode)]
    return sorted([(k, o) for k, o in src if all(p is None or k[i] == p for i, p in enumerate(pre))], key=lambda x: x[0][-1])


def m(tag, mode, pre, f, agg=np.nanmean):
    v = [o[f] for k, o in rows(tag, mode, pre)]
    v = [np.nan if x is None else x for x in v]
    return (agg(v) if v else np.nan), len(v)


def cell(tag, pre, f, modes=('pub', 'earned', 'earned0'), fmt='%.3f'):
    out = []
    for md in modes:
        x, n = m(tag, md, pre, f)
        out.append((fmt % x) + ('' if n else ' (not run)') if n else 'not run')
    return out


def diff(tag, mode, preA, preB, f):
    a = rows(tag, mode, preA); b = rows(tag, mode, preB)
    if not a or not b or len(a) != len(b): return 'not run'
    d = np.array([x[1][f] for x in a]) - np.array([x[1][f] for x in b]); se = d.std(ddof=1) / np.sqrt(len(d))
    return '%+.2f [%+.2f,%+.2f] n=%d' % (d.mean(), d.mean() - 1.96 * se, d.mean() + 1.96 * se, len(d))


def T(head, body):
    print('| ' + ' | '.join(head) + ' |'); print('|' + '---|' * len(head))
    for b in body: print('| ' + ' | '.join(str(x) for x in b) + ' |')
    print()


MODES = ('pub', 'earned', 'earned0')
H = ['cell', 'measure', 'typed-in (published)', 'earned (1-day reading)', 'earned (perfect reader)']

print('## Earned pay-offs (share of a day\'s food above staying inland, one hour inland, 9 test years)\n')
for nm in ('earned_gain.json', 'earned_gain_eye0.json'):
    E = json.load(open(nm))
    T(['file (%s)' % nm, 'ratio', 'typed full', 'earned full', 'method', 'typed moon+shift+season', 'earned', 'method', 'repeat yesterday', 'moon table', 'watch'],
      [[nm, s, '%.4f' % M['typed_full'], '%.4f' % M['mean']['full'], M['method']['full'], '%.4f' % M['typed_ms'], '%.4f' % M['mean']['ms'],
        M['method']['ms'], '%.4f' % M['old_mean']['yesterday'], '%.4f' % M['old_mean']['learned'], '%.4f' % M['old_mean']['live']]
       for s, M in E['meta'].items()])

print('## P7\n')
B = []
for s in ('3.0', '4.5'):
    for rr in (0.0005, 0.002):
        for arm in ('possible', 'possible_ritual'):
            for f in ('prophet_share', 'tenure', 'succ_student', 'gain', 'full_holders', 'prophet_birth', 'other_birth', 'pop'):
                B.append(['%s rr=%s f0=0.05 %s' % (s, rr, arm), f] + cell('p7', [s, 0.05, rr, arm], f))
        B.append(['%s rr=%s f0=0.05' % (s, rr), 'pop gain possible vs impossible'] + [diff('p7', md, [s, 0.05, rr, 'possible'], [s, 0.05, rr, 'impossible'], 'pop') for md in MODES])
        B.append(['%s rr=%s f0=0.05' % (s, rr), 'food gain ritual vs possible'] + [diff('p7', md, [s, 0.05, rr, 'possible_ritual'], [s, 0.05, rr, 'possible'], 'gain') for md in MODES])
    for arm in ('possible',):
        B.append(['%s f0=0.15 rr=0.002 %s' % (s, arm), 'full_holders'] + cell('p7', [s, 0.15, 0.002, arm], 'full_holders'))
        B.append(['%s f0=0.15 rr=0.002 %s' % (s, arm), 'prophet_share'] + cell('p7', [s, 0.15, 0.002, arm], 'prophet_share'))
T(H, B)

print('## P8 (typed column here = current code; published lore arms differ slightly)\n')
B = []
for s in ('3.0', '4.5'):
    for rr in (0.0005, 0.002):
        for arm in ('none', 'none+weaklore', 'none+lore', 'secret_rite'):
            for f in ('origins', 'prophet_share', 'tenure', 'gain'):
                B.append(['%s rr=%s %s' % (s, rr, arm), f] + cell('p8', [s, 0.05, rr, arm], f, modes=('pub', 'typed', 'earned', 'earned0')))
T(['cell', 'measure', 'published', 'typed rerun (current code)', 'earned', 'earned0'], B)

print('## P9\n')
B = []
for s in ('3.0', '4.5'):
    for rr in (0.0005, 0.002):
        for arm in ('none_d0.00', 'secret+weaklore_d0.00', 'secret+weaklore_d0.02', 'secret+weaklore_d0.05', 'none_d0.05', 'secret_d0.05', 'secret_d0.02'):
            for f in ('prophet_share', 'tenure', 'office_tenure', 'stuck', 'gain', 'full_holders', 'pop'):
                B.append(['%s rr=%s %s' % (s, rr, arm), f] + cell('p9', [s, 0.05, rr, arm], f))
        B.append(['%s rr=%s secret+weaklore_d0.02' % (s, rr), 'food gain vs impossible'] + [diff('p9', md, [s, 0.05, rr, 'secret+weaklore_d0.02'], [s, 0.05, rr, 'impossible'], 'gain') for md in MODES])
        B.append(['%s rr=%s secret+weaklore_d0.02' % (s, rr), 'pop gain vs impossible'] + [diff('p9', md, [s, 0.05, rr, 'secret+weaklore_d0.02'], [s, 0.05, rr, 'impossible'], 'pop') for md in MODES])
T(H, B)

print('## P10 (first 600 or more of the 3,000 published draws; the same draws in every column)\n')
import mc_prophet as MP
D = MP.draws(3000)
def p10(mode):
    if mode == 'pub': return {i: P10[i] for i in P10}
    return {k[0]: o for k, o in RR[('p10', mode)]}
S = {md: p10(md) for md in ('pub', 'typed', 'earned')}
common = sorted(set(S['typed']) & set(S['earned']) & set(S['pub']))
print('Draws in common: %d\n' % len(common))
def reg(o):
    ps, ot, te, st, fh = o['prophet_share'], o['office_tenure'], o['tenure'], o['stuck'] or 0.0, o['full_holders']
    return {'no forecasting': ps < 0.05, 'lone prophet': (0.05 <= ps < 0.3) and te > 8, 'lasting office': ps > 0.5 and ot > 12 and st < 0.1,
            'common lore': fh > 0.2 and ot < 6, 'entrenched': st > 0.2}
B = []
for r in ('no forecasting', 'lone prophet', 'lasting office', 'common lore', 'entrenched'):
    row = [r]
    for md in ('pub', 'typed', 'earned'):
        sel = [i for i in common if reg(S[md][i])[r]]
        row.append('%.1f%% (food gain %.3f)' % (100 * len(sel) / max(1, len(common)), np.nanmedian([S[md][i]['food_gain'] for i in sel]) if sel else np.nan))
    B.append(row)
T(['regime', 'published (bug)', 'typed, bug fixed', 'earned, bug fixed'], B)
B = []
for name in ('f0', 'delta', 'rr', 'lore', 'secret', 'ritual', 'tribute'):
    x = np.array([float(D[i][name]) for i in common])
    row = [name]
    for md in ('pub', 'typed', 'earned'):
        row += ['%+.2f' % MP.spearman(x, np.array([S[md][i][o] for i in common], float)) for o in ('prophet_share', 'food_gain', 'pop_gain')]
    B.append(row)
T(['assumption'] + ['%s %s' % (md, o) for md in ('pub', 'typed', 'earned') for o in ('prophet', 'food', 'pop')], B)
print('Median food gain over these draws: ' + ', '.join('%s %.4f' % (md, np.nanmedian([S[md][i]['food_gain'] for i in common])) for md in ('pub', 'typed', 'earned')) + '\n')

for tag, title in (('p11', 'P11 (fixed window, no lifelong learning)'), ('p12', 'P12 (lifelong ZPD learning)')):
    print('## %s, youth labour cost 0.3\n' % title)
    B = []
    for s in ('3.0', '4.5'):
        for f0 in (0.05, 0.1):
            for w in (6, 10, 14, 20):
                B.append(['%s f0=%s W=%d' % (s, f0, w), 'prophet years'] + cell(tag, [s, f0, 0.3, w, True], 'prophet_share', modes=('pub', 'earned')))
                B.append(['%s f0=%s W=%d' % (s, f0, w), 'band size gain vs no calendar'] + [diff(tag, md, [s, f0, 0.3, w, True], [s, f0, 0.3, w, False], 'pop') for md in ('pub', 'earned')])
            B.append(['%s f0=%s evolve' % (s, f0), 'evolved W, learnable minus not'] + [diff(tag, md, [s, f0, 0.3, 'evolve', True], [s, f0, 0.3, 'evolve', False], 'W_end') for md in ('pub', 'earned')])
    T(['cell', 'measure', 'typed-in (published)', 'earned'], B)

print('## P13 (3x unless noted)\n')
B = []
for s in ('3.0', '4.5'):
    for q in (0.0, 0.05, 0.1, 0.15, 0.2, 0.3):
        for poss in (True, False):
            for f in ('shore_spring', 'shore_neap', 'shore_share', 'pop'):
                B.append(['%s q=%.2f a=0 %s' % (s, q, 'learnable' if poss else 'not'), f] + cell('p13', [s, q, 0.0, poss], f, modes=('pub', 'earned', 'earnedcal'), fmt='%.2f'))
T(['cell', 'measure', 'typed-in (published)', 'earned', 'earned, calendar expectation'], B)

print('## P14 (band size; differences are paired by seed)\n')
B = []
for s in ('1.5', '3.0'):
    for I in (0.7, 0.85, 1.0):
        for sd in (0.0, 0.2):
            for lab, A, Bm in (('calendar vs inland only', 'shore_calendar', 'inland_only'), ('no calendar vs inland only', 'shore_no_calendar', 'inland_only'),
                               ('calendar vs no calendar', 'shore_calendar', 'shore_no_calendar')):
                B.append(['%s I=%.2f sd=%.1f' % (s, I, sd), lab] + [diff('p14', md, [s, I, sd, A], [s, I, sd, Bm], 'pop') for md in MODES + ('earnedcal',)])
T(H + ['earned, calendar expectation for camp choice'], B)

print('## P15 (teaching 0.05 unless noted; die-offs = band refoundings per world)\n')
B = []
for f0 in (0.05, 0.1):
    for sch in ('none', 'gap1500_dur200_cut30', 'gap1500_dur200_cut50', 'gap1500_dur1300_cut30', 'gap1500_dur1300_cut50', 'gap5000_dur1300_cut30', 'gap5000_dur1300_cut50'):
        for arm in ('inland_only', 'shore_no_calendar', 'shore_calendar'):
            B.append(['%s %s %s' % (f0, sch, arm), 'die-offs'] + cell('p15', [f0, sch, arm], 'refounds', modes=('pub', 'earned', 'earnedcal'), fmt='%.2f'))
        B.append(['%s %s' % (f0, sch), 'die-offs, calendar minus no calendar'] + [diff('p15', md, [f0, sch, 'shore_calendar'], [f0, sch, 'shore_no_calendar'], 'refounds') for md in ('pub', 'earned', 'earnedcal')])
        B.append(['%s %s' % (f0, sch), 'die-offs, shore with calendar minus inland only'] + [diff('p15', md, [f0, sch, 'shore_calendar'], [f0, sch, 'inland_only'], 'refounds') for md in ('pub', 'earned', 'earnedcal')])
        B.append(['%s %s shore_calendar' % (f0, sch), 'lost >100 yrs after shock'] + cell('p15', [f0, sch, 'shore_calendar'], 'lost_after', modes=('pub', 'earned', 'earnedcal'), fmt='%.2f'))
T(['cell', 'measure', 'typed-in (published)', 'earned', 'earned, calendar expectation'], B)

print('## P16\n')
P16 = collections.defaultdict(list)
for k, o in RR[('p16', 'eye')] + RR[('p16', 'own')] + RR[('p16', 'herd2')] + RR[('p16', 'tide_eye')] + RR[('p16', 'herd2_eye')] + RR[('p16', 'own_counting_off')]:
    r, s, sd, kw = k; P16[(r, s, kw)].append(o)
def pm(r, s, kw, f):
    v = [o[f] for o in P16.get((r, s, json.dumps(kw, sort_keys=True)), [])]
    return ('%.2f' % np.mean(v)) if v else 'not run'
def prange(r, s, kw, f):
    v = [o[f] for o in P16.get((r, s, json.dumps(kw, sort_keys=True)), [])]
    return ('%.2f [%.2f-%.2f] n=%d' % (np.mean(v), min(v), max(v), len(v))) if v else 'not run'
RUNG = {'0': 'body', '1': 'talk', '2': 'counting', '3': 'marks', '4': 'proof'}
for s in (3.0, 4.5):
    print('### Eye error sweep, return %sx (share of leader-years at or above the 50%% cut-off; range over seeds)\n' % s)
    T(['eye error (days)'] + [RUNG[r] for r in '01234'], [[e] + [prange(r, s, dict(eye=e), 'forecaster') for r in '01234'] for e in (0.5, 0.75, 1.0, 1.5, 2.0)])
    print('### Cut-off sweep at eye 1.0, return %sx\n' % s)
    T(['cut-off'] + [RUNG[r] for r in '01234'], [[c] + [pm(r, s, dict(eye=1.0), 'fc_%g' % c) for r in '01234'] for c in (0.3, 0.4, 0.5, 0.6, 0.7, 0.8)]
      + [['continuous share'] + [pm(r, s, dict(eye=1.0), 'share') for r in '01234'], ['50% and calendar in use'] + [pm(r, s, dict(eye=1.0), 'fc_used') for r in '01234'],
         ['band food gain'] + ['%s' % pm(r, s, dict(eye=1.0), 'gain') for r in '01234'], ['band size'] + [pm(r, s, dict(eye=1.0), 'pop') for r in '01234'],
         ['centre error (days)'] + [pm(r, s, dict(eye=1.0), 'err_centre') for r in '01234']])
    print('### Own correction rate (eye 1.0), return %sx\n' % s)
    T(['own'] + [RUNG[r] for r in '01234'], [[ow] + [prange(r, s, dict(eye=1.0) if ow == 0.1 else dict(own=ow), 'forecaster') for r in '01234'] for ow in (0.0, 0.03, 0.1, 0.3)])
    print('### Counting without its reading-error cut (sd_rule=eye), return %sx\n' % s)
    T(['setting'] + [RUNG[r] for r in '01234'], [['own 0.1'] + [prange(r, s, dict(sd_rule='eye'), 'forecaster') for r in '01234']]
      + [['own %g' % ow] + [prange(r, s, dict(own=ow, sd_rule='eye'), 'forecaster') for r in '01234'] for ow in (0.0, 0.03, 0.3)])
print('### Animal control with the tide structure (herd2), 3x\n')
T(['setting'] + [RUNG[r] for r in '01234'], [['reading error set by medium (as tides)'] + [prange(r, 3.0, dict(skill='herd2'), 'forecaster') for r in '01234'],
   ['same, continuous share'] + [pm(r, 3.0, dict(skill='herd2'), 'share') for r in '01234'],
   ['reading error 1.0 for every medium'] + [prange(r, 3.0, dict(sd_rule='eye', skill='herd2'), 'forecaster') for r in '01234'],
   ['tide, published setting (for comparison)'] + [prange(r, 3.0, dict(eye=1.0), 'forecaster') for r in '01234']])
