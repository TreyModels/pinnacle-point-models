import json,time
from pathlib import Path
import pandas as pd
import numpy as np
from model import run
from run import tasks
from analyze import OUT,save_rows
p=OUT/'confirmation.jsonl';done={(r['cell'],r['params']['seed']) for r in map(json.loads,p.open())} if p.exists() else set()
configs={t['cell']:dict(t['params']) for t in tasks('screen') if t['cell']%5==0}
with p.open('a') as f:
 for i,c in sorted(configs.items()):
  for seed in range(87001,87101):
   if (i,seed) in done:continue
   v=c|dict(seed=seed);start=time.monotonic();r=run(v);f.write(json.dumps(dict(cell=i,group='confirmation',params=v,result=r,seconds=time.monotonic()-start,status='completed',model='rank_renewal_v2'))+'\n')
  f.flush()
r=list(map(json.loads,p.open())); y={i:np.mean([x['result']['retain'] for x in r if x['cell']==i]) for i in configs};ds=pd.read_csv(OUT/'heldout_predictions.csv');a=[]
for m,g in ds.groupby('model'):
 q=g.predicted.to_numpy();z=np.array([y[x] for x in g.cell]);a.append(dict(model=m,cell_rmse=np.sqrt(np.mean((q-z)**2)),world_brier=np.mean(z*(1-q)**2+(1-z)*q*q),bias=np.mean(q-z),logloss=-np.mean(z*np.log(np.clip(q,1e-7,1-1e-7))+(1-z)*np.log(np.clip(1-q,1e-7,1-1e-7)))))
save_rows(a,OUT/'confirmation_metrics.csv');save_rows([dict(cell=i,retain=v,n=100) for i,v in y.items()],OUT/'confirmation_cells.csv');print(a)
