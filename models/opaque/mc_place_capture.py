"""Preregistered place-capture experiment. Usage: python mc_place_capture.py OUT.jsonl NPROC."""
import json
import multiprocessing as mp
from pathlib import Path
import sys

import e3c

ITINERARIES = {
    'fixed': dict(trace_sites=1, dwell_years=1),
    '4 annual': dict(trace_sites=4, dwell_years=1),
    '12 annual': dict(trace_sites=12, dwell_years=1),
    '12 decade': dict(trace_sites=12, dwell_years=10),
    '12 portable': dict(trace_sites=12, dwell_years=1, portable_traces=True),
}
BASE = dict(ratchet=True, years=1200, m=2.0)


def tasks():
    designs = [(0.5, make, decay, list(ITINERARIES)) for make in (0.05, 0.5) for decay in (0.05, 0.25)]
    designs += [(s, 0.5, 0.05, list(ITINERARIES)) for s in (0.4, 0.65)]
    designs += [(0.0, 0.5, 0.05, ['fixed', '12 annual'])]
    return [dict(s=s, p_make=make, decay=decay, itinerary=name, seed=seed)
            for s, make, decay, names in designs for name in names for seed in range(101, 121)]


def one(task):
    params = {k: v for k, v in task.items() if k != 'itinerary'}
    return {'t': task, 'r': e3c.run(**BASE, **params, **ITINERARIES[task['itinerary']])}


def key(task):
    return json.dumps(task, sort_keys=True)


def run(out, workers):
    done = {key(json.loads(line)['t']) for line in out.read_text().splitlines()} if out.exists() else set()
    todo = [t for t in tasks() if key(t) not in done]
    print(f'{len(todo)} pending, {len(done)} complete', flush=True)
    with out.open('a') as f, mp.Pool(workers) as pool:
        for i, result in enumerate(pool.imap(one, todo, chunksize=4), 1):
            f.write(json.dumps(result) + '\n')
            if i % 40 == 0:
                f.flush()
                print(f'{i}/{len(todo)} complete', flush=True)
    print('Finished', flush=True)


if __name__ == '__main__':
    run(Path(sys.argv[1]), int(sys.argv[2]))
