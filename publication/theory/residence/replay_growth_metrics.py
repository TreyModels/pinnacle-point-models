"""Post-primary metric supplement, exact same F schedules and seeds; compare recorded results."""
from pathlib import Path
import argparse,json,time
from model import run
P=Path(__file__).resolve().parents[1]/'results/residence'
p=argparse.ArgumentParser();p.add_argument('slice',type=int);v=p.parse_args().slice
old=P/f'ceilings-{v}.jsonl';out=P/f'ceiling_metrics-{v}.jsonl';done={(r['cell'],r['seed']) for r in map(json.loads,out.open())} if out.exists() else set()
with out.open('a') as f:
 for line in old.open():
  x=json.loads(line);c=x['params'];key=(x['cell'],c['seed'])
  if key in done:continue
  r=run(c);assert all((r[k]==vv or r[k] is None and vv is None) for k,vv in x['result'].items()),key
  f.write(json.dumps(dict(cell=key[0],seed=key[1],kept100=r['kept100'],first_majority=r['first_majority'],exact_replay=True))+'\n');
  if c['seed']%10==0:f.flush()
