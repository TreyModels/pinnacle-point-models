"""Small paired pilots for the documented P7–P16 open audit items."""
import itertools, json, multiprocessing as mp, os, sys, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT/'models/prophet')
sys.path.insert(0,str(Path.cwd()))
import prophet, medium


def tasks():
    for seed in range(220,226):
        for noise,payoff in itertools.product((.003,.01,.03,.1),('typed','earned')):
            yield dict(tag='standing',seed=seed,noise=noise,payoff=payoff,secret=True,lore=True,lam=1.,delta=.02,f0=.05,s='3.0',Y=1500)
        for s,scale in itertools.product(('1.5','3.0','4.5'),(.1,1.)):
            yield dict(tag='returns',seed=seed,s=s,discovery_scale=scale,payoff='earned',secret=True,lore=True,lam=1.,f0=.15,Y=1500)
        for exposure,refound,coast in ((False,True,0.),(True,True,0.),(True,False,0.),(True,False,.5)):
            for arm in ('inland','no_calendar','calendar'):
                yield dict(tag='shock',seed=seed,s='3.0',Y=1500,residence=True,payoff='earnedcal',q_shore=.1,a_in=.25,secret=True,lore=True,lam=1.,delta=.02,f0=.05,shock_R=250,shock_D=100,shock_cut=.5,noshore=arm=='inland',possible=arm=='calendar',exposure_gate=exposure,refound=refound,coast_shock=coast)
        # Separate shoreline opportunity from fission and shared-food shock. A positive exposure floor is a proxy for exploratory visits.
        for exposure,floor,refound,coast in ((False,0.,False,0.),(False,0.,False,.5),(True,.02,False,0.),(True,.02,False,.5),(True,.10,False,0.),(True,.10,False,.5)):
            for arm in ('no_calendar','calendar'):
                yield dict(tag='shock_followup',seed=seed,s='3.0',Y=1500,residence=True,payoff='earnedcal',q_shore=.1,a_in=.25,secret=True,lore=True,lam=1.,delta=.02,f0=.05,shock_R=250,shock_D=100,shock_cut=.5,noshore=False,possible=arm=='calendar',exposure_gate=exposure,exposure_floor=floor,refound=refound,coast_shock=coast)
        for noise in (.003,.01,.03,.1):
            yield dict(tag='medium',seed=seed,noise=noise,rung='3',d=1.,s=3.,Y=1500)


def run(t):
    args=dict(t); tag=args.pop('tag'); start=time.monotonic()
    try:
        r=(medium.run if tag=='medium' else prophet.run)(**args)
        return dict(task=t,result=r,seconds=round(time.monotonic()-start,2))
    except Exception as exc: return dict(task=t,error=repr(exc))

if __name__=='__main__':
    out=ROOT/'results/robustness/prophet.jsonl'
    done={json.dumps(x['task'],sort_keys=True) for line in out.read_text().splitlines() if 'result' in (x:=json.loads(line))} if out.exists() else set()
    pending=[t for t in tasks() if json.dumps(t,sort_keys=True) not in done]
    print(len(pending),'pending',flush=True)
    with out.open('a') as f, mp.Pool(int(sys.argv[1])) as p:
        for i,row in enumerate(p.imap_unordered(run,pending,chunksize=1),1):
            f.write(json.dumps(row)+'\n'); f.flush()
            if i%10==0 or 'error' in row: print(i,row.get('error',''),flush=True)
