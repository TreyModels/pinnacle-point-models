"""Independent, rank-search extension of E3c. Timing and outcomes are explicit.
Numba kernel uses portable/shared trace slots and lazy equivalent unattended decay.
"""
import math
import numpy as np
from numba import njit


@njit
def social_target(t, count, n, threshold):
    while t>0 and count[t]<threshold*n:
        t-=1
    return t


@njit
def ban_expired(expiry, year):
    return expiry>0 and year>=expiry


@njit
def uniform(state, stream):
    # xorshift64*, separate streams for search, teaching, mortality, innovation, traces, absence
    x = state[stream]
    x ^= x >> np.uint64(12)
    x ^= x << np.uint64(25)
    x ^= x >> np.uint64(27)
    state[stream] = x
    return float((x * np.uint64(2685821657736338717)) >> np.uint64(11)) / 9007199254740992.0


@njit
def trace_period(d, a, g, decay, u0, u1, cycles=10000, initial=0.):
    p = g * (1 - decay * (1 - u0))
    q = 1 - decay * (1 - u1)
    beta = q-p
    B = beta ** d
    if abs(1-beta) < 1e-14:
        c = p*d
    else:
        c = p*(1-B)/(1-beta)
    survive = (1-decay)**a
    coefficient = survive*B
    offset = survive*c
    if abs(1-coefficient) < 1e-14:
        arrival = initial + cycles*offset
    else:
        steady = offset/(1-coefficient)
        arrival = steady + (initial-steady)*coefficient**cycles
    avg = 0.
    x = arrival
    for _ in range(d):
        avg += x / d
        x = p + beta*x
    return arrival, avg, x


@njit
def trace_control(d,a,g,decay,u0,u1,paths,cycles,seed):
    np.random.seed(seed)
    t = np.zeros(paths, np.bool_)
    for _ in range(cycles):
        for __ in range(d):
            for i in range(paths):
                before=t[i]
                if not before and np.random.random()<g: t[i]=True
                if t[i] and np.random.random() < decay*(1-(u1 if before else u0)): t[i]=False
        for i in range(paths):
            if t[i] and np.random.random() > (1-decay)**a: t[i]=False
    arr=t.mean(); avg=0.
    for __ in range(d):
        avg += t.mean()/d
        for i in range(paths):
            before=t[i]
            if not before and np.random.random()<g:t[i]=True
            if t[i] and np.random.random()<decay*(1-(u1 if before else u0)):t[i]=False
    return arr,avg,t.mean()


@njit(cache=True)
def simulate(seed, N, years, k, cap, nested, initial, m, V, A, rho, decay, strength, portability,
             sites, dwell, away, irregular, automatic, staged, initial_traces, renewal_after, protect, budget_years, target_rule, renewal_by_fraction, cooldown_years, social_threshold, measure_renewal, youth_duration, youth_survival, adult_survival, provisioning_regime, grant_arm, adult_grant, lifelong_retry):
    state=np.empty(6,np.uint64)
    for i in range(6): state[i]=np.uint64(seed)*np.uint64(11400714819323198485)+np.uint64(i+1)*np.uint64(65537)
    age=np.full(N,youth_duration,np.int64); born=np.zeros(N,np.bool_)
    L=np.full(N,initial,np.int64); target=np.zeros(N,np.int64); banned=np.full(N,cap+1,np.int64)
    ban_expiry=np.zeros(N,np.int64)
    progress=np.zeros(N); need=np.zeros(N); cost=np.zeros(N); stopped=np.zeros(N,np.bool_)
    cache=np.zeros((sites+1,cap+1),np.bool_); last=np.full(sites,-1,np.int64)
    portable=np.zeros(cap+1,np.bool_)
    for j in range(1,cap+1):portable[j]=math.floor(j*portability+1e-9)>math.floor((j-1)*portability+1e-9)
    if initial_traces:
        for j in range(1,cap+1):
            if portable[j]:cache[sites,j]=True
            else:
                for site in range(sites):cache[site,j]=True
    n_hist=np.zeros(years); held_hist=np.zeros(years); top_hist=np.zeros(years); trace_hist=np.zeros(years)
    trace_pre=np.zeros(years); skilled_arr=np.zeros(years); acquired=np.zeros(years); renewed=np.zeros(years)
    site_hist=np.zeros(years,np.int64); visits=np.zeros((years,13)); nv=0
    hazard=1-math.exp(-1/45); pfx=np.zeros(cap+1); count=np.zeros(cap+2,np.int64)
    use=np.zeros(cap+1,np.bool_); order=np.arange(N); n_new=0; innovations=0; loss=0; lost=False
    oldtop=initial; site=-1; duration=0; cycle=0; nextsite=0; visit_start=0; prior_site=-1
    arrstock=0.; arrholders=0.; visit_acq=0.; visit_renew=0.; occstock=0.; first_renew=-1.; restored=-1.
    late_opportunities=0;late_probability_sum=0.;late_made=0
    support_years=0.;denied_years=0.;slots_spent=0.;slots_capacity=0.;potential_grants=0.;given=0.;extra_used=0.;births=0.;early_deaths=0.;adult_level_total=0.;adult_obs=0.
    for y in range(years):
        if y>=duration:
            if y>0:
                visits[nv,0]=prior_site;visits[nv,1]=visit_start;visits[nv,2]=y-visit_start;visits[nv,3]=arrstock
                visits[nv,4]=trace_pre[y-1];visits[nv,5]=occstock/(y-visit_start);visits[nv,6]=arrholders
                visits[nv,7]=visit_acq;visits[nv,8]=visit_renew;visits[nv,9]=first_renew;visits[nv,10]=restored
                visits[nv,11]=held_hist[y-1];visits[nv,12]=trace_hist[y-1];nv+=1
                last[site]=y
            site=nextsite
            if sites==1:
                step=years;nextsite=0
            elif away>0:
                if site==0:
                    step=dwell
                    if irregular:step=max(1,dwell//2) if cycle%2==0 else 2*dwell-max(1,dwell//2)
                    nextsite=1
                else:
                    step=away
                    if irregular:step=max(1,away//2) if cycle%2==0 else 2*away-max(1,away//2)
                    nextsite=0;cycle+=1
            else:
                step=dwell;nextsite=(site+1)%sites
            duration=y+step;prior_site=site;visit_start=y
            if last[site]>=0:
                keep=(1-decay)**(y-last[site])
                for j in range(1,cap+1):
                    if cache[site,j] and uniform(state,5)>=keep:cache[site,j]=False
            arrstock=0.;arrholders=0.;visit_acq=0.;visit_renew=0.;occstock=0.;first_renew=-1.;restored=-1.
            den=k if not nested else max(1,L.max())
            for j in range(1,den+1):
                if cache[sites if portable[j] else site,j]:arrstock+=1/den
            for i in range(N):arrholders+=(L[i]>=den)
        site_hist[y]=site
        top=L.max(); desired=max(top,1) if nested else k
        den=desired
        use[:]=False;count[:]=0
        adults=0
        for i in range(N):
            if age[i]>=youth_duration:
                count[L[i]]+=1;adults+=1
        for j in range(cap,0,-1):count[j-1]+=count[j]
        pfx[0]=0.
        stock=0.
        for j in range(1,cap+1):
            present=cache[sites if portable[j] else site,j]
            pfx[j]=pfx[j-1]+1-strength*present
            if j<=den and present:stock+=1/den
        trace_hist[y]=stock;occstock+=stock
        if restored<0 and stock>=.9:restored=y-visit_start
        skilled_arr[y]=count[den]
        # Start episodes. Need is random normalized rank from original candidate set; changes preserve normalized effort.
        for i in range(N):
            if lifelong_retry and age[i]>=youth_duration and (age[i]-youth_duration)%5==0:stopped[i]=False
            if cooldown_years>0 and ban_expired(ban_expiry[i],y):
                banned[i]=cap+1;ban_expiry[i]=0
            t=min(desired,banned[i]-1)
            if stopped[i]:continue
            if target[i]==0 or target[i]>desired or target[i]>=banned[i] or target[i]<=L[i]:
                target[i]=0
                if social_threshold>0 and nested:
                    t=social_target(t,count,N,social_threshold)
                if target_rule and nested:
                    while t>L[i]+1:
                        h=pfx[t]-pfx[L[i]]
                        if staged:h=min(1.,h)
                        reward=20*(1+.2*(t-1))
                        budget_attempts=A*m*(math.floor(budget_years*reward/(A*t*.2))+1)
                        if .5*math.exp(h*math.log(V))<=budget_attempts:break
                        t-=1
                if t>L[i]:
                    target[i]=t;progress[i]=0.;cost[i]=0.
                    h=pfx[t]-pfx[L[i]]
                    if staged:h=min(1.,h)
                    size=math.exp(h*math.log(V));need[i]=(math.floor(uniform(state,0)*size)+1)/size
                    if need[i]>1:need[i]=1.
        # Teaching allocation in order of descending target level, random priority within a level.
        for i in range(N-1,0,-1):
            j=int(uniform(state,1)*(i+1));order[i],order[j]=order[j],order[i]
        capacity=3*count[1];youth=N-adults;supported=youth
        if provisioning_regime>0:
            supported=min(supported,capacity)
            if provisioning_regime==2:supported=min(supported,adults//2)
        debit=supported if provisioning_regime>0 else 0
        assert debit<=capacity
        if provisioning_regime==2:assert supported<=adults//2
        support=np.zeros(N,np.bool_);assigned=0
        for z in range(N):
            i=order[z]
            if age[i]<youth_duration and assigned<supported:support[i]=True;assigned+=1
        support_years+=supported;denied_years+=youth-supported;slots_spent+=debit;slots_capacity+=capacity;potential_grants+=A*supported
        for i in range(N):
            if grant_arm==0 and support[i]:given+=A
            elif grant_arm==1 and age[i]>=youth_duration and born[i]:given+=adult_grant
        occupied_teach=debit
        for t in range(desired,0,-1):
            room=max(0,3*count[t]-occupied_teach)
            for z in range(N):
                i=order[z]
                if stopped[i] or target[i]!=t or L[i]>=t:continue
                mult=1.
                if room>0:mult=m;room-=1;occupied_teach+=1
                h=pfx[t]-pfx[L[i]]
                if staged:h=min(1.,h)
                for j in range(L[i]+1,t+1):use[j]=True
                bonus=0.
                if grant_arm==0 and support[i]:bonus=A
                elif grant_arm==1 and age[i]>=youth_duration and born[i]:bonus=adult_grant
                extra_used+=bonus
                progress[i]+=(A+bonus)*mult*math.exp(-h*math.log(V));cost[i]+=A*t*.2
                reward=20*(1+.2*(t-1)) if nested else 20.
                if progress[i]>=need[i]:
                    L[i]=t;target[i]=0;acquired[y]+=1;n_new+=1
                elif cost[i]>budget_years*reward:
                    target[i]=0
                    if nested:
                        banned[i]=t
                        if cooldown_years>0:ban_expiry[i]=y+cooldown_years+1
                    else:stopped[i]=True
        assert occupied_teach<=capacity
        top=L.max()
        if nested and 0<top<cap:
            n_top=0
            for i in range(N):n_top+=L[i]==top
            if uniform(state,3)<1-(1-.002)**n_top:
                for i in range(N):
                    if L[i]==top:L[i]+=1;break
                top+=1;innovations+=1
        # Renewal occurs after learning, so new traces benefit subsequent starts.
        eligible=cap if automatic else top
        if not nested:eligible=k if automatic or top>=k else 0
        renewal_rate=rho
        if renewal_by_fraction and not automatic:
            holders=0
            for i in range(N):
                holders+=L[i]>=k
            renewal_rate=rho*holders/N
        for j in range(1,cap+1):
            aidx=sites if portable[j] else site
            make=uniform(state,4);died=uniform(state,4)
            observed=measure_renewal and y>=years-max(1,years//5) and j<=k and not cache[aidx,j] and (renewal_after<0 or y<renewal_after)
            if observed:
                late_opportunities+=1
                if j<=eligible:late_probability_sum+=renewal_rate
            if j<=eligible and not cache[aidx,j] and make<renewal_rate and (renewal_after<0 or y<renewal_after):
                cache[aidx,j]=True;renewed[y]+=1
                if observed:late_made+=1
            if cache[aidx,j] and (not protect or not use[j]) and died<decay:cache[aidx,j]=False
        if renewed[y]>0 and first_renew<0:first_renew=y-visit_start
        visit_renew+=renewed[y];visit_acq+=acquired[y]
        dep=0.
        for j in range(1,den+1):dep+=cache[sites if portable[j] else site,j]/den
        trace_pre[y]=dep
        top_hist[y]=top;loss+=top<oldtop;oldtop=top
        count[:]=0
        for i in range(N):count[L[i]]+=1
        for j in range(cap,0,-1):count[j-1]+=count[j]
        l=0
        for j in range(1,cap+1):
            if count[j]>=.5*N:l=j
        held_hist[y]=l
        n_hist[y]=count[k]/N if not nested else count[max(1,top)]/N
        lost=lost or (top<k if not nested else top==0)
        if y>=years//2:
            for i in range(N):
                if age[i]>=youth_duration:adult_obs+=1;adult_level_total+=(L[i]>=k)
        for i in range(N):
            q=youth_survival if age[i]<youth_duration else adult_survival
            if uniform(state,2)<1-q:
                if age[i]<youth_duration:early_deaths+=1
                L[i]=0;target[i]=0;banned[i]=cap+1;ban_expiry[i]=0;stopped[i]=False;need[i]=0.;progress[i]=0.;cost[i]=0.
                age[i]=0;born[i]=True;births+=1
            else:age[i]+=1
    # Record final (possibly truncated) visit explicitly.
    visits[nv,0]=prior_site;visits[nv,1]=visit_start;visits[nv,2]=years-visit_start;visits[nv,3]=arrstock
    visits[nv,4]=trace_pre[-1];visits[nv,5]=occstock/(years-visit_start);visits[nv,6]=arrholders
    visits[nv,7]=visit_acq;visits[nv,8]=visit_renew;visits[nv,9]=first_renew;visits[nv,10]=restored
    visits[nv,11]=held_hist[-1];visits[nv,12]=trace_hist[-1];nv+=1
    return n_hist,held_hist,top_hist,trace_hist,trace_pre,site_hist,visits[:nv],n_new,innovations,loss,lost,late_opportunities,late_probability_sum,late_made,support_years,denied_years,slots_spent,slots_capacity,potential_grants,given,extra_used,births,early_deaths,adult_level_total,adult_obs


def run(c, diagnostic=False):
    defaults=dict(N=25,years=2400,k=5,cap=5,nested=False,initial=5,m=2.,V=5.,A=12.,rho=.5,decay=.05,strength=.5,portability=0.,sites=2,dwell=10,away=20,irregular=False,automatic=False,staged=False,initial_traces=False,renewal_after=-1,protect=True,budget_years=5.,target_rule=False,renewal_by_fraction=False,cooldown_years=0,social_threshold=0.,measure_renewal=False,youth_duration=0,youth_survival=math.exp(-1/90),adult_survival=math.exp(-1/45),provisioning_regime=0,grant_arm=0,adult_grant=0.,lifelong_retry=False)
    params={**defaults,**c}; kw={k:params[k] for k in ('seed',*defaults)}
    if params['renewal_by_fraction'] and params['nested']:
        raise ValueError('fractional renewal is defined only for the fixed-recipe model')
    if params['cooldown_years']<0 or int(params['cooldown_years'])!=params['cooldown_years']:
        raise ValueError('cooldown_years must be a nonnegative integer')
    if not 0<=params['social_threshold']<=1:
        raise ValueError('social_threshold must lie in [0, 1]')
    if params['social_threshold'] and params['target_rule']:
        raise ValueError('select one target rule')
    if (params['cooldown_years'] or params['social_threshold']) and not params['nested']:
        raise ValueError('cooldowns and social targets require the nested model')
    if params['measure_renewal'] and params['nested']:
        raise ValueError('renewal measurement is defined only for the fixed-recipe model')
    out=simulate(**kw); skilled,held,top,trace,dep,site,vis,new,innov,loss,lost,opp,prob_sum,made,support,denied,slots,capacity,potential,given,extra,births,early,adult_level,adult_obs=out
    y=len(held);late=max(1,y//5);v=vis[vis[:,0]==0]
    # Complete focal visits only; final truncated occupation excluded from per-visit inference.
    if vis[-1,0]==0 and params['sites']>1:v=v[:-1]
    if not len(v):v=vis
    finite=lambda x: float(x.mean()) if len(x) else None
    res=dict(late_fraction=float(skilled[-late:].mean()),retain=bool(not lost and skilled[-late:].mean()>=.5),late_level=float(held[-late:].mean()),last200=float(held[-200:].mean()),previous_level=float(held[-2*late:-late].mean()),max_level=int(held.max()),max_top=int(top.max()),cap_fraction=float((held==params['cap']).mean()),never_zero=not lost,acquisitions=int(new),innovations=int(innov),top_losses=int(loss),arrival=finite(v[:,3]),departure=finite(v[:,4]),occupied=finite(v[:,5]),knowledgeable_arrivals=finite(v[:,6]),renewals=finite(v[:,8]),first_renew=finite(v[v[:,9]>=0,9]),restored=finite(v[v[:,10]>=0,10]),restored_fraction=float((v[:,10]>=0).mean()),visits=len(v),mean_trace=float(trace.mean()),late_trace=float(trace[-late:].mean()),late_departure_trace=float(dep[-late:].mean()),late_focal_stock=float(trace[-late:][site[-late:]==0].mean()) if (site[-late:]==0).any() else None)
    res['kept100']=int(np.lib.stride_tricks.sliding_window_view(held, min(100,len(held))).min(axis=1).max())
    if params['measure_renewal']:
        res['late_renewal_opportunities']=int(opp)
        res['late_renewal_probability_sum']=float(prob_sum)
        res['late_renewals']=int(made)
    majority=np.flatnonzero(held>=params['k']);res['first_majority']=int(majority[0]) if len(majority) else None
    res['extension_metrics']=dict(support_years=float(support),denied_years=float(denied),slots_spent=float(slots),slots_capacity=float(capacity),potential_youth_grants=float(potential),granted=float(given),extra_used=float(extra),births=float(births),early_deaths=float(early),adult_late_fraction=float(adult_level/max(1,adult_obs)),late_fraction_half=float(skilled[y//2:].mean()))
    if diagnostic: res['diagnostic']={'visits':vis.tolist(),'decadal_level':[float(held[i:i+10].mean()) for i in range(0,y,10)],'decadal_trace':[float(trace[i:i+10].mean()) for i in range(0,y,10)]}
    return res
