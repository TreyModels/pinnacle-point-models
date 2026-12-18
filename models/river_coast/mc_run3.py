"""Run 3 driver. Usage: python mc_run3.py STAGE OUT.jsonl NPROC [RULE]   (STAGE: s1, s2, s3). Resumable."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rc

NILE = dict(regime='river', flood_sd=0.3, flood_corr=0.9, eff=0.961, cue_cost=0.3)
COAST = dict(regime='coast', flood_sd=0.3, flood_corr=0.1, eff=0.894, cue_cost=0.5)


def s1():
    T = []
    cfg = {'nile_c0.1': dict(NILE, c_riv=0.1), 'nile_c0.9': dict(NILE, c_riv=0.9), 'nile_iso': dict(NILE, c_riv=0.4, shock_rate=0.03),
           'coast_low': dict(COAST, c_low=0.05, g_freq=0.1, G=3), 'coast_high': dict(COAST, c_low=0.3, g_freq=2.0, G=10),
           'coast_iso': dict(COAST, c_low=0.05, g_freq=0.1, G=3, shock_rate=0.03)}
    for rule in ('top', 'prestige', 'gap'):
        for m in (2.0, 3.3):
            for s in (0.0, 0.4):
                for name, c in cfg.items():
                    for sd in range(1, 21):
                        T.append(dict(tag='s1', cell=name, rule=rule, m=m, s=s, inv=1.0, crash=0.0, years=1500, seed=sd, **c))
    return T


def s2(rule):
    T = []
    ways = {'rigid_river': dict(NILE, c_riv=0.4, m=3.3, s=0.0, inv=0.25),
            'predictive_coast': dict(COAST, c_low=0.05, g_freq=0.5, G=5, m=2.0, s=0.4, inv=1.0, eff=0.894, cue_cost=0.5),
            'rigid_coast': dict(COAST, c_low=0.05, g_freq=0.5, G=5, m=3.3, s=0.0, inv=0.25, eff=0.961, cue_cost=0.3),
            'predictive_river': dict(NILE, c_riv=0.4, m=2.0, s=0.4, inv=1.0, eff=0.894, cue_cost=0.5)}
    envs = {'control': dict(dry_loss=0.0, dry_food=0.0, dry_var=0.0, dry_contact=0.0),
            'moderate': dict(dry_loss=0.5, dry_food=0.3), 'severe': dict(dry_loss=0.8, dry_food=0.5)}
    for sd in range(1, 21):
        for D in (300, 1000):
            for wn, w in ways.items():
                for en, e in envs.items():
                    for wave in ((False, True) if en != 'control' else (False,)):
                        t = dict(tag='s2', way=wn, env=en, D=D, wave=wave, rule=rule, seed=sd, crash=0.0, years=D + 900, track=True,
                                 dry_start=400, dry_len=D, **w, **e)
                        if wave: t['wave_year'] = 400 + D + 200
                        T.append(t)
    return T


def s2w(rule):
    # post hoc (Amendment 3): the wave arrives at the end of the drying ramp, while the old lineage may still exist
    T = []
    for x in s2(rule):
        if x['wave'] and x['env'] != 'control':
            x = dict(x); x['tag'] = 's2w'; x['wave_year'] = 400 + x['D']; T.append(x)
    return T


def s3(rule):
    T = []
    for sd in range(1, 21):
        for regname, rg in (('nile', dict(NILE, c_riv=0.4)), ('coast', dict(COAST, c_low=0.05, g_freq=0.1, G=3))):
            for ladder in (False, True):
                for inv in (1.0, 0.1, 0.02):
                    for pa, ri in ((0.1, 0.0005), (0.5, 0.0005), (0.9, 0.0005), (0.5, 0.0)):
                        T.append(dict(tag='s3', env=regname, ladder=ladder, inv=inv, p_attr=pa, r_ind=ri, rule=rule, seed=sd, m=2.0, s=0.0,
                                      crash=0.0, years=6000, start_level=4, track=True, **rg))
    return T


def key(t): return json.dumps(t, sort_keys=True)


def one(t):
    kw = {a: b for a, b in t.items() if a not in ('tag', 'cell', 'way', 'env', 'D', 'wave') or a in ()}
    kw = {a: b for a, b in kw.items()}
    if t['tag'] in ('s2', 's2w'): kw['wave_year'] = t.get('wave_year') if t['wave'] else None
    kw.pop('env', None)
    return dict(t=t, r=rc.run(**kw))


if __name__ == '__main__':
    stage, out, nproc = sys.argv[1], sys.argv[2], int(sys.argv[3])
    rule = sys.argv[4] if len(sys.argv) > 4 else 'top'
    allt = {'s1': s1, 's2': lambda: s2(rule), 's2w': lambda: s2w(rule), 's3': lambda: s3(rule)}[stage]()
    done = set()
    if os.path.exists(out):
        for l in open(out):
            try: done.add(key(json.loads(l)['t']))
            except Exception: pass
    todo = [t for t in allt if key(t) not in done]
    print('todo', len(todo), 'done', len(done), flush=True)
    t0 = time.time()
    with open(out, 'a') as fh, mp.Pool(nproc) as pool:
        for i, o in enumerate(pool.imap(one, todo, chunksize=5)):
            fh.write(json.dumps(o) + '\n')
            if i % 100 == 0: fh.flush(); print(i, round(time.time() - t0), flush=True)
    print('FINISHED', round(time.time() - t0), flush=True)
