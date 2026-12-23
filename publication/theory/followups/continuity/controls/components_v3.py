"""Individual-capacity, fresh-retry component experiment."""
import math
import sys
from pathlib import Path
import numpy as np
from numba import njit
from design import lifetime_mean, calibrated_adult_survival
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'inputs'))
import model as old

@njit(cache=True)
def eligible_retry(year, deadline, age, tau):
    return deadline>0 and year>=deadline and age>=tau

@njit(cache=True)
def apprentice_eligible(age,tau,has_skill,used_years,born):
    return born and age>=tau and not has_skill and used_years<tau

@njit(cache=True)
def core(base,req,gives,elig,pay,budget,initial,prod,target,u,seed,tau,qj,qa,regime,arm,adult_grant):
    np.random.seed(seed)
    years,N=u.shape;n=len(base);A=12.;V=5.;m=2.;cap=3
    cost=np.empty(n);mask=0;teachmask=0
    for j in range(n):
        steps=base[j]
        for c in range(n):
            if req[j,c]:steps+=base[c]
        cost[j]=steps*.2
        if initial[j]:mask|=1<<j
        if elig[j]:
            teachmask|=1<<j
            for c in range(n):
                if req[j,c]:teachmask|=1<<c
    held=np.full(N,mask,np.int64);gone=np.zeros(N,np.int64);tgt=np.full(N,-1,np.int64)
    need=np.zeros(N);effort=np.zeros(N);spent=np.zeros(N);age=np.full(N,tau,np.int64)
    retry=np.zeros((N,n),np.int64);birth=np.full(N,-1,np.int64);apprenticed=np.zeros(N,np.int64)
    counts=np.zeros(n,np.int64);late=np.zeros(n);acq=np.zeros(n,np.int64);abandoned=np.zeros(n,np.int64)
    first=-1;alive=True;zero=0;adult_skill=0.;adult_obs=0.;adult_years=0.;interior_adult=0.
    births=0.;cohort_births=0.;early=0.;grants=0.;used_bonus=0.;cohort_grants=0.;cohort_used=0.
    supported_total=0.;denied=0.;spent_slots=0.;capacity_total=0.;max_provider_use=0
    for y in range(years):
        counts[:]=0;adults=0;remaining=np.zeros(N,np.int64);order=np.random.permutation(N)
        for i in range(N):
            if age[i]>=tau:
                adults+=1
                if held[i]&teachmask:remaining[i]=cap
                for j in range(n):counts[j]+=bool(held[i]&(1<<j))
        # Clear expired target-specific cooldowns before deciding whether support can be used.
        for i in range(N):
            for j in range(n):
                if eligible_retry(y,retry[i,j],age[i],tau):gone[i]&=~(1<<j);retry[i,j]=0
        capacity=remaining.sum();issued=remaining.copy();support=np.zeros(N,np.bool_);ns=0;requested=0
        for z in range(N):
            i=order[z];request=False
            if arm==0:request=age[i]<tau
            elif arm==1:request=birth[i]>=0 and age[i]>=tau
            elif arm==2:
                request=apprentice_eligible(age[i],tau,bool(held[i]&(1<<target)),apprenticed[i],birth[i]>=0)
                if request and tgt[i]<0:
                    candidate,rank=old.choose(held[i],gone[i],n,elig,base,req,pay,cost,counts,0,N,V,A,m)
                    request=candidate>=0
            if not request:continue
            requested+=1
            if regime==2 and ns>=adults//2:continue
            if regime==0:support[i]=True;ns+=1
            else:
                for zz in range(N):
                    teacher=order[zz]
                    if teacher!=i and remaining[teacher]>0:
                        remaining[teacher]-=1;support[i]=True;ns+=1;break
        debit=ns if regime>0 else 0
        capacity_total+=capacity;spent_slots+=debit;supported_total+=ns;denied+=requested-ns
        used_teaching=0
        for ii in range(N):
            i=order[ii];cohort=birth[i]>=100 and birth[i]<=years-200
            for j in range(n):
                if eligible_retry(y,retry[i,j],age[i],tau):gone[i]&=~(1<<j);retry[i,j]=0
            if birth[i]>=0 and age[i]>=tau:
                adult_years+=1
                if cohort:interior_adult+=1
            bonus=0.
            if arm==0 and support[i] and age[i]<tau:bonus=A
            elif arm==1 and support[i]:bonus=adult_grant
            elif arm==2 and support[i]:bonus=A;apprenticed[i]+=1
            grants+=bonus
            if cohort:cohort_grants+=bonus
            left=A+bonus
            for _ in range(8):
                if left<1e-9:break
                if tgt[i]<0:
                    j,rank=old.choose(held[i],gone[i],n,elig,base,req,pay,cost,counts,0,N,V,A,m)
                    if j<0:break
                    tgt[i]=j;effort[i]=0.;spent[i]=0.;need[i]=1.+np.floor(np.random.random()*rank)
                j=tgt[i];mult=1.
                for zz in range(N):
                    teacher=order[zz]
                    if teacher!=i and remaining[teacher]>0 and held[teacher]&(1<<j):
                        remaining[teacher]-=1;mult=m;used_teaching+=1;break
                allowed=min(left,max(0.,(budget[j]-spent[i])/cost[j])+bonus)
                needed=max(0.,need[i]-effort[i])/mult
                step=min(allowed,needed);sub=min(step,bonus);bonus-=sub;used_bonus+=sub
                if cohort:cohort_used+=sub
                effort[i]+=step*mult;spent[i]+=(step-sub)*cost[j];left-=step
                if needed<=allowed+1e-10:
                    new=gives[j]&~held[i]
                    for q in range(n):
                        if new&(1<<q):acq[q]+=1
                    held[i]|=gives[j];tgt[i]=-1
                    if (new&(1<<target)) and birth[i]>=0 and first<0:first=y
                    if arm==2 and new&(1<<target):left-=bonus;bonus=0.
                elif spent[i]>=budget[j]-1e-10 and bonus<=1e-10:
                    gone[i]|=1<<j;tgt[i]=-1;abandoned[j]+=1;retry[i,j]=y+5
                else:break
        assert debit+used_teaching+remaining.sum()==capacity
        for i in range(N):
            assert 0<=remaining[i]<=issued[i]
            assert 0<=issued[i]-remaining[i]<=cap
            max_provider_use=max(max_provider_use,issued[i]-remaining[i])
        nt=0
        for i in range(N):nt+=bool(held[i]&(1<<target))
        if nt==0:alive=False;zero+=1
        if y>=years//2:
            for j in range(n):
                for i in range(N):late[j]+=bool(held[i]&(1<<j))
            for i in range(N):
                if age[i]>=tau:adult_obs+=1;adult_skill+=bool(held[i]&(1<<target))
        for i in range(N):
            q=qj if age[i]<tau else qa
            if u[y,i]<1-q:
                if age[i]<tau:early+=1
                held[i]=0;gone[i]=0;tgt[i]=-1;effort[i]=0.;spent[i]=0.;need[i]=0.;age[i]=0;birth[i]=y+1;retry[i,:]=0;apprenticed[i]=0;births+=1
                if 100<=y+1<=years-200:cohort_births+=1
            else:age[i]+=1
    late/=N*(years-years//2)
    return (late[target],(1. if alive and late[target]>=.5 else 0.),adult_skill/max(1.,adult_obs),
            grants,used_bonus,births,cohort_grants,cohort_used,cohort_births,adult_years,interior_adult,
            supported_total,denied,spent_slots,capacity_total,early,max_provider_use)

def simulate(net,seed,*,years=1000,pop=25,tau=0,regime=0,arm=0,adult_grant=0.,extended=False):
    q0=math.exp(-1/45);qj=math.exp(-1/90);L=lifetime_mean(0,qj,q0)
    qa=q0 if extended else calibrated_adult_survival(tau,qj,L)
    u=np.random.default_rng([seed,935]).random((years,pop))
    r=core(*old.arrays(net),u,seed,tau,qj,qa,regime,arm,adult_grant)
    keys=('late','persist','adult_late','granted','used','births','cohort_grants','cohort_used','cohort_births','adult_years','cohort_adult_years','support','denied','slots_spent','slots_capacity','early_deaths','max_provider_use')
    return dict(zip(keys,map(float,r)))
