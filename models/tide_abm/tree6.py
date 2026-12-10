"""Rev P3 (= B5b paid what bands earn): `earned` is a list of annual coastal food gains per head (fraction of a
normal day, from prov.py for one collector policy); each year all coastal bands draw the same year (shared
tide and weather). `hungry` gives that year's share of weeks with a net loss; learners on the coast lose
k_int of their learning rate in proportion. demo_fixed: births and deaths ignore food (population held).
The old constant subsidy is kept when earned is None (software regression).
Rev B5: the package. Each band has a learning-window norm W (age at which youths are counted adult);
youths 12..W produce only yfrac of an adult share, so long windows cost food (surplus pays for the nest). W
drifts and is copied from better-fed neighbours. Graduation into roles: if gate, a youth graduates at W only
once proficient in some part (else learns on, up to W+5) and wears a marker; markers raise link reliability
and help find the best teacher (mk). Arms remove parts: windfall, long window, gate/markers, bow.
cm = extra share of children dying before age 5 (infanticide and disease); fertility responds through food.
Rev B5b fixes: bow capability (all parts performable) is kept separate from this year's cooperation roll;
bow invention has its own draws (does not divert from the main stack); partial holders reconstruct a lost
part at rate recon (someone who knows part of it figures out the rest).
Built on rev B4: no skill cap. Learning costs time in the developmental window (cost years per skill, shortened by
encoding `enc`), plus a small extra cost per skill already held (kcog). Skills fade only when not used: a share
`loc` of notch parts is habitat-specific (home vs frontier); those fade where they do not apply. Encoding also
slows fading. Frontier bands must rebuild local parts (retooling). Built on rev B3 (frontier): home region (with windfall coast) plus a line of empty habitats beyond it with poorer
hunting (fr). The bow is a side kit of mb parts (needs notch >= bow_req); it narrows the frontier gap by bow_eff
and adds bow_home at home; it pays only if the people covering its parts cooperate (q per extra person).
Paired: bow possible vs impossible. Built on rev B2:
 Henrich (copying quality, numbers) vs Hidalgo (personbyte capacity, cost of linking people).
Skills are parts of notches (notch L needs 2+L//2 parts). Each person holds at most C skills (personbyte),
each with a proficiency 0..1. A skill is performable in a band if someone holds it at >= theta; held below
that it is known only ('archived'). Youths 12-20 learn: the skill is chosen by the band's rule (admin = the
part the band can least perform; rel = a random skill of a random elder); the teacher is the band's most
proficient holder with probability pbest, else a random holder. Copying loses `loss` on average with noise
sd `sig` (sometimes beating the teacher). Practice raises proficiency each year (faster with coastal
nutrition `nut`, the release effect). A notch pays only if the people covering its parts cooperate: each
extra person needed is a link that holds with probability q (Hidalgo's linking cost). Food -> births/deaths.
Arms: no windfall / windfall food only / windfall + nutrition. Model years not calibrated to ka."""
import numpy as np
def run(seed=1,Y=3000,B=40,H=16,coast=5,mb=8,bow_req=3,bow_eff=0.6,bow_home=0.03,fr=0.75,bow=True,p_bud=0.05,cost=3.0,enc=0.3,kcog=0.03,adult_rate=0.2,loc=0.3,fade=0.15,W0=16,wfix=False,gate=True,mk=0.5,yfrac=0.3,inten=1.0,imit=0.02,cm=0.0,recon=0.2,earned=None,hungry=None,k_int=0.0,demo_fixed=False,K=16,g=0.08,wf=0.6,windfall=True,nut=0.0,C=3,theta=0.5,pbest=0.5,
        loss=0.1,sig=0.1,prac=0.05,head=0.15,q=0.9,alloc_admin=0.5,mu=0.002,mig=0.01,N0=25,Kc=None,**_):
    rng=np.random.default_rng(seed); Kc=Kc or int(N0*2.4)
    m=[2+l//2 for l in range(K)]; ST=sum(m); off=np.cumsum([0]+m); S=ST+mb; bs_=np.arange(ST,S)
    rng0=np.random.default_rng(seed+99); tag=np.zeros(S,int); tag[:ST]=np.where(rng0.random(ST)<loc,1,0)
    cap=B*Kc*2; age=np.zeros(cap,int); band=-np.ones(cap,int); alive=np.zeros(cap,bool); P=np.zeros((cap,S)); CE=np.zeros((cap,S)); LH=np.zeros((cap,S),bool); GR=np.zeros(cap,bool); MK=np.zeros(cap,bool); Wb=np.full(B,W0)
    for b in range(H):
        idx=np.where(~alive)[0][:N0]; alive[idx]=True; band[idx]=b; age[idx]=rng.integers(0,50,N0)
    coastal=np.arange(B)<coast; front=np.arange(B)>=H; bowok=np.zeros(B,bool); bowcap=np.zeros(B,bool); bowlost=0; prevbow=np.zeros(B,bool); farthest=H-1; reach=-1; bowdie=0; rec=[]; losses=0; prevlev=np.zeros(B,int)
    for yr in range(Y):
        A=np.where(alive)[0]; nb=np.bincount(band[A],minlength=B)
        Ad=A[GR[A]]; mshare=np.zeros(B)
        if len(Ad):
            nbA=np.bincount(band[Ad],minlength=B); mshare=np.bincount(band[Ad],weights=MK[Ad].astype(float),minlength=B)/np.maximum(nbA,1)
        qb=q+(1-q)*mk*mshare; pbb=pbest+(1-pbest)*mk*mshare
        bowok[:]=False; bowcap[:]=False; lev=np.zeros(B,int); real=np.zeros(B); perf=np.zeros((B,S),bool); know=np.zeros((B,S),bool)
        red=np.zeros(B); ppl=np.zeros(B)
        for b in np.where(nb>0)[0]:
            M=A[band[A]==b]; Pm=P[M]*np.where((tag[None,:]==1)&(LH[M]!=front[b]),0,1); ok=Pm>=theta; perf[b]=ok.any(0); know[b]=(Pm>0).any(0)
            gap=np.where((Pm>0).any(0)&~perf[b])[0]
            for s3 in gap:
                if rng.random()<recon:
                    j=M[np.argmax(Pm[:,s3])]; CE[j,s3]=max(CE[j,s3],min(1,theta+0.1))
            L=0
            while L<K and perf[b,off[L]:off[L+1]].all(): L+=1
            lev[b]=L; cnt=ok.sum(0); red[b]=cnt[perf[b]].mean() if perf[b].any() else 0
            # realised payoff: for each working notch, greedy count of people needed; each extra link holds w.p. q
            mult=1.0; need_tot=0
            for l in range(L):
                parts=set(range(off[l],off[l+1])); k=0
                while parts:
                    best=max(range(len(M)),key=lambda j: len(parts & set(np.where(ok[j])[0])))
                    parts-=set(np.where(ok[best])[0]); k+=1
                need_tot+=k
                if rng.random()<qb[b]**(k-1): mult*=1+g
            okb=perf[b,ST:].all() and L>=bow_req; bowcap[b]=okb
            if okb:
                parts=set(range(ST,S)); k=0
                while parts:
                    best=max(range(len(M)),key=lambda j: len(parts & set(np.where(ok[j])[0])))
                    got=parts & set(np.where(ok[best])[0])
                    if not got: break
                    parts-=got; k+=1
                okb=(not parts) and rng.random()<qb[b]**(k-1)
            bowok[b]=okb
            real[b]=mult; ppl[b]=need_tot/max(L,1)
        losses+=int(((prevlev-lev)>0).sum()); prevlev=lev
        if earned is not None:
            yi=rng.integers(len(earned)); wfpc=np.where(coastal,earned[yi],0.0); hg=hungry[yi] if hungry is not None else 0.0
        else:
            wfpc=np.where(coastal&windfall,wf*N0/np.maximum(nb,1),0.0); hg=0.0
        hab=np.where(front,fr+(1-fr)*bow_eff*bowok,1.0)*np.where(bowok,1+bow_home,1.0)
        yo=np.bincount(band[A],weights=((age[A]>=12)&~GR[A]).astype(float),minlength=B)/np.maximum(nb,1)
        f=real*hab*(Kc-nb)/(Kc-N0)*(1-yo*(1-yfrac))+wfpc
        bowlost+=int((prevbow&~bowcap&(nb>0)).sum()); bowdie+=int((prevbow&(nb==0)).sum()); prevbow=bowcap.copy()
        occ=np.where(nb>0)[0]
        if len(occ) and occ.max()>farthest:
            farthest=occ.max()
            if farthest==B-1 and reach<0: reach=yr
        fa=(np.ones(len(A)) if demo_fixed else f[band[A]]); adult=age[A]>=12
        pb=np.clip(0.036*fa/(1-cm),0,0.12/(1-cm))*(adult&(age[A]<45)); pd=np.clip(0.02/np.maximum(fa,0.05),0.005,0.3)
        pd=np.where(age[A]<5,1-(1-pd)*(1-cm)**0.2,pd)
        die=A[rng.random(len(A))<pd]; alive[die]=False; band[die]=-1; P[die]=0; CE[die]=0; GR[die]=False; MK[die]=False
        moms=A[(rng.random(len(A))<pb)&alive[A]]; free=np.where(~alive)[0][:len(moms)]; moms=moms[:len(free)]
        alive[free]=True; band[free]=band[moms]; age[free]=0; P[free]=0; CE[free]=0; GR[free]=False; MK[free]=False
        A=np.where(alive)[0]; age[A]+=1
        # practice: held skills improve (nutrition speeds it on the windfall coast)
        r=prac*(1+np.where(coastal[band[A]]&windfall,nut,0.0))
        held=P[A]>0; P[A]=np.where(held,P[A]+r[:,None]*np.maximum(0,CE[A]-P[A]),0)
        inF=front[band[A]]; unused=(tag[None,:]==1)&(LH[A]!=inF[:,None])&held
        P[A]=np.where(unused,np.maximum(0,P[A]-fade*(1-enc)),P[A]); CE[A]=np.where(P[A]>0,CE[A],0)
        # invention: a missing part of the next notch, by an adult with room (spare time from food helps)
        fa=f[band[A]]
        for i in A[(age[A]>=15)&(rng.random(len(A))<mu*(1+5*np.clip(fa-1,0,1)))]:
            b=band[i]; L=lev[b]
            miss=[s for s in range(off[L],off[L+1]) if not perf[b,s]] if L<K else []
            if miss:
                s2=miss[rng.integers(len(miss))]; P[i,s2]=theta*0.8; LH[i,s2]=front[b]; CE[i,s2]=min(1,theta*0.8+head*(1+(nut if (coastal[b] and windfall) else 0)))
        if bow:
            for i in A[(age[A]>=15)&(rng.random(len(A))<mu*(1+5*np.clip(fa-1,0,1)))]:
                b=band[i]
                if lev[b]<bow_req: continue
                mb_=[s for s in range(ST,S) if not perf[b,s]]
                if mb_:
                    s2=mb_[rng.integers(len(mb_))]; P[i,s2]=theta*0.8; LH[i,s2]=front[b]; CE[i,s2]=min(1,theta*0.8+head)
        # apprenticeship
        for i in A[(age[A]>=12)]:
            nh=(P[i]>0).sum(); rate=(inten if not GR[i] else adult_rate)/(cost*(1-enc)*(1+kcog*nh))*(1-k_int*hg if coastal[band[i]] else 1.0)
            if rng.random()>rate: continue
            M=A[band[A]==band[i]]; M=M[M!=i]; Pm=P[M]
            if rng.random()<alloc_admin:
                okc=(Pm>=theta).sum(0); hasc=(Pm>0).any(0)&(P[i]==0)
                cand=np.where(hasc)[0]
                if len(cand)==0: continue
                w=1.0/(1+okc[cand]); s=rng.choice(cand,p=w/w.sum())
            else:
                el=M[(age[M]>=25)&(P[M]>0).any(1)]
                if len(el)==0: continue
                e=el[rng.integers(len(el))]; cand=np.where((P[e]>0)&(P[i]==0))[0]
                if len(cand)==0: continue
                s=cand[rng.integers(len(cand))]
            hold=M[P[M,s]>0]
            t=hold[np.argmax(P[hold,s])] if rng.random()<pbb[band[i]] else hold[rng.integers(len(hold))]
            P[i,s]=float(np.clip(P[t,s]-loss+rng.normal(0,sig),0.01,1)); LH[i,s]=LH[t,s]
            CE[i,s]=min(1,P[i,s]+head*(1+(nut if (coastal[band[i]] and windfall) else 0)))
        for i in A[(age[A]>=12)&~GR[A]]:
            w=Wb[band[i]]
            if age[i]>=w:
                if not gate: GR[i]=True
                elif (P[i]>=theta).any(): GR[i]=True; MK[i]=True
                elif age[i]>=w+5: GR[i]=True
        if not wfix:
            occb=np.where(nb>0)[0]
            for b in occb:
                if rng.random()<0.01: Wb[b]=int(np.clip(Wb[b]+rng.choice([-1,1]),14,30))
                if rng.random()<imit:
                    nbr=[x for x in (b-1,b+1) if 0<=x<B and nb[x]>0]
                    if nbr:
                        x=nbr[rng.integers(len(nbr))]
                        if f[x]>f[b]: Wb[b]=Wb[x]
        for i in A[(age[A]>=12)&(rng.random(len(A))<mig)]:
            nbb=band[i]+rng.choice([-1,1])
            if 0<=nbb<B and nb[nbb]>0: band[i]=nbb
        nb=np.bincount(band[np.where(alive)[0]],minlength=B)
        for b in np.where((nb>N0)&(rng.random(B)<p_bud))[0]:
            empt=[x for x in (b-1,b+1) if 0<=x<B and nb[x]==0]
            if empt:
                mem=np.where(alive&(band==b))[0]; go=rng.choice(mem,max(4,len(mem)//3),replace=False); tgt=empt[rng.integers(len(empt))]; band[go]=tgt; Wb[tgt]=Wb[b]
        nb=np.bincount(band[np.where(alive)[0]],minlength=B)
        for b in np.where(nb>2*N0)[0]:
            empt=[x for x in (b-1,b+1) if 0<=x<B and nb[x]==0]
            if empt:
                mem=np.where(alive&(band==b))[0]; go=rng.choice(mem,len(mem)//2,replace=False); band[go]=empt[0]; Wb[empt[0]]=Wb[b]
        if yr%25==0:
            Al=np.where(alive)[0]; nb=np.bincount(band[Al],minlength=B)
            Pa=P[Al]; hp=Pa>0
            cz=coastal[band[Al]]
            def ind(mask):
                if not mask.any(): return [0,0,0]
                h=hp[mask]; return [float(h.sum(1).mean()),float(Pa[mask][h].mean()) if h.any() else 0.,
                                    float(((Pa[mask]>0)&(Pa[mask]<theta)).sum(1).mean())]
            inl=(~coastal)&(~front)
            rec.append([yr,float(lev[coastal].mean()),float(lev[inl].mean()),float(nb[coastal].mean()),float(nb[inl].mean()),
                        float(perf[coastal].sum(1).mean()),float((know[coastal]&~perf[coastal]).sum(1).mean()),float(red[coastal].mean()),
                        float(ppl[coastal].mean()),float(real[coastal].mean())]+ind(cz)+ind(inl[band[Al]])+[float((nb[front]>0).sum()),float(bowcap[~front&(nb>0)].mean()) if (~front&(nb>0)).any() else 0.,float(bowcap[front&(nb>0)].mean()) if (front&(nb>0)).any() else 0.,float(nb[front].sum())])
    R=np.array(rec); h=R[len(R)//2:]
    keys=['lev_coast','lev_inland','pop_coast','pop_inland','perform_coast','archived_coast','redund_coast','people_per_notch',
          'realised_coast','skills_pp_coast','prof_coast','known_only_pp_coast','skills_pp_inland','prof_inland','known_only_pp_inland']
    keys+=['front_bands','bow_home_share','bow_front_share','front_pop']
    o={k:float(h[:,i+1].mean()) for i,k in enumerate(keys)}; o['notch_losses']=losses
    occ=np.where(np.bincount(band[np.where(alive)[0]],minlength=B)>0)[0]
    o.update(W_coast=float(Wb[[x for x in occ if coastal[x]]].mean()) if any(coastal[x] for x in occ) else 0.,W_inland=float(Wb[[x for x in occ if not coastal[x] and not front[x]]].mean()) if any((not coastal[x]) and (not front[x]) for x in occ) else 0.,W_front=float(Wb[[x for x in occ if front[x]]].mean()) if any(front[x] for x in occ) else 0.,farthest=int(farthest-H+1),reach_year=reach,bow_losses=bowlost,bow_band_deaths=bowdie,front_bands_max=float(R[:,-4].max())); return o
if __name__=='__main__':
    import time; t=time.time()
    for arm,kw in (('no bow',dict(bow=False)),('bow',dict(bow=True))):
        print(arm,{k:round(v,2) for k,v in run(Y=1200,**kw).items()})
    print('secs',round(time.time()-t,1))
