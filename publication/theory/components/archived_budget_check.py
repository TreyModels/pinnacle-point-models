"""Post-primary targeted archival-source confirmation of the overshoot hypothesis.
After B outcomes: original E3b on matched seeds 46001–46050, five-step bow, no other products,
b=0 and b=1e-5, m=2 and all native parameters. This verifies a discontinuity at one
very small positive payoff, not the exact limiting behavior or economic threshold.
"""
from pathlib import Path
import sys,multiprocessing as mp,json,time
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'models'/'parts'))
import e3b
OUT=Path(__file__).resolve().parent.parent/'results'/'components'/'archive_budget_worlds.jsonl'
def run(x):
    b,seed=x; now=time.monotonic();r=e3b.run(arm='teach',m=2,seed=seed,net=e3b.make_network(5,0,b))
    return dict(reward=b,seed=seed,status='complete',elapsed_seconds=time.monotonic()-now,**r)
if __name__=='__main__':
    done={(x['reward'],x['seed']) for l in OUT.read_text().splitlines() if (x:=json.loads(l))} if OUT.exists() else set()
    tasks=[(b,s) for b in (0.,.00001) for s in range(46001,46051) if (b,s) not in done]
    with OUT.open('a') as f,mp.Pool(2) as p:
        for x in p.imap_unordered(run,tasks): f.write(json.dumps(x)+'\n');f.flush()
