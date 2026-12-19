"""Fixed paired design extension; resumable and one CPU by default."""
import json,pathlib,sys,time,concurrent.futures as cf
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2];sys.path.insert(0,str(ROOT/'models/niche'));import p21
out=P/'recovery_new.jsonl'
def taskgen():
    for seed in range(81001,81051):
        for arm,q in [('trace',0),('trace',.1),('trace',.2),('trace',.35),('trace',1),('baseline',1)]:
            yield dict(seed=seed,arm=arm,q_name=q,M=16384,L=3,G_meet=1.,slots='priced',q_point=.5,mark_noise=0.,trace_life=1000.)
def run(kw):
    tick=time.monotonic()
    try:return dict(task=kw,result=p21.summarize(p21.run(**kw)),status='completed',seconds=time.monotonic()-tick,model_revision='aeba8c43',classification='prospective follow-up')
    except Exception as e:return dict(task=kw,status='error',error=repr(e),seconds=time.monotonic()-tick)
if __name__=='__main__':
    done={json.dumps(x['task'],sort_keys=True) for x in map(json.loads,out.open()) if x['status']=='completed'} if out.exists() else set()
    tasks=[t for t in taskgen() if json.dumps(t,sort_keys=True) not in done]
    with cf.ProcessPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv)>1 else 1) as pool,out.open('a') as f:
        for i,x in enumerate(pool.map(run,tasks)):
            f.write(json.dumps(x)+'\n');f.flush()
            if i%10==0:print(i+1,x['seconds'],flush=True)
