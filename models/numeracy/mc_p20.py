"""P20 driver: runs the pre-registered grid in parallel and appends one JSON line per world.
Usage: python mc_p20.py OUT.jsonl NPROC [MAIN_SEEDS] [SWEEP_SEEDS] [Y]
Order: main cells first, seed by seed (so a cut-off run still gives balanced, paired cells)."""
import sys, os, json, time, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import p20

def tasks(main_seeds, sweep_seeds, Y):
    T = []
    for s in range(1, main_seeds + 1):
        for arm in ('tides', 'shared', 'decoupled'):
            for nut in (0.0, 0.1):
                for cult in ('off', 'placebo', 'on'):
                    T.append(dict(cell='main', arm=arm, nut=nut, cult=cult, seed=s, Y=Y))
        if s <= sweep_seeds:
            for arm in ('shared', 'decoupled'):
                for R in (0.1, 0.5):
                    T.append(dict(cell='R%.1f' % R, arm=arm, R_M=R, R_P=R, seed=s, Y=Y))
            for arm in ('tides', 'shared', 'decoupled'):
                for a in (2, 4):
                    T.append(dict(cell='att%d' % a, arm=arm, att=a, seed=s, Y=Y))
                for im in (0.3, 3.0):
                    T.append(dict(cell='inv%.1f' % im, arm=arm, inv_mult=im, seed=s, Y=Y))
    return T

def one(t):
    t0 = time.time(); kw = {k: v for k, v in t.items() if k != 'cell'}
    try:
        o = p20.run(**kw)
    except Exception as e:
        return dict(task=t, error=repr(e))
    o.pop('params', None); o['task'] = t; o['secs'] = round(time.time() - t0, 1)
    return o

if __name__ == '__main__':
    out = sys.argv[1]; npr = int(sys.argv[2])
    ms = int(sys.argv[3]) if len(sys.argv) > 3 else 40; ss = int(sys.argv[4]) if len(sys.argv) > 4 else 20
    Y = int(sys.argv[5]) if len(sys.argv) > 5 else 5000
    done = set()
    files = [out] + [f for f in os.environ.get('DONE_FILES', '').split(',') if f]   # also skip tasks finished elsewhere
    for fn in files:
        if not os.path.exists(fn): continue
        for line in open(fn):
            try: done.add(json.dumps(json.loads(line)['task'], sort_keys=True))
            except Exception: pass
    T = [t for t in tasks(ms, ss, Y) if json.dumps(t, sort_keys=True) not in done]
    if os.environ.get('SHARD'):                      # e.g. SHARD=0/3 keeps seeds with seed % 3 == 0
        ks, m_ = os.environ['SHARD'].split('/'); ks = set(map(int, ks.split(','))); m_ = int(m_)
        T = [t for t in T if t['seed'] % m_ in ks]          # SHARD=1,2/3 keeps two thirds
    if os.environ.get('CELLS'): T = [t for t in T if t['cell'] in os.environ['CELLS'].split(',')]   # e.g. CELLS=main
    if os.environ.get('MINSEED'): T = [t for t in T if t['seed'] >= int(os.environ['MINSEED'])]   # extra seeds only
    if os.environ.get('REVERSE'): T = T[::-1]            # highest seeds first (to meet another machine in the middle)
    print('tasks', len(T), 'already', len(done), flush=True)
    with mp.Pool(npr) as pool, open(out, 'a') as f:
        for o in pool.imap(one, T, chunksize=1):
            f.write(json.dumps(o) + '\n'); f.flush()
