"""Post-primary additional starting-condition and component-loss worlds."""
from pathlib import Path
import itertools,json,multiprocessing as mp,time
from model import graph,simulate
OUT=Path(__file__).resolve().parent.parent/'results'/'components'/'extension_worlds.jsonl'

def tasks():
    for v,choice,start in itertools.product(('none','shared','disjoint','inaccessible'),('minrank','random'),('empty','established')):
        net=graph(v)
        if start=='empty':net['initial']=[False]*len(net['initial'])
        for s in range(47001,47101): yield dict(family='start',variant=v,choice=choice,start=start,seed=s),net,{} if start=='established' else {'shock_year':-1}
    for elig,shock in itertools.product(('positive','all'),('none','cord','adhesive')):
        net=graph('shared',0.,elig,elig=='all'); mask=0; comp=-1
        if shock!='none':
            comp=net['names'].index(shock);mask=(1<<comp)
            for j,r in enumerate(net['reqs']):
                if comp in r:mask|=(1<<j)
        for s in range(48001,48101):yield dict(family='loss',elig=elig,shock=shock,seed=s,choice='minrank'),net,dict(shock_year=500,shock_mask=mask,shock_component=comp)

def work(task):
    cfg,net,kw=task;t=time.monotonic();r=simulate(net,cfg['seed'],cfg['choice'],**kw)
    return dict(task=cfg,status='complete',seconds=time.monotonic()-t,**r)
if __name__=='__main__':
    done={json.dumps(json.loads(l)['task'],sort_keys=True) for l in OUT.read_text().splitlines()} if OUT.exists() else set()
    with OUT.open('a') as f,mp.Pool(2) as p:
        for x in p.imap_unordered(work,[t for t in tasks() if json.dumps(t[0],sort_keys=True) not in done],chunksize=8):f.write(json.dumps(x)+'\n');f.flush()
