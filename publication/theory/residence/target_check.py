from model import run
import itertools,json,time
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'results/residence/target-check.jsonl';done=set()
if p.exists():
 for l in p.open():
  r=json.loads(l);done.add((r['cell'],r['params']['seed']))
with p.open('a') as out:
 for i,(cap,y,t) in enumerate(itertools.product([20,80,160],[5000,20000],[False,True])):
  for seed in range(86001,86051):
   if (i,seed) in done:continue
   c=dict(seed=seed,years=y,sites=1,away=0,dwell=1,strength=.8,cap=cap,nested=True,k=1,initial=1,target_rule=t);start=time.monotonic();r=run(c);out.write(json.dumps(dict(group='target',cell=i,params=c,result=r,seconds=time.monotonic()-start,status='completed',model='rank_renewal_v2'))+'\n')
  out.flush()
