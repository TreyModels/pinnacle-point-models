"""Rev B4 frontier (no skill cap, time cost, fading by disuse) Monte Carlo: same draws and seeds, bow possible vs impossible (windfall coast on in both).
Predictions written before the run:
 F1 With the bow possible, people spread further into the empty land (more frontier bands, farther reach).
 F2 The bow is held far more often at home than on the frontier (small pioneer groups lose multi-specialist kits).
 F3 Whether the bow is ever assembled depends on personbyte capacity and link reliability (Hidalgo), because the
    kit needs more parts than one person can hold.
Exploratory beyond these. Model years not calibrated to ka."""
import numpy as np, json, sys, multiprocessing as mp
from tree4 import run
SPEC=[('N0',12,40,'int'),('pbest',0.0,1.0,'lin'),('loss',0.0,0.25,'lin'),('cost',1.0,6.0,'lin'),('enc',0.0,0.8,'lin'),('kcog',0.0,0.1,'lin'),('loc',0.1,0.5,'lin'),('q',0.5,1.0,'lin'),
 ('mb',5,10,'int'),('bow_eff',0.0,1.0,'lin'),('fr',0.6,0.95,'lin'),('p_bud',0.01,0.2,'log'),('bow_req',1,5,'int'),
 ('alloc_admin',0.0,1.0,'lin'),('wf',0.2,1.0,'lin'),('mig',1e-3,0.05,'log'),('head',0.05,0.3,'lin')]
def draw(N,seed=61):
    rng=np.random.default_rng(seed); U=np.stack([(rng.permutation(N)+rng.random(N))/N for _ in SPEC],1); out=[]
    for u in U:
        p={}
        for (k,lo,hi,sc),x in zip(SPEC,u):
            p[k]=float(np.exp(np.log(lo)+x*(np.log(hi)-np.log(lo)))) if sc=='log' else lo+x*(hi-lo)
            if sc=='int': p[k]=int(round(p[k]))
        out.append(p)
    return out
def job(a):
    i,p,bw=a; return dict(i=i,bow=bw,p=p,o=run(seed=1700+i,Y=3000,bow=bw,**p))
def sp(a,b):
    a=np.argsort(np.argsort(a)); b=np.argsort(np.argsort(b)); return 0. if a.std()==0 or b.std()==0 else float(np.corrcoef(a,b)[0,1])
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draw(N)
    with mp.Pool(W) as pool: R=pool.map(job,[(i,P[i],bw) for i in range(N) for bw in (False,True)])
    json.dump(R,open('b4_mc.json','w'))
    on={r['i']:r['o'] for r in R if r['bow']}; off={r['i']:r['o'] for r in R if not r['bow']}; ids=sorted(on); L=['# Rev B4 frontier (no skill cap, time cost, fading by disuse), %d paired draws, 3000 years'%len(ids)]
    for k in ('front_bands','front_bands_max','farthest','front_pop','bow_home_share','bow_front_share','bow_losses','bow_band_deaths','lev_coast','lev_inland','perform_coast'):
        a=np.array([off[i][k] for i in ids],float); b=np.array([on[i][k] for i in ids],float); d=b-a; se=d.std(ddof=1)/np.sqrt(len(d))
        L.append('%-16s median no-bow %.2f bow %.2f | bow minus no-bow %+.2f [%+.2f,%+.2f] higher in %d, lower in %d'%(k,np.median(a),np.median(b),d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,(d>0).sum(),(d<0).sum()))
    r1=[on[i]['reach_year'] for i in ids]; r0=[off[i]['reach_year'] for i in ids]
    L.append('reached the far end of the frontier: bow %d/%d worlds, no bow %d/%d'%(sum(x>=0 for x in r1),len(ids),sum(x>=0 for x in r0),len(ids)))
    ever=[i for i in ids if on[i]['bow_home_share']>0 or on[i]['bow_front_share']>0]
    L.append('bow ever working (bow worlds): %d/%d'%(len(ever),len(ids)))
    L.append(''); L.append('Spearman rho (|rho|>~%.2f beyond noise)'%(2/np.sqrt(len(ids))))
    dsp=[on[i]['front_bands']-off[i]['front_bands'] for i in ids]
    L.append('| param | bow held at home | bow held on frontier | spread gain from bow |'); L.append('|---|---|---|---|')
    for k,*_ in SPEC:
        x=[P[i][k] for i in ids]
        L.append('| %s | %.2f | %.2f | %.2f |'%(k,sp(x,[on[i]['bow_home_share'] for i in ids]),sp(x,[on[i]['bow_front_share'] for i in ids]),sp(x,dsp)))
    txt='\n'.join(L); open('RESULTS_b4.md','w').write(txt+'\n'); print(txt)
