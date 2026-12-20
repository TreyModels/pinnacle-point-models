"""Independent calibration and validation of a skill-independent renewal control."""
import csv
import itertools
from pathlib import Path
import numpy as np
from model import run

OUT=Path(__file__).resolve().parents[1]/'results'/'residence'
CELLS=list(itertools.product((10,15,25),(1,10),(.05,.25)))
TRAIN=range(91001,91051)
VALIDATE=range(92001,92101)


def save(name, rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)


def world(n,dwell,decay,seed,arm,rate):
    c=dict(N=n,dwell=dwell,decay=decay,seed=seed,sites=12,away=0,years=2400,
           rho=rate,measure_renewal=True)
    if arm=='fractional':c['renewal_by_fraction']=True
    else:c['automatic']=True
    r=run(c)
    return dict(N=n,dwell=dwell,decay=decay,seed=seed,arm=arm,rho=rate,
                late_fraction=r['late_fraction'],late_trace=r['late_trace'],retain=int(r['retain']),
                opportunities=r['late_renewal_opportunities'],
                probability_sum=r['late_renewal_probability_sum'],renewals=r['late_renewals'])


def main():
    calibration=[]; rows=[]
    for n,dwell,decay in CELLS:
        train=[world(n,dwell,decay,seed,'fractional',.5) for seed in TRAIN]
        opportunities=sum(x['opportunities'] for x in train)
        rate=sum(x['probability_sum'] for x in train)/opportunities
        calibration.append(dict(N=n,dwell=dwell,decay=decay,training_worlds=len(train),
                                late_missing_opportunities=opportunities,matched_rho=rate))
        for seed in VALIDATE:
            for arm,rho in [('fractional',.5),('matched_auto',rate),('full_auto',.5)]:
                rows.append(world(n,dwell,decay,seed,arm,rho))
        print(f'Completed N={n}, dwell={dwell}, decay={decay}, matched rho={rate:.6f}',flush=True)
    save('matched_rate_calibration.csv',calibration);save('matched_rate_worlds.csv',rows)
    summary=[];contrasts=[];rng=np.random.default_rng(91583)
    for n,dwell,decay in CELLS:
        cell=[r for r in rows if (r['N'],r['dwell'],r['decay'])==(n,dwell,decay)]
        arms={a:sorted((x for x in cell if x['arm']==a),key=lambda x:x['seed'])
              for a in ('fractional','matched_auto','full_auto')}
        for arm,group in arms.items():
            opp=sum(x['opportunities'] for x in group)
            summary.append(dict(N=n,dwell=dwell,decay=decay,arm=arm,n=len(group),
                                mean_late_fraction=np.mean([x['late_fraction'] for x in group]),
                                retain_rate=np.mean([x['retain'] for x in group]),
                                mean_late_trace=np.mean([x['late_trace'] for x in group]),
                                propensity_per_opportunity=sum(x['probability_sum'] for x in group)/opp,
                                realized_per_opportunity=sum(x['renewals'] for x in group)/opp,
                                opportunities=opp))
        for baseline in ('matched_auto','full_auto'):
            x=arms['fractional'];y=arms[baseline]
            assert [q['seed'] for q in x]==[q['seed'] for q in y]
            diff=np.array([a['late_fraction']-b['late_fraction'] for a,b in zip(x,y)])
            ci=np.quantile(diff[rng.integers(len(diff),size=(5000,len(diff)))].mean(axis=1),[.025,.975])
            contrasts.append(dict(N=n,dwell=dwell,decay=decay,contrast='fractional_minus_'+baseline,
                                  n=len(diff),difference=diff.mean(),ci95_low=ci[0],ci95_high=ci[1]))
    save('matched_rate_summary.csv',summary);save('matched_rate_contrasts.csv',contrasts)
    print(f'Wrote {len(rows)} independent validation worlds',flush=True)

if __name__=='__main__':main()
