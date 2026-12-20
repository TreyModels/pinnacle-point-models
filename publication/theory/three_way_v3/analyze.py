"""Prespecified v3 summaries, grant diagnostics and seed-paired contrasts."""
import csv
from pathlib import Path
import numpy as np
OUT=Path(__file__).resolve().parents[1]/'results'/'three_way_juvenility_v3'
KEYS=('benchmark','N','scaffold','dwell','rho','cost','life','tau','arm')

def save(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
    with (OUT/'worlds.csv').open() as f:rows=list(csv.DictReader(f))
    for r in rows:
        for k in ('N','dwell','cost','tau','seed'):r[k]=int(r[k])
        for k in ('rho','late','persist','adult_late','granted','used','births','cohort_grants','cohort_used','cohort_births','adult_years','cohort_adult_years','support','denied','slots_spent','slots_capacity','early_deaths','max_provider_use'):
            r[k]=float(r[k])
    groups={}
    for r in rows:groups.setdefault(tuple(r[k] for k in KEYS),[]).append(r)
    summary=[]
    for k,g in sorted(groups.items(),key=lambda x:str(x[0])):
        births=sum(x['births'] for x in g);cb=sum(x['cohort_births'] for x in g);support=sum(x['support'] for x in g);denied=sum(x['denied'] for x in g)
        summary.append({**dict(zip(KEYS,k)),'n':len(g),'mean_late':np.mean([x['late'] for x in g]),
                        'persistence':np.mean([x['persist'] for x in g]),'adult_late':np.mean([x['adult_late'] for x in g]),
                        'grant_per_birth':sum(x['granted'] for x in g)/births if births else None,
                        'used_per_birth':sum(x['used'] for x in g)/births if births else None,
                        'cohort_grant_per_birth':sum(x['cohort_grants'] for x in g)/cb if cb else None,
                        'cohort_used_per_birth':sum(x['cohort_used'] for x in g)/cb if cb else None,
                        'support_rate':support/(support+denied) if support+denied else 1.,
                        'max_provider_use':max(x['max_provider_use'] for x in g)})
    save('summary.csv',summary)
    def change(k,**kw):
        d=dict(zip(KEYS,k));d.update(kw);return tuple(d[x] for x in KEYS)
    def vector(k):
        v=sorted(groups[k],key=lambda x:x['seed']);return np.array([x['late'] for x in v]),[x['seed'] for x in v]
    rng=np.random.default_rng(103100);contrasts=[]
    def compare(label,ks,weights):
        v=[vector(k) for k in ks];assert all(x[1]==v[0][1] for x in v)
        delta=sum(w*x[0] for x,w in zip(v,weights))
        ci=np.quantile(delta[rng.integers(len(delta),size=(5000,len(delta)))].mean(axis=1),(.025,.975))
        contrasts.append({**dict(zip(KEYS,ks[0])),'contrast':label,'n':len(delta),'difference':delta.mean(),'ci95_low':ci[0],'ci95_high':ci[1]})
    for k in sorted(groups,key=str):
        d=dict(zip(KEYS,k))
        if d['arm']!='0':continue
        if d['tau']>0:compare('youth_minus_zero',[k,change(k,tau=0)],[1,-1])
        if d['tau']==10:
            for arm,label in (('1','youth_minus_population_adult'),('2','youth_minus_apprenticeship')):
                compare(label,[k,change(k,arm=arm)],[1,-1])
        if d['benchmark']=='A' and d['N'] in (25,50,100):
            compare('double_N_minus_baseline',[change(k,N=2*d['N']),k],[1,-1])
        if d['scaffold'] in ('shared','trace'):
            no='disjoint' if d['benchmark']=='A' else 'none'
            compare('scaffold_minus_none',[k,change(k,scaffold=no)],[1,-1])
            if d['tau']==10 and d['N']==25:
                compare('interaction',[k,change(k,tau=0),change(k,scaffold=no),change(k,scaffold=no,tau=0)],[1,-1,-1,1])
    save('contrasts.csv',contrasts)
    diag=[]
    for k,g in groups.items():
        d=dict(zip(KEYS,k))
        if d['tau']!=10 or d['arm']!='0':continue
        cg=lambda seq:sum(x['cohort_grants'] for x in seq)/sum(x['cohort_births'] for x in seq)
        cu=lambda seq:sum(x['cohort_used'] for x in seq)/sum(x['cohort_births'] for x in seq)
        fg=lambda seq:sum(x['granted'] for x in seq)/sum(x['births'] for x in seq)
        fu=lambda seq:sum(x['used'] for x in seq)/sum(x['births'] for x in seq)
        pop=groups[change(k,arm='1')];app=groups[change(k,arm='2')]
        y,p,t=cg(g),cg(pop),cg(app);diff=(p-y)/y if y else 0.
        diag.append({**{kk:d[kk] for kk in KEYS if kk!='arm'},'cohort_youth_grant':y,'cohort_c1_grant':p,
                     'cohort_c2_grant':t,'cohort_c1_relative_mismatch':diff,'flag_gt_2pct':int(abs(diff)>.02),
                     'cohort_youth_used':cu(g),'cohort_c1_used':cu(pop),'cohort_c2_used':cu(app),
                     'full_youth_grant':fg(g),'full_c1_grant':fg(pop),'full_c2_grant':fg(app),
                     'full_youth_used':fu(g),'full_c1_used':fu(pop),'full_c2_used':fu(app)})
    save('matching.csv',diag)
    print('Analyzed',len(rows),'worlds,',len(summary),'cells,',len(contrasts),'contrasts')

if __name__=='__main__':main()
