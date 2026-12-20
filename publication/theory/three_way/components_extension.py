"""Prospective age and provisioning extension of components.run_core.

Development only: the three-way grid has not been run or finalized.
"""
import math
import sys
from pathlib import Path
import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'components'))
import model as components
from design import lifetime_mean, calibrated_adult_survival


@njit(cache=True)
def core(base, req, gives, elig, pay, budget, initial, prod, target, deaths_u, seed,
         tau, qj, qa, regime, grant_arm, adult_grant, lifelong_retry, m=2., V=5., A=12., cap=3):
    np.random.seed(seed)
    years,N=deaths_u.shape; n=len(base)
    cost=np.empty(n)
    for j in range(n):
        steps=base[j]
        for c in range(n):
            if req[j,c]:steps+=base[c]
        cost[j]=steps*.1*2
    mask=0
    for j in range(n):
        if initial[j]:mask|=1<<j
    held=np.full(N,mask,np.int64);gone=np.zeros(N,np.int64)
    tgt=np.full(N,-1,np.int64);need=np.zeros(N);effort=np.zeros(N);spent=np.zeros(N)
    born=np.zeros(N,np.bool_); age=np.full(N,tau,np.int64)
    counts=np.zeros(n,np.int64);late=np.zeros(n); acquired=np.zeros(n,np.int64); abandoned=np.zeros(n,np.int64)
    first_target=-1; alive=True; empty_years=0
    late_adult_skilled=0.;late_adults=0.; late_total_years=0
    support_years=0.;denied_years=0.;slots_spent=0.;slots_capacity=0.;potential=0.;given=0.;extra_used=0.;births=0.;early_deaths=0.
    for y in range(years):
        counts[:]=0; adults=0
        for i in range(N):
            if age[i]>=tau:
                adults+=1
                for j in range(n):counts[j]+=bool(held[i]&(1<<j))
        avail=cap*counts.copy();order=np.random.permutation(N)
        capacity=0
        for j in range(n):capacity+=avail[j]
        youth=N-adults; supported=youth
        if regime>0:
            supported=min(supported,capacity)
            if regime==2:supported=min(supported,adults//2)
        debit=supported if regime>0 else 0
        remaining=debit
        for j in range(n):
            take=min(remaining,avail[j]);avail[j]-=take;remaining-=take
        assert remaining==0
        slots_capacity+=capacity;slots_spent+=debit;support_years+=supported;denied_years+=youth-supported
        support=np.zeros(N,np.bool_);assigned=0
        for z in range(N):
            i=order[z]
            if age[i]<tau and assigned<supported:support[i]=True;assigned+=1
        potential+=A*supported
        used_teaching=0
        for ii in range(N):
            i=order[ii]
            # Periodic re-entry keeps adult learning possible throughout life.
            if lifelong_retry and age[i]>=tau and (age[i]-tau)%5==0:gone[i]=0
            bonus=0.
            if grant_arm==0 and support[i]:bonus=A
            elif grant_arm==1 and age[i]>=tau and born[i]:bonus=adult_grant
            given+=bonus
            left=A+bonus
            for _ in range(8):
                if left<1e-9:break
                if tgt[i]<0:
                    j,rank=components.choose(held[i],gone[i],n,elig,base,req,pay,cost,counts,0,N,V,A,m)
                    if j<0:break
                    tgt[i]=j;effort[i]=0.;spent[i]=0.;need[i]=1.+np.floor(np.random.random()*rank)
                j=tgt[i];mult=1.
                if avail[j]>0:avail[j]-=1;mult=m;used_teaching+=1
                remaining=min(left,max(0.,(budget[j]-spent[i])/cost[j])+bonus)
                needed=max(0.,need[i]-effort[i])/mult
                used=min(remaining,needed);subsidized=min(used,bonus);bonus-=subsidized;extra_used+=subsidized
                effort[i]+=used*mult;spent[i]+=(used-subsidized)*cost[j];left-=used
                if needed<=remaining+1e-10:
                    new=gives[j]&~held[i]
                    for q in range(n):
                        if new&(1<<q):acquired[q]+=1
                    held[i]|=gives[j];tgt[i]=-1
                    if (new&(1<<target)) and born[i] and first_target<0:first_target=y
                elif spent[i]>=budget[j]-1e-10 and bonus<=1e-10:
                    gone[i]|=1<<j;tgt[i]=-1;abandoned[j]+=1
                else:break
        assert debit+used_teaching+avail.sum()==capacity
        ctarget=0
        for i in range(N):
            if held[i]&(1<<target):ctarget+=1
        if ctarget==0:alive=False;empty_years+=1
        if y>=years//2:
            late_total_years+=1
            for j in range(n):
                for i in range(N):late[j]+=bool(held[i]&(1<<j))
            for i in range(N):
                if age[i]>=tau:
                    late_adults+=1;late_adult_skilled+=bool(held[i]&(1<<target))
        for i in range(N):
            q=qj if age[i]<tau else qa
            if deaths_u[y,i] < 1-q:
                if age[i]<tau:early_deaths+=1
                held[i]=0;gone[i]=0;tgt[i]=-1;effort[i]=0.;spent[i]=0.;need[i]=0.;born[i]=True;age[i]=0;births+=1
            else:age[i]+=1
    late/=N*(years-years//2)
    return (float(late[target]),bool(alive and late[target]>=.5),late,acquired,abandoned,first_target,empty_years,
            late_adult_skilled/max(1.,late_adults),late_adults/max(1,late_total_years),support_years,denied_years,
            slots_spent,slots_capacity,potential,given,extra_used,births,early_deaths)


def simulate(net, seed, *, years=1000, pop=25, tau=0, regime=0, arm='juvenile', adult_grant=0., extended_life=False, lifelong_retry=False):
    q0=math.exp(-1/45);qj=math.exp(-1/90);L=lifetime_mean(0,qj,q0)
    qa=q0 if extended_life else calibrated_adult_survival(tau,qj,L)
    u=np.random.default_rng([seed,935]).random((years,pop))
    values=core(*components.arrays(net),u,seed,tau,qj,qa,regime,0 if arm=='juvenile' else 1,adult_grant,lifelong_retry)
    keys=('late','persist','late_all','acquired','abandoned','first_target','empty_years','adult_late',
          'mean_adults','support_years','denied_years','slots_spent','slots_capacity','potential_youth_grants',
          'granted','extra_used','births','early_deaths')
    return {k:(v.tolist() if isinstance(v,np.ndarray) else float(v)) for k,v in zip(keys,values)}
