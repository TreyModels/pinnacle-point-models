from pathlib import Path
import sys, csv, importlib
import numpy as np
p=Path(__file__).resolve().parents[2]/'inputs'
sys.path.insert(0,str(p))
import shift as original
src=(p/'shift.py').read_text()
src=src.replace('bonus = A if bonus_on<=age[i]<bonus_on+10 else 0.0','bonus = A if bonus_on<=age[i]<bonus_on+10 and (regime==0 or age[i]>=tau or support[i]) else 0.0')
# Store component choice, eliminated values, reward counts and sums for each learner.
src=src.replace('scores=np.zeros(4)','choice=np.zeros((N,4),np.int64)\n    eliminated=np.zeros((N,4,5),np.int64)\n    counts=np.zeros((N,4,5),np.int64)\n    rewards=np.zeros((N,4,5),np.float64)\n    scores=np.zeros(4)')
start=src.index('            for _ in range(max_attempt_iters):')
end=src.index('        # Exact per-adult slot conservation checks',start)
block='''            # One assigned target per specialist, state persists across years.
            if tgt[i] < 0:
                j=choose_module(held[i],gone[i],assigned[i],M,arch)
                if j < 0: continue
                tgt[i]=j
                effort[i]=0.0
                spent[i]=0.0
                for c in range(4):
                    choice[i,c]=int(np.random.random()*5)
                    for a in range(5):
                        eliminated[i,c,a]=0
                        counts[i,c,a]=0
                        rewards[i,c,a]=0.0
            j=tgt[i]
            teacher_found=False
            for zz in range(N):
                teacher=order[zz]
                if teacher!=i and remaining[teacher]>0 and (held[teacher] & (1<<j))!=0:
                    remaining[teacher]-=1
                    used_teaching+=1
                    teacher_found=True
                    break
            # Copy exactly one actual component, possibly incorrectly.
            if MODE==2 and teacher_found:
                c=int(np.random.random()*4)
                if np.random.random()<0.8: choice[i,c]=0
                else: choice[i,c]=int(np.random.random()*5)
            mult=2.0 if teacher_found and MODE!=2 else 1.0
            allowed=min(left,max(0.0,(budget-spent[i])/cost)+bonus)
            sub=min(allowed,bonus)
            bonus-=sub
            spent[i]+=(allowed-sub)*cost
            effort[i]+=allowed*mult
            # Fully specified joint configurations require 10 effort units.
            while effort[i]>=10.0:
                effort[i]-=10.0
                if MODE==1:
                    for c in range(4):
                        if np.random.random()<0.25:
                            choice[i,c]=int(np.random.random()*5)
                        else:
                            best=-1.0
                            nbest=0
                            for a in range(5):
                                # Optimistic initialization forces untried actions to be explored.
                                value=1.0 if counts[i,c,a]==0 else rewards[i,c,a]/counts[i,c,a]
                                if value>best:
                                    best=value
                                    nbest=1
                                    choice[i,c]=a
                                elif value==best:
                                    nbest+=1
                                    if np.random.random()<1.0/nbest: choice[i,c]=a
                        a=choice[i,c]
                        counts[i,c,a]+=1
                        if a==0: rewards[i,c,a]+=1.0
                wrong=0
                selected=-1
                for c in range(4):
                    if choice[i,c]!=0:
                        wrong+=1
                        if np.random.random()<1.0/wrong: selected=c
                if wrong==0:
                    held[i] |= 1<<j
                    acquired_total+=1.0
                    tgt[i]=-1
                    break
                if MODE!=1:
                    eliminated[i,selected,choice[i,selected]]=1
                    n=0
                    for a in range(5):
                        if eliminated[i,selected,a]==0:
                            n+=1
                            if np.random.random()<1.0/n: choice[i,selected]=a
            if tgt[i]>=0 and spent[i]>=budget-1e-10 and bonus<=1e-10:
                gone[i]|=1<<j
                tgt[i]=-1
                abandoned_total+=1.0
                retry[i,j]=y+RETRY_COOLDOWN

'''
for name,mode in [('feedback',0),('bandit',1),('copy_process',2)]:
 out=src[:start]+block.replace('MODE',str(mode))+src[end:]
 Path(name+'.py').write_text(out)
mods={k:importlib.import_module(k) for k in ['feedback','bandit','copy_process']}
mods['baseline']=importlib.import_module('baseline')
qa=original.calibrated_adult_survival(10,original.QJ_REF,original.TARGET_LIFETIME)
endargs=(0,0,0.,0.,0.,0.)
with open('runs.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['seed','engine','regime','start','available','adult_available','continuity','adult_continuity','late','adult_late'])
 for seed in range(2315000,2315100):
  u=np.random.default_rng([seed,935]).random((1000,40))
  for engine,m in mods.items():
   for regime in (0,1):
    for start in (-10,0,10):
     v=m.core(6,4,2,u,seed,10,m.QJ_REF,qa,regime,10,start,*endargs)
     w.writerow([seed,engine,regime,start,*v[[1,3,5,7,9,11]]])
  if seed%10==9: print('seed',seed,flush=True);f.flush()
