"""Run prespecified v3 cohort calibration followed by disjoint validation."""
import argparse
import csv
import itertools
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys
import components_v3 as a
import residence_v3 as b
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'three_way'))
import components_extension as legacy_a
import residence_extension as legacy_b

OUT=Path(__file__).resolve().parents[1]/'results'/'three_way_juvenility_v3'
CAL=range(101001,101051);VAL=range(102001,102051)

def key(c):return tuple(c[k] for k in ('benchmark','N','scaffold','dwell','rho','cost','life'))
def configs():
    for n,scaf,cost,life in itertools.product((25,50,100,200),('disjoint','shared'),range(3),('constant','extended')):
        yield dict(benchmark='A',N=n,scaffold=scaf,dwell=0,rho=0.,cost=cost,life=life)
    for dwell,rho,scaf,cost,life in itertools.product((1,10),(.05,.5),('none','trace'),range(3),('constant','extended')):
        yield dict(benchmark='B',N=25,scaffold=scaf,dwell=dwell,rho=rho,cost=cost,life=life)

def world(task):
    c,seed,tau,arm,rate=task;extended=c['life']=='extended'
    if arm=='legacy':
        if c['benchmark']=='A':
            r=legacy_a.simulate(a.old.graph(c['scaffold']),seed,years=1000,pop=c['N'],tau=0)
            late=r['late'];persist=r['persist'];adult=r['adult_late']
        else:
            p=dict(seed=seed,N=25,sites=12,dwell=c['dwell'],away=0,years=2400,decay=.05,rho=c['rho'],strength=0. if c['scaffold']=='none' else .5)
            x=legacy_b.run(p);late=x['extension_metrics']['late_fraction_half'];persist=float(x['never_zero'] and late>=.5);adult=late
        r=dict(late=late,persist=persist,adult_late=adult,granted=0.,used=0.,births=0.,cohort_grants=0.,cohort_used=0.,cohort_births=0.,adult_years=0.,cohort_adult_years=0.,support=0.,denied=0.,slots_spent=0.,slots_capacity=0.,early_deaths=0.,max_provider_use=0.)
    elif c['benchmark']=='A':
        r=a.simulate(a.old.graph(c['scaffold']),seed,years=1000,pop=c['N'],tau=tau,regime=c['cost'],arm=arm,adult_grant=rate,extended=extended)
    else:
        r=b.simulate(seed,years=2400,pop=25,dwell=c['dwell'],rho=c['rho'],strength=0. if c['scaffold']=='none' else .5,
                     tau=tau,regime=c['cost'],arm=arm,adult_grant=rate,extended=extended)
    return {**c,'tau':tau,'arm':arm,'seed':seed,'adult_grant':rate,**r}

def save(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)

def execute(tasks,workers,label):
    rows=[]
    with ProcessPoolExecutor(max_workers=workers) as ex:
        for i,row in enumerate(ex.map(world,tasks,chunksize=4),1):
            rows.append(row)
            if i%500==0:print(label,i,'/',len(tasks),flush=True)
    return rows

def main():
    p=argparse.ArgumentParser();p.add_argument('--workers',type=int,default=4);p.add_argument('--output',type=Path,default=OUT);args=p.parse_args()
    args.output.mkdir(exist_ok=True,parents=True);cfg=list(configs())
    cal=execute([(c,s,10,0,0.) for c in cfg for s in CAL],args.workers,'calibration')
    save(args.output/'calibration_worlds.csv',cal)
    rates={};rate_rows=[]
    for c in cfg:
        group=[x for x in cal if key(x)==key(c)]
        grants=sum(x['cohort_grants'] for x in group);exposure=sum(x['cohort_adult_years'] for x in group)
        if exposure==0:raise RuntimeError('no eligible cohort adult-years')
        rates[key(c)]=grants/exposure
        rate_rows.append({**c,'worlds':len(group),'cohort_births':sum(x['cohort_births'] for x in group),
                          'cohort_youth_grants':grants,'cohort_adult_years':exposure,'adult_year_grant':grants/exposure})
    save(args.output/'calibration_rates.csv',rate_rows)
    tasks=[]
    for c in cfg:
        for tau in ((0,5,10,15) if c['benchmark']=='A' else (0,10)):
            for seed in VAL:tasks.append((c,seed,tau,0,0.))
        for arm in (1,2):
            for seed in VAL:tasks.append((c,seed,10,arm,rates[key(c)] if arm==1 else 0.))
        for seed in VAL:tasks.append((c,seed,0,'legacy',0.))
    rows=execute(tasks,args.workers,'validation');save(args.output/'worlds.csv',rows)
    print('Finished',len(cal),'calibration worlds and',len(rows),'validation worlds',flush=True)

if __name__=='__main__':main()
