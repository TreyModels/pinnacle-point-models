# generated variant of fish.py: tidal trap / net catch concentrated at the daily low
"""rev P4: fishing x calendar complementarity.
Fishing in tide pools is a learned skill (spear + technique). Each band-year draws a proficiency q ~ Beta(6,4)
(mean 0.6, teaching with errors) [H]. During exposed, calm daylight steps it adds F*q*depth food-hours per hour,
where depth = (bed threshold - water level)/0.15 m, capped at 2: more fish are stranded on the lowest (spring) lows [H].
Arms: fishing absent (F=0) or present, crossed with calendar absent (live watching) or present (learned table / perfect).
Prediction written before running: calendar value appears only with fishing; fishing pays more with the calendar.
"""
import numpy as np, json, itertools, multiprocessing as mp
from prov import tides, CALM

def trip(vals,hr,step,leave,d,Hmax,sett,stay):
    arr=leave+d; endw=min(arr+stay,sett)
    win=(hr>=arr)&(hr<endw)&(vals>0)
    n=int(win.sum()); m=min(n,int(round(Hmax/step)))
    if m>0:
        idx=np.flatnonzero(win)[:m]; food=vals[idx].sum()*step; back=hr[idx[-1]]+step
    else: food=0.0; back=endw
    return food+max(0.0,8.0-((back-leave)+d)), m>0

def run(d=0.5,s=1.5,F=0.0,thr=-0.75,Hmax=2.5,k=3,e=0.1,seed=1,years=12):
    rng=np.random.default_rng(seed); qr=np.random.default_rng(seed+999)
    z,hr,rise,sett,lunar,season,step=tides(years)
    nd=len(z); calm=rng.random(nd)<CALM[season]
    q=qr.beta(6,4,size=years+1)[(np.arange(nd)//365.25).astype(int)]
    day=(hr[None,:]>=rise[:,None])&(hr[None,:]<=sett[:,None])
    expT=(z<thr)&day; exp_=expT&calm[:,None]
    depth=np.clip((thr-z)/0.15,0,2)
    zl=np.where(day,z,9).min(1); near=np.abs(z-zl[:,None])<1e-9
    hl=hr[np.argmax(near,1)]; win=(np.abs(hr[None,:]-hl[:,None])<=0.5)&exp_
    catch=F*np.clip((thr-zl)/0.15,0,2)
    val=np.where(exp_, s, 0.0)+np.where(win, catch[:,None], 0.0)          # food-hours per hour on the bed
    lowt=np.array([hr[np.argmin(np.where(day[i],z[i],9))] for i in range(nd)])
    tideok=expT.any(1); kd=int(k*365.25)
    tab_p=np.zeros(30); tab_t=np.full(30,12.0)
    for L in range(30):
        m=lunar[:kd]==L
        if m.any(): tab_p[L]=tideok[:kd][m].mean()
        if (m&tideok[:kd]).any(): tab_t[L]=np.median(lowt[:kd][m&tideok[:kd]])
    ex_h=(expT[:kd].sum(1)*step)[tideok[:kd]]; Eexp=float(ex_h.mean())
    vT=np.where(expT, s+F*np.clip((thr-z)/0.15,0,2)*0.5, 0.0)[:kd]; vbar=float(vT[expT[:kd]].mean())   # what experience says an hour is worth
    def worth(p,hv,wait):
        return p*(vbar*hv+max(0,8-(2*d+wait+hv)))+(1-p)*max(0,8-(2*d+wait+1.0))>8
    out={}
    for strat in ('live','learned','perfect'):
        g=np.zeros(nd)
        for i in range(kd,nd):
            if not calm[i]: continue
            leave=None
            if strat=='perfect':
                if not expT[i].any(): continue
                best=0
                for lv in np.arange(rise[i],sett[i]-d,0.25):
                    v,_=trip(val[i],hr,step,lv,d,Hmax,sett[i],3.0)
                    if v-8>best: best=v-8; leave=lv
            elif strat=='live':
                if exp_[i].any():
                    t0=hr[exp_[i]][0]
                    if t0<sett[i]-d-0.5 and worth(1.0,min(max(Eexp-d,0),Hmax),0): leave=t0
            else:
                L=lunar[i]
                if rng.random()<e: L=(L+rng.choice([-1,1]))%30
                pt=tab_t[L]
                if tab_p[L]>0.3 and rise[i]+d<=pt<=sett[i]-0.5 and worth(tab_p[L],min(Eexp,Hmax),0.75): leave=pt-d-0.75
            if leave is None: continue
            v,_=trip(val[i],hr,step,max(leave,rise[i]),d,Hmax,sett[i],1.75 if strat=='learned' else 3.0)
            g[i]=v-8
        out[strat]=float(g[kd:].mean()/8)        # extra food as share of a day's food
    return out

