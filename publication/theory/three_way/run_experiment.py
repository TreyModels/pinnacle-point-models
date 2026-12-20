"""Run the frozen three-way experiment. Calibration precedes validation."""
import argparse
import csv
import itertools
import math
import os
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from design import lifetime_mean, calibrated_adult_survival
import components_extension as comp
import residence_extension as res

OUT=Path(__file__).resolve().parents[1]/'results'/'three_way_juvenility_v2'
OUT.mkdir(parents=True,exist_ok=True)
QJ=math.exp(-1/90);Q0=math.exp(-1/45);L=lifetime_mean(0,QJ,Q0)
CA=range(97001,97051);VA=range(98001,98051)


def config_key(c):
    return (c['benchmark'],c['N'],c['scaffold'],c['dwell'],c['rho'],c['cost'],c['life'])


def configs():
    for n,scaf,cost,life in itertools.product((25,50,100,200),('disjoint','shared'),range(3),('constant','extended')):
        yield dict(benchmark='A',N=n,scaffold=scaf,dwell=0,rho=0.,cost=cost,life=life)
    for dwell,rho,scaf,cost,life in itertools.product((1,10),(.05,.5),('none','trace'),range(3),('constant','extended')):
        yield dict(benchmark='B',N=25,scaffold=scaf,dwell=dwell,rho=rho,cost=cost,life=life)


def world(task):
    c,seed,tau,arm,rate=task
    qa=Q0 if c['life']=='extended' else calibrated_adult_survival(tau,QJ,L)
    if c['benchmark']=='A':
        r=comp.simulate(comp.components.graph(c['scaffold']),seed,years=1000,pop=c['N'],tau=tau,
                        regime=c['cost'],arm=arm,adult_grant=rate,extended_life=c['life']=='extended',lifelong_retry=arm!='legacy')
        value=dict(late=r['late'],persist=int(r['persist']),adult_late=r['adult_late'],
                   mean_adults=r['mean_adults'],support_years=r['support_years'],denied_years=r['denied_years'],
                   slots_spent=r['slots_spent'],slots_capacity=r['slots_capacity'],
                   potential_youth_grants=r['potential_youth_grants'],granted=r['granted'],extra_used=r['extra_used'],
                   births=r['births'],early_deaths=r['early_deaths'])
    else:
        p=dict(seed=seed,N=c['N'],sites=12,dwell=c['dwell'],away=0,years=2400,decay=.05,rho=c['rho'],
               strength=0. if c['scaffold']=='none' else .5,youth_duration=tau,youth_survival=QJ,
               adult_survival=qa,provisioning_regime=c['cost'],grant_arm=0 if arm=='juvenile' else 1,adult_grant=rate,
               lifelong_retry=arm!='legacy')
        r=res.run(p);m=r['extension_metrics'];late=m['late_fraction_half']
        value=dict(late=late,persist=int(r['never_zero'] and late>=.5),adult_late=m['adult_late_fraction'],
                   mean_adults=None,support_years=m['support_years'],denied_years=m['denied_years'],
                   slots_spent=m['slots_spent'],slots_capacity=m['slots_capacity'],
                   potential_youth_grants=m['potential_youth_grants'],granted=m['granted'],extra_used=m['extra_used'],
                   births=m['births'],early_deaths=m['early_deaths'])
    return {**c,'tau':tau,'arm':arm,'seed':seed,'adult_grant':rate,**value}


def save(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def execute(tasks, workers, label):
    rows=[]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for idx,row in enumerate(ex.map(world,tasks,chunksize=4),1):
            rows.append(row)
            if idx%500==0:print(label,idx,'/',len(tasks),flush=True)
    return rows


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--workers',type=int,default=4);args=parser.parse_args()
    allc=list(configs())
    caltasks=[(c,seed,10,'juvenile',0.) for c in allc for seed in CA]
    cal=execute(caltasks,args.workers,'calibration');save(OUT/'calibration_worlds.csv',cal)
    rates={};rate_rows=[]
    for c in allc:
        rows=[r for r in cal if config_key(r)==config_key(c)]
        births=sum(r['births'] for r in rows);grants=sum(r['potential_youth_grants'] for r in rows)
        qa=Q0 if c['life']=='extended' else calibrated_adult_survival(10,QJ,L)
        rate=(grants/births)/(QJ**10/(1-qa))
        rates[config_key(c)]=rate
        rate_rows.append({**c,'worlds':len(rows),'births':births,'youth_grants_per_birth':grants/births,'adult_year_grant':rate})
    save(OUT/'calibration_rates.csv',rate_rows)
    tasks=[]
    for c in allc:
        for tau in ((0,5,10,15) if c['benchmark']=='A' else (0,10)):
            for seed in VA:tasks.append((c,seed,tau,'juvenile',0.))
        for seed in VA:tasks.append((c,seed,10,'adult',rates[config_key(c)]))
        for seed in VA:tasks.append((c,seed,0,'legacy',0.))
    rows=execute(tasks,args.workers,'validation');save(OUT/'worlds.csv',rows)
    print('Completed',len(cal),'calibration worlds and',len(rows),'validation worlds',flush=True)

if __name__=='__main__':main()
