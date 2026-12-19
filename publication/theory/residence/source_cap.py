from pathlib import Path
import sys,json,itertools,time,multiprocessing as mp
P=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(P.parents[1]/'models/opaque'))
import e3c
O=P/'results/residence/source_cap.jsonl'

def one(t):
    start=time.monotonic(); r=e3c.run(ratchet=True,years=5000,m=2.,**t)
    return dict(params=t,result={k:v for k,v in r.items() if k!='kh_dec'},seconds=time.monotonic()-start,status='completed')
if __name__=='__main__':
    tasks=[dict(Kmax=cap,s=s,seed=seed) for cap,s in [(k,.8) for k in [10,20,40,80,160]]+[(10,.5),(40,.5)] for seed in range(85001,85021)]
    done={json.dumps(json.loads(l)['params'],sort_keys=True) for l in O.open()} if O.exists() else set()
    tasks=[t for t in tasks if json.dumps(t,sort_keys=True) not in done]
    with O.open('a') as fh,mp.Pool(2) as pool:
        for i,r in enumerate(pool.imap_unordered(one,tasks,1)):
            fh.write(json.dumps(r)+'\n');fh.flush()
            if i%20==0:print(i,len(tasks),flush=True)
