import csv, importlib.util, random, statistics, hashlib
from pathlib import Path
src=Path(__file__).resolve().with_name('directed_chains.py')
spec=importlib.util.spec_from_file_location('directed',src); d=importlib.util.module_from_spec(spec); spec.loader.exec_module(d)
out=Path(__file__).resolve().parent
bow=d.to_mask(d.TARGETS[-1][4]); weights=[1]*len(d.PHASES)
crafts={n:d.to_mask(p) for n,c,p in d.STEPPING_STONES}
# Hypothetical precedence of completed products, not established archaeological chronology.
pre={'craft_bow_unstrung':{'craft_flake'},'craft_arrow_shaft':{'craft_shaft'},'craft_bowstring':{'craft_cordage'},'craft_adhesive':{'craft_fire'},'craft_hafted_arrow':{'craft_silcrete_bladelet','craft_adhesive','craft_arrow_shaft','craft_bowstring'}}
target_pre={'craft_bow_unstrung','craft_bowstring','craft_hafted_arrow'}
def solve(retained, ordered):
    # Exact closure for a fixed bottleneck: all affordable, eligible products can be
    # completed, and their fixed retained masks are permanently pooled.
    for b in range(bow.bit_count()+1):
        known=0; completed=set()
        while True:
            old=(known,len(completed))
            for name,req in crafts.items():
                if name not in completed and (not ordered or pre.get(name,set()) <= completed) and (req & ~known).bit_count() <= b:
                    completed.add(name); known |= retained[name]
            if (known,len(completed))==old: break
        if (not ordered or target_pre <= completed) and (bow & ~known).bit_count() <= b: return b
    raise AssertionError('unreachable')
full={n:m for n,m in crafts.items()}
base=d.bottleneck_monotone(bow,list(crafts.values()),weights)
assert base==d.bottleneck_dijkstra(bow,list(crafts.values()),weights)==solve(full,False)==3
assert bow.bit_count()==19
rng=random.Random(20261223); rows=[]
for rep in range(1000):
    # Common random numbers provide paired comparisons across transfer rates.
    u={(n,i):rng.random() for n,m in crafts.items() for i in range(len(d.PHASES)) if m>>i&1}
    for p in (0,0.25,0.5,0.75,1):
        ret={n:sum(1<<i for i in range(len(d.PHASES)) if m>>i&1 and u[n,i]<p) for n,m in crafts.items()}
        for ordered in (False,True):
            rows.append(dict(rep=rep,transfer_probability=p,ordering=int(ordered),bottleneck=solve(ret,ordered)))
with (out/'results.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
with (out/'summary.csv').open('w',newline='') as f:
    fields=['transfer_probability','ordering','n','mean','median','min','max','fraction_b_le_3','fraction_b_lt_19'];w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
    for p in (0,0.25,0.5,0.75,1):
        for order in (0,1):
            x=[r['bottleneck'] for r in rows if r['transfer_probability']==p and r['ordering']==order]
            w.writerow(dict(transfer_probability=p,ordering=order,n=len(x),mean=round(statistics.mean(x),3),median=statistics.median(x),min=min(x),max=max(x),fraction_b_le_3=sum(y<=3 for y in x)/len(x),fraction_b_lt_19=sum(y<19 for y in x)/len(x)))
print('Source SHA256:',hashlib.sha256(src.read_bytes()).hexdigest());print((out/'summary.csv').read_text())
# Independent state-space check for a small paired sample, including prerequisite cases.
import heapq
names=list(crafts); idx={n:i for i,n in enumerate(names)}
def exhaustive(ret,ordered):
    pq=[(0,0,0)]; best={0:0}
    while pq:
        cost,state,known=heapq.heappop(pq)
        if cost != best[state]: continue
        done={n for n in names if state & (1<<idx[n])}
        if (not ordered or target_pre <= done):
            final=max(cost,(bow & ~known).bit_count())
            # A direct target is an edge; queue a sentinel to preserve Dijkstra ordering.
            heapq.heappush(pq,(final,1<<len(names),0))
        for n in names:
            if n in done or (ordered and not pre.get(n,set()) <= done): continue
            s=state | (1<<idx[n]); c=max(cost,(crafts[n] & ~known).bit_count())
            if c < best.get(s,100): best[s]=c; heapq.heappush(pq,(c,s,known | ret[n]))
        if pq and pq[0][1] == 1<<len(names): return pq[0][0]
    raise AssertionError
check_rng=random.Random(17)
for j in range(20):
    ret={n:sum(1<<i for i in range(len(d.PHASES)) if m>>i&1 and check_rng.random()<0.5) for n,m in crafts.items()}
    for ordered in (False,True): assert solve(ret,ordered)==exhaustive(ret,ordered)
print('Independent state-space checks passed: 40')
