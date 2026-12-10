"""Yearly earned-food series for beach cast nets (go on calm days, net at any tide, shellfish when better), for tree6 earned=."""
import numpy as np, json
from prov import tides, CALM
from fish import trip
def series(d,s,N,seed=1,years=12,H=6.0):
    rng=np.random.default_rng(seed); z,hr,rise,sett,lunar,season,step=tides(years)
    nd=len(z); calm=rng.random(nd)<CALM[season]
    day=(hr[None,:]>=rise[:,None])&(hr[None,:]<=sett[:,None]); ok=day&calm[:,None]
    val=np.where(ok, np.where(z<-0.75, max(s,N), N), 0.0)
    g=np.zeros(nd)
    for i in range(nd):
        if calm[i]:
            best=0
            for lv in np.arange(rise[i],sett[i]-d,0.5):
                v,_=trip(val[i],hr,step,lv,d,H,sett[i],12); best=max(best,v-8)
            g[i]=best
    yl=365; ny=nd//yl; Y=g[:ny*yl].reshape(ny,yl)
    W=g[:nd//7*7].reshape(-1,7).sum(1); wy=W[:ny*52].reshape(ny,52)
    return dict(year_gain=(Y.mean(1)/8).tolist(),hungry=((wy<0).mean(1)).tolist())
out={}
for d in (0.0,0.5):
    for N in (1.0,1.25,1.5,2.0):
        out['net%.2f_d%.1f'%(N,d)]=series(d,1.5,N); print(d,N,np.mean(out['net%.2f_d%.1f'%(N,d)]['year_gain']),flush=True)
json.dump(out,open('net_series.json','w'))
