"""Fixed-recipe 12-site extension with individual adult capacity."""
import math
import sys
from pathlib import Path
import numpy as np
from numba import njit
from design import lifetime_mean, calibrated_adult_survival
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'inputs'))
from residence_extension import uniform

@njit(cache=True)
def eligible_retry(year, deadline, age, tau):
    return deadline>0 and year>=deadline and age>=tau

@njit(cache=True)
def apprentice_eligible(age,tau,has_skill,used_years,born):
    return born and age>=tau and not has_skill and used_years<tau

@njit(cache=True)
def fresh_need(draw,size):
    return min(1.,(math.floor(draw*size)+1)/size)

@njit(cache=True)
def core(seed,N,years,dwell,rho,strength,tau,qj,qa,regime,arm,adult_grant):
    A=12.;V=5.;k=5;sites=12;decay=.05;m=2.;cap=3
    state=np.empty(6,np.uint64)
    for i in range(6):state[i]=np.uint64(seed)*np.uint64(11400714819323198485)+np.uint64(i+1)*np.uint64(65537)
    L=np.full(N,k,np.int64);age=np.full(N,tau,np.int64);birth=np.full(N,-1,np.int64)
    target=np.zeros(N,np.bool_);stopped=np.zeros(N,np.bool_);retry=np.zeros(N,np.int64)
    progress=np.zeros(N);need=np.zeros(N);cost=np.zeros(N);apprenticed=np.zeros(N,np.int64)
    cache=np.zeros((sites,k+1),np.bool_);last=np.full(sites,-1,np.int64);order=np.arange(N)
    grants=0.;used=0.;births=0.;cg=0.;cu=0.;cb=0.;adultyears=0.;cay=0.
    support_total=0.;denied=0.;slotcost=0.;capacity_total=0.;early=0.;adult_skill=0.;adult_obs=0.;late=0.;zero=False;max_use=0
    site=-1
    for y in range(years):
        if y%dwell==0:
            if y>0:last[site]=y
            site=(site+1)%sites
            if last[site]>=0:
                keep=(1-decay)**(y-last[site])
                for j in range(1,k+1):
                    if cache[site,j] and uniform(state,5)>=keep:cache[site,j]=False
        h=0.
        for j in range(1,k+1):h+=1-strength*cache[site,j]
        for i in range(N):
            if stopped[i] and eligible_retry(y,retry[i],age[i],tau):stopped[i]=False;retry[i]=0
            if not stopped[i] and not target[i] and L[i]<k:
                target[i]=True;progress[i]=0.;cost[i]=0.;size=math.exp(h*math.log(V))
                need[i]=fresh_need(uniform(state,0),size)
        for i in range(N-1,0,-1):
            j=int(uniform(state,1)*(i+1));order[i],order[j]=order[j],order[i]
        remaining=np.zeros(N,np.int64);adults=0
        for i in range(N):
            if age[i]>=tau:
                adults+=1
                if L[i]>=k:remaining[i]=cap
        capacity=remaining.sum();issued=remaining.copy();support=np.zeros(N,np.bool_);ns=0;requested=0
        for z in range(N):
            i=order[z];request=False
            if arm==0:request=age[i]<tau
            elif arm==1:request=birth[i]>=0 and age[i]>=tau
            else:request=apprentice_eligible(age[i],tau,L[i]>=k,apprenticed[i],birth[i]>=0) and not stopped[i] and target[i]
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
        capacity_total+=capacity;slotcost+=debit;support_total+=ns;denied+=requested-ns
        bonuses=np.zeros(N)
        for i in range(N):
            cohort=100<=birth[i]<=years-200
            if birth[i]>=0 and age[i]>=tau:
                adultyears+=1
                if cohort:cay+=1
            if arm==0 and support[i] and age[i]<tau:bonuses[i]=A
            elif arm==1 and support[i]:bonuses[i]=adult_grant
            elif arm==2 and support[i]:bonuses[i]=A;apprenticed[i]+=1
            grants+=bonuses[i]
            if cohort:cg+=bonuses[i]
        teachused=0;use=False
        for z in range(N):
            i=order[z]
            if stopped[i] or not target[i] or L[i]>=k:continue
            mult=1.
            for zz in range(N):
                teacher=order[zz]
                if teacher!=i and remaining[teacher]>0 and L[teacher]>=k:
                    remaining[teacher]-=1;mult=m;teachused+=1;break
            use=True;used+=bonuses[i]
            if 100<=birth[i]<=years-200:cu+=bonuses[i]
            progress[i]+=(A+bonuses[i])*mult*math.exp(-h*math.log(V));cost[i]+=A*k*.2
            if progress[i]>=need[i]:L[i]=k;target[i]=False
            elif cost[i]>100.:target[i]=False;stopped[i]=True;retry[i]=y+5
        assert debit+teachused+remaining.sum()==capacity
        for i in range(N):
            assert 0<=remaining[i]<=issued[i]
            assert 0<=issued[i]-remaining[i]<=cap
            max_use=max(max_use,issued[i]-remaining[i])
        top=L.max()
        for j in range(1,k+1):
            make=uniform(state,4);died=uniform(state,4)
            if top>=k and not cache[site,j] and make<rho:cache[site,j]=True
            if cache[site,j] and not use and died<decay:cache[site,j]=False
        skilled=0
        for i in range(N):skilled+=L[i]>=k
        if skilled==0:zero=True
        if y>=years//2:
            late+=skilled/N
            for i in range(N):
                if age[i]>=tau:adult_obs+=1;adult_skill+=L[i]>=k
        for i in range(N):
            q=qj if age[i]<tau else qa
            if uniform(state,2)<1-q:
                if age[i]<tau:early+=1
                L[i]=0;target[i]=False;stopped[i]=False;retry[i]=0;progress[i]=0.;need[i]=0.;cost[i]=0.;age[i]=0;birth[i]=y+1;apprenticed[i]=0;births+=1
                if 100<=y+1<=years-200:cb+=1
            else:age[i]+=1
    late/=(years-years//2)
    return (late,(1. if not zero and late>=.5 else 0.),adult_skill/max(1.,adult_obs),grants,used,births,cg,cu,cb,adultyears,cay,support_total,denied,slotcost,capacity_total,early,max_use)

def simulate(seed,*,years=2400,pop=25,dwell=1,rho=.5,strength=.5,tau=0,regime=0,arm=0,adult_grant=0.,extended=False):
    q0=math.exp(-1/45);qj=math.exp(-1/90);L=lifetime_mean(0,qj,q0);qa=q0 if extended else calibrated_adult_survival(tau,qj,L)
    r=core(seed,pop,years,dwell,rho,strength,tau,qj,qa,regime,arm,adult_grant)
    keys=('late','persist','adult_late','granted','used','births','cohort_grants','cohort_used','cohort_births','adult_years','cohort_adult_years','support','denied','slots_spent','slots_capacity','early_deaths','max_provider_use')
    return dict(zip(keys,map(float,r)))
