import numpy as np, json, sys, multiprocessing as mp
from tree import run
SPEC=[('g',0.02,0.15,'lin'),('wf',0.2,1.0,'lin'),('mu',5e-4,5e-3,'log'),('phi',0.4,0.95,'lin'),('C',2,5,'int'),
      ('mig',1e-3,0.05,'log'),('N0',12,40,'int'),('kspare',0.0,1.0,'lin'),('coast',3,10,'int')]
def draw(N,seed=31):
    rng=np.random.default_rng(seed); U=np.stack([(rng.permutation(N)+rng.random(N))/N for _ in SPEC],1); out=[]
    for u in U:
        p={}
        for (k,lo,hi,sc),x in zip(SPEC,u):
            p[k]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else lo+x*(hi-lo)
            if sc=='int': p[k]=int(round(p[k]))
        p['Kc']=int(p['N0']*2.4); out.append(p)
    return out
def job(a):
    i,p,w=a; o=run(seed=900+i,Y=3000,windfall=w,**p); o.pop('series'); return dict(i=i,w=w,p=p,o=o)
def sp(a,b):
    a=np.argsort(np.argsort(a)); b=np.argsort(np.argsort(b)); return 0. if a.std()==0 or b.std()==0 else float(np.corrcoef(a,b)[0,1])
if __name__=='__main__':
    N=int(sys.argv[1]); P=draw(N)
    with mp.Pool(2) as pool: R=pool.map(job,[(i,P[i],w) for i in range(N) for w in (True,False)])
    json.dump(R,open('tree_mc.json','w'))
    on={r['i']:r for r in R if r['w']}; off={r['i']:r for r in R if not r['w']}; ids=sorted(on)
    def d(k): return np.array([on[i]['o'][k]-off[i]['o'][k] for i in ids])
    for k in ('lev_coast','lev_inland','pop_coast','skills_coast','skills_pp','notch_losses','inventions'):
        x=d(k); se=x.std(ddof=1)/np.sqrt(len(x))
        print('%-13s windfall-minus-none mean %+.3f [%+.3f,%+.3f] up in %d/%d | off median %.2f on median %.2f'%(k,x.mean(),x.mean()-1.96*se,x.mean()+1.96*se,(x>0).sum(),len(x),np.median([off[i]['o'][k] for i in ids]),np.median([on[i]['o'][k] for i in ids])))
    dl=d('lev_coast')
    print('rho with coastal notch gain:',{k:round(sp([on[i]['p'][k] for i in ids],dl),2) for k,*_ in SPEC})
    ks=np.array([on[i]['p']['kspare'] for i in ids])
    print('gain when spare-time effect ~0 (kspare<0.2): mean %+.2f, n=%d; when >0.8: %+.2f'%(dl[ks<0.2].mean(),(ks<0.2).sum(),dl[ks>0.8].mean()))
    lo=np.array([off[i]['o']['lev_max'] for i in ids]); hi=np.array([on[i]['o']['lev_max'] for i in ids])
    print('highest notch ever: none median %d, windfall median %d'%(np.median(lo),np.median(hi)))
