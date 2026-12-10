"""Toy calendar-ritual model v2. Predictions written BEFORE the full run:
P1 At contact 0.05, ritual raises the share of years with level>=3 held (vs plain).
P2 At contact 0.01, neither ritual nor build bonus gives level 3 in >10% of runs.
P3 Build bonus (ritual-encoded base eases the next level) raises the number of distinct lineages that
   reach level 3 only when ritual is on.
P4 Independent lineages coexist (>=2 at once) in more runs at contact 0.01-0.05 than at 0.25,
   because high contact lets one lineage sweep and overwrite the rest.
Anything else is exploratory. Time units are arbitrary 'years'; rates are invented."""
import numpy as np, json, sys, itertools
def run(S=100,B=100,Y=100000,coast=0.4,d=(0.002,5e-7,2e-6),enc_rate=0.01,build=1.0,
        h_plain=0.02,h_enc=0.0005,contact=0.05,p_plain=0.3,p_enc=0.9,shock=0.002,
        shock_w=10,ritual=True,seed=1):
    r=np.random.default_rng(seed)
    lvl=np.zeros((S,B),int); enc=np.zeros((S,B),bool); lin=-np.ones((S,B),int)
    iscoast=np.zeros(B,bool); iscoast[:int(B*coast)]=True
    nid=np.zeros(S,int); origins=np.zeros(S,int)
    l3lin=[set() for _ in range(S)]; coexist=np.zeros(S,bool); maxlin=np.zeros(S,int)
    any2=np.zeros(S); any3=np.zeros(S); ext2=np.zeros(S,int); prev=np.zeros(S,bool)
    first3=np.full(S,-1)
    for t in range(Y):
        # level 0->1 (anywhere), 1->2 (coast; new lineage), 2->3 (coast; builds on lineage)
        u=r.random((S,B)); ok=(lvl==0)&(u<d[0]); lvl[ok]=1
        u=r.random((S,B)); ok=(lvl==1)&(u<d[1])&iscoast[None,:]
        for s,b in zip(*np.where(ok)): lin[s,b]=nid[s]; nid[s]+=1; origins[s]+=1
        lvl[ok]=2
        rate=np.where(enc,d[2]*build,d[2])
        u=r.random((S,B)); ok=(lvl==2)&(u<rate)&iscoast[None,:]
        for s,b in zip(*np.where(ok)):
            l3lin[s].add(int(lin[s,b]))
            if first3[s]<0: first3[s]=t
        lvl[ok]=3
        if ritual: enc|=(lvl>=2)&(~enc)&(r.random((S,B))<enc_rate)
        h=np.where(enc,h_enc,h_plain)*(lvl>0)
        lost=r.random((S,B))<h; lvl[lost]-=1; enc[lost&(lvl<2)]=False; lin[lvl==0]=-1
        for s in np.where(r.random(S)<shock)[0]:
            a=r.integers(B); idx=(a+np.arange(shock_w))%B; lvl[s,idx]=0; enc[s,idx]=False; lin[s,idx]=-1
        for sft in (1,-1):
            nb=np.roll(lvl,sft,1); ne=np.roll(enc,sft,1); nl=np.roll(lin,sft,1)
            p=np.where(ne,p_enc,p_plain)*contact
            ok=(nb>lvl)&(r.random((S,B))<p)
            lvl[ok]=nb[ok]; lin[ok]=nl[ok]; enc[ok]=ne[ok]
        h2=(lvl>=2).any(1); any2+=h2; any3+=(lvl>=3).any(1); ext2+=(prev&~h2); prev=h2
        if t%25==0:
            for s in range(S):
                k=len(set(lin[s][lvl[s]>=2].tolist()))
                if k>maxlin[s]: maxlin[s]=k
                if k>=2: coexist[s]=True
    return dict(any2=any2.mean()/Y, any3=any3.mean()/Y, origins=origins.mean(), ext=ext2.mean(),
        reach3=float((first3>=0).mean()), lin3=float(np.mean([len(x) for x in l3lin])),
        coexist=float(coexist.mean()), maxlin=float(maxlin.mean()),
        first3=float(first3[first3>=0].mean()) if (first3>=0).any() else None)
if __name__=="__main__":
    S=int(sys.argv[1]) if len(sys.argv)>1 else 100; Y=int(sys.argv[2]) if len(sys.argv)>2 else 100000
    out=[]
    print("ritual build contact | any2 any3 origins ext reach3 lin3 coexist maxlin first3",flush=True)
    for rit,bd,c in itertools.product([False,True],[1.0,5.0],[0.01,0.05,0.25]):
        if not rit and bd>1: pass
        o=run(S=S,Y=Y,ritual=rit,build=bd,contact=c); o.update(ritual=rit,build=bd,contact=c); out.append(o)
        print(f"{int(rit)} {bd:4.1f} {c:5.2f} | {o['any2']:.2f} {o['any3']:.2f} {o['origins']:5.2f} {o['ext']:5.1f} {o['reach3']:.2f} {o['lin3']:.2f} {o['coexist']:.2f} {o['maxlin']:.2f} {o['first3']}",flush=True)
    json.dump(out,open('cal2.json','w'))
