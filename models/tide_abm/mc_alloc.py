"""Who fills the developmental window? Same worlds (same seeds, windfall on the coast), three teaching rules:
rel = youth learns a random skill from a random elder (relationship-based);
admin = youth is assigned the skill the band holds fewest of (administered, like initiation into a specialty);
mixed = half and half. Prediction written before the run: admin keeps higher notches and loses fewer of them,
with the biggest gain in small bands; per-person skill unchanged."""
import numpy as np, json, multiprocessing as mp, sys
from tree import run
from mc_tree import draw, sp, SPEC
def job(a):
    i,p,al=a; o=run(seed=900+i,Y=3000,windfall=True,alloc=al,**p); o.pop('series'); return dict(i=i,al=al,p=p,o=o)
if __name__=='__main__':
    N=int(sys.argv[1]); P=draw(N,seed=41)
    with mp.Pool(2) as pool: R=pool.map(job,[(i,P[i],al) for i in range(N) for al in ('rel','mixed','admin')])
    json.dump(R,open('alloc_mc.json','w'))
    by={al:{r['i']:r['o'] for r in R if r['al']==al} for al in ('rel','mixed','admin')}; ids=sorted(by['rel'])
    for k in ('lev_coast','lev_inland','lev_max','notch_losses','skills_coast','skills_inland','skills_pp','pop_coast'):
        med={al:np.median([by[al][i][k] for i in ids]) for al in by}
        d=np.array([by['admin'][i][k]-by['rel'][i][k] for i in ids]); se=d.std(ddof=1)/np.sqrt(len(d))
        dm=np.array([by['mixed'][i][k]-by['rel'][i][k] for i in ids])
        print('%-13s median rel %.2f mixed %.2f admin %.2f | admin-rel %+.3f [%+.3f,%+.3f] up %d/%d | mixed-rel %+.3f'%(k,med['rel'],med['mixed'],med['admin'],d.mean(),d.mean()-1.96*se,d.mean()+1.96*se,(d>0).sum(),len(d),dm.mean()))
    d=np.array([by['admin'][i]['lev_coast']-by['rel'][i]['lev_coast'] for i in ids])
    print('rho with admin gain (coast):',{k:round(sp([by['rel'][i] and P[i][k] for i in ids],d),2) for k,*_ in SPEC})
    di=np.array([by['admin'][i]['lev_inland']-by['rel'][i]['lev_inland'] for i in ids])
    print('admin gain inland (no windfall bands) mean %+.3f; coast %+.3f'%(di.mean(),d.mean()))
