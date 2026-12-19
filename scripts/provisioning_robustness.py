"""Fresh weather and exposure threshold checks for P1–P4 tide/food models."""
from pathlib import Path
import itertools,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'models/provisioning'))
import prov,fish,trap,castnet
with (ROOT/'results/robustness/provisioning.jsonl').open('w') as f:
    for seed,threshold in itertools.product((201,202),(-.9,-.6)):
        for name,fn,params in [('shell',prov.run,{}),('fish',fish.run,dict(F=4.)),('trap',trap.run,dict(F=4.)),('net',castnet.run,dict(N=1.5))]:
            out=fn(seed=seed,thr=threshold,d=1.,s=1.5,years=6,**params)
            f.write(json.dumps(dict(task=dict(seed=seed,thr=threshold,model=name,years=6,d=1.,s=1.5,**params),result=out))+'\n');f.flush()
