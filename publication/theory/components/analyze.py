"""Tables, test-set errors, component and cue figures. Run after run.py and cues.py."""
from pathlib import Path
import json,math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from model import graph_metrics,CHOICES
OUT=Path(__file__).resolve().parent.parent/'results'/'components'
COL=['#0072B2','#D55E00','#009E73','#CC79A7','#E69F00','#444444']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none','savefig.dpi':300})

def wilson(p,n):
 z=1.95996398454;den=1+z*z/n;c=(p+z*z/(2*n))/den;r=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
 return max(0,c-r),min(1,c+r)

def save(fig,name):
 for ext in ('svg','pdf','png'):fig.savefig(OUT/(name+'.'+ext),bbox_inches='tight');
 plt.close(fig)

def fit(train,test,cols):
 def X(d): return np.column_stack([np.ones(len(d))]+[d[c].to_numpy(float) for c in cols])
 b=np.linalg.lstsq(X(train),train.late.to_numpy(float),rcond=None)[0];p=np.clip(X(test)@b,0,1);y=test.late.to_numpy(float)
 return b,p,float(np.sqrt(np.mean((p-y)**2))),float(np.mean(np.abs(p-y))),float(np.mean(p-y))

def boot_diff(a,b,seed=725):
 a,b=a.sort_values('seed'),b.sort_values('seed');assert a.seed.tolist()==b.seed.tolist();v=a.late.to_numpy()-b.late.to_numpy();idx=np.random.default_rng(seed).integers(0,len(v),(10000,len(v)))
 return v.mean(),*np.quantile(v[idx].mean(1),[.025,.975])

def main():
 registry=json.loads((OUT/'registry.json').read_text());cfg=registry['configs'];raw=pd.read_json(OUT/'worlds.jsonl',lines=True)
 meta=pd.DataFrame([{k:v for k,v in d.items() if k not in ('net','seeds')}|graph_metrics(d['net']) for d in cfg])
 stats=raw.groupby('cell').agg(n=('seed','count'),late=('late','mean'),persist=('persist','mean'),repertoire=('repertoire','mean'),first_target=('first_target','median'),empty_years=('empty_years','mean'));d=meta.join(stats);d.insert(0,'cell',d.index)
 d[['lo','hi']]=pd.DataFrame([wilson(p,n) for p,n in zip(d.persist,d.n)],index=d.index); d.to_csv(OUT/'summary.csv',index=False)
 a=d[d.family=='network'];train=a[a.rule=='training'];test=a[a.rule=='holdout'];ps=[];err=[]
 for name,cols in [('nominal',['nominal']),('overlap',['overlap']),('entry',['entry']),('additive',['nominal','overlap','entry','degree']),('bottleneck',['bottleneck']),('bottleneck_plus',['bottleneck','degree','entry'])]:
  b,p,rmse,mae,bias=fit(train,test,cols);err.append(dict(model=name,features=cols,coef=b.tolist(),rmse=rmse,mae=mae,bias=bias));ps.extend(dict(cell=int(c),model=name,observed=float(y),predicted=float(z)) for c,y,z in zip(test.cell,test.late,p))
 pd.DataFrame(ps).to_csv(OUT/'network_heldout_predictions.csv',index=False);pd.DataFrame(err).to_csv(OUT/'network_heldout_metrics.csv',index=False)
 print(pd.DataFrame(err)[['model','rmse','mae','bias']].round(3).to_string(index=False))
 conf=d[d.family=='confirmation'];lookup={(r.rule,r.variant,r.choice):int(r.cell) for r in conf.itertuples()}; contrasts=[]
 for A,B in [(('legacy_tiny','none','minrank'),('exact_tiny','none','minrank')),(('zero_fixed','none','minrank'),('exact_tiny','none','minrank')),(('zero','shared','minrank'),('zero','disjoint','minrank')),(('zero','shared','rate'),('zero','disjoint','rate'))]:
  x,lo,hi=boot_diff(raw[raw.cell==lookup[A]],raw[raw.cell==lookup[B]]);contrasts.append(dict(a=A,b=B,delta=x,lo=lo,hi=hi))
 pd.DataFrame(contrasts).to_csv(OUT/'paired_confirmation.csv',index=False);print(pd.DataFrame(contrasts).to_string(index=False))
 fig,axs=plt.subplots(1,3,figsize=(12.3,3.6),layout='constrained');reward=d[d.family=='reward']
 for i,(rule,lab) in enumerate([('legacy','Legacy annual overshoot'),('positive_exact','Positive-pay eligibility, strict cap'),('eligible_paybudget','Independent eligibility, strict cap'),('eligible_fixedbudget','Independent eligibility, fixed budget'),('ineligible','Ineligible components')]):
  q=reward[reward.rule==rule];axs[0].plot(q.reward,q.late,marker=['o','s','^','D','v'][i],ms=4,lw=1.6,color=COL[i],label=lab)
 axs[0].set_xscale('symlog',linthresh=1e-5);axs[0].set(xticks=[0,1e-5,1e-3,1e-1,10],xticklabels=['0','10⁻⁵','10⁻³','10⁻¹','10'],xlabel='Standalone component reward',ylabel='Mean late target prevalence',title='A  Budget and eligibility',ylim=(-.04,1.05));axs[0].legend(fontsize=7,loc='center left',bbox_to_anchor=(.04,.45),frameon=False)
 q=d[(d.family=='structure') & (d.rule=='zero')];xx=np.arange(len(CHOICES));w=.19
 for i,v in enumerate(('none','shared','disjoint','inaccessible')):
  z=q[q.variant==v].set_index('choice').loc[list(CHOICES)];axs[1].bar(xx+(i-1.5)*w,z.persist,w,color=COL[i],label=v);axs[1].errorbar(xx+(i-1.5)*w,z.persist,yerr=[np.maximum(0,z.persist-z.lo),np.maximum(0,z.hi-z.persist)],fmt='none',capsize=1.8,ecolor='#333333',lw=.65)
 axs[1].set(xticks=xx,xticklabels=['min rank','random','net return','return/time','softmin','social'],ylabel='Retention probability',title='B  Matched product repertoires',ylim=(-.04,1.12));axs[1].tick_params(axis='x',rotation=30);axs[1].legend(fontsize=7,loc='upper center',bbox_to_anchor=(.5,-.32),ncol=2,frameon=False)
 for rule,c,marker in [('training',COL[0],'o'),('holdout',COL[1],'s')]:
  q=a[a.rule==rule];axs[2].scatter(q.bottleneck,q.late,label=rule,color=c,marker=marker,alpha=.8)
 b,_,rmse,*_=fit(train,test,['bottleneck']);k=np.linspace(min(a.bottleneck),max(a.bottleneck),100);axs[2].plot(k,np.clip(b[0]+b[1]*k,0,1),'--',color='#555555',label=f'Training fit; test RMSE {rmse:.2f}')
 axs[2].set(xlabel='Minimax hidden operations along an entry path',ylabel='Mean late target prevalence',title='C  Structural accessibility',ylim=(-.04,1.05));axs[2].legend(fontsize=7,frameon=False);save(fig,'component_figure')
 # Explicit cue summaries, treating hard-support exhaustion as failure at finite budget.
 c=pd.read_json(OUT/'cue_worlds.jsonl',lines=True)
 if (OUT/'cue_extension_worlds.jsonl').exists(): c=pd.concat([c,pd.read_json(OUT/'cue_extension_worlds.jsonl',lines=True)],ignore_index=True)
 rows=[]
 for key,g in c.groupby('config',sort=False):
  for policy in ('hard','mixed','bayes','uniform'):
   rank=np.array([x[policy] if x[policy] is not None else np.inf for x in g.ranks])
   eff=np.where(np.isfinite(rank),rank,g.support.to_numpy())
   for B in [10,25,100,250]:
    ok=rank<=B
    rows.append(dict(config=key,policy=policy,budget=B,n=len(g),acquisition=float(ok.mean()),expenditure=float(np.minimum(eff,B).mean()),entropy=float(g.entropy.mean()),posterior_expected_rank=float(g.expected_rank.mean())))
 cs=pd.DataFrame(rows);cs.to_csv(OUT/'cue_summary.csv',index=False)
 fig,axs=plt.subplots(1,3,figsize=(11.8,3.3),layout='constrained');labs={'hard':'Hard adherence','mixed':'Mixed search','bayes':'Calibrated rank','uniform':'Uniform search'}
 for i,policy in enumerate(labs):
  q=cs[(cs.policy==policy)&(cs.budget==25)&cs.config.str.startswith('named_q')].copy();q['accuracy']=q.config.str.replace('named_q','').astype(float);q=q.sort_values('accuracy');axs[0].plot(q.accuracy,q.acquisition,'o-',label=labs[policy],color=COL[i],ms=4)
 axs[0].set(xlabel='Probability named setting is correct',ylabel='Acquisition within 25 candidates',title='A  Two named settings',ylim=(-.05,1.05));axs[0].legend(fontsize=7,frameon=False)
 for i,key in enumerate(('exact2_q0.5','subset4_q0.5','exact2_q0.8','subset4_q0.8','exact2_q1.0','subset4_q1.0')):
  q=cs[(cs.config==key)&(cs.budget==25)&(cs.policy=='bayes')].iloc[0];axs[1].scatter(q.entropy,q.posterior_expected_rank,marker='s' if key.startswith('subset') else 'o',color=COL[i//2],s=50,label=('Four pairs' if key.startswith('subset') else 'Two names')+' q='+key.split('_q')[1])
 axs[1].set(xlabel='Mean posterior entropy (bits)',ylabel='Expected search rank',title='B  Equal nominal four-bit cue');axs[1].legend(fontsize=7,frameon=False)
 keys=['none','conflict','conflict_equal','place_only','conflict_misleading'] if 'conflict_misleading' in set(cs.config) else ['none','conflict','conflict_equal','place_only','eliminate'];xx=np.arange(len(keys));w=.2
 for i,policy in enumerate(labs):
  q=cs[(cs.budget==100)&(cs.policy==policy)].set_index('config').loc[keys];axs[2].bar(xx+(i-1.5)*w,q.acquisition,w,color=COL[i],label=labs[policy])
 axs[2].set(xticks=xx,xticklabels=['none','conflict\n(.8/.2)','conflict\n(.8/.8)','place\nonly','conflict\n(.8/.05)' if 'conflict_misleading' in keys else 'eliminate'],ylabel='Acquisition within 100 candidates',title='C  Conflicting information',ylim=(-.04,1.05));axs[2].tick_params(axis='x',rotation=20);save(fig,'cue_figure')
 print(cs[(cs.budget==25)&(cs.config.str.startswith('named_q'))].pivot(index='config',columns='policy',values='acquisition').round(3).to_string());print(cs[(cs.budget==25)&(cs.policy=='bayes')][['config','entropy','posterior_expected_rank','acquisition']].round(3).to_string(index=False))
if __name__=='__main__': main()
