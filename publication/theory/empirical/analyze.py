"""Exact monotone accessibility analysis of Paige & Perreault's archived CSV."""
import csv
import itertools
import random
import statistics as st
import sys
from pathlib import Path
from collections import defaultdict

OUT = Path(__file__).resolve().parent
SOURCE = Path(sys.argv[1])
rows = list(csv.DictReader(SOURCE.open(encoding="latin1", newline="")))
cols = [k for k in rows[0] if k.startswith("PU.")]
assert len(cols) == 32
assert all(r[k] in ("0", "1") for r in rows for k in cols)
def mask(r):
    return sum(int(r[k]) << i for i,k in enumerate(cols))
def region(r):
    lat, lon = float(r["Latitude"]), float(r["Longitude"])
    if r["Site name"] == "Hawaiian adze reconstruction": return "Oceania"
    if lon < -35: return "Americas"
    if lon > 110: return "Oceania"
    if lat < 35 and -20 <= lon < 32 or lat < 25 and 32 <= lon < 55: return "Africa"
    return "western Eurasia"
arch = [r for r in rows if r["Arch"] == "1"]
masks = [mask(r) for r in arch]
ages = [float(r["Mean_Age"]) for r in arch]
bounds = [(float(r["Early_Age"]),float(r["Late_Age"])) for r in arch]
assert all(l<=m<=u for (l,u),m in zip(bounds,ages))
regions = [region(r) for r in arch]
baseline = 0
for r in rows:
    if r["Arch"] == "0": baseline |= mask(r)
old = [m for m,a in zip(masks,ages) if a>=1800]
oldowan = sum(1<<k for k in range(len(cols)) if sum(bool(m&(1<<k)) for m in old)>=.8*len(old))
starts = {"empty":0,"baseline":baseline,"oldowan":oldowan}
pools = {"global":None,"regional":None,"regional100":100,"regional500":500}
def reachable(target,pool,start,cap):
    known=start
    while True:
        prev=known
        for option in pool:
            if (option&~known).bit_count()<=cap: known |= option
        if known==prev: return (target&~known).bit_count()<=cap
def bottleneck(target,pool,start):
    lo,hi=0,(target&~start).bit_count()
    while lo<hi:
        mid=(lo+hi)//2
        if reachable(target,pool,start,mid): hi=mid
        else: lo=mid+1
    return lo
def score(ms,ts,pool_name,start):
    window=pools[pool_name]
    return [bottleneck(m,[mj for j,mj in enumerate(ms) if i!=j and ts[j]>ts[i] and (pool_name=="global" or regions[i]==regions[j]) and (window is None or ts[j]-ts[i]<=window)],start) for i,m in enumerate(ms)]
def curveball(ms,rng):
    ms=ms.copy()
    for _ in range(20*len(ms)):
        i,j=rng.sample(range(len(ms)),2)
        a,b=ms[i]&~ms[j],ms[j]&~ms[i]
        if not a or not b: continue
        both=ms[i]&ms[j]
        union=a|b
        bits=[1<<k for k in range(len(cols)) if union&(1<<k)]
        selected=sum(rng.sample(bits,a.bit_count()))
        ms[i]=both|selected
        ms[j]=both|(union^selected)
    assert [m.bit_count() for m in ms]==[m.bit_count() for m in masks]
    assert all(sum(bool(m&(1<<k)) for m in ms)==sum(bool(m&(1<<k)) for m in masks) for k in range(len(cols)))
    return ms
def shuffle(ts,keys,rng):
    groups=defaultdict(list)
    for i,key in enumerate(keys): groups[key].append(i)
    result=ts.copy()
    for idx in groups.values():
        vals=[ts[i] for i in idx]; rng.shuffle(vals)
        for i,v in zip(idx,vals): result[i]=v
    return result
def quant(values,q):
    s=sorted(values); k=(len(s)-1)*q
    return s[int(k)]+(k-int(k))*(s[min(int(k)+1,len(s)-1)]-s[int(k)])
def metrics(bs,ms,ts,start,assembly):
    idx=[i for i,t in enumerate(ts) if t<=600]
    direct=[(ms[i]&~start).bit_count()+assembly for i in idx]
    v=[bs[i]+assembly for i in idx]
    return st.mean(v), st.mean((d-b)/d if d else 0 for d,b in zip(direct,v)), max(v),st.mean(b<=6 for b in v)
def writer(name,header,records):
    with (OUT/name).open("w",newline="") as f:
        w=csv.writer(f); w.writerow(header); w.writerows(records)
def main():
    rng=random.Random(20261219)
    date_draws=[[rng.uniform(l,u) for l,u in bounds] for _ in range(200)]
    cb=[curveball(masks,rng) for _ in range(500)]
    time_globals=[shuffle(ages,[0]*len(ages),rng) for _ in range(500)]
    time_regions=[shuffle(ages,regions,rng) for _ in range(500)]
    time_counts={pool:[shuffle(ages,[(regions[i] if pool!="global" else "",m.bit_count()) for i,m in enumerate(masks)],rng) for _ in range(500)] for pool in ("global","regional")}
    seq=[]; summaries=[]; nullrows=[]
    for start_name,pool in itertools.product(starts,pools):
        start=starts[start_name]
        observed=score(masks,ages,pool,start)
        draws=list(zip(*(score(masks,t,pool,start) for t in date_draws)))
        nulls={"curveball":[(score(m,ages,pool,start),m,ages) for m in cb]}
        for label,ts in [("temporal",time_globals if pool=="global" else time_regions),("count_temporal",time_counts["global" if pool=="global" else "regional"])]:
            nulls[label]=[(score(masks,t,pool,start),masks,t) for t in ts]
        for assembly in (0,1):
            obs=metrics(observed,masks,ages,start,assembly)
            for i,r in enumerate(arch):
                v=[b+assembly for b in draws[i]]
                seq.append([i,r["Site name"],regions[i],ages[i],masks[i].bit_count(),start_name,pool,assembly,observed[i]+assembly,st.mean(v),quant(v,.05),quant(v,.95),(masks[i]&~start).bit_count()+assembly])
            for label,items in nulls.items():
                vals=[metrics(b,m,t,start,assembly) for b,m,t in items]
                for j,v in enumerate(vals): nullrows.append([start_name,pool,assembly,label,j,*v])
                x,y=zip(*[(v[0],v[1]) for v in vals])
                summaries.append([start_name,pool,assembly,start.bit_count(),*obs,label,st.mean(x),quant(x,.05),quant(x,.95),(1+sum(v<=obs[0] for v in x))/501,st.mean(y),quant(y,.05),quant(y,.95),(1+sum(v>=obs[1] for v in y))/501])
        print(start_name,pool,flush=True)
    writer("sequences.csv",["id","site","region","age_ka","raw_pu","start","pool","assembly","b_mid","b_mean","b_q05","b_q95","direct"],seq)
    writer("null_draws.csv",["start","pool","assembly","null","rep","mean_b","gain_fraction","max_b","fraction_le6"],nullrows)
    writer("summary.csv",["start","pool","assembly","mastered","mean_b","gain_fraction","max_b","fraction_le6","null","null_mean_b","null_b_q05","null_b_q95","p_lower_b","null_gain","null_gain_q05","null_gain_q95","p_upper_gain"],summaries)
if __name__=="__main__": main()
