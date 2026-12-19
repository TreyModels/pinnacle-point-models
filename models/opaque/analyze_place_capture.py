"""Summarize place-capture cells and paired differences. Usage: python analyze_place_capture.py RAW.jsonl OUT.md."""
from collections import defaultdict
import json
from pathlib import Path
import sys

import numpy as np
from mc_place_capture import tasks, key

METRICS = ('kh_late', 'kept', 'traces_made', 'net_late')


def mean_ci(values, rng):
    values = np.asarray(values, dtype=float)
    boot = rng.choice(values, (2000, len(values)), replace=True).mean(axis=1)
    return float(values.mean()), *np.quantile(boot, [0.025, 0.975])


def summarize(source, out):
    rows = [json.loads(line) for line in source.read_text().splitlines()]
    expected = {key(t) for t in tasks()}
    assert len(rows) == len(expected) and {key(r['t']) for r in rows} == expected
    groups = defaultdict(dict)
    for row in rows:
        t = row['t']
        groups[(t['s'], t['p_make'], t['decay'], t['itinerary'])][t['seed']] = row['r']
    rng = np.random.default_rng(2302)
    lines = ['# Place capture: full cell results', '',
             'Paired mean differences relative to fixed residence, with bootstrap 95% intervals. Model years uncalibrated.', '',
             '| s | make | decay | itinerary | late level | late Δ [95%] | kept | traces made | net days | net Δ [95%] |',
             '|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|']
    for (s, make, decay, name), worlds in groups.items():
        fixed = groups[(s, make, decay, 'fixed')]
        if name == '12 portable' or s == 0:
            assert worlds == fixed, (s, make, decay, name)
        means = {m: np.mean([v[m] for v in worlds.values()]) for m in METRICS}
        late = mean_ci([v['kh_late'] - fixed[seed]['kh_late'] for seed, v in worlds.items()], rng)
        net = mean_ci([v['net_late'] - fixed[seed]['net_late'] for seed, v in worlds.items()], rng)
        lines.append(f'| {s} | {make} | {decay} | {name} | {means["kh_late"]:.2f} | {late[0]:+.2f} [{late[1]:+.2f}, {late[2]:+.2f}] | {means["kept"]:.2f} | {means["traces_made"]:.1f} | {means["net_late"]:.2f} | {net[0]:+.2f} [{net[1]:+.2f}, {net[2]:+.2f}] |')
    out.write_text('\n'.join(lines) + '\n')


if __name__ == '__main__':
    summarize(Path(sys.argv[1]), Path(sys.argv[2]))
