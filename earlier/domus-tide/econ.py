"""Rev T3: three economies in one world (reactive / scheduled hunting / shellfish).
Reactive foraging (carcasses, plants found by encounter) = the fallback return, with noise; needs no calendar.
Scheduled hunting: herds pass a crossing in one season; if dawn_dusk, mostly at dawn and dusk (else any hour).
Shellfish: real tide physics (tide.py); coastal bands only. Inland bands can only forage and hunt.
People learn which cues to attend to (season / moon / time of day) exactly as in tide.py; ritual is a copied
memory aid with a time cost. Paired test: same world with game time-of-day structured vs not, so the question
'does schedule-thinking from hunting make the tide map easier to reach?' is answered, not assumed.
Model years are not calibrated to ka; herd timing and returns are assumptions."""
import numpy as np, math
from tide import tide_table, CALM, QAVG, QSIZE, view, REP
def hview(H,G):
    X=np.where(G[:,0:1,None]==1,H,H.mean(1,keepdims=True))
    return np.where(G[:,2:3,None]==1,X,X.mean(2,keepdims=True))
def run(seed=1,Y=4000,B=20,N=25,coast=0.4,r_in=0.25,r_sd=0.1,thr=-0.75,slh=9.0,herd_season=3,p_hunt=0.8,
        p_off=0.05,dawn_dusk=True,mu=0.01,Ttrial=4,lam=0.8,phi=0.9,w=0.5,beta=5.0,v=0.5,mig=0.02,md=0.03,
        ritual=True,rho=0.5,c=0.1,mur=1e-3,rec=25,**_):
    rng=np.random.default_rng(seed)
    P=tide_table(thr,slh)*CALM[None,:,None]
    Ph=np.full((6,6),p_off)
    if dawn_dusk: Ph[herd_season,[0,5]]=p_hunt; Ph[herd_season,1:5]=p_hunt*0.2
    else: Ph[herd_season,:]=p_hunt*(2+4*0.2)/6       # same total yield, spread over the day
    n=B*N; band=np.repeat(np.arange(B),N); coastb=np.arange(B)<max(1,int(round(B*coast)))
    age=rng.integers(0,60,n); F=np.zeros((n,3),int); r=np.zeros(n,int)
    A=np.zeros((n,30,6,6)); Bc=np.zeros_like(A); HA=np.zeros((n,6,6)); HB=np.zeros_like(HA)
    fit=np.full(n,r_in); uid=np.arange(n); nextuid=n; parent=-np.ones(n,int)
    tl=np.zeros(n,int); tsum=np.zeros(n); ofit=np.zeros(n); oF=np.zeros_like(F)
    oA=np.zeros_like(A); oB=np.zeros_like(A); oHA=np.zeros_like(HA); oHB=np.zeros_like(HA)
    V=lambda X,G: view(X,G[:,0],G[:,1],G[:,2])
    tide=lambda G: (G[:,1]>=1)&(G[:,2]==1); sched=lambda G: (G[:,0]==1)&(G[:,2]==1)
    series=[]; first={}; tide_origins=0; tide_losses=0; prev_t=False
    for yr in range(Y):
        adult=age>=12; cz=coastb[band]; pay=np.zeros(n); shell=np.zeros(n); hunt=np.zeros(n)
        ca=np.where(adult)[0]; k=len(ca)
        Ai=A[ca]; Bi=Bc[ca]; Hi=HA[ca]; Hj=HB[ca]; G=F[ca]; coastal=cz[ca]
        bs=(np.where(G[:,0]==1,1.,6.)*np.where(G[:,2]==1,1.,6.))[:,None]*np.where(G[:,1:2]==2,1.,np.where(G[:,1:2]==1,QSIZE[None,:],30.))
        bs=np.repeat(bs[:,:,None],6,2).reshape(k,180)
        hb=(np.where(G[:,0]==1,1.,6.)*np.where(G[:,2]==1,1.,6.))[:,None]
        rows=np.repeat(np.arange(k),4)
        for s_ in range(6):
            a=Ai[:,:,s_,:].reshape(k,180); b=Bi[:,:,s_,:].reshape(k,180)
            ds=rng.beta(a*bs+1,b*bs+1)[np.arange(k)[:,None],REP[G[:,1]*2+G[:,2]]]; ds[~coastal]=-1
            dh=rng.beta(Hi[:,s_,:]*hb+1,Hj[:,s_,:]*hb+1); dh=np.where(G[:,2:3]==1,dh,dh[:,:1])
            dr=np.concatenate([dh,ds],1)+rng.random((k,186))*1e-9
            top=np.argpartition(-dr,4,axis=1)[:,:4]; dv=np.take_along_axis(dr,top,1)
            go=dv>r_in; ish=top>=6
            pt=np.where(ish,P[:,s_,:].ravel()[np.clip(top-6,0,179)],Ph[s_,np.clip(top,0,5)])
            succ=go&(rng.random(go.shape)<pt)
            inl=(~go).sum(1); pay[ca]+=succ.sum(1)+np.maximum(0,rng.normal(r_in*inl,r_sd*np.sqrt(np.maximum(inl,1))))
            shell[ca]+=(succ&ish).sum(1); hunt[ca]+=(succ&~ish).sum(1)
            sh=go&ish; hh=go&~ish
            np.add.at(a,(rows[sh.ravel()],(top-6).ravel()[sh.ravel()]),succ.ravel()[sh.ravel()].astype(float))
            np.add.at(b,(rows[sh.ravel()],(top-6).ravel()[sh.ravel()]),(~succ).ravel()[sh.ravel()].astype(float))
            ha=Hi[:,s_,:]; hj=Hj[:,s_,:]
            np.add.at(ha,(rows[hh.ravel()],top.ravel()[hh.ravel()]),succ.ravel()[hh.ravel()].astype(float))
            np.add.at(hj,(rows[hh.ravel()],top.ravel()[hh.ravel()]),(~succ).ravel()[hh.ravel()].astype(float))
            Ai[:,:,s_,:]=a.reshape(k,30,6); Bi[:,:,s_,:]=b.reshape(k,30,6); Hi[:,s_,:]=ha; Hj[:,s_,:]=hj
        A[ca]=V(Ai,G); Bc[ca]=V(Bi,G); HA[ca]=hview(Hi,G); HB[ca]=hview(Hj,G)
        pay[adult&(r==1)]*=(1-c)
        payn=pay/24; fit[adult]=0.7*fit[adult]+0.3*payn[adult]
        keep=np.where(r==1,lam+rho*(1-lam),lam); A*=keep[:,None,None,None]; Bc*=keep[:,None,None,None]; HA*=keep[:,None,None]; HB*=keep[:,None,None]
        it=tl>0; tsum[it]+=payn[it]; tl[it]-=1; done=it&(tl==0)
        fail=done&(tsum/Ttrial<ofit); acc=done&~fail; est=adult&(tl==0)&~done
        newt=acc&tide(F)&~tide(oF)
        if newt.any() and not (est&tide(F)).any(): tide_origins+=1
        f=np.where(fail)[0]
        if len(f):
            dk=lam**Ttrial; F[f]=oF[f]; A[f]=oA[f]*dk; Bc[f]=oB[f]*dk; HA[f]=oHA[f]*dk; HB[f]=oHB[f]*dk
        st=np.where(adult&(tl==0)&~done&(rng.random(n)<mu))[0]
        if len(st):
            oF[st]=F[st]; ofit[st]=fit[st]; oA[st]=A[st]; oB[st]=Bc[st]; oHA[st]=HA[st]; oHB[st]=HB[st]
            G=F[st].copy(); mv=rng.integers(0,4,len(st))
            up=(mv==2)&(G[:,1]<2); dn=(mv==3)&(G[:,1]>0); G[up,1]+=1; G[dn,1]-=1
            ts=(mv==0)|((mv>=2)&~(up|dn)&(rng.random(len(st))<.5)); tt=(mv==1)|((mv>=2)&~(up|dn)&~ts)
            G[ts,0]=1-G[ts,0]; G[tt,2]=1-G[tt,2]
            F[st]=G; A[st]=V(A[st],G); Bc[st]=V(Bc[st],G); HA[st]=hview(HA[st],G); HB[st]=hview(HB[st],G)
            tl[st]=Ttrial; tsum[st]=0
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
            for d_ in (0,2):
                if rng.random()>ph: G[d_]=0
            if rng.random()>ph: G[1]=max(0,G[1]-1)
            F[i]=G; g1=G[None]
            A[i]=V((wd*A[t_])[None],g1)[0]; Bc[i]=V((wd*Bc[t_])[None],g1)[0]
            HA[i]=hview((wd*HA[t_])[None],g1)[0]; HB[i]=hview((wd*HB[t_])[None],g1)[0]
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
            age[i]=0; F[i]=0; r[i]=0; A[i]=0; Bc[i]=0; HA[i]=0; HB[i]=0; tl[i]=0; fit[i]=r_in; uid[i]=nextuid; nextuid+=1
        ht=bool(((age>=12)&(tl==0)&tide(F)).any())
        if prev_t and not ht: tide_losses+=1
        prev_t=ht
        if yr%rec==0:
            row=[yr]
            for reg in (cz,~cz):
                m=adult&reg; kk=max(1,m.sum()); p=np.sort(pay[m]); g=0.
                if len(p)>1 and p.sum()>0: g=float((2*np.arange(1,len(p)+1)-len(p)-1).dot(p)/(len(p)*p.sum()))
                row+=[float((m&tide(F)).sum()/kk),float((m&sched(F)).sum()/kk),float(pay[m].mean()/24) if m.any() else 0.,g,
                      float(shell[m].sum()/max(1,(shell[m]+hunt[m]).sum()))]
            row.append(float((adult&(r==1)).sum()/max(1,adult.sum())))
            for nm,vv in (('tide_coast',row[1]),('sched_inland',row[7])):
                if vv>0.1 and nm not in first: first[nm]=yr
            series.append(row)
    S=np.array(series); h=S[len(S)//2:]
    cols=['tide_coast','sched_coast','pay_coast','gini_coast','shellshare_coast','tide_inland','sched_inland','pay_inland','gini_inland','shellshare_inland','ritual']
    out={c_:float(h[:,i+1].mean()) for i,c_ in enumerate(cols)}
    out.update(held_tide=float((S[:,1]>0.25).mean()),held_sched=float((S[:,7]>0.25).mean()),tide_origins=tide_origins,
               tide_losses=tide_losses,first=first,series=S[::4].tolist())
    return out
if __name__=='__main__':
    import time,sys
    Y=int(sys.argv[1]) if len(sys.argv)>1 else 300
    for dd in (True,False):
        t=time.time(); o=run(Y=Y,dawn_dusk=dd,mur=0.01)
        print('dawn_dusk' if dd else 'any_hour',round(time.time()-t,1),{k:(round(v,3) if isinstance(v,float) else v) for k,v in o.items() if k!='series'})
