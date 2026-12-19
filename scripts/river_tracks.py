"""Rerun the original ecology contexts with correlation fully crossed and zero innovation."""
import itertools, json, multiprocessing as mp, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/'models/river_coast'))
import rc

def jobs():
    for seed in range(201,209):
        for regime,corr,way in itertools.product(('river','coast'),(.1,.9),('rigid','predictive')):
            yield dict(seed=seed,regime=regime,flood_corr=corr,way=way)
        for regime,inv,ladder in itertools.product(('river','coast'),(0.,.02),(False,True)):
            yield dict(seed=seed,regime=regime,inv=inv,ladder=ladder)

def one(t):
    k=dict(t); regime=k['regime']; config=dict(c_riv=.4) if regime=='river' else dict(c_low=.05,g_freq=.5,G=5)
    if 'way' in k:
        way=k.pop('way'); culture=dict(m=3.3,s=0.,inv=.25,eff=.961,cue_cost=.3) if way=='rigid' else dict(m=2.,s=.4,inv=1.,eff=.894,cue_cost=.5)
        r=rc.run(**k,**config,**culture,years=1200,rule='prestige',crash=0.,track=True,flood_sd=.3,dry_start=400,dry_len=300,dry_loss=.8,dry_food=.5)
    else:
        r=rc.run(**k,**config,years=6000,rule='prestige',crash=0.,track=True,flood_sd=.3,flood_corr=.9 if regime=='river' else .1,m=2.,s=0.,start_level=4,eff=.961 if regime=='river' else .894,cue_cost=.3 if regime=='river' else .5)
    return dict(task=t,result=r)

if __name__=='__main__':
    out=ROOT/'results/robustness/river_tracked.jsonl'; done={json.dumps(x['task'],sort_keys=True) for l in out.read_text().splitlines() if (x:=json.loads(l))} if out.exists() else set()
    todo=[t for t in jobs() if json.dumps(t,sort_keys=True) not in done]
    with out.open('a') as f, mp.Pool(int(sys.argv[1])) as p:
        for i,o in enumerate(p.imap_unordered(one,todo),1):
            f.write(json.dumps(o)+'\n'); f.flush()
            if i%16==0: print(i,flush=True)
