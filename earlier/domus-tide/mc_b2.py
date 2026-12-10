"""Rev B2 Monte Carlo. Same draws and seeds in three arms: no windfall / windfall food / windfall food + nutrition.
Predictions written before the run:
 H (Henrich) complexity depends mainly on band size and copying quality (copy-the-best, low copying loss and noise).
 D (Hidalgo) complexity depends mainly on personbyte capacity and link reliability; extra people help little
   when links are weak (the windfall's gain shrinks as link reliability falls).
 R (release) nutrition adds to the food effect on coastal complexity but not to inland bands.
Reported as Spearman ranks of each parameter against complexity, and paired arm differences."""
import numpy as np, json, sys, multiprocessing as mp
from tree2 import run
SPEC=[('N0',12,40,'int'),('pbest',0.0,1.0,'lin'),('loss',0.0,0.3,'lin'),('sig',0.02,0.2,'lin'),('C',2,6,'int'),
 ('q',0.6,1.0,'lin'),('head',0.05,0.3,'lin'),('prac',0.01,0.1,'lin'),('alloc_admin',0.0,1.0,'lin'),('g',0.03,0.15,'lin'),
 ('wf',0.2,1.0,'lin'),('mig',1e-3,0.05,'log'),('nut',0.0,0.5,'lin')]
def draw(N,seed=51):
    rng=np.random.default_rng(seed); U=np.stack([(rng.permutation(N)+rng.random(N))/N for _ in SPEC],1); out=[]
    for u in U:
        p={}
        for (k,lo,hi,sc),x in zip(SPEC,u):
            p[k]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else lo+x*(hi-lo)
            if sc=='int': p[k]=int(round(p[k]))
        out.append(p)
    return out
def job(a):
    i,p,arm=a; q=dict(p)
    if arm=='none': q.update(windfall=False,nut=0.0)
    elif arm=='food': q.update(windfall=True,nut=0.0)
    else: q.update(windfall=True)
    return dict(i=i,arm=arm,p=p,o=run(seed=1300+i,Y=2500,**q))
def sp(a,b):
    a=np.argsort(np.argsort(a)); b=np.argsort(np.argsort(b)); return 0. if a.std()==0 or b.std()==0 else float(np.corrcoef(a,b)[0,1])
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draw(N)
    with mp.Pool(W) as pool: R=pool.map(job,[(i,P[i],a) for i in range(N) for a in ('none','food','nut')])
    json.dump(R,open('b2_mc.json','w'))
    by={a:{r['i']:r['o'] for r in R if r['arm']==a} for a in ('none','food','nut')}; ids=sorted(by['none']); L=[]
    L.append('# Rev B2: Henrich vs Hidalgo, %d draws x 3 arms, 2500 years'%len(ids))
    for k in ('lev_coast','lev_inland','pop_coast','perform_coast','redund_coast','people_per_notch','skills_pp_coast','prof_coast','known_only_pp_coast','notch_losses'):
        med=[np.median([by[a][i][k] for i in ids]) for a in by]
        d1=np.array([by['food'][i][k]-by['none'][i][k] for i in ids]); d2=np.array([by['nut'][i][k]-by['food'][i][k] for i in ids])
        se1=d1.std(ddof=1)/np.sqrt(len(ids)); se2=d2.std(ddof=1)/np.sqrt(len(ids))
        L.append('%-20s median none %.2f food %.2f food+nut %.2f | food-none %+.2f [%+.2f,%+.2f] | nut-food %+.2f [%+.2f,%+.2f]'%(k,*med,d1.mean(),d1.mean()-1.96*se1,d1.mean()+1.96*se1,d2.mean(),d2.mean()-1.96*se2,d2.mean()+1.96*se2))
    L.append(''); L.append('Spearman rho: parameter vs complexity (notch level) and vs the windfall gain; |rho|>~%.2f beyond noise'%(2/np.sqrt(len(ids))))
    gain=[by['food'][i]['lev_coast']-by['none'][i]['lev_coast'] for i in ids]
    ngain=[by['nut'][i]['lev_coast']-by['food'][i]['lev_coast'] for i in ids]
    L.append('| param | level, no windfall (all bands) | level, coast with food | food gain | nutrition gain |'); L.append('|---|---|---|---|---|')
    for k,*_ in SPEC:
        x=[P[i][k] for i in ids]
        L.append('| %s | %.2f | %.2f | %.2f | %.2f |'%(k,sp(x,[(by['none'][i]['lev_coast']+by['none'][i]['lev_inland'])/2 for i in ids]),sp(x,[by['food'][i]['lev_coast'] for i in ids]),sp(x,gain),sp(x,ngain)))
    txt='\n'.join(L); open('RESULTS_b2.md','w').write(txt+'\n'); print(txt)
