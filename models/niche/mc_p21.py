"""P21 driver. One task = one world (seed, L, n_noise); it runs every arm, meeting gain and
pricing on that same world, and appends one JSON line per run. Seeds run in order, so a grid
cut short stays paired.
Usage: python mc_p21.py OUT.jsonl SEED_FROM SEED_TO [PROCS]"""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(__file__))
import p21

LEADS = (1, 3, 7, 14)
NOISE = (0, 8, 32, 128)
GMEET = (0.0, 0.5, 1.0, 2.0)
LORE_ARMS = ('lore', 'trace_lore')


def task(args):
    seed, L, nn = args
    Y = p21.DEFAULTS['Y_burn'] + p21.DEFAULTS['Y_break'] + p21.DEFAULTS['Y_after']
    W = p21.World(seed, Y, nn, L)
    rows = []
    for arm in p21.ARMS:
        for g in GMEET:
            for pr in ((False, True) if arm in LORE_ARMS else (False,)):
                rows.append(p21.run(seed, arm, L=L, gmeet=g, n_noise=nn, priced=pr, world=W))
    return rows


def main():
    out, s0, s1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 7
    tasks = [(s, L, nn) for s in range(s0, s1 + 1) for nn in NOISE for L in LEADS]
    t0 = time.time()
    with Pool(procs) as pool, open(out, 'a') as fh:
        for i, rows in enumerate(pool.imap(task, tasks)):
            for r in rows:
                fh.write(json.dumps(r) + '\n')
            fh.flush()
            if i % 16 == 15:
                print(f'{i+1}/{len(tasks)} worlds, {time.time()-t0:.0f}s', flush=True)


if __name__ == '__main__':
    main()
