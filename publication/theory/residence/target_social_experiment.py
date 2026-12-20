"""Exploratory nested-model lockout and observable target-rule sweep."""
import csv
import itertools
from pathlib import Path
import numpy as np
from model import run

OUT = Path(__file__).resolve().parents[1] / 'results' / 'residence'
RULES = {'highest': {}, 'exact_budget': {'target_rule': True},
         'social_25': {'social_threshold': .25}, 'social_50': {'social_threshold': .5}}
LOCKS = {'permanent': 0, 'cooldown_5': 5}
SEEDS = range(93001, 93051)


def main():
    rows=[]
    for cap, (lock, cooldown), (rule, extra) in itertools.product((20,80,160), LOCKS.items(), RULES.items()):
        for seed in SEEDS:
            params=dict(seed=seed,years=5000,sites=1,away=0,dwell=1,strength=.8,
                        cap=cap,nested=True,k=1,initial=1,cooldown_years=cooldown,**extra)
            r=run(params)
            rows.append(dict(cap=cap,lock=lock,rule=rule,seed=seed,late_level=r['late_level'],
                             max_top=r['max_top'],innovations=r['innovations'],never_zero=int(r['never_zero'])))
        print(f'Completed cap={cap} lock={lock} rule={rule}',flush=True)
    with (OUT/'target_social_worlds.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    summary=[]
    for cap, lock, rule in itertools.product((20,80,160),LOCKS,RULES):
        subset=[r for r in rows if (r['cap'],r['lock'],r['rule'])==(cap,lock,rule)]
        v=np.array([r['late_level'] for r in subset]);se=v.std(ddof=1)/np.sqrt(len(v))
        summary.append(dict(cap=cap,lock=lock,rule=rule,n=len(v),late_level=v.mean(),
                            ci95_low=v.mean()-1.96*se,ci95_high=v.mean()+1.96*se,
                            mean_max_top=np.mean([r['max_top'] for r in subset]),
                            mean_innovations=np.mean([r['innovations'] for r in subset]),
                            never_zero_rate=np.mean([r['never_zero'] for r in subset])))
    with (OUT/'target_social_summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=summary[0]);w.writeheader();w.writerows(summary)
    contrasts=[];rng=np.random.default_rng(93100)
    def compare(cap, a, b, label):
        x=sorted((r for r in rows if r['cap']==cap and (r['lock'],r['rule'])==a),key=lambda r:r['seed'])
        y=sorted((r for r in rows if r['cap']==cap and (r['lock'],r['rule'])==b),key=lambda r:r['seed'])
        assert [r['seed'] for r in x]==[r['seed'] for r in y]
        d=np.array([p['late_level']-q['late_level'] for p,q in zip(x,y)])
        ci=np.quantile(d[rng.integers(len(d),size=(5000,len(d)))].mean(axis=1),[.025,.975])
        contrasts.append(dict(cap=cap,contrast=label,n=len(d),difference=d.mean(),ci95_low=ci[0],ci95_high=ci[1]))
    for cap in (20,80,160):
        for rule in RULES:
            compare(cap,('cooldown_5',rule),('permanent',rule),f'cooldown_minus_permanent_{rule}')
        for lock in LOCKS:
            for rule in ('social_25','social_50'):
                compare(cap,(lock,rule),(lock,'exact_budget'),f'{rule}_minus_exact_{lock}')
    with (OUT/'target_social_contrasts.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=contrasts[0]);w.writeheader();w.writerows(contrasts)
    print(f'Wrote {len(rows)} worlds and {len(summary)} summaries',flush=True)

if __name__=='__main__':main()
