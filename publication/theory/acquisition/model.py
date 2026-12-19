"""Independent E3 extension and finite learner analytical formulas."""
from math import exp, floor, log, log1p, expm1
import numpy as np
from numba import njit


def age_budget(k, A, f, W):
    """Annual spending occurs IN FULL and gives up strictly after exceeding W*20."""
    return floor(W * 20 / (A * k * .1 * (1 + f)) + 1e-11) + 1


def learner_cdf(t, S, A, m=1, policy='speed', solutions=3):
    trials = np.floor(np.asarray(t) * A * m + 1e-10)
    if policy == 'replacement':
        if S <= 1:
            return (trials > 0).astype(float)
        return -np.expm1(trials * np.log1p(-1 / S))
    if policy == 'multiple':
        b = np.clip(trials, 0, S)
        out = np.ones_like(b, dtype=float)
        for j in range(min(solutions, S)):
            out *= np.maximum(0, (S - b - j) / (S - j))
        return 1 - out
    return np.minimum(1, trials / S)


def lifetime_probability(S, H, A, m, L, policy='speed'):
    q = exp(-1 / L)
    t = np.arange(H + 1)
    cdf = learner_cdf(t, S, A, m, policy)
    inc = np.diff(cdf)
    weighted = inc * q ** t[:-1]
    return weighted.sum(), (weighted * t[1:]).sum() / max(1e-300, weighted.sum())


def _state(a, S, H, A, m, L):
    """Stationary randomly assigned teacher approximation: binomial convolution."""
    q = exp(-1 / L)
    dist = np.ones(1)
    p = 0.
    active = 0.
    for t in range(H):
        f = np.minimum(1., np.floor(A * (t + (m-1)*np.arange(t+1)) + 1e-10) / S)
        Ft = np.dot(dist, f)
        active += (1-q)*q**t*(1-Ft)
        if t:
            p += (1-q)*q**(t-1)*Ft
        if Ft > 1-1e-13:
            p += q**t
            return min(1., p), active
        if t + 1 == H:
            break
        dist = np.pad(dist*(1-a), (0, 1)) + np.pad(dist*a, (1, 0))
    dist = np.pad(dist*(1-a), (0, 1)) + np.pad(dist*a, (1, 0))
    fh = np.dot(dist, np.minimum(1., np.floor(A * (H + (m-1)*np.arange(H+1)) + 1e-10)/S))
    p += q**(H-1)*fh
    return min(1., p), active


def meanfield(S, H, A, m, L, cap):
    """Iterate the availability closure from fully taught and zero-teaching starts.

    This is an approximation, not an exact population persistence probability.
    The binomial assignments are iid conditional on fixed teaching probability.
    """
    q = exp(-1/L)
    result = []
    for initial in (1., 0.):
        a = initial
        converged = False
        for it in range(55):
            p, active = _state(a,S,H,A,m,L)
            target = min(1., cap*q*p/max(1e-300,active))
            if abs(target-a) < 1e-6:
                converged = True
                break
            a = .5*a + .5*target
        p, active = _state(a,S,H,A,m,L)
        result.extend((p, a, int(converged)))
    return result


@njit(cache=True)
def _rank(u, S, policy):
    if policy == 1 and S > 1:  # replacement geometric, inverse CDF
        return np.floor(np.log1p(-u)/np.log1p(-1/S)) + 1
    if policy == 5:  # minimum of uniformly sampled unique successful ranks
        M = min(3, int(S))
        lo = 1; hi = int(S)
        while lo < hi:
            mid = (lo+hi)//2
            surv = 1.
            for j in range(M):
                surv *= max(0., (S-mid-j)/(S-j))
            if 1.-surv >= u:
                hi = mid
            else:
                lo = mid+1
        return float(lo)
    return np.floor(u*S)+1


POLICIES = dict(speed=0, replacement=1, identify=2, eliminate=3, stages=4, multiple=5, reuse=6, feedback=7)

@njit(cache=True)
def _partial_rank(k,V):
    locked=0.
    r=k//2
    for j in range(r):
        locked=max(locked,np.floor(np.random.random()*V)+1)
    return locked + np.floor(np.random.random()*V**float(k-r))+1

@njit(cache=True)
def _simulate(k,V,A,m,f,W,N,L,cap,years,policy,reuse,empty,death,rank_u,teach_u,stage_seed):
    np.random.seed(stage_seed)
    S=V**float(k); H=int(np.floor(W*20/(A*k*.1*(1+f))+1e-11))+1
    q=np.exp(-1/L)
    newS = S
    if policy == 2:
        removed = min(k,int(np.floor(np.log(m)/np.log(V)+1e-10)))
        newS=V**float(k-removed)
    if policy == 3:
        # Each step starts with V alternatives. Remove one alternative from
        # each unresolved step in turn, while joint cardinality >= S/m.
        each=np.full(k,V); total=S
        while total > 1:
            idx=np.argmax(each)
            if each[idx]<=1: break
            candidate=total*(each[idx]-1)/each[idx]
            if candidate < S/m-1e-8: break
            total=candidate; each[idx]-=1
        newS=max(1.,float(np.rint(total)))
    if policy == 6: S=V**float(max(0,k-reuse))
    skilled=np.ones(N,np.bool_)
    if empty: skilled[:]=False
    need=np.zeros(N)
    efforts=np.zeros(N)
    ages=np.zeros(N,np.int64)
    gone=np.zeros(N,np.bool_)
    instructed=np.zeros(N,np.bool_)
    for i in range(N):
        if policy == 4:
            need[i]=0.
            for j in range(k): need[i]+=int(np.random.random()*V)+1
        elif policy == 7: need[i]=_partial_rank(k,V)
        else: need[i]=_rank(rank_u[0,i],S,policy)
    n_birth=N if empty else 0
    acq=0; aq_time=0.; abandon=0; demand=0; unmet=0; attempts=0.
    late=0.; first_zero=years+1; zero=0
    for y in range(years):
        ns=0; ls=0
        for i in range(N):
            if skilled[i]: ns+=1
            elif not gone[i]: ls+=1
        room=min(cap*ns,ls)
        demand+=ls; unmet+=ls-room
        pending=ls
        for i in range(N):
            if skilled[i] or gone[i]: continue
            taught=room>0 and teach_u[y,i] < room/pending
            pending-=1
            if taught: room-=1
            ages[i]+=1
            mult=m if taught and (policy==0 or policy==1 or policy==4 or policy==5 or policy==7) else 1.
            if taught and (policy==2 or policy==3) and not instructed[i]:
                instructed[i]=True
                # Preserve percentile of candidate-space progress and rank;
                # this is an idealized conditional-set coupling, not direct instruction costs.
                efforts[i]*=newS/S
                need[i]=max(1.,np.floor((need[i]-1)*newS/S)+1)
            efforts[i]+=A*mult; attempts+=A
            if efforts[i] >= need[i]:
                skilled[i]=True; ns+=1; acq+=1; aq_time+=ages[i]
            elif ages[i]>=H:
                gone[i]=True; abandon+=1
        if y>=years//2: late+=ns/N
        if ns==0:
            zero+=1
            if first_zero==years+1: first_zero=y+1
        for i in range(N):
            if death[y,i]>q:
                skilled[i]=False; gone[i]=False; ages[i]=0; instructed[i]=False
                efforts[i]=0; n_birth+=1
                if policy==4:
                    need[i]=0.
                    for j in range(k): need[i]+=int(np.random.random()*V)+1
                elif policy==7: need[i]=_partial_rank(k,V)
                else: need[i]=_rank(rank_u[y+1,i],S,policy)
    late /= (years-years//2)
    return (1.0 if late>=.5 and zero==0 else 0.0), late, float(first_zero), float(zero), float(acq), float(n_birth), aq_time/max(acq,1), float(abandon), float(demand), float(unmet), attempts


def simulate(c, seed):
    N=c['N']; years=c['years']; policy=c.get('policy','speed')
    def rng(stream): return np.random.default_rng([int(seed),stream])
    death=rng(1).random((years,N)); rank_u=rng(2).random((years+1,N)); teach_u=rng(3).random((years,N))
    vals=_simulate(c['k'],c['V'],c['A'],c['m'],c['f'],c['W'],N,c['L'],c['cap'],years,POLICIES[policy],c.get('reuse',0),c.get('empty',False),death,rank_u,teach_u,int(seed+3208))
    return dict(zip(('persist','late','first_zero','zero_years','acquired','births','acq_time_conditional','abandoned','teaching_demand','unmet_demand','attempts'),map(float,vals)))
