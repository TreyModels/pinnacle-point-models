"""rev P7: can a tide prophet emerge, earn standing, and pass the role on?
Bands live 1 h inland from the Mossel Bay shore. Each day's extra food comes from the real tide model (prov.py, daily gains,
9 test years) under the forecasting rule the band follows. Nothing below says a prophet must appear.

Knowledge pieces [A]: 0 moon-day count, 1 daily ~50-min shift of the low, 2 seasonal/daylight shift, 3 which lows go deep enough.
What a person can forecast from the pieces they hold [A]:
  none -> watch the water (live); shift only -> repeat yesterday; moon count -> moon-day table (learned);
  moon+shift+season -> half the days perfect, else table; all four -> 90% of days perfect, else table.
Each person's forecast is checked against what the tide actually did: standing = running average of the food their forecasts
would have brought (+ noise). A band follows its highest-standing adult. Followed forecaster may receive a share of the
extra food (tribute), which raises their fertility. Learners pick teachers by standing (prestige-biased copying) and copy each
piece with fidelity f per year; ritual raises f and costs food. Discovery needs beach experience; pieces 2-3 are rare.
"""
import numpy as np, json, sys, multiprocessing as mp
DG={s:{k:np.array(v) for k,v in o.items()} for s,o in json.load(open('daily_gain.json')).items()}
NY=9; YD=365

EG={}
def earned_yearly(s,payoff):
    name={'earned':'earned_gain.json','earnedcal':'earned_gain.json','earned0':'earned_gain_eye0.json'}[payoff]
    if name not in EG: EG[name]=json.load(open(name))['series']
    return {'e_'+k:np.array(v)[:NY*YD].reshape(NY,YD).mean(1) for k,v in EG[name][s].items()}

def yearly(s):
    g=DG[s]; out={}
    for k,v in g.items(): out[k]=v[:NY*YD].reshape(NY,YD).mean(1)
    return out

def run(s='4.5',possible=True,ritual=False,secret=False,lore=False,lam=5.0,lore_decay=0.98,mix=0.05,n_init=2,delta=0.0,residence=False,q_shore=0.25,a_in=0.25,cm=0.05,I_in=1.0,sd_in=0.0,noshore=False,shock_R=0,shock_D=0,shock_cut=0.0,window=None,evolve=False,zpd=False,a0=0.5,W_ref=15.0,k_teach=3,c_lab=0.3,W_lo=4.0,W_hi=30.0,tribute=0.3,seed=1,log=None,B=10,Y=2000,K0=25,
        r=(0.02,0.03,0.002,0.002),f0=0.15,rit_mult=2.0,c_rit=0.01,beta=40.0,noise=0.01,payoff='typed',legacy_secret_f0=False,discovery_scale=1.0,exposure_gate=False,refound=True,coast_shock=0.0,exposure_floor=0.0):
    # payoff: 'typed' (default, the original 0.9/0.5 shares of the oracle) or 'earned' / 'earned0' (earned.py: best calendar
    # rule scored on the tides with a 1-day / perfect moon reading). legacy_secret_f0=True restores the line-174 bug (review 10).
    rng=np.random.default_rng(seed); G=yearly(s)
    if payoff!='typed': G.update(earned_yearly(s,payoff))
    rr=np.array(r,float)
    if not possible: rr[2:]=0.0
    f=min(0.95,f0*rit_mult) if ritual else f0
    fs=min(0.95,f0*rit_mult)   # secret rite: high fidelity, initiates only
    L=np.zeros(B); last_proph=-1e9*np.ones(B); origins=0; lore_hist=[]
    # people: band, age, pieces(4 bool), standing, parent id, id
    n0=B*K0; band=np.repeat(np.arange(B),K0); age=rng.integers(0,50,n0).astype(float)
    P=np.zeros((n0,4),bool); ini=np.zeros(n0,bool); st=np.zeros(n0); pid=-np.ones(n0,int); ids=np.arange(n0); nxt=n0
    prophet=-np.ones(B,int); leader=-np.ones(B,int); lten=np.zeros(B); ltens=[]; stuck=[0,0]; tenure=np.zeros(B); stats=dict(init_share=[],pop=[],prophet_years=0,band_years=0,tenures=[],succ_student=0,succ_total=0,
               gain=[],holders_full=[],proph_kids=[],other_kids=[])
    teacher_of={}
    def tier_gain(p,y):
        m,sh,se,dp=p
        if payoff!='typed':
            k='full' if (m and sh and se and dp) else 'ms' if (m and sh and se) else 'moonshift' if (m and sh) else 'moon' if m else 'shift' if sh else 'none'
            return G['e_'+k][y]
        if m and sh and se and dp: q=0.9
        elif m and sh and se: q=0.5
        else: q=0.0
        if m: base=G['learned'][y]
        elif sh: base=G['yesterday'][y]
        else: base=G['live'][y]
        return q*G['perfect'][y]+(1-q)*base
    if residence:
        from res import Res
        RS=Res(s,B,payoff=payoff,q=q_shore,a=a_in,cm=cm,I=I_in,sd=sd_in,noshore=noshore,seed=seed,Y=Y,shock_R=shock_R,shock_D=shock_D,shock_cut=shock_cut,coast_shock=coast_shock)
    def code(p):
        m,sh,se,dp=p
        return 'full' if (m and sh and se and dp) else 'ms' if (m and sh and se) else 'moon' if m else 'shift' if sh else 'none'
    Wb=np.full(B,17.0) if window is None else (rng.uniform(8,22,B) if evolve else np.full(B,float(window)))
    popwin=np.zeros(B); Whist=[]
    PRE=np.array([[0,0,0,0],[0,0,0,0],[1,0,0,0],[1,0,1,0]],bool)   # season needs moon count; depth needs moon count + season
    def reach(PP): return ~(PRE[None,:,:]&~PP[:,None,:]).any(2)     # piece j within reach if its prerequisites are held
    ts=[]; nfull_t=[0]; refounds=[0]; empty_band_years=0
    for t in range(Y):
        if residence: RS.t=t; RS.exposure.fill(0.0)
        y=rng.integers(NY)
        # forecasts checked against the tide -> standing
        tg=np.array([tier_gain(P[i],y) for i in range(len(age))])
        st=0.8*st+0.2*(tg+rng.normal(0,noise,len(age)))
        adult=age>=18
        gain_b=np.zeros(B); fert_bonus=np.zeros(len(age))
        if log is not None: lg_full=[None]*B; lg_np=[None]*B   # optional per-year log (read-only; no extra random draws)
        for b in range(B):
            mb=np.flatnonzero((band==b)&adult)
            if len(mb)==0: prophet[b]=-1; continue
            best=mb[np.argmax(st[mb])]
            cur=np.flatnonzero((ids==leader[b])&(band==b)&adult)
            if len(cur):                                   # incumbency: rival must beat the holder by delta
                lead=cur[0] if st[best]<=st[cur[0]]+delta else best
            else:                                          # vacancy: an initiate heir takes the office if there is one
                hb=mb[ini[mb]] if secret else mb[:0]
                lead=hb[np.argmax(st[hb])] if len(hb) else best
            if ids[lead]!=leader[b]:
                if leader[b]>=0 and t>=Y//4: ltens.append(lten[b])
                leader[b]=ids[lead]; lten[b]=0
            lten[b]+=1
            if t>=Y//4 and P[mb].all(1).any():
                stuck[1]+=1; stuck[0]+= (not P[lead].all())
            full=P[lead].all()
            lid=ids[lead]
            if log is not None: lg_full[b]=bool(full); lg_np[b]=int(P[lead].sum())
            if full:
                if prophet[b]<0 and t-last_proph[b]>100 and t>=Y//4: origins+=1
                last_proph[b]=t; L[b]=1.0
                stats['prophet_years']+=1; nfull_t[0]+=1
                if prophet[b]!=lid:
                    if prophet[b]>=0: stats['tenures'].append(tenure[b])
                    if prophet[b]>=0:
                        stats['succ_total']+=1
                        if teacher_of.get(lid,-9)==prophet[b] or pid[lead]==prophet[b]: stats['succ_student']+=1
                    prophet[b]=lid; tenure[b]=0
                tenure[b]+=1
            else:
                if prophet[b]>=0: stats['tenures'].append(tenure[b]); prophet[b]=-1; tenure[b]=0
            stats['band_years']+=1
            gb=(RS.year(b,code(P[lead]),y) if residence else tier_gain(P[lead],y))-(c_rit if ritual else 0.0)
            if window is not None:
                inb=band==b; nb_=max(1,inb.sum())
                gb-=c_lab*((age[inb]>=14)&(age[inb]<8+Wb[b])).sum()/nb_
            gain_b[b]=gb
            nb=int((band==b).sum())
            if tribute>0 and gb>0: fert_bonus[lead]+=tribute*gb*nb   # share of the band's extra food
        stats['gain'].append(gain_b.mean())
        if residence: ts.append((RS.insh[t],len(age)/B,nfull_t[0]))
        nfull_t[0]=0
        # demography
        nb_arr=np.bincount(band,minlength=B)
        K=K0*(1+np.maximum(gain_b,-0.5))
        wom=(age>=np.maximum(16,8+Wb[band]) if window is not None else age>=16)&(age<45)
        pb=0.16*(1+fert_bonus)*np.clip(1-nb_arr[band]/(1.2*K[band]),0,None)*wom
        pb=np.clip(pb,0,0.9)
        born=rng.random(len(age))<pb
        dth=(rng.random(len(age))<np.where(age<5,0.06,np.where(age<45,0.015,0.06)))|(age>70)
        par=np.flatnonzero(born)
        n_new=len(par)
        if t>=Y//4:
            fullh=P.all(1)&wom
            stats['proph_kids'].append(born[fullh].mean() if fullh.any() else np.nan)
            lw=np.isin(ids[:len(born)],leader)&wom
            stats.setdefault('lead_kids',[]).append(born[lw].mean() if lw.any() else np.nan)
            stats.setdefault('nonlead_kids',[]).append(born[(~lw)&wom].mean() if ((~lw)&wom).any() else np.nan)
            stats['other_kids'].append(born[(~fullh)&wom].mean() if ((~fullh)&wom).any() else np.nan)
        band=np.concatenate([band,band[par]]); age=np.concatenate([age,np.zeros(n_new)]); P=np.vstack([P,np.zeros((n_new,4),bool)]); ini=np.concatenate([ini,np.zeros(n_new,bool)])
        st=np.concatenate([st,np.zeros(n_new)]); pid=np.concatenate([pid,ids[par]]); ids=np.concatenate([ids,np.arange(nxt,nxt+n_new)]); nxt+=n_new
        keep=np.concatenate([~dth,np.ones(n_new,bool)])
        band,age,P,st,pid,ids,ini=band[keep],age[keep],P[keep],st[keep],pid[keep],ids[keep],ini[keep]
        age+=1
        # discovery (needs beach experience: adults only) and teaching
        n=len(age); ad=age>=15
        L*=lore_decay; L+=mix*(L.mean()-L); lore_hist.append(L.mean())
        boost=(1+lam*L[band]) if lore else np.ones(n)
        exposure = np.maximum(RS.exposure[band], exposure_floor if not noshore else 0.0) if exposure_gate and residence else np.ones(n)
        disc=(rng.random((n,4))<np.minimum(1,rr[None,:]*boost[:,None]*discovery_scale*exposure[:,None]))&ad[:,None]
        if zpd: disc&=reach(P)
        P|=disc
        young=np.flatnonzero((age>=8)&(age<(8+Wb[band] if window is not None else 25)))
        if secret:
            for b in range(B):
                mb=np.flatnonzero((band==b)&(age>=18)&P.all(1))
                for h in mb:
                    cand=young[(band[young]==b)&~ini[young]]
                    have=int((ini[young]&(band[young]==b)).sum())
                    if len(cand)==0 or have>=n_init*len(mb): continue
                    kin=cand[pid[cand]==ids[h]]; pick=kin if len(kin) else cand[np.argsort(-st[cand])[:1]]
                    ini[pick[:1]]=True
        if zpd:   # lifelong learning inside the zone of proximal development, teachers have limited time
            inwin=(age>=8)&(age<8+Wb[band]) if window is not None else (age>=8)&(age<25)
            Wn=(Wb[band] if window is not None else np.full(len(age),17.0))
            rate=np.where(inwin,1.0,np.where(age>=8,a0*np.minimum(1.0,Wn/W_ref),0.0))   # learning to learn: adult rate set by own window
            for b in range(B):
                mb=np.flatnonzero((band==b)&(age>=18)); lb=np.flatnonzero((band==b)&(age>=8)&~P.all(1))
                if len(mb)==0 or len(lb)==0: continue
                load=dict(); rng.shuffle(lb)
                w=np.exp(beta*(st[mb]-st[mb].max()))
                for i in lb:
                    want=reach(P[i:i+1])[0]&~P[i]
                    useful=(P[mb]&want[None,:]).any(1)&(mb!=i)
                    ok=useful&np.array([load.get(h,0)<k_teach for h in mb])
                    if not ok.any(): continue
                    ww=w*ok; h=rng.choice(mb,p=ww/ww.sum()); load[h]=load.get(h,0)+1
                    fi=(fs if (secret and ini[i] and P[h].all()) else f)*rate[i]
                    gotj=P[h]&want&(rng.random(4)<fi)
                    if secret and not ini[i] and P[h].all(): gotj[2:]=False
                    if gotj.any(): P[i]|=gotj; teacher_of[ids[i]]=ids[h]
        for b in (range(B) if not zpd else []):
            mb=np.flatnonzero((band==b)&(age>=18))
            yb=young[band[young]==b]
            if len(mb)==0 or len(yb)==0: continue
            w=np.exp(beta*(st[mb]-st[mb].max())); w/=w.sum()
            T=rng.choice(mb,size=len(yb),p=w)
            if secret:
                fm=np.where(ini[yb][:,None]&P[T].all(1)[:,None],fs,f0 if legacy_secret_f0 else f)*np.ones((1,4))   # was f0 (review 10)
                # holders keep pieces 2-3 from non-initiates
                block=(~ini[yb])[:,None]&P[T].all(1)[:,None]&(np.arange(4)[None,:]>=2)
                cp=P[T]&(rng.random((len(yb),4))<fm)&~block
            else:
                cp=P[T]&(rng.random((len(yb),4))<f)
            P[yb]|=cp
            for j,i in enumerate(yb):
                if cp[j].any(): teacher_of[ids[i]]=ids[T[j]]
        popwin+=np.bincount(band,minlength=B)
        if evolve and t%25==24:
            for b in range(B):
                o=rng.integers(B)
                if o!=b and popwin[o]>popwin[b] and rng.random()<0.5: Wb[b]=Wb[o]
                Wb[b]=float(np.clip(Wb[b]+rng.normal(0,1.5),W_lo,W_hi))
            popwin[:]=0
        # extinct bands refounded from the largest band (fission)
        nb_arr=np.bincount(band,minlength=B)
        empty_band_years += int((nb_arr == 0).sum())
        for b in np.flatnonzero(nb_arr<3) if refound else []:
            refounds[0]+=1
            src=np.argmax(nb_arr); mv=np.flatnonzero(band==src); mv=mv[rng.random(len(mv))<0.5]; band[mv]=b; nb_arr=np.bincount(band,minlength=B)
        if log is not None:
            nbl=np.bincount(band,minlength=B); hold=np.bincount(band[P.all(1)&(age>=18)],minlength=B)
            log.append(dict(t=t,leader_full=lg_full,leader_pieces=lg_np,lore=[round(float(x),4) for x in L],
                            pop=[int(x) for x in nbl],full_holders=[int(x) for x in hold]))
        if t>=Y//4:
            Whist.append(Wb.mean())
            stats['init_share'].append(ini.mean()); stats['pop'].append(len(age)/B); stats['holders_full'].append((P.all(1)&(age>=18)).mean())
    extra=RS.summary(Y,B) if residence else {}
    if residence:
        T=np.array(ts,float); sh=T[:,0]>0; burn=Y//10
        T2=T[burn:]; sh2=sh[burn:]
        extra.update(pop_in_shock=float(T2[sh2,1].mean()) if sh2.any() else float('nan'),pop_out=float(T2[~sh2,1].mean()),
                     pop_min=float(T2[:,1].min()),refounds=refounds[0],shock_share=float(sh2.mean()),
                     proph_in_shock=float(T2[sh2,2].mean()/B) if sh2.any() else float('nan'),proph_out=float(T2[~sh2,2].mean()/B))
        rec=[]; ends=np.flatnonzero(sh[:-1]&~sh[1:])+1
        for e in ends:
            if e<burn: continue
            k=np.flatnonzero(T[e:min(len(T),e+1000),2]>0); rec.append(int(k[0]) if len(k) else 1000)
        extra.update(recovery=float(np.mean(rec)) if rec else float('nan'),lost_after=float(np.mean([x>=100 for x in rec])) if rec else float('nan'))
    return dict(**extra,empty_band_year_share=empty_band_years/(B*Y),W=float(np.mean(Whist)) if Whist else float('nan'),W_end=float(Wb.mean()),leader_birth=float(np.nanmean(stats.get('lead_kids',[np.nan]))),nonleader_birth=float(np.nanmean(stats.get('nonlead_kids',[np.nan]))),office_tenure=float(np.mean(ltens)) if ltens else float(Y),stuck=stuck[0]/max(1,stuck[1]),origins=origins*1000.0/(B*(Y-Y//4)),lore=float(np.mean(lore_hist[Y//4:])),pop=float(np.mean(stats['pop'])),prophet_share=stats['prophet_years']/max(1,stats['band_years']),
                tenure=float(np.mean(stats['tenures'])) if stats['tenures'] else 0.0,
                succ_student=stats['succ_student']/max(1,stats['succ_total']),
                gain=float(np.mean(stats['gain'][Y//4:])),full_holders=float(np.mean(stats['holders_full'])),
                prophet_birth=float(np.nanmean(stats['proph_kids'])) if stats['proph_kids'] else float('nan'),
                other_birth=float(np.nanmean(stats['other_kids'])))

ARMS={'impossible':dict(possible=False)}
for dl in (0.0,0.02,0.05):
    ARMS['none_d%.2f'%dl]=dict(delta=dl); ARMS['secret_d%.2f'%dl]=dict(secret=True,delta=dl); ARMS['secret+weaklore_d%.2f'%dl]=dict(secret=True,lore=True,lam=1.0,delta=dl)
def job(a):
    s,f0,rr,arm,seed=a; return a,run(s=s,seed=seed,f0=f0,r=(0.02,0.03,rr,rr),**ARMS[arm])
if __name__=='__main__':
    N=int(sys.argv[1]); Y=int(sys.argv[2]) if len(sys.argv)>2 else 2000
    jobs=[(s,f0,rr,arm,sd) for s in ('3.0','4.5') for f0 in (0.05,) for rr in (0.0005,0.002) for arm in ARMS for sd in range(N)]
    with mp.Pool(2) as p: R=p.map(job,jobs)
    json.dump([[list(a),o] for a,o in R],open('p9_mc.json','w'))
    keys=['office_tenure','stuck','origins','lore','pop','prophet_share','tenure','succ_student','gain','full_holders','prophet_birth','other_birth']
    L=['# Rev P9: incumbency (deference to office holder), %d worlds per arm, %d years, band 1 h inland'%(N,Y),'','| ratio | copy fidelity | rare discovery | arm | '+' | '.join(keys)+' |','|---|---|---|---|'+'---|'*len(keys)]
    for s in ('3.0','4.5'):
     for f0 in (0.05,):
      for rr in (0.0005,0.002):
        for arm in ARMS:
            v=[o for a,o in R if tuple(a[:4])==(s,f0,rr,arm)]
            L.append('| %s | %s | %s | %s | '%(s,f0,rr,arm)+' | '.join('%.3f'%np.nanmean([o[k] for o in v]) for k in keys)+' |')
    txt='\n'.join(L); open('RESULTS_p9.md','w').write(txt+'\n'); print(txt)
