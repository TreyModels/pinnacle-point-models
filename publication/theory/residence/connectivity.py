"""Two-band independently instrumented fixed-recipe rank model. See specs/connectivity.md."""
from pathlib import Path
import argparse, itertools, json, math, time
import numpy as np
from numba import njit
from model import uniform, run
O=Path(__file__).resolve().parents[1]/'results/residence'

@njit(cache=True)
def pair(seed,sites,dwell,portability,rho,p_contact,mode,clear,years=2400,N=25,k=5,decay=.05,strength=.5):
    state=np.empty(7,np.uint64)
    for i in range(7):state[i]=np.uint64(seed)*np.uint64(11400714819323198485)+np.uint64(i+1)*np.uint64(65537)
    skill=np.ones((2,N),np.bool_);stopped=np.zeros((2,N),np.bool_);progress=np.zeros((2,N));rank=np.zeros((2,N));cost=np.zeros((2,N));fresh=np.ones((2,N),np.bool_)
    cache=np.zeros((2,sites+1,k),np.bool_);port=np.zeros(k,np.bool_)
    for j in range(k):port[j]=math.floor((j+1)*portability+1e-9)>math.floor(j*portability+1e-9)
    hist=np.zeros((years,2));stocks=np.zeros((years,2));n_ext=0;teach=0;ever_zero=False;rec=-1;lostlocal=0
    hazard=1-math.exp(-1/45)
    for y in range(years):
        site=(y//dwell)%sites
        if clear and y==years//2:skill[1,:]=False;stopped[1,:]=False;progress[1,:]=0.;fresh[1,:]=True;cost[1,:]=0.
        contact=uniform(state,6)<p_contact
        if contact and mode==2:
            for _ in range(2):
                i=int(uniform(state,6)*N);j=int(uniform(state,6)*N)
                skill[0,i],skill[1,j]=skill[1,j],skill[0,i];stopped[0,i],stopped[1,j]=stopped[1,j],stopped[0,i]
                progress[0,i],progress[1,j]=progress[1,j],progress[0,i];rank[0,i],rank[1,j]=rank[1,j],rank[0,i]
                fresh[0,i],fresh[1,j]=fresh[1,j],fresh[0,i];cost[0,i],cost[1,j]=cost[1,j],cost[0,i]
        if contact and mode==3:
            for j in range(k):
                aidx=sites if port[j] else site;both=cache[0,aidx,j] or cache[1,aidx,j]
                cache[0,aidx,j]=both;cache[1,aidx,j]=both
        own=np.zeros(2,np.int64);demand=np.zeros(2,np.int64)
        for b in range(2):
            own[b]=skill[b].sum();demand[b]=np.sum(~skill[b]&~stopped[b])
        available=3*own
        local=np.minimum(available,demand);external=np.zeros(2,np.int64)
        if contact and (mode==0 or mode==1):
            if mode==0:
                for b in range(2):
                    other=1-b
                    if own[other]>0:external[b]=min(3,max(0,available[other]-local[other]),max(0,demand[b]-local[b]))
            else:
                for b in range(2):external[b]=min(max(0,available[1-b]-local[1-b]),max(0,demand[b]-local[b]))
        for b in range(2):
            stock=0
            for j in range(k):stock+=cache[b,sites if port[j] else site,j]
            stocks[y,b]=stock/k;size=math.exp((k-strength*stock)*math.log(5));remaining=local[b]+external[b];use=False;order=np.arange(N)
            for i in range(N-1,0,-1):
                j=int(uniform(state,1)*(i+1));order[i],order[j]=order[j],order[i]
            for q in range(N):
                i=order[q]
                if skill[b,i] or stopped[b,i]:continue
                use=True
                if fresh[b,i]:rank[b,i]=min(1.,(math.floor(uniform(state,0)*size)+1)/size);fresh[b,i]=False
                mult=1.
                if remaining>0:
                    mult=2.;remaining-=1;teach+=1
                    if remaining<external[b]:n_ext+=1
                progress[b,i]+=12*mult/size;cost[b,i]+=12*k*.2
                if progress[b,i]>=rank[b,i]:skill[b,i]=True
                elif cost[b,i]>100:stopped[b,i]=True
            competent=skill[b].any()
            for j in range(k):
                aidx=sites if port[j] else site
                if competent and not cache[b,aidx,j] and uniform(state,4)<rho:cache[b,aidx,j]=True
                if cache[b,aidx,j] and not use and uniform(state,4)<decay:cache[b,aidx,j]=False
                if not port[j]:
                    for v in range(sites):
                        if v!=site and cache[b,v,j] and uniform(state,5)<decay:cache[b,v,j]=False
            hist[y,b]=skill[b].mean()
        ever_zero=ever_zero or hist[y].sum()==0;lostlocal+=(hist[y,0]==0)+(hist[y,1]==0)
        if clear and rec<0 and y>=years//2 and hist[y,1]>=.5:rec=y-years//2
        for b in range(2):
            for i in range(N):
                if uniform(state,2)<hazard:skill[b,i]=False;stopped[b,i]=False;fresh[b,i]=True;progress[b,i]=0.;cost[b,i]=0.
    return hist[-years//5:].mean(),hist[-years//5:,0].mean(),hist[-years//5:,1].mean(),not ever_zero,lostlocal,rec,stocks.mean(),teach,n_ext


def tasks(group):
    if group=='social':
        i=0
        for (sites,d),port,rho,mode,contact,clear in itertools.product([(1,1),(12,1),(12,10)],[0.,.5,1.],[.05,.5],range(4),[0.,.1,.5,1.],[False,True]):
            # All four no-contact modes are redundant; keep one explicitly.
            if contact==0 and mode!=0:continue
            for seed in range(84001,84051):yield i,dict(seed=seed,sites=sites,dwell=d,portability=port,rho=rho,p_contact=contact,mode=mode,clear=clear)
            i+=1
    else:
        for i,(initial,rich,rho,(sites,d),years) in enumerate(itertools.product([0,5],[False,True],[.05,.5],[(1,1),(12,1),(12,10)],[2400,10000])):
            for seed in range(84001,84051):yield i,dict(seed=seed,initial=initial,initial_traces=rich,rho=rho,sites=sites,dwell=d,away=0,years=years)


def main():
    arg=argparse.ArgumentParser();arg.add_argument('group');arg.add_argument('--slice',type=int,default=0);arg.add_argument('--slices',type=int,default=1);z=arg.parse_args();p=O/f'{z.group}-{z.slice}.jsonl';done=set()
    if p.exists():
        for l in p.open():
            try:r=json.loads(l);done.add((r['cell'],r['params']['seed']))
            except ValueError:pass
    with p.open('a') as out:
        for n,(i,c) in enumerate(tasks(z.group)):
            if n%z.slices!=z.slice or (i,c['seed']) in done:continue
            t=time.monotonic()
            if z.group=='social':
                v=pair(**c);r=dict(zip(['late_fraction','late_band0','late_band1','never_zero','local_zero_bandyears','recovery','mean_trace','teaching','external_teaching'],map(float,v)));r['recovered']=r['recovery']>=0
            else:r=run(c)
            out.write(json.dumps(dict(group=z.group,cell=i,params=c,result=r,status='completed',seconds=time.monotonic()-t,model='connectivity_v1' if z.group=='social' else 'rank_renewal_v1'))+'\n')
            if n%100==0:out.flush()
            if n%1000==0:print(n,flush=True)
if __name__=='__main__':main()
