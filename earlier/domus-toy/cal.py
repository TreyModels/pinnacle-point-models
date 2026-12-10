import numpy as np, sys
def run(S=40,B=100,Y=20000,coast=0.4,d=(0.002,2e-6,1e-5),enc_rate=0.01,
        h_plain=0.02,h_enc=0.0005,contact=0.05,p_plain=0.3,p_enc=0.9,shock=0.002,
        shock_w=10,ritual=True,seed=1):
    r=np.random.default_rng(seed)
    lvl=np.zeros((S,B),int); enc=np.zeros((S,B),bool); lin=-np.ones((S,B),int)
    iscoast=np.zeros(B,bool); iscoast[:int(B*coast)]=True
    nextid=np.zeros(S,int)            # next lineage id per run
    first2=np.full(S,-1); first3=np.full(S,-1); origins=np.zeros(S,int)
    anyyrs=np.zeros(S); ext2=np.zeros(S,int); prev=np.zeros(S,bool)
    l3yrs=np.zeros(S); sim=np.arange(S)
    for t in range(Y):
        # discovery
        for L in range(3):
            u=r.random((S,B))
            ok=(lvl==L)&(u<d[L])
            if L>=1: ok&=iscoast[None,:]
            if L==0:
                ids=np.where(ok)
                for s,b in zip(*ids): lin[s,b]=nextid[s]; nextid[s]+=1
            if L==1:
                for s,b in zip(*np.where(ok)):
                    lin[s,b]=nextid[s]; nextid[s]+=1; origins[s]+=1
                    if first2[s]<0: first2[s]=t
            lvl[ok]=L+1 if L!=2 else lvl[ok]
            if L==2:
                lvl[ok]=3
                for s in np.unique(np.where(ok)[0]):
                    if first3[s]<0: first3[s]=t
        # encoding (ritual)
        if ritual:
            e=(lvl>=2)&(~enc)&(r.random((S,B))<enc_rate); enc|=e
        # loss: drop one level, lineage lost at 0
        h=np.where(enc,h_enc,h_plain)*(lvl>0)
        lost=r.random((S,B))<h
        lvl[lost]-=1; enc[lost&(lvl<2)]=False
        lin[lvl==0]=-1
        # shocks: wipe a contiguous block
        sh=np.where(r.random(S)<shock)[0]
        for s in sh:
            a=r.integers(B); idx=(a+np.arange(shock_w))%B
            lvl[s,idx]=0; enc[s,idx]=False; lin[s,idx]=-1
        # contact: ring neighbor, copy higher level
        for sft in (1,-1):
            nb=np.roll(lvl,sft,axis=1); nenc=np.roll(enc,sft,axis=1); nlin=np.roll(lin,sft,axis=1)
            p=np.where(nenc,p_enc,p_plain)*contact
            ok=(nb>lvl)&(r.random((S,B))<p)
            lvl[ok]=nb[ok]; lin[ok]=nlin[ok]; enc[ok]=nenc[ok]
        has2=(lvl>=2).any(1)
        anyyrs+=has2; l3yrs+=(lvl>=3).any(1)
        ext2+=(prev&~has2); prev=has2
    alive=[len(set(lin[s][lvl[s]>=2])) for s in range(S)]
    return dict(any2=anyyrs.mean()/Y, any3=l3yrs.mean()/Y, origins=origins.mean(),
        extinctions=ext2.mean(), lin_alive=np.mean(alive), frac2=(lvl>=2).mean(),
        first2=np.mean(first2[first2>=0]) if (first2>=0).any() else np.nan,
        first3=np.mean(first3[first3>=0]) if (first3>=0).any() else np.nan,
        reached3=(first3>=0).mean())
if __name__=="__main__":
    rows=[("plain (no ritual)",dict(ritual=False)),("ritual",dict(ritual=True)),
          ("ritual, no contact",dict(contact=0.0)),("ritual, 5x contact",dict(contact=0.25)),
          ("ritual, 5x shocks",dict(shock=0.01)),("plain, 5x contact",dict(ritual=False,contact=0.25))]
    print(f"{'config':22} any2  any3  origins ext  linAlive frac2 first2 first3 reach3")
    for n,k in rows:
        o=run(S=60,Y=20000,**k)
        print(f"{n:22} {o['any2']:.2f}  {o['any3']:.2f}  {o['origins']:6.1f} {o['extinctions']:5.1f} {o['lin_alive']:6.2f} {o['frac2']:.2f} {o['first2']:6.0f} {o['first3']:6.0f} {o['reached3']:.2f}")
