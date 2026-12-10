"""rev P4c: beach cast nets. Netting works at any tide, in calm daylight [H]; yields N inland-hours of food per hour.
On exposed hours people take the better of shellfish (s) or netting. Day at the shore: up to 6 h of collecting.
Strategies: inland only; go whenever calm (no calendar); perfect tide calendar (best leave time). Calendar value = perfect - go-when-calm."""
import numpy as np, json
from prov import tides, CALM
from fish import trip
def run(d=0.5,s=1.5,N=1.0,thr=-0.75,seed=1,years=12,H=6.0):
    rng=np.random.default_rng(seed); z,hr,rise,sett,lunar,season,step=tides(years)
    nd=len(z); calm=rng.random(nd)<CALM[season]
    day=(hr[None,:]>=rise[:,None])&(hr[None,:]<=sett[:,None]); ok=day&calm[:,None]
    val=np.where(ok, np.where(z<thr, max(s,N), N), 0.0); val[val<=0]=0
    out={}
    for strat in ('calm','perfect'):
        g=np.zeros(nd)
        for i in range(1095,nd):
            if not calm[i]: continue
            if strat=='calm': v,_=trip(val[i],hr,step,rise[i],d,H,sett[i],12); g[i]=max(0,v-8)
            else:
                best=0
                for lv in np.arange(rise[i],sett[i]-d,0.25):
                    v,_=trip(val[i],hr,step,lv,d,H,sett[i],12); best=max(best,v-8)
                g[i]=best
        out[strat]=float(g[1095:].mean()/8)
    return out
if __name__=='__main__':
    R={}
    print('ratio walk net | go-when-calm perfect | calendar adds')
    for s in (1.5,3.0):
        for d in (0.0,0.5,1.0):
            for N in (0.0,1.0,1.5,2.0):
                r=[run(d=d,s=s,N=N,seed=k) for k in (1,2)]; m={k:np.mean([x[k] for x in r]) for k in r[0]}
                R['%s_%s_%s'%(s,d,N)]=m
                print('%.1f %.1f %.1f | %+.3f %+.3f | %+.3f'%(s,d,N,m['calm'],m['perfect'],m['perfect']-m['calm']),flush=True)
    json.dump(R,open('castnet_results.json','w'))
