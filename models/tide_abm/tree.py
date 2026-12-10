"""Rev B1: combinatorial tech tree near a windfall. Each notch L needs m_L part-skills (more for higher notches).
A notch works for a band when every part of it, and of every lower notch, has at least one living holder in
the band (knowledge can be spread over several people). Parts are invented at random, by adults with spare
time; taught to youths with errors; lost when holders die. Each person can keep up at most C skills. Working
notches raise food by g each. Food drives births, deaths, band growth, splitting into empty land, extinction.
Paired test: same seed, coastal windfall on vs off. Nothing ties the windfall to invention except spare time.
Years are model years, not calibrated to ka."""
import numpy as np, sys, json
def parts(K): return [2+l//2 for l in range(K)]          # 2,2,3,3,4,4,5,5 ...
def run(seed=1,Y=3000,B=24,coast=6,K=10,g=0.08,wf=0.6,windfall=True,mu=0.002,phi=0.7,C=3,mig=0.01,
        N0=25,Kc=60,base=1.0,kspare=1.0,alloc='admin',**_):
    rng=np.random.default_rng(seed); m=parts(K); S=sum(m); off=np.cumsum([0]+m)
    lvl_of=np.concatenate([[l]*m[l] for l in range(K)])
    cap=B*Kc*2; age=np.zeros(cap,int); band=-np.ones(cap,int); alive=np.zeros(cap,bool); sk=np.zeros((cap,S),bool)
    for b in range(B):
        idx=np.where(~alive)[0][:N0]; alive[idx]=True; band[idx]=b; age[idx]=rng.integers(0,50,N0)
    coastal=np.arange(B)<coast; rec=[]; inv=0; lost=0
    occ_c=np.zeros(B); lev_hist=np.zeros(B)
    for yr in range(Y):
        A=np.where(alive)[0]; nb=np.bincount(band[A],minlength=B)
        # working notch per band
        lev=np.zeros(B,int); held=np.zeros((B,S),bool)
        for b in np.where(nb>0)[0]:
            held[b]=sk[A[band[A]==b]].any(0)
            L=0
            while L<K and held[b,off[L]:off[L+1]].all(): L+=1
            lev[b]=L
        lost+=int(((lev_hist-lev)>0).sum()); lev_hist=lev.copy()
        # food per capita
        wfpc=np.where(coastal&windfall,wf*N0/np.maximum(nb,1),0.0)
        f=base*(1+g)**lev*(Kc-nb)/(Kc-N0)+wfpc
        fa=f[band[A]]; adult=age[A]>=12
        # births / deaths
        pb=np.clip(0.036*fa,0,0.12)*(adult&(age[A]<45)); pd=np.clip(0.02/np.maximum(fa,0.05),0.005,0.3)
        die=A[rng.random(len(A))<pd]
        alive[die]=False; band[die]=-1; sk[die]=False
        moms=A[(rng.random(len(A))<pb)&alive[A]]
        free=np.where(~alive)[0][:len(moms)]; moms=moms[:len(free)]
        alive[free]=True; band[free]=band[moms]; age[free]=0; sk[free]=False
        A=np.where(alive)[0]; age[A]+=1
        # invention: adults with spare time try a missing part of the next notch
        fa=f[band[A]]; spare=np.clip(fa-1,0,1)
        tr=A[(age[A]>=15)&(rng.random(len(A))<mu*(1+kspare*10*spare))]
        for i in tr:
            b=band[i]; L=lev[b]
            if L>=K or sk[i].sum()>=C: continue
            miss=[s for s in range(off[L],off[L+1]) if not held[b,s]]
            if miss: s=miss[rng.integers(len(miss))]; sk[i,s]=True; held[b,s]=True; inv+=1
        # teaching: youths 12-20 learn one skill their band holds (rarest first), with errors
        for i in A[(age[A]>=12)&(age[A]<=20)]:
            if sk[i].sum()>=C or rng.random()>phi: continue
            b=band[i]; mates=A[(band[A]==b)]
            mode=alloc if alloc!='mixed' else ('admin' if rng.random()<0.5 else 'rel')
            if mode=='admin':
                cnt=sk[mates].sum(0); cand=np.where((cnt>0)&~sk[i])[0]
                if len(cand)==0: continue
                w=1.0/cnt[cand]; s=rng.choice(cand,p=w/w.sum()); sk[i,s]=True
            else:
                el=mates[(age[mates]>=25)&(sk[mates].any(1))]
                if len(el)==0: continue
                t_=el[rng.integers(len(el))]; cand=np.where(sk[t_]&~sk[i])[0]
                if len(cand)==0: continue
                sk[i,cand[rng.integers(len(cand))]]=True
        # migration and splitting
        for i in A[(age[A]>=12)&(rng.random(len(A))<mig)]:
            nbb=(band[i]+rng.choice([-1,1]))%B
            if nb[nbb]>0: band[i]=nbb
        nb=np.bincount(band[np.where(alive)[0]],minlength=B)
        for b in np.where(nb>2*N0)[0]:
            empt=[x for x in ((b-1)%B,(b+1)%B) if nb[x]==0]
            if empt:
                mem=np.where(alive&(band==b))[0]; go=rng.choice(mem,len(mem)//2,replace=False); band[go]=empt[0]
        if yr%25==0:
            nb=np.bincount(band[np.where(alive)[0]],minlength=B)
            rec.append([yr,float(lev[coastal].mean()),float(lev[~coastal].mean()),int(lev.max()),
                        float(nb[coastal].mean()),float(nb[~coastal].mean()),
                        float(held[coastal].sum(1).mean()),float(held[~coastal].sum(1).mean()),
                        float(sk[np.where(alive)[0]].sum(1).mean()) if alive.any() else 0.])
    R=np.array(rec); h=R[len(R)//2:]
    return dict(lev_coast=float(h[:,1].mean()),lev_inland=float(h[:,2].mean()),lev_max=int(R[:,3].max()),
        pop_coast=float(h[:,4].mean()),pop_inland=float(h[:,5].mean()),skills_coast=float(h[:,6].mean()),
        skills_inland=float(h[:,7].mean()),skills_pp=float(h[:,8].mean()),inventions=inv,notch_losses=lost,
        series=R[::4].tolist())
if __name__=='__main__':
    import time; t=time.time()
    for w in (True,False):
        o=run(Y=int(sys.argv[1]) if len(sys.argv)>1 else 600,windfall=w)
        print('windfall' if w else 'no windfall',{k:v for k,v in o.items() if k!='series'})
    print('secs',round(time.time()-t,1))
