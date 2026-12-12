"""Rev P1 provisioning model (outside review, first run, step 1). Daily decision: stay inland or walk to the shore.
Tide: Mossel Bay harmonic constants (M2 0.588, S2 0.298, K1 0.072, O1 0.019 m; published 40-year station
analysis via the outside review). N2, K2, P1, Sa scaled from standard ratios [A]. Phases use the same astronomical
scheme as tide.py with spring lows at `slh` [A]. 10-minute resolution, daylight at 34.2 S, seasonal calm sea [A].
Food units: one inland foraging hour = 1. Shore harvest pays `s` per exposed hour collected (De Vynck et al.
measured ~1,492 kcal/h on site; the inland comparison is the open question, so s is swept). A day has 8
foraging hours; walking (2 x one-way time) and waiting are taken from them. Collectors:
 inland      never go
 live        a free, instant report when exposure starts; leave then (the reviewer's 'act on live water level')
 yesterday   remember yesterday's daylight low: expect today's low ~50 min later, go if yesterday was exposed
 learned     table of exposure chance and low time by lunar day, built from k years of own observation
 perfect     knows today's tide exactly
Every collector goes only if its own expected value of the trip beats staying inland.
Everyone sees the morning weather and skips rough days [A].
 subsidy     the old automatic windfall: constant wf per day, no trips (for reproducing B-series results)
Outputs per strategy and walk time: mean net gain per day over inland, worst-10%-of-weeks gain, share of days
with a trip, share of trips that paid. Model years not calibrated to ka."""
import numpy as np, math, sys, json
D2R=math.pi/180
SPEED={'M2':28.9841042,'S2':30.0,'N2':28.4397295,'K2':30.0821373,'K1':15.0410686,'O1':13.9430356,'P1':14.9589314,'Sa':0.0410686}
AMP={'M2':0.588,'S2':0.298,'N2':0.588*0.19,'K2':0.298*0.27,'K1':0.072,'O1':0.019,'P1':0.072*0.33,'Sa':0.04}
CALM=np.array([0.70,0.60,0.40,0.35,0.50,0.65])
LON=22.14   # Mossel Bay, degrees E
GPH={'M2':42.87,'S2':66.39,'K1':136.86,'O1':254.46}   # Greenwich phase lags, Rautenbach et al. station table
_sl=(GPH['S2']-GPH['M2'])/(SPEED['S2']-SPEED['M2'])    # inferred semidiurnal phase slope for N2, K2 [A]
GPH.update(N2=GPH['M2']+_sl*(SPEED['N2']-SPEED['M2']),K2=GPH['S2']+_sl*(SPEED['K2']-SPEED['S2']),P1=GPH['K1'],Sa=0.0)
def tides(years=19,slh=None,lat=-34.2,step=1/6):
    """t is local mean solar time (hours); astronomical arguments are evaluated at Greenwich (UTC).
    slh is ignored when None: phases come from the published Greenwich lags."""
    t=np.arange(0,years*365.25*24,step); tu=t-LON/15.0; D=tu/24
    s=218.3165+13.17639648*D; h=280.4661+0.98564736*D; p=83.3535+0.11140353*D; T=(tu%24)*15
    V={'M2':2*T+2*h-2*s,'S2':2*T,'N2':2*T+2*h-3*s+p,'K2':2*T+2*h,'K1':T+h+90,'O1':T+h-2*s-90,'P1':T-h-90,'Sa':h}
    if slh is None: g=GPH
    else:
        gS2=30*slh-180; g={'M2':gS2-37,'S2':gS2,'N2':gS2-57,'K2':gS2,'K1':0,'O1':0,'P1':0,'Sa':0}
    z=sum(AMP[k]*np.cos((V[k]-g[k])*D2R) for k in AMP)
    per=int(round(24/step)); nd=len(t)//per; z=z[:nd*per].reshape(nd,per); hr=np.arange(per)*step
    hd=h[::per][:nd]; sd=s[::per][:nd]
    dec=np.arcsin(math.sin(23.44*D2R)*np.sin(hd*D2R)); H=np.arccos(np.clip(-math.tan(lat*D2R)*np.tan(dec),-1,1))/D2R/15
    rise=12-H; sett=12+H
    lunar=(((sd-hd)%360)//12).astype(int)%30; season=(((hd-280)%360)//60).astype(int)
    return z,hr,rise,sett,lunar,season,step
def day_value(exp_mask,hr,step,leave,d,s,Hmax,rise,sett,stay=3.0):
    """Food for a trip leaving at `leave`: walk d, collect exposed steps for up to Hmax hours within a stay
    of `stay` hours, walk back; remaining of 8 foraging hours spent inland."""
    arr=leave+d; endw=min(arr+stay,sett)
    win=(hr>=arr)&(hr<endw)&exp_mask
    coll=min(win.sum()*step,Hmax)
    if coll>0:
        last=hr[win][min(int(Hmax/step),win.sum())-1]+step; back=last
    else: back=endw
    away=(back-leave)+d
    return s*coll+max(0.0,8.0-away), coll>0
def run(d=0.5,s=3.0,thr=-0.75,Hmax=2.5,k=3,e=0.1,wf=0.6,slh=None,seed=1,years=12,series=False,daily=False):
    rng=np.random.default_rng(seed)
    z,hr,rise,sett,lunar,season,step=tides(years,slh)
    nd=len(z); calm=rng.random(nd)<CALM[season]
    day=(hr[None,:]>=rise[:,None])&(hr[None,:]<=sett[:,None])
    exp_=(z<thr)&day&calm[:,None]          # collectable: exposed, daylight, calm
    expT=(z<thr)&day                       # tide alone (what a tide forecast can know)
    lowt=np.array([hr[np.argmin(np.where(day[i],z[i],9))] for i in range(nd)])
    tideok=expT.any(1)
    # learned table from k years of observation (first k*365 days), by lunar day: exposure share and mean low time
    kd=int(k*365.25); tab_p=np.zeros(30); tab_t=np.zeros(30)
    for L in range(30):
        m=lunar[:kd]==L
        tab_p[L]=tideok[:kd][m].mean() if m.any() else 0; tab_t[L]=np.median(lowt[:kd][m&tideok[:kd]]) if (m&tideok[:kd]).any() else 12
    ex_h=(expT[:kd].sum(1)*step)[tideok[:kd]]; Eexp=float(ex_h.mean()) if len(ex_h) else 0.0
    p_y=float((tideok[1:kd]&tideok[:kd-1]).sum()/max(1,tideok[:kd-1].sum()))
    def worth(p,hv,d,wait):
        ok=s*hv+max(0.0,8-(2*d+wait+hv)); bad=max(0.0,8-(2*d+wait+1.0)); return p*ok+(1-p)*bad>8
    out={}
    for strat in ('inland','live','yesterday','learned','perfect','subsidy'):
        gain=np.zeros(nd); trip=np.zeros(nd,bool); paid=np.zeros(nd,bool)
        for i in range(kd,nd):
            if strat=='inland': continue
            if strat=='subsidy': gain[i]=wf*8; continue
            leave=None
            if not calm[i]: continue          # weather is visible from camp: nobody walks out into a storm [A]
            if strat=='perfect':
                best=0; 
                for lv in np.arange(rise[i],sett[i]-d,0.25):
                    v,_=day_value(exp_[i],hr,step,lv,d,s,Hmax,rise[i],sett[i]); 
                    if v-8>best: best=v-8; leave=lv
                if not expT[i].any(): leave=None
            elif strat=='live':
                if exp_[i].any():
                    t0=hr[exp_[i]][0]
                    if t0<sett[i]-d-0.5 and worth(1.0,min(max(Eexp-d,0),Hmax),d,0): leave=t0
            elif strat=='yesterday':
                if tideok[i-1]:
                    pt=lowt[i-1]+50/60
                    if pt>=rise[i]+d and pt<=sett[i]-0.5 and worth(p_y,min(Eexp,Hmax),d,0.75): leave=pt-d-0.75
            elif strat=='learned':
                L=lunar[i]
                if rng.random()<e: L=(L+rng.choice([-1,1]))%30
                if tab_p[L]>0.3:
                    pt=tab_t[L]
                    if pt>=rise[i]+d and pt<=sett[i]-0.5 and worth(tab_p[L],min(Eexp,Hmax),d,0.75): leave=pt-d-0.75
            if leave is None: continue
            leave=max(leave,rise[i])
            st=1.75 if strat in ('yesterday','learned') else 3.0
            v,ok=day_value(exp_[i],hr,step,leave,d,s,Hmax,rise[i],sett[i],stay=st)
            gain[i]=v-8; trip[i]=True; paid[i]=ok
        g=gain[kd:]; wk=g[:len(g)//7*7].reshape(-1,7).sum(1)/7
        if daily: out[strat]=(g/8).tolist(); continue
        if series:
            yl=int(365.25); ny=len(g)//yl
            Y=g[:ny*yl].reshape(ny,yl); W=g[:len(g)//7*7].reshape(-1,7).sum(1)
            wy=W[:ny*52].reshape(ny,52)
            out[strat]=dict(year_gain=(Y.mean(1)/8).tolist(),hungry=((wy<0).mean(1)).tolist(),lean=((wy<=0).mean(1)).tolist())
            continue
        out[strat]=dict(mean=float(g.mean()),worst10=float(np.percentile(wk,10)),trips=float(trip[kd:].mean()),
                        paid=float(paid[kd:].sum()/max(1,trip[kd:].sum())))
    return out
if __name__=='__main__':
    import itertools, multiprocessing as mp
    grid=list(itertools.product((1.0,1.5,2.0,3.0),(-0.75,-0.6),(0.0,0.5,1.0,1.5)))
    def f(a): s_,t_,d_=a; return (a,run(d=d_,s=s_,thr=t_))
    with mp.Pool(2) as p: R=p.map(f,grid)
    res={'s%.1f_thr%.2f_d%.1f'%a:o for a,o in R}
    json.dump(res,open('prov_results.json','w'))
    for a,o in R:
        print('shell/inland %.1f  bed %.2f  walk %.1f | '%a+'  '.join('%s %+.2f/%+.2f/%.2f/%.2f'%(k[:5],v['mean'],v['worst10'],v['trips'],v['paid']) for k,v in o.items() if k not in('inland','subsidy')),flush=True)
