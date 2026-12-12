"""Rev P2 learnability (outside review, run B). A learner gets n informative observations a year (a day's lunar
phase, whether the shore was exposed in daylight, and the hour of the low), for Ytr years. It builds a rule
with B phase bins (4 = spring/neap quarters, 12, 30 = day of lunar month), optionally updated by the most
recent low (+50 min a day). The rule is scored on later, unseen years against the live report and the
perfect forecast, with the same go-if-it-pays decision and walk costs as prov.py."""
import numpy as np, itertools, json, multiprocessing as mp
from prov import tides, day_value, CALM
def score(B,nobs,Ytr,recent,d,s,thr=-0.75,Hmax=2.5,seed=1,years=12):
    rng=np.random.default_rng(seed)
    z,hr,rise,sett,lunar,season,step=tides(years)
    nd=len(z); calm=rng.random(nd)<CALM[season]
    day=(hr[None,:]>=rise[:,None])&(hr[None,:]<=sett[:,None])
    exp_=(z<thr)&day&calm[:,None]; expT=(z<thr)&day; tideok=expT.any(1)
    lowt=np.array([hr[np.argmin(np.where(day[i],z[i],9))] for i in range(nd)])
    bins=(lunar*B)//30
    kd=int(Ytr*365.25)
    obs=rng.choice(kd,size=min(kd,int(nobs*Ytr)),replace=False)
    cnt=np.zeros(B); hit=np.zeros(B); tsum=np.zeros(B); tn=np.zeros(B)
    for i in obs:
        b=bins[i]; cnt[b]+=1; hit[b]+=tideok[i]
        if tideok[i]: tsum[b]+=lowt[i]; tn[b]+=1
    p=(hit+1)/(cnt+2); tl=np.where(tn>0,tsum/np.maximum(tn,1),12.0)
    ex_h=(expT[:kd].sum(1)*step)[tideok[:kd]]; Eexp=float(ex_h.mean())
    def worth(pp,hv,wait):
        ok=s*hv+max(0.0,8-(2*d+wait+hv)); bad=max(0.0,8-(2*d+wait+1.0)); return pp*ok+(1-pp)*bad>8
    test=range(kd,nd); g={'rule':[], 'live':[], 'perfect':[]}
    last_obs=None
    for i in test:
        for k in g: g[k].append(0.0)
        if not calm[i]: continue
        # rule
        b=bins[i]; pt=tl[b]
        if recent and last_obs is not None and i-last_obs<=3 and tideok[last_obs]: pt=lowt[last_obs]+(i-last_obs)*50/60
        if p[b]>0.3 and worth(p[b],min(Eexp,Hmax),0.75) and rise[i]+d<=pt<=sett[i]-0.5:
            v,ok=day_value(exp_[i],hr,step,max(rise[i],pt-d-0.75),d,s,Hmax,rise[i],sett[i],stay=1.75); g['rule'][-1]=v-8
            last_obs=i                       # a trip is an observation
        # live report
        if exp_[i].any():
            t0=hr[exp_[i]][0]
            if t0<sett[i]-d-0.5 and worth(1.0,min(max(Eexp-d,0),Hmax),0):
                v,_=day_value(exp_[i],hr,step,t0,d,s,Hmax,rise[i],sett[i]); g['live'][-1]=v-8
        # perfect
        if expT[i].any():
            best=0
            for lv in np.arange(rise[i],sett[i]-d,0.25):
                v,_=day_value(exp_[i],hr,step,lv,d,s,Hmax,rise[i],sett[i]); best=max(best,v-8)
            g['perfect'][-1]=best
    return {k:float(np.mean(v)) for k,v in g.items()}
def job(a): return (a,score(*a))
if __name__=='__main__':
    grid=list(itertools.product((4,12,30),(24,72,144),(1,3,10),(False,True),(1.0,),(1.5,3.0)))
    with mp.Pool(2) as pool: R=pool.map(job,grid)
    json.dump([[list(a),o] for a,o in R],open('learn_results.json','w'))
    for a,o in R:
        B,n,Y,rc,d,s=a
        cap=(o['rule'])/(o['perfect']) if o['perfect']>0 else float('nan')
        print('bins %2d obs/yr %3d years %2d recent %d walk %.1f s %.1f | rule %+.3f live %+.3f perfect %+.3f | rule captures %.0f%% of perfect'%(B,n,Y,rc,d,s,o['rule'],o['live'],o['perfect'],100*cap),flush=True)
