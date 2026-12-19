import importlib.util, pathlib, json, sys, subprocess, math, time
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parents[2]
# Separate subprocesses avoid E3/E3b modules of the same name shadowing each other.
targets=[('models/opaque/mc_e3.py','results/e3/e3_worlds.jsonl',dict(tag='main',arm='teach',k=4,m=3,f=1,seed=1)),
('models/parts/mc_e3b.py','results/e3b/e3b_worlds.jsonl',dict(tag='main',kb=5,n=3,b=0,m=2,f=1,seed=1)),
('models/opaque/mc_e3c.py','results/e3c/e3c_worlds.jsonl',dict(tag='main',m=2,s=.5,seed=1)),
('models/opaque/mc_place_capture.py','results/place_capture/raw.jsonl',dict(itinerary='12 decade',s=.5,p_make=.5,decay=.05)),
('models/niche/mc_p21.py','results/p21/p21_worlds.jsonl',dict(kind='break',arm='trace',L=3,M=1024,G_meet=1,slots='priced',seed=1)),
('models/niche/mc_p21b.py','results/p21b/p21b_worlds.jsonl',dict(kind='p21b',arm='trace',M=1024,q_name=.1,mark_noise=0,q_point=.5,seed=1))]
runner="""import sys, pathlib, json
p=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(p.parent))
m=__import__(p.stem)
f=getattr(m,'one',getattr(m,'worker',None))
print(json.dumps(f(json.loads(sys.argv[2]))))
"""
def eq(a,b):
    if isinstance(a,dict) and isinstance(b,dict):return all(k=='secs' or k in b and eq(v,b[k]) for k,v in a.items()) and set(a)-{'secs'}==set(b)-{'secs'}
    if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(eq(x,y) for x,y in zip(a,b))
    if isinstance(a,float) and isinstance(b,(int,float)):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9) or (math.isnan(a) and math.isnan(b))
    return a==b
out=[]
for drv,path,selector in targets:
    def match(r):t=r.get('t',r.get('task'));return all(t.get(k)==v for k,v in selector.items())
    a=next((json.loads(l) for l in (ROOT/path).open() if match(json.loads(l))),None)
    if a is None:out.append(dict(driver=drv,status='selector not found',selector=selector));continue
    t=a.get('t',a.get('task'));start=time.monotonic()
    got=subprocess.run([sys.executable,'-c',runner,str(ROOT/drv),json.dumps(t)],capture_output=True,text=True,timeout=120)
    if got.returncode:out.append(dict(driver=drv,status='failed',task=t,error=got.stderr,seconds=time.monotonic()-start));continue
    b=json.loads(got.stdout.strip().splitlines()[-1]);out.append(dict(driver=drv,task=t,status='identical' if eq(a,b) else 'different',seconds=time.monotonic()-start,archived=a,rerun=b))
(P/'replays.json').write_text(json.dumps(out,indent=2))
for o in out:print(o['driver'],o['status'],o.get('error','')[:300])
