"""Agent-based component learning variant, independent from the archived E3b implementation."""
from __future__ import annotations
import heapq
import numpy as np
from numba import njit

REWARDS = (0., .00001, .0001, .001, .01, .025, .05, .1, .25, .5, 1., 2., 5., 10.)
CHOICES = ('minrank','random','net','rate','softmin','social')

def graph(variant='shared', reward=0., eligibility='positive', fixed_budget=False):
    """Target is cord+shaft+stave+assembly. Disjoint products are exact-copy scaffolds."""
    base = [2,1,1,1,2]; names=['cord','shaft','stave','point','adhesive']; reqs=[[] for _ in base]; pp=[False]*len(base)
    nodes = [('bow',[0,1,2]),('net',[0]),('snare',[0,2]),('spear',[1,3,4])]
    if variant == 'none': nodes=nodes[:1]
    elif variant=='disjoint':
        n0=len(base); base += base.copy(); names += ['other_'+n for n in names]; reqs += [[] for _ in range(n0)]; pp += [False]*n0
        nodes = [nodes[0]] + [(n,[c+n0 for c in rr]) for n,rr in nodes[1:]]
    for name,rr in nodes:
        names.append(name); base.append(1); reqs.append(rr); pp.append(True)
    net = dict(names=names, base=base, reqs=reqs, prod=pp, target=names.index('bow'))
    pay=[20. if p else reward for p in pp]
    eligible=[p or eligibility=='all' or (eligibility=='positive' and reward>0) for p in pp]
    if variant=='inaccessible':
        for p in range(net['target']+1,len(names)): eligible[p]=False
    initial=[True]*len(names)
    if variant=='inaccessible':
        for p in range(net['target']+1,len(names)): initial[p]=False
    active_components={j for i,r in enumerate(reqs) if pp[i] for j in r}
    for i in range(len(names)):
        if not pp[i] and i not in active_components:
            eligible[i]=False; initial[i]=False
    budgets=[100. if fixed_budget and not pr else 5*p for p,pr in zip(pay,pp)]
    net.update(pay=pay,eligible=eligible,budgets=budgets,initial=initial)
    return net

@njit(cache=True)
def missing_steps(held, j, base, req):
    s=base[j]
    for c in range(len(base)):
        if req[j,c] and (held & (1<<c))==0:
            s+=base[c]
    return s

@njit(cache=True)
def choose(held, quitmask, n, elig, base, req, pay, cost, counts, choice, pop, V, A, m):
    best=-1; score=-1e300; best_rank=0.
    for j in range(n):
        if not elig[j] or ((held|quitmask)&(1<<j)):
            continue
        rank=V**missing_steps(held,j,base,req)
        teach=m if counts[j]>0 else 1.
        need=(rank+1.)/(2.*teach)
        val = 0.
        if choice==0:
            val=-rank+1e-9*pay[j]
        elif choice==1:
            val=np.random.random()
        elif choice==2:
            val=45.*pay[j]-need*cost[j]
        elif choice==3:
            val=pay[j]/(need/A)
        elif choice==4:
            val=-np.log(rank)-np.log(-np.log(max(np.random.random(),1e-14)))
        else:
            val=-np.log(rank)+2.*(counts[j]/pop)
        if val>score:
            score=val; best=j; best_rank=rank
    return best, best_rank

@njit(cache=True)
def run_core(base, req, gives, elig, pay, budget, initial, prod, target, choice, exact, deaths, seed,
             m=2., V=5., A=12., cap=3, f=1., c_step=.1, shock_year=-1, shock_mask=0, shock_component=-1):
    np.random.seed(seed)
    years,N=deaths.shape; n=len(base)
    cost=np.empty(n)
    for j in range(n):
        steps=base[j]
        for c in range(n):
            if req[j,c]: steps+=base[c]
        cost[j]=steps*c_step*(1+f)
    mask=0
    for j in range(n):
        if initial[j]: mask|=(1<<j)
    held=np.full(N,mask,np.int64); gone=np.zeros(N,np.int64)
    tgt=np.full(N,-1,np.int64); need=np.zeros(N); effort=np.zeros(N); spent=np.zeros(N)
    counts=np.zeros(n,np.int64)
    late=np.zeros(n); acquired=np.zeros(n,np.int64); abandoned=np.zeros(n,np.int64)
    first_target=-1; alive=True; empty_years=0
    born=np.zeros(N,np.bool_)
    after_target=-1; after_component=-1
    for y in range(years):
        if y==shock_year:
            for i in range(N):
                held[i]&=~shock_mask; gone[i]=0; tgt[i]=-1; effort[i]=0.;spent[i]=0.;need[i]=0.
        counts[:]=0
        for i in range(N):
            for j in range(n):
                counts[j]+=bool(held[i]&(1<<j))
        avail=cap*counts.copy(); order=np.random.permutation(N)
        # Randomly order learners. Slots based on holders at start of year; new skills can be taught next year.
        for ii in range(N):
            i=order[ii]; left=A
            for _ in range(8):
                if left<1e-9: break
                if tgt[i]<0:
                    j,rank=choose(held[i],gone[i],n,elig,base,req,pay,cost,counts,choice,N,V,A,m)
                    if j<0: break
                    tgt[i]=j; effort[i]=0.; spent[i]=0.
                    need[i]=1.+np.floor(np.random.random()*rank)
                j=tgt[i]
                mult=1.
                if avail[j]>0:
                    avail[j]-=1; mult=m
                remaining=left
                if exact: remaining=min(remaining,max(0.,(budget[j]-spent[i])/cost[j]))
                needed=max(0.,need[i]-effort[i])/mult
                used=min(remaining,needed)
                effort[i]+=used*mult; spent[i]+=used*cost[j]; left-=used
                if needed<=remaining+1e-10:
                    new = gives[j] & ~held[i]
                    for q in range(n):
                        if new&(1<<q): acquired[q]+=1
                    held[i]|=gives[j]; tgt[i]=-1
                    if (new&(1<<target)) and born[i] and first_target<0: first_target=y
                elif (exact and spent[i]>=budget[j]-1e-10) or (not exact and spent[i]>budget[j]+1e-10):
                    gone[i]|=(1<<j); tgt[i]=-1; abandoned[j]+=1
                    if not exact: left=0.
                else: break
        # Observe before death, as in legacy simulation.
        ctarget=0
        for i in range(N):
            if held[i]&(1<<target): ctarget+=1
        if ctarget==0: alive=False; empty_years+=1
        if y>=shock_year and shock_year>=0:
            if ctarget>0 and after_target<0: after_target=y-shock_year
            if shock_component>=0 and after_component<0:
                for i in range(N):
                    if held[i]&(1<<shock_component): after_component=y-shock_year;break
        if y>=years//2:
            for j in range(n):
                for i in range(N): late[j]+=bool(held[i]&(1<<j))
        for i in range(N):
            if deaths[y,i]:
                held[i]=0; gone[i]=0; tgt[i]=-1; effort[i]=0.; spent[i]=0.; need[i]=0.; born[i]=True
    late/=N*(years-years//2)
    return float(late[target]), bool(alive and late[target]>=.5), late, acquired, abandoned, first_target, empty_years, after_target, after_component


def arrays(net):
    base=np.array(net['base'],np.int64); n=len(base); req=np.zeros((n,n),np.bool_); gives=np.zeros(n,np.int64)
    for j,rr in enumerate(net['reqs']):
        gives[j]=1<<j
        for c in rr: req[j,c]=True; gives[j]|=1<<c
    return base,req,gives,np.array(net['eligible']),np.array(net['pay']),np.array(net['budgets']),np.array(net['initial']),np.array(net['prod']),net['target']


def simulate(net, seed, choice='minrank', exact=True, years=1000, pop=25, m=2., shock_year=-1, shock_mask=0, shock_component=-1):
    rng=np.random.default_rng([seed,935]); deaths=rng.random((years,pop)) < -np.expm1(-1./45.)
    late,persist,late_all,acquired,abandoned,first,empty,rec_target,rec_comp=run_core(*arrays(net),CHOICES.index(choice),exact,deaths,seed,m,shock_year=shock_year,shock_mask=shock_mask,shock_component=shock_component)
    return dict(late=float(late),persist=bool(persist),late_all=late_all.tolist(), acquired=acquired.tolist(), abandoned=abandoned.tolist(),first_target=int(first),empty_years=int(empty),recovery_target=int(rec_target),recovery_component=int(rec_comp), repertoire=float(sum(x for x,pr in zip(late_all,net['prod']) if pr)))


def graph_metrics(net):
    """Exact minimax path from empty learner to target; lower bound ignoring economics and learning limits."""
    base,req,gives,elig,*_=arrays(net); n=len(base); target=net['target']
    target_set=set(net['reqs'][target]); nom=int(base[target]+sum(base[c] for c in target_set))
    best={0:(0,0.)}; queue=[(0,0.,0)]
    bn=None; sumrank=None
    while queue:
        bottleneck,total,state=heapq.heappop(queue)
        if best[state]!=(bottleneck,total): continue
        if state&(1<<target): bn=bottleneck;sumrank=total;break
        for j in range(n):
            if not elig[j] or state&(1<<j):continue
            h=int(base[j]+sum(base[c] for c in net['reqs'][j] if not state&(1<<c)))
            ns=state|int(gives[j]);key=max(bottleneck,h),total+(5.**h+1.)/2.
            if ns not in best or key<best[ns]:best[ns]=key;heapq.heappush(queue,(*key,ns))
    others=[set(net['reqs'][j]) for j,p in enumerate(net['prod']) if p and j!=target]
    return dict(nominal=nom,bottleneck=bn if bn is not None else nom+1,rank_sum=sumrank,overlap=sum(len(r&target_set) for r in others),entry=sum(e for j,e in enumerate(elig) if not net['prod'][j]),degree=len(others))


def random_network(seed=43000,count=40):
    rng=np.random.default_rng(seed)
    for z in range(count):
        nc=int(rng.integers(3,8)); npd=int(rng.integers(1,6)); overlap=float(rng.uniform()); ep=float(rng.uniform())
        base=rng.integers(1,3,size=nc).tolist()+[1]*npd; r0=rng.choice(nc,size=int(rng.integers(3,min(6,nc)+1)),replace=False).tolist()
        reqs=[[] for _ in range(nc)]+[r0]
        for _ in range(npd-1):
            rr=[j for j in range(nc) if rng.random() < (overlap if j in r0 else 1-overlap)]
            reqs.append(rr or [int(rng.integers(nc))])
        product=[False]*nc+[True]*npd; pay=[0.]*nc+[20.]*npd
        elig=(rng.random(nc)<ep).tolist()+[True]*npd; budgets=[100.]*len(base)
        yield dict(names=[f'c{x}' for x in range(nc)]+[f'p{x}' for x in range(npd)],base=base,reqs=reqs,prod=product,target=nc,pay=pay,eligible=elig,budgets=budgets,initial=[True]*len(base))
