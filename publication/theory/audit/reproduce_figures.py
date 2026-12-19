import json, math
from pathlib import Path
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
ROOT=Path(__file__).resolve().parents[3]/'results'; OUT=Path(__file__).parent/'reproduced_figures'; OUT.mkdir(exist_ok=True)
import csv
figure_rows=[]
def row(fig, series, x, n, y, low='', high='', **kwargs):
 figure_rows.append(dict(figure=fig,series=series,x=x,n=n,y=y,lo=low,hi=high,**kwargs))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.labelsize':10,'axes.titlesize':11,'legend.fontsize':9,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':False,'figure.dpi':150,'savefig.dpi':300,'axes.edgecolor':'#444444','xtick.color':'#333333','ytick.color':'#333333','figure.facecolor':'white'})
colors=['#126e78','#3565a0','#bd6732','#744b8f','#333333']; rng=np.random.default_rng(10293)
def load(p): return [json.loads(x) for x in (ROOT/p).open()]
def save(fig,n): [fig.savefig(OUT/f'fig{n}.{ext}',bbox_inches='tight',pad_inches=.10) for ext in ('png','pdf','svg')];plt.close(fig)
def mean_ci(x):
 x=np.asarray(x); boot=x[rng.integers(0,len(x),size=(10000,len(x)))].mean(axis=1); return x.mean(), *np.quantile(boot,[.025,.975])
def wilson(s,n):
 p=s/n; z=1.95996398454; den=1+z*z/n; ctr=(p+z*z/(2*n))/den; d=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den; return max(0,ctr-d),min(1,ctr+d)
# 1. E3 original, empirical points rather than interpolated threshold
r=load('e3/e3_worlds.jsonl'); g=defaultdict(list)
for x in r:
 t=x['t'];
 if t['tag']=='main' and t['arm']=='teach' and t['f']==1: g[t['k'],t['m']].append(x['r']['persist'])
fig,ax=plt.subplots(figsize=(6.65,3.16),layout='constrained')
for k,c in zip([3,4,5,6,7],colors):
 xs=sorted(m for kk,m in g if kk==k); y=[np.mean(g[k,m]) for m in xs]; assert all(len(g[k,m])==100 for m in xs)
 for x,v in zip(xs,y):row(1,f'k={k}',x,100,v)
 ax.plot(xs,y,'o-',lw=1.9,ms=3.5,color=c,label=f'{k} hidden steps')
ax.set(xscale='log',xlabel='Teaching multiplier (log scale)',ylabel='Worlds retaining the recipe',ylim=(-.045,1.06));ax.yaxis.set_major_formatter(PercentFormatter(1));ax.set_xticks([1,3,10,30,100,300,1000],labels=['1','3','10','30','100','300','1,000']);ax.grid(axis='y',alpha=.2); ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.24),frameon=False);save(fig,1)
# 2. component structures
r=load('e3b/e3b_worlds.jsonl'); g=defaultdict(list)
for x in r:
 t=x['t'];
 if t['tag']=='main' and t['f']==1 and t['m']==2: g[t['kb'],t['n'],t['b']].append(x['r']['p'])
fig,ax=plt.subplots(figsize=(6.65,3.15),layout='constrained'); ks=[4,5,6,8]; xx=np.arange(len(ks)); w=.23
for j,((n,b),lab,c) in enumerate(zip([(0,0),(3,0),(0,.5)],['No reuse','Three other products','Standalone payoff'],colors)):
 y=[np.mean(g[k,n,b]) for k in ks]; ns=[len(g[k,n,b]) for k in ks]; assert ns==[30]*4,(n,b,ns); ci=np.array([wilson(round(p*n0),n0) for p,n0 in zip(y,ns)]); ax.bar(xx+(j-1)*w,y,w*.86,label=lab,color=c,zorder=3); ax.errorbar(xx+(j-1)*w,y,yerr=[np.maximum(0,np.array(y)-ci[:,0]),np.maximum(0,ci[:,1]-y)],fmt='none',ecolor='#252525',capsize=3,lw=1,zorder=4); print('fig2',lab,y)
 for x,v,ns_,(lo_,hi_) in zip(ks,y,ns,ci):row(2,lab,x,ns_,v,lo_,hi_)
ax.set(xticks=xx,xticklabels=ks,xlabel='Hidden steps in target product',ylabel='Worlds retaining target product',ylim=(-.025,1.08)); ax.yaxis.set_major_formatter(PercentFormatter(1));ax.grid(axis='y',alpha=.2);ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.23),frameon=False);save(fig,2)
# 3. E3c trace strength
r=load('e3c/e3c_worlds.jsonl');g=defaultdict(list)
for x in r:
 t=x['t'];
 if t['tag']=='main':g[t['m'],t['s']].append(x['r'])
fig,axs=plt.subplots(1,2,figsize=(6.65,3.05),sharey=True,layout='constrained')
for ax,key,title in zip(axs,['kept','kh_late'],['A  Maximum sustained level','B  Mean late level']):
 for m,c in zip([1,2,3,5],colors):
  ss=sorted(s for mm,s in g if mm==m); vals=[mean_ci([r[key] for r in g[m,s]]) for s in ss]; assert all(len(g[m,s])==60 for s in ss); yy,lo,hi=np.asarray(vals).T; ax.plot(ss,yy,'o-',lw=1.6,ms=3,color=c,label=f'{m}×');ax.fill_between(ss,lo,hi,color=c,alpha=.12)
  for x,v,l,h in zip(ss,yy,lo,hi):row(3,f'{key}:m={m}',x,60,v,l,h)
 ax.set(xlabel='Trace strength',title=title,ylim=(0,10.4),xticks=[0,.25,.5,.75,1]); ax.grid(axis='y',alpha=.18)
axs[0].set_ylabel('Technology level'); axs[1].legend(title='Teaching',frameon=False,loc='lower right');save(fig,3)
# 4. point intervals paired fresh and archive
r=load('place_capture/raw.jsonl');g=defaultdict(dict)
for x in r:
 t=x['t'];
 if t['s']==.5: g[t['p_make'],t['decay'],t['itinerary']][t['seed']]=x['r']['kh_late']
fresh=load('robustness/fresh.jsonl');g2=defaultdict(dict)
for x in fresh:
 t=x['task'];
 if t['family']=='place':g2[t['p_make'],t['decay'],t['ladder'],t['trace_sites'],t['dwell_years'],t['portable_traces']][t['seed']]=x['result']['kh_late']
fig,ax=plt.subplots(figsize=(6.65,3.8),layout='constrained'); labels=[]
for i,(pm,d,lad,label) in enumerate([(.5,.05,False,'Standard renewal'),(.05,.05,False,'Slow renewal'),(.5,.25,False,'Faster decay'),(.5,.05,True,'Staged learning')]):
 labels.extend([label+' · annual',label+' · decadal']);
 for j,(it,dy) in enumerate([('12 annual',1),('12 decade',10)]):
  p=2*i+j
  if not lad:
   a,b=g[pm,d,'fixed'],g[pm,d,it]; x=[b[s]-a[s] for s in sorted(a.keys()&b.keys())]; assert len(x)==20; v,lo,hi=mean_ci(x);ax.errorbar(v,p-.13,xerr=[[v-lo],[hi-v]],fmt='o',color=colors[1],capsize=3,label='Original (20 pairs)' if p==0 else None,ms=5,lw=1.5)
   row(4,label+' archive',dy,20,v,lo,hi)
  a,b=g2[pm,d,lad,1,1,False],g2[pm,d,lad,12,dy,False];x=[b[s]-a[s] for s in sorted(a.keys()&b.keys())]; assert len(x)==8;v,lo,hi=mean_ci(x);ax.errorbar(v,p+.13,xerr=[[v-lo],[hi-v]],fmt='D',color=colors[2],capsize=3,label='Fresh (8 pairs)' if p==0 else None,ms=4,lw=1.5);print('fig4',label,dy,round(v,3),round(lo,3),round(hi,3))
  row(4,label+' fresh',dy,8,v,lo,hi)
ax.axvline(0,color='#555555',ls='--',lw=1);ax.set(yticks=range(len(labels)),yticklabels=labels,xlabel='Difference in late technology level (rotation − fixed)');ax.invert_yaxis();ax.legend(loc='lower left',frameon=False);save(fig,4)
# 5. Original P21 and P21b
p21=load('p21/p21_worlds.jsonl');p21b=load('p21b/p21b_worlds.jsonl');g=defaultdict(list);h=defaultdict(list)
for x in p21:
 t=x['task'];
 if t['kind']=='break' and t['slots']=='priced' and t['L']==3 and t['G_meet']==1: g[t['M'],t['arm']].append(301 if x['relight'] is None else x['relight'])
for x in p21b:
 t=x['task'];
 if t['L']==3 and t['G_meet']==1 and t['q_point']==.5 and t['mark_noise']==0: h[t['M'],t['q_name']].append(301 if x['relight'] is None else x['relight'])
fig,axs=plt.subplots(1,2,figsize=(6.65,3.2),layout='constrained'); ms=[64,1024,16384]; xx=np.arange(3)
for arm,c,l in zip(['baseline','trace','decoy','place'],colors,['No mark','Named cue','Decoy','Place only']):
 y=[np.median(g[M,arm]) for M in ms]; assert all(len(g[M,arm])==25 for M in ms);axs[0].plot(xx,y,'o-',color=c,label=l,lw=1.6,ms=4);print('fig5',arm,y)
 for x,v in zip(ms,y):row(5,'A '+arm,x,25,v)
axs[0].set(xticks=xx,xticklabels=['64','1,024','16,384'],xlabel='Candidate cues',ylabel='Median years to recovery',title='A  Search difficulty',yscale='log',ylim=(.85,400)); axs[0].legend(frameon=False,fontsize=8,loc='upper left');axs[0].grid(axis='y',alpha=.2)
for M,c,l in zip(ms,colors,['64','1,024','16,384']):
 q=sorted(q for mm,q in h if M==mm); y=[np.median(h[M,q0]) for q0 in q];assert all(len(h[M,q0])==25 for q0 in q);axs[1].plot(q,y,'o-',color=c,label=l,lw=1.6,ms=3.5);print('fig5b',M,q,y)
 for x,v in zip(q,y):row(5,'B '+str(M),x,25,v)
axs[1].set(xlabel='Fraction of marks naming a cue',title='B  Information in the marks',yscale='log',ylim=(.85,400),xticks=[0,.25,.5,.75,1]);axs[1].legend(title='Candidate cues',frameon=False,fontsize=8,loc='upper right');axs[1].grid(axis='y',alpha=.2);save(fig,5)

with (OUT/'original-figure-data.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=['figure','series','x','n','y','lo','hi']);w.writeheader();w.writerows(figure_rows)
