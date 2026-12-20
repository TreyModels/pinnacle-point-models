"""Prespecified paired comparisons for the three-way experiment."""
import csv
import itertools
from pathlib import Path
import numpy as np

OUT=Path(__file__).resolve().parents[1]/'results'/'three_way_juvenility_v2'
KEYS=('benchmark','N','scaffold','dwell','rho','cost','life','tau','arm')

def read():
    with (OUT/'worlds.csv').open() as f: rows=list(csv.DictReader(f))
    for r in rows:
        for k in ('N','dwell','cost','tau','seed','persist'):r[k]=int(r[k])
        for k in ('rho','late','adult_late','support_years','denied_years','slots_spent','slots_capacity','potential_youth_grants','granted','extra_used','births','early_deaths','adult_grant'):r[k]=float(r[k])
    return rows

def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)

def main():
    rows=read();groups={}
    for r in rows:groups.setdefault(tuple(r[k] for k in KEYS),[]).append(r)
    summ=[]
    for key,group in sorted(groups.items()):
        births=sum(r['births'] for r in group);supports=sum(r['support_years'] for r in group);denied=sum(r['denied_years'] for r in group)
        summ.append({**dict(zip(KEYS,key)),'n':len(group),'late':np.mean([r['late'] for r in group]),
                     'persist_rate':np.mean([r['persist'] for r in group]),
                     'adult_late':np.mean([r['adult_late'] for r in group]),
                     'support_rate':supports/(supports+denied) if supports+denied else 1.,
                     'grant_per_birth':sum(r['granted'] for r in group)/births,
                     'used_per_birth':sum(r['extra_used'] for r in group)/births,
                     'early_death_per_birth':sum(r['early_deaths'] for r in group)/births})
    save('summary.csv',summ)
    rng=np.random.default_rng(95182);contrasts=[]
    def vector(key):
        x=sorted(groups[key],key=lambda r:r['seed']);return np.array([r['late'] for r in x]),[r['seed'] for r in x]
    def compare(label, keys, weights, description):
        vecs=[vector(k) for k in keys]
        assert all(seeds==vecs[0][1] for _,seeds in vecs)
        diff=sum(w*arr for (arr,_),w in zip(vecs,weights))
        low,high=np.quantile(diff[rng.integers(len(diff),size=(5000,len(diff)))].mean(axis=1),(.025,.975))
        base=dict(zip(KEYS,keys[0]));base.update(contrast=label,description=description,n=len(diff),difference=diff.mean(),ci95_low=low,ci95_high=high)
        contrasts.append(base)
    def change(k,**kw):
        d=dict(zip(KEYS,k));d.update(kw);return tuple(d[x] for x in KEYS)
    for k in sorted(groups):
        d=dict(zip(KEYS,k))
        if d['arm']!='juvenile':continue
        if d['tau']>0:
            compare('youth_minus_zero',[k,change(k,tau=0)],[1,-1],'same configuration')
        if d['tau']==10:
            compare('youth_minus_adult',[k,change(k,arm='adult')],[1,-1],'expected-grant control')
        if d['benchmark']=='A' and d['N'] in (25,50,100):
            compare('double_N_minus_baseline',[change(k,N=2*d['N']),k],[1,-1],'same graph and age')
        if d['scaffold'] in ('shared','trace'):
            no='disjoint' if d['benchmark']=='A' else 'none'
            compare('scaffold_minus_none',[k,change(k,scaffold=no)],[1,-1],'same demography')
        if d['tau']==10 and d['N']==25 and d['scaffold'] in ('shared','trace'):
            no='disjoint' if d['benchmark']=='A' else 'none'
            compare('interaction',[k,change(k,tau=0),change(k,scaffold=no),change(k,scaffold=no,tau=0)],
                    [1,-1,-1,1],'difference in youth effect with scaffolding')
    save('contrasts.csv',contrasts)
    matches=[]
    for r in summ:
        if r['tau']!=10 or r['arm']!='juvenile':continue
        k=tuple(r[x] for x in KEYS);a=groups[change(k,arm='adult')];birth=sum(x['births'] for x in a)
        adult=sum(x['granted'] for x in a)/birth;youth=r['grant_per_birth']
        relative=(adult-youth)/youth if youth else 0.
        matches.append({**{x:r[x] for x in KEYS if x!='arm'},'youth_grant_per_birth':youth,
                        'adult_grant_per_birth':adult,'relative_mismatch':relative,
                        'flag_over_5_percent':int(abs(relative)>.05),
                        'youth_used_per_birth':r['used_per_birth'],
                        'adult_used_per_birth':sum(x['extra_used'] for x in a)/birth})
    save('match_diagnostics.csv',matches)
    print('Summarized',len(rows),'worlds in',len(summ),'cells;',len(contrasts),'paired contrasts')

if __name__=='__main__':main()
