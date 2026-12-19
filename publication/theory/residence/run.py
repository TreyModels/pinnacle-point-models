"""Deterministic, resumable independent simulation grids."""
import argparse, itertools, json, time, os
from pathlib import Path
import numpy as np
from model import run, trace_control, trace_period
P=Path(__file__).resolve().parents[1]; O=P/'results/residence'; O.mkdir(exist_ok=True,parents=True)

def cell(label,i,params,seeds):
    for seed in seeds: yield dict(group=label,cell=i,params={**params,'seed':seed})

def horizon(d,a=0,n=2,cycles=12):
    cyc=d+a if a>0 else n*d
    return max(cyc*cycles,((2400+cyc-1)//cyc)*cyc)

def tasks(group):
    seeds=range(82001,82051);i=0
    if group=='screen':
        rng=np.random.default_rng(31470)
        vals=[[1,2,3,5,10,20,40,80],[1,2,4,8,12,24],[0,.01,.025,.05,.10,.25,.50],[0,.01,.05,.10,.25,.50,1],[0,.25,.50,.65,.80],[0,.25,.50,.75,1],[10,25,50,100],[1,2,3,5]]
        rows=np.array([rng.permutation(180) for _ in vals]).T
        for i,row in enumerate(rows):
            d,n,de,rho,s,p,N,m=[v[min(len(v)-1,int(x*len(v)/180))] for v,x in zip(vals,row)]
            n=int(n);d=int(d);cyc=n*d;y=max(2000,8*cyc);y=((y+cyc-1)//cyc)*cyc
            yield from cell(group,i,dict(sites=n,dwell=d,away=0,years=y,decay=de,rho=rho,strength=s,portability=p,N=N,m=m),range(81001,81026) if i%5 else range(83001,83051))
    elif group=='focal':
        for d,a,de,rho in itertools.product([1,2,3,5,10,20,40,80],[1,5,20,80],[.05,.25],[.05,.5]):
            yield from cell(group,i,dict(sites=2,dwell=d,away=a,years=horizon(d,a),decay=de,rho=rho),seeds);i+=1
    elif group=='rotate':
        for d,de,rho in itertools.product([1,2,3,5,10,20,40,80],[.05,.25],[.05,.5]):
            yield from cell(group,i,dict(sites=12,dwell=d,away=0,years=horizon(d,n=12),decay=de,rho=rho),seeds);i+=1
    elif group=='controls':
        for de,rho in itertools.product([.05,.25],[.05,.5]):
            for d,n,a,extra in [(1,1,0,{}),(10,1,0,{}),(1,12,0,{}),(10,12,0,{}),*[(d,12,0,{'portability':p}) for d,p in itertools.product([1,10],[.25,.5,.75,1])], *[(d,12,0,x) for d,x in itertools.product([1,10],[{'strength':0},{'staged':True},{'decay':0},{'rho':1},{'renewal_after':0,'initial_traces':True},{'automatic':True},{'automatic':True,'rho':1},{'protect':False}])],*[(d,2,a,{'irregular':True}) for d,a in [(2,5),(10,20),(40,80)]],*[(d,2,a,{}) for d,a in [(2,5),(10,20),(40,80)]]]:
                y=horizon(d,a,n);yield from cell(group,i,dict(sites=n,dwell=d,away=a,years=y,decay=de,rho=rho,**{})|extra,seeds);i+=1
    elif group=='nested_residence':
        # Independent test of the original result in accumulating model, matching duration/absence separately.
        for d,a,de,rho in itertools.product([1,5,10,20,40],[1,20,80],[.05,.25],[.05,.5]):
            yield from cell(group,i,dict(sites=2,dwell=d,away=a,years=horizon(d,a),decay=de,rho=rho,nested=True,initial=1,k=1,cap=20),seeds);i+=1
        for d,n,de,rho in itertools.product([1,10],[1,12],[.05,.25],[.05,.5]):
            yield from cell(group,i,dict(sites=n,dwell=d,away=0,years=2400,decay=de,rho=rho,nested=True,initial=1,k=1,cap=20),seeds);i+=1
    elif group=='ceilings':
        for cap,y,(m,s) in itertools.product([10,20,40,80,160],[2000,5000,10000,20000],[(2,0),(2,.5),(2,.8),(3,.65)]):
            yield from cell(group,i,dict(sites=1,dwell=1,away=0,years=y,nested=True,initial=1,k=1,cap=cap,m=m,strength=s),seeds);i+=1
        for cap,y,initial,staged in itertools.product([20,80,160],[5000,20000],[1,4],[False,True]):
            yield from cell(group,i,dict(sites=1,dwell=1,away=0,years=y,nested=True,initial=initial,k=1,cap=cap,m=2,strength=.5,staged=staged),seeds);i+=1
    elif group=='diagnostic':
        for d,n,rho,de in itertools.product([1,10],[12],[.05,.5],[.05,.25]):
            yield from cell(group,i,dict(sites=n,dwell=d,away=0,years=2400,decay=de,rho=rho,nested=True,k=1,cap=20,initial=1),[82001]);i+=1

def occupancy():
    f=O/'occupancy.jsonl'
    rng=np.random.default_rng(31471); cases=[]
    for i in range(60):
        d=int(rng.choice([1,2,3,5,10,20,40,80]));a=int(rng.choice([0,1,5,20,80,960]));g=float(rng.choice([0,.01,.05,.1,.25,.5,1]));dec=float(rng.choice([0,.01,.025,.05,.1,.25,.5]));u0=float(rng.random());u1=float(rng.random());cases.append((d,a,g,dec,u0,u1))
    with f.open('w') as out:
        for i,(d,a,g,de,u0,u1) in enumerate(cases):
            c=1000; pred=trace_period(d,a,g,de,u0,u1,c); t=time.monotonic();obs=trace_control(d,a,g,de,u0,u1,200,c,80000+i);out.write(json.dumps(dict(cell=i,dwell=d,away=a,rho=g,decay=de,u0=u0,u1=u1,cycles=c,paths=200,seed=80000+i,pred=list(pred),observed=list(obs),seconds=time.monotonic()-t))+'\n');out.flush()

def main():
    p=argparse.ArgumentParser();p.add_argument('groups',nargs='+');p.add_argument('--slice',type=int,default=0);p.add_argument('--slices',type=int,default=1);args=p.parse_args()
    for group in args.groups:
        if group=='occupancy':occupancy();continue
        out=O/f'{group}-{args.slice}.jsonl'; todo=[t for n,t in enumerate(tasks(group)) if n%args.slices==args.slice]
        done=set()
        if out.exists():
            for line in out.open():
                try:r=json.loads(line); done.add((r['cell'],r['params']['seed'])) if 'result' in r else None
                except ValueError:pass
        start=time.monotonic();print(group,args.slice,len(todo),'already',len(done),flush=True)
        with out.open('a') as f:
            for i,t in enumerate(todo):
                if (t['cell'],t['params']['seed']) in done:continue
                before=time.monotonic()
                r=run(t['params'],diagnostic=group=='diagnostic')
                f.write(json.dumps({**t,'result':r,'seconds':time.monotonic()-before,'status':'completed','model':'rank_renewal_v1'})+'\n')
                if i%50==0:f.flush()
                if i%500==0:print(group,i,len(todo),round(time.monotonic()-start,1),flush=True)
        print('complete',group,args.slice,round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':main()
