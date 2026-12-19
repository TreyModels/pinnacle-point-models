"""Create fixed design and run one phase with checkpointing.

python run.py design; python run.py screen; python analyze.py train;
python run.py holdout; python run.py focal; python run.py policies; python run.py reuse.
"""
import itertools,json,sys,time,hashlib
from pathlib import Path
import numpy as np
from model import simulate, age_budget, lifetime_probability
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent/'results'/'acquisition'; OUT.mkdir(exist_ok=True,parents=True)
DEFAULT=dict(V=5,A=12,m=1,f=1,W=5,N=25,L=45,cap=3,years=500,policy='speed',reuse=0,empty=False)
VALUES=dict(k=list(range(1,13)),V=[2,3,5,8,10],m=[1,2,5,10,25,50,100,250,500,1000],A=[3,6,12,24,48],f=[0,1,4],W=[1,2,5,10,20],N=[10,25,50,100,250],L=[15,30,45,60,90],cap=[1,3,6,12])

def space(n,seed):
    r=np.random.default_rng(seed)
    pars={k:np.array(v)[(r.permutation(n)*len(v)//n)] for k,v in VALUES.items()}
    rows=[]
    for i in range(n):
        c=DEFAULT|{k:int(v[i]) for k,v in pars.items()}
        if i < n//2:
            H=age_budget(c['k'],c['A'],c['f'],c['W']);S=c['V']**c['k']
            # Boundary sampling from opportunity scale; no outcome observed.
            m=S/max(1,c['A']*min(H,c['L']))*10**r.uniform(-.7,.7)
            c['m']=min(1000,max(1,float(m)))
        rows.append(c)
    return rows

def design():
    out={}
    out['screen']=space(160,412399);out['holdout']=space(80,412400)
    rows=[]
    for V,k in itertools.product([3,5], range(3,8)):
        c=DEFAULT|dict(V=V,k=k,years=1000);S=V**k;H=age_budget(k,12,1,5)
        # exact all-taught equilibrium .5 threshold by deterministic binary search
        lo,hi=0.,5.
        for _ in range(40):
            mid=(lo+hi)/2
            if lifetime_probability(S,H,12,10**mid,45)[0]>=.5:hi=mid
            else:lo=mid
        bound=10**hi
        for mult in [.5,1,2]:rows.append(c|dict(m=max(1,bound*mult),bound=bound,ratio=mult))
    out['focal']=rows
    r=np.random.default_rng(412401);rows=[]
    for i in range(24):
        c=DEFAULT|dict(k=int(r.integers(3,9)),V=int(r.choice([2,5,8])),m=int(r.choice([1,5,25,125])),cap=int(r.choice([1,3,12])),W=int(r.choice([2,5,10])),L=int(r.choice([20,45,70])))
        for pol in ['speed','replacement','identify','eliminate','stages','multiple']:
            rows.append(c|{'policy':pol,'scenario':i})
    out['policies']=rows
    rows=[]
    for r_,dk,w,cap in itertools.product([1,2,3],[3,4],[2,5],[1,12]):
        c=DEFAULT|dict(k=r_+dk,W=w,cap=cap,years=500,scenario=f'{r_}-{dk}-{w}-{cap}')
        rows.extend([c|dict(policy='speed',m=5**r_),c|dict(policy='reuse',reuse=r_)])
    out['reuse']=rows
    for phase,cells in out.items():
        for i,c in enumerate(cells):c['cell']=i
    (OUT/'design.json').write_text(json.dumps(out,indent=2))
    print({k:len(v) for k,v in out.items()})

def main(phase):
    if phase=='design':return design()
    d=json.loads((OUT/'design.json').read_text());d=d[phase]
    start,count={'screen':(210000,24),'holdout':(220000,24),'focal':(230000,100),'policies':(240000,50),'reuse':(250000,50)}[phase]
    file=OUT/(phase+'.jsonl');done=set()
    if file.exists():
        for line in file.open():
            try:
                x=json.loads(line);done.add((x['cell'],x['seed']))
            except ValueError:raise RuntimeError('partial checkpoint: repair before resume')
    begin=time.monotonic()
    with file.open('a',buffering=1) as f:
        for c in d:
            for seed in range(start,start+count):
                if (c['cell'],seed) in done:continue
                t=time.monotonic();result=simulate(c,seed)
                f.write(json.dumps(dict(phase=phase,cell=c['cell'],seed=seed,seconds=round(time.monotonic()-t,6),config=c,result=result,version='1.0'))+'\n')
            if c['cell']%10==0: print(phase,c['cell'],round(time.monotonic()-begin,1),flush=True)
    print(phase,'completed',len(d)*count,round(time.monotonic()-begin,1),flush=True)

if __name__=='__main__':main(sys.argv[1])
