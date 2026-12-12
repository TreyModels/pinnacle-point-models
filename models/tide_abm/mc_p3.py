"""Rev P3: pay the package model what bands earn (outside review, run C). Same draws and seeds in every arm.
Arms: none (no coastal food); subsidy (old constant +0.6, software regression); earned food from prov.py on the
real Mossel Bay tide for collector policies (live report, learned calendar, perfect forecast) at shellfish/inland
ratio 3.0 (optimistic) walk 0.5 h and 0 h, and ratio 1.5 (published reference) at the shore. Learners lose up to
half their learning rate in losing weeks (k_int 0.5). Two arms repeat with population held fixed. Bow off.
Prediction written before the run: earned food (at most ~8% of daily food) moves the coastal stack far less than
the old subsidy; perfect scheduling beats live reports only away from the shore."""
import numpy as np, json, sys, multiprocessing as mp
from tree6 import run
from mc_b5 import draw, sp
SER=json.load(open('series.json'))
ARMS={'none':dict(earned=[0.0],hungry=[0.0]),'subsidy':dict(),
 'live_s3_d0.5':'s3.0_d0.5_live','learned_s3_d0.5':'s3.0_d0.5_learned','perfect_s3_d0.5':'s3.0_d0.5_perfect',
 'live_s3_shore':'s3.0_d0.0_live','learned_s3_shore':'s3.0_d0.0_learned','live_s1.5_shore':'s1.5_d0.0_live',
 'none_fixedpop':dict(earned=[0.0],hungry=[0.0],demo_fixed=True),'subsidy_fixedpop':dict(demo_fixed=True),
 'perfect_s3_d0.5_fixedpop':('s3.0_d0.5_perfect',True)}
def kw(a):
    v=ARMS[a]
    if isinstance(v,dict): return dict(v)
    if isinstance(v,tuple): k,fx=v; return dict(earned=SER[k]['year_gain'],hungry=SER[k]['hungry'],demo_fixed=fx)
    return dict(earned=SER[v]['year_gain'],hungry=SER[v]['hungry'])
def job(t):
    i,p,a=t; q=dict(p); q.update(kw(a)); q.update(bow=False,k_int=0.5)
    return dict(i=i,arm=a,o=run(seed=2100+i,Y=1500,**q))
if __name__=='__main__':
    N=int(sys.argv[1]); W=int(sys.argv[2]); P=draw(N)
    with mp.Pool(W) as pool: R=pool.map(job,[(i,P[i],a) for i in range(N) for a in ARMS])
    json.dump(R,open('p3_mc.json','w'))
    by={a:{r['i']:r['o'] for r in R if r['arm']==a} for a in ARMS}; ids=sorted(by['none'])
    keys=['lev_coast','lev_inland','pop_coast','perform_coast','skills_pp_coast']
    L=['# Rev P3: package model paid what bands earn, %d draws, 1500 years'%len(ids),'',
       '| arm | '+' | '.join(keys)+' |','|---|'+'---|'*len(keys)]
    for a in ARMS:
        cells=[]
        for k in keys:
            base='none_fixedpop' if a.endswith('fixedpop') else 'none'
            d=np.array([by[a][i][k]-by[base][i][k] for i in ids]); se=d.std(ddof=1)/np.sqrt(len(d)) if len(d)>1 else 0
            cells.append('%.2f (%+.2f [%+.2f,%+.2f])'%(np.median([by[a][i][k] for i in ids]),d.mean(),d.mean()-1.96*se,d.mean()+1.96*se))
        L.append('| %s | '%a+' | '.join(cells)+' |')
    L+=['','Cells: median; in brackets mean difference from the no-coastal-food arm with the same demography [95% interval].']
    txt='\n'.join(L); open('RESULTS_p3.md','w').write(txt+'\n'); print(txt)
