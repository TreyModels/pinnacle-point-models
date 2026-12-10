"""Emergent tide-knowledge ABM (rev T1).
Environment: real harmonic tide prediction (M2,S2,N2,K2,K1,O1,P1,Sa) with standard astronomical
arguments (Doodson mean longitudes s,h,p), approximate south-Cape amplitudes, daylight at 34.2 S,
seasonal swell. Shellfish reachable on a day if the daylight low tide falls below an exposure level
and the sea is calm. Nothing about 'season', 'moon' or 'tide map' is given a value: their value is
whatever the tide physics makes it.
People: each adult forages 6 seasons x 4 days/yr. They choose days by Thompson sampling from their
own success/failure counts, read through a 'frame' (which cues they attend to: season yes/no;
moon none/quarter/day-of-lunar-month). They go to the shore only if the sampled estimate beats the
inland return. Counts fade each year (memory). Adults sometimes try another frame for a few years
and keep it only if they did better (most such trials fail by noise). At 12 a youth copies a teacher
(parent or a payoff-biased band adult): frame with fidelity phi, experience with depth w.
Ritual is a copied trait with a time cost that works as a mnemonic: participants forget their
experience more slowly and teach their frame and experience more faithfully (strength rho). It keeps
whatever is encoded, right or wrong. Whether ritual spreads or helps is not set: it is measured, paired against the
same world with ritual impossible.
Model years are not calibrated to ka. Amplitudes, swell and the inland return are assumptions."""
import numpy as np, json, sys, os, math
D2R=math.pi/180
SPEED={'M2':28.9841042,'S2':30.0,'N2':28.4397295,'K2':30.0821373,'K1':15.0410686,'O1':13.9430356,'P1':14.9589314,'Sa':0.0410686}
AMP={'M2':0.72,'S2':0.38,'N2':0.16,'K2':0.10,'K1':0.06,'O1':0.04,'P1':0.02,'Sa':0.04}
CALM=np.array([0.70,0.60,0.40,0.35,0.50,0.65])  # Jan-Feb .. Nov-Dec, winter swell (assumed)
QB=((np.arange(30)*12+6+45)%360)//90           # 0 new,1 first q,2 full,3 last q
QAVG=(QB[:,None]==QB[None,:]).astype(float); QAVG/=QAVG.sum(0,keepdims=True)
QSIZE_=None
QSIZE=np.array([np.sum(QB==QB[d]) for d in range(30)],float)


def _rep():
    """For each (moon resolution, time resolution): the cell whose draw a whole bin shares."""
    R=np.zeros((6,180),int); first_q={q:int(np.where(QB==q)[0][0]) for q in range(4)}
    for m in range(3):
        for t_ in range(2):
            for d in range(30):
                for s in range(6):
                    dd=d if m==2 else (first_q[QB[d]] if m==1 else 0); ss=s if t_==1 else 0
                    R[m*2+t_,d*6+s]=dd*6+ss
    return R
REP=_rep()

def tide_table(thr=-0.75, spring_low_hour=9.0, years=19, lat=-34.2, step=0.5):
    t=np.arange(0,years*365.25*24,step); D=t/24.0
    s=218.3165+13.17639648*D; h=280.4661+0.98564736*D; p=83.3535+0.11140353*D
    T=(t%24)*15.0
    V={'M2':2*T+2*h-2*s,'S2':2*T,'N2':2*T+2*h-3*s+p,'K2':2*T+2*h,'K1':T+h+90,'O1':T+h-2*s-90,'P1':T-h-90,'Sa':h}
    gS2=30*spring_low_hour-180; g={'M2':gS2-37,'S2':gS2,'N2':gS2-57,'K2':gS2,'K1':0,'O1':0,'P1':0,'Sa':0}
    z=sum(AMP[k]*np.cos((V[k]-g[k])*D2R) for k in AMP)
    nd=int(len(t)*step/24); per=int(24/step); z=z[:nd*per].reshape(nd,per); hr=np.arange(per)*step
    hd=h[::per][:nd]; sd=s[::per][:nd]
    dec=np.arcsin(math.sin(23.44*D2R)*np.sin(hd*D2R))
    cH=np.clip(-math.tan(lat*D2R)*np.tan(dec),-1,1); H=np.arccos(cH)/D2R/15
    day=(hr[None,:]>=12-H[:,None])&(hr[None,:]<=12+H[:,None])
    el=((sd-hd)%360); dbin=(el//12).astype(int)%30; sbin=(((hd-280)%360)//60).astype(int)
    tab=np.zeros((30,6,6)); cnt=np.zeros((30,6))
    np.add.at(cnt,(dbin,sbin),1)
    for j in range(6):
        win=day&(hr[None,:]>=6+2*j)&(hr[None,:]<8+2*j)
        ok=(np.where(win,z,9).min(1)<thr)
        np.add.at(tab[:,:,j],(dbin,sbin),ok)
    return tab/np.maximum(cnt,1)[:,:,None]

def frame_values(P,r_in,k=4,reps=40,seed=0):
    """Expected share of 24 visits that pay, under perfect knowledge read through each frame
    (S=season, Q/D=moon quarter/day, T=time of day). Ties broken at random."""
    rng=np.random.default_rng(seed); out={}
    for sres in (0,1):
      for mres in (0,1,2):
        for tres in (0,1):
            X=view(P[None],np.array([sres]),np.array([mres]),np.array([tres]))[0]
            tot=0.
            for _ in range(reps):
                for s_ in range(6):
                    x=X[:,s_,:].ravel()+rng.random(180)*1e-9; p=P[:,s_,:].ravel()
                    for c_ in np.argsort(-x)[:k]: tot+= p[c_] if x[c_]>r_in else r_in
            out['%s%s%s'%('S' if sres else '-','-QD'[mres],'T' if tres else '-')]=tot/24/reps
    return out

def view(A,sres,mres,tres):
    """What an agent can distinguish: average away the cues its frame ignores."""
    X=np.where(sres[:,None,None,None]==1,A,A.mean(2,keepdims=True))
    X=np.where(tres[:,None,None,None]==1,X,X.mean(3,keepdims=True))
    Xq=np.einsum('ndst,de->nest',X,QAVG); X0=X.mean(1,keepdims=True)
    m=mres[:,None,None,None]
    return np.where(m==2,X,np.where(m==1,Xq,X0))
def run(seed=1,Y=4000,B=20,N=25,coast=0.4,r_in=0.25,thr=-0.75,slh=9.0,mu=0.01,Ttrial=4,lam=0.8,
        phi=0.9,w=0.5,beta=5.0,v=0.5,mig=0.02,md=0.03,ritual=True,rho=0.5,c=0.1,mur=1e-3,rec=25,psi=None,kappa=None):
    rng=np.random.default_rng(seed)
    P=tide_table(thr,slh)*CALM[None,:,None]
    n=B*N; band=np.repeat(np.arange(B),N); coastb=np.arange(B)<max(1,int(round(B*coast)))
    age=rng.integers(0,60,n); F=np.zeros((n,3),int)   # frame: season(0/1), moon(0/1/2), time(0/1)
    r=np.zeros(n,int); A=np.zeros((n,30,6,6)); Bc=np.zeros_like(A); fit=np.full(n,r_in)
    uid=np.arange(n); nextuid=n; parent=-np.ones(n,int)
    tl=np.zeros(n,int); tsum=np.zeros(n); ofit=np.zeros(n); oF=np.zeros_like(F); oA=np.zeros_like(A); oB=np.zeros_like(A)
    fv=frame_values(P,r_in); opt=max(fv.values())*24
    V=lambda X,G: view(X,G[:,0],G[:,1],G[:,2])
    series=[]; origins=0; band_disc=0; mtrials=0; macc=0; losses=0; prev_hold=False; first={}
    deep=lambda G: (G[:,1]>=1)&(G[:,2]==1)          # moon AND time: a working tide map
    deep_origins=0; deep_losses=0; prev_deep=False
    for yr in range(Y):
        adult=age>=12; cz=coastb[band]; pay=np.zeros(n)
        ca=np.where(adult&cz)[0]
        if len(ca):
            Ai=A[ca]; Bi=Bc[ca]; G=F[ca]; k=len(ca)
            bs=(np.where(G[:,0]==1,1.,6.)*np.where(G[:,2]==1,1.,6.))[:,None]*np.where(G[:,1:2]==2,1.,np.where(G[:,1:2]==1,QSIZE[None,:],30.))
            bs=np.repeat(bs[:,:,None],6,2).reshape(k,180)
            pc=np.zeros(k); rows=np.repeat(np.arange(k),4)
            for s_ in range(6):
                a=Ai[:,:,s_,:].reshape(k,180); b=Bi[:,:,s_,:].reshape(k,180)
                draw=rng.beta(a*bs+1,b*bs+1); draw=draw[np.arange(k)[:,None],REP[G[:,1]*2+G[:,2]]]+rng.random((k,180))*1e-9
                top=np.argpartition(-draw,4,axis=1)[:,:4]
                dv=np.take_along_axis(draw,top,1); go=dv>r_in
                pt=P[:,s_,:].ravel()[top]
                succ=go&(rng.random(go.shape)<pt)
                pc+=succ.sum(1)+(~go).sum(1)*r_in
                np.add.at(a,(rows,top.ravel()),succ.ravel().astype(float))
                np.add.at(b,(rows,top.ravel()),(go&~succ).ravel().astype(float))
                Ai[:,:,s_,:]=a.reshape(k,30,6); Bi[:,:,s_,:]=b.reshape(k,30,6)
            A[ca]=V(Ai,G); Bc[ca]=V(Bi,G); pay[ca]=pc
        pay[adult&~cz]=24*r_in
        pay[adult&(r==1)]*=(1-c)
        payn=pay/24; fit[adult]=0.7*fit[adult]+0.3*payn[adult]
        keep=np.where(r==1,lam+rho*(1-lam),lam)[:,None,None,None]; A*=keep; Bc*=keep
        # frame trials: try a neighbouring frame for Ttrial years, keep it only if it paid better
        it=tl>0; tsum[it]+=payn[it]; tl[it]-=1; done=it&(tl==0)
        fail=done&(tsum/Ttrial<ofit); acc=done&~fail
        est=adult&(tl==0)&~done                       # established holders (not mid-trial)
        newm=acc&(F[:,1]>=1)&(oF[:,1]==0)
        if newm.any():
            macc+=int(newm.sum())
            if not (est&(F[:,1]>=1)).any(): origins+=1
            for i in np.where(newm)[0]:
                if not (est&(F[:,1]>=1)&(band==band[i])).any(): band_disc+=1
        newd=acc&deep(F)&~deep(oF)
        if newd.any() and not (est&deep(F)).any(): deep_origins+=1
        f=np.where(fail)[0]
        if len(f): F[f]=oF[f]; A[f]=oA[f]*lam**Ttrial; Bc[f]=oB[f]*lam**Ttrial
        st=np.where(adult&(tl==0)&~done&(rng.random(n)<mu))[0]
        if len(st):
            oF[st]=F[st]; ofit[st]=fit[st]; oA[st]=A[st]; oB[st]=Bc[st]
            G=F[st].copy(); mv=rng.integers(0,4,len(st))
            up=(mv==2)&(G[:,1]<2); dn=(mv==3)&(G[:,1]>0)
            G[up,1]+=1; G[dn,1]-=1
            ts=(mv==0)|((mv>=2)&~(up|dn)&(rng.random(len(st))<.5)); tt=(mv==1)|((mv>=2)&~(up|dn)&~ts)
            G[ts,0]=1-G[ts,0]; G[tt,2]=1-G[tt,2]
            mtrials+=int(((G[:,1]>=1)&(F[st,1]==0)).sum())
            F[st]=G; A[st]=V(A[st],G); Bc[st]=V(Bc[st],G); tl[st]=Ttrial; tsum[st]=0
        # apprenticeship at 12: copy a teacher (parent with prob v, else payoff-biased band adult)
        for i in np.where(age==12)[0]:
            mates=np.where((band==band[i])&(age>=20))[0]
            if len(mates)==0: continue
            t_=-1
            if rng.random()<v and parent[i]>=0:
                pj=np.where(uid==parent[i])[0]
                if len(pj): t_=pj[0]
            if t_<0:
                wt=np.exp(beta*(fit[mates]-fit[mates].max())); t_=rng.choice(mates,p=wt/wt.sum())
            G=F[t_].copy(); ph=phi+rho*(1-phi) if r[t_]==1 else phi; wd=w+rho*(1-w) if r[t_]==1 else w
            if rng.random()>ph: G[0]=0
            if rng.random()>ph: G[1]=max(0,G[1]-1)
            if rng.random()>ph: G[2]=0
            F[i]=G; A[i]=V((wd*A[t_])[None],G[None])[0]; Bc[i]=V((wd*Bc[t_])[None],G[None])[0]
            r[i]=r[t_] if ritual else 0
            if ritual and rng.random()<mur: r[i]=1-r[i]
            fit[i]=fit[t_]
        for i in np.where(adult&(rng.random(n)<mig))[0]:
            nb=(band[i]+(1 if rng.random()<.5 else -1))%B
            cand=np.where(band==nb)[0]; j=cand[rng.integers(len(cand))]; band[i],band[j]=band[j],band[i]
        age+=1
        for i in np.where(rng.random(n)<md)[0]:
            mates=np.where((band==band[i])&(age>=15)&(np.arange(n)!=i))[0]
            if len(mates):
                wt=np.maximum(fit[mates],1e-3); parent[i]=uid[rng.choice(mates,p=wt/wt.sum())]
            age[i]=0; F[i]=0; r[i]=0; A[i]=0; Bc[i]=0; tl[i]=0; fit[i]=r_in; uid[i]=nextuid; nextuid+=1
        est=(age>=12)&(tl==0)
        hold=bool((est&(F[:,1]>=1)).any()); dh=bool((est&deep(F)).any())
        if prev_hold and not hold: losses+=1
        if prev_deep and not dh: deep_losses+=1
        prev_hold=hold; prev_deep=dh
        if yr%rec==0:
            m=adult&cz; kk=max(1,m.sum())
            fr={'moon':(m&(F[:,1]>=1)).sum()/kk,'time':(m&(F[:,2]==1)).sum()/kk,'map':(m&deep(F)).sum()/kk,
                'season':(m&(F[:,0]==1)).sum()/kk,'full':(m&deep(F)&(F[:,0]==1)&(F[:,1]==2)).sum()/kk}
            for a_,b_ in fr.items():
                if b_>0.1 and a_ not in first: first[a_]=yr
            eff=float(pay[m].sum()/kk/opt)
            series.append([yr,float(fr['moon']),float(fr['map']),float(fr['season']),float(fr['time']),
                           float((adult&(r==1)).sum()/max(1,adult.sum())),eff])
    S=np.array(series); h2=S[len(S)//2:]
    def coll(x): return int(np.sum((x[1:]<0.05)&(x[:-1]>=0.05)&(np.maximum.accumulate(x)[:-1]>0.25)))
    return dict(fv=fv,moon=float(h2[:,1].mean()),map=float(h2[:,2].mean()),season=float(h2[:,3].mean()),
        time=float(h2[:,4].mean()),ritual=float(h2[:,5].mean()),eff=float(h2[:,6].mean()),
        held_moon=float((S[:,1]>0.25).mean()),held_map=float((S[:,2]>0.25).mean()),
        coll_moon=coll(S[:,1]),coll_map=coll(S[:,2]),origins=origins,deep_origins=deep_origins,band_disc=band_disc,
        moon_trials=mtrials,moon_accepts=macc,losses=losses,deep_losses=deep_losses,first=first,series=S[::4].tolist())
if __name__=='__main__':
    import time
    P=tide_table()*CALM[None,:,None]
    print('frame values:',{k:round(v,3) for k,v in frame_values(P,0.25).items()})
    t=time.time(); o=run(Y=int(sys.argv[1]) if len(sys.argv)>1 else 300); print('secs',round(time.time()-t,1))
    print({k:v for k,v in o.items() if k not in ('series','fv')})
