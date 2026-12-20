"""Exploratory fixed-recipe scarcity sweep; run from any working directory."""
import csv
import itertools
import math
from pathlib import Path
import numpy as np
from model import run

OUT = Path(__file__).resolve().parents[1] / 'results' / 'residence'
ARMS = {'automatic': dict(automatic=True), 'original': {},
        'fractional': dict(renewal_by_fraction=True)}
SEEDS = range(89001, 89051)


def main():
    rows = []
    for n, dwell, decay in itertools.product((10, 15, 25), (1, 10), (.05, .25)):
        for seed in SEEDS:
            for arm, extra in ARMS.items():
                params = dict(seed=seed, N=n, sites=12, dwell=dwell, away=0,
                              years=2400, decay=decay, rho=.5, **extra)
                result = run(params)
                rows.append(dict(N=n, dwell=dwell, decay=decay, seed=seed, arm=arm,
                                 late_fraction=result['late_fraction'], retain=int(result['retain']),
                                 late_trace=result['late_trace'], never_zero=int(result['never_zero'])))
    with (OUT / 'scarcity_worlds.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0]); writer.writeheader(); writer.writerows(rows)
    summary = []
    for n, dwell, decay in itertools.product((10, 15, 25), (1, 10), (.05, .25)):
        cell = [r for r in rows if (r['N'],r['dwell'],r['decay']) == (n,dwell,decay)]
        by_arm = {arm: sorted((r for r in cell if r['arm']==arm), key=lambda r:r['seed']) for arm in ARMS}
        for arm in ARMS:
            values = np.array([r['late_fraction'] for r in by_arm[arm]])
            base = np.array([r['late_fraction'] for r in by_arm['automatic']])
            diff = values-base
            se = diff.std(ddof=1)/math.sqrt(len(diff))
            summary.append(dict(N=n,dwell=dwell,decay=decay,arm=arm,n=len(values),
                                mean_late_fraction=values.mean(),
                                retain_rate=np.mean([r['retain'] for r in by_arm[arm]]),
                                mean_late_trace=np.mean([r['late_trace'] for r in by_arm[arm]]),
                                difference_vs_auto=diff.mean(), ci95_low=diff.mean()-1.96*se,
                                ci95_high=diff.mean()+1.96*se))
    with (OUT / 'scarcity_summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=summary[0]); writer.writeheader(); writer.writerows(summary)
    print(f'Wrote {len(rows)} worlds and {len(summary)} summaries to {OUT}')

if __name__ == '__main__':
    main()
