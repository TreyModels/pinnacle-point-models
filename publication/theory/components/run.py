"""Deterministic resumable paper-B experiment runner. python run.py [workers]"""
from __future__ import annotations
import os,json,pathlib,time,itertools,multiprocessing as mp,sys,subprocess
from model import *
OUT=pathlib.Path(__file__).resolve().parent.parent/'results'/'components'


def configurations():
    rules=[('legacy','positive',False,False),('positive_exact','positive',False,True),('eligible_paybudget','all',False,True),('eligible_fixedbudget','all',True,True),('ineligible','none',False,True)]
    for r,e,f,x in rules:
        for b in REWARDS:
            yield {'family':'reward','rule':r,'variant':'none','reward':b,'exact':x,'choice':'minrank','net':graph('none',b,e,f),'seeds':[41001,41050]}
    for variant,ch,(rule,b,e,f) in itertools.product(('none','shared','disjoint','inaccessible'),CHOICES,[('zero',0.,'positive',False),('positive_reward',.5,'positive',False),('fixed_access',0.,'all',True)]):
        yield dict(family='structure',rule=rule,variant=variant,reward=b,choice=ch,exact=True,net=graph(variant,b,e,f),seeds=[42001,42050])
    for r,b,e,f,x in [('legacy_tiny',.00001,'positive',False,False),('exact_tiny',.00001,'positive',False,True),('zero_fixed',0.,'all',True,True)]:
        yield dict(family='confirmation',rule=r,variant='none',reward=b,choice='minrank',exact=x,net=graph('none',b,e,f),seeds=[44001,44100])
    for v,ch in itertools.product(('shared','disjoint'),('minrank','rate')):
        yield dict(family='confirmation',rule='zero',variant=v,reward=0.,choice=ch,exact=True,net=graph(v,0.),seeds=[44001,44100])
    for i,net in enumerate(random_network()):
        yield dict(family='network',rule='holdout' if i>=28 else 'training',variant=i,reward=0.,choice='minrank',exact=True,net=net,seeds=[45001,45030])


def worker(item):
    ci,conf,seed=item; start=time.monotonic()
    res=simulate(conf['net'],seed,choice=conf['choice'],exact=conf['exact'])
    return dict(cell=ci,seed=seed,status='complete',elapsed_seconds=time.monotonic()-start,**res)


def main(n=2):
    OUT.mkdir(parents=True,exist_ok=True)
    configs=list(configurations()); reg=OUT/'registry.json'; raw=OUT/'worlds.jsonl'
    rev=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    record=dict(spec='publication/theory/components/spec.md', model='publication/theory/components/model.py',code_revision=rev,years=1000,population=25,configs=configs)
    if reg.exists():
        saved=json.loads(reg.read_text()); assert saved['configs']==configs,'configuration changed; use a new output directory'
    else: reg.write_text(json.dumps(record,indent=2))
    done={(x['cell'],x['seed']) for l in raw.read_text().splitlines() if (x:=json.loads(l))['status']=='complete'} if raw.exists() else set()
    tasks=[(i,c,s) for i,c in enumerate(configs) for s in range(c['seeds'][0],c['seeds'][1]+1) if (i,s) not in done]
    print(f'{len(configs)} cells, {len(tasks)} incomplete worlds',flush=True)
    with raw.open('a') as f, mp.Pool(n) as p:
        for j,row in enumerate(p.imap_unordered(worker,tasks,chunksize=8),1):
            f.write(json.dumps(row,separators=(',',':'))+'\n')
            if j%200==0: f.flush();print(f'complete {j}/{len(tasks)}',flush=True)
    print('complete',flush=True)

if __name__=='__main__': main(int(sys.argv[1]) if len(sys.argv)>1 else 2)
