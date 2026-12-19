from analyze import records,save_rows,OUT,save_fig
import numpy as np
import matplotlib.pyplot as plt
r=records('target');rng=np.random.default_rng(89211);rows=[]
for y in [5000,20000]:
 for cap in [20,80,160]:
  v=[{x['params']['seed']:x['result']['late_level'] for x in r if x['params']['years']==y and x['params']['cap']==cap and x['params']['target_rule']==t} for t in [False,True]]
  sd=sorted(v[0]);a=np.array([v[0][s] for s in sd]);b=np.array([v[1][s] for s in sd]);d=b-a;ci=np.quantile(d[rng.integers(len(sd),size=(2000,len(sd)))].mean(1),[.025,.975]);rows.append(dict(years=y,cap=cap,n=len(sd),baseline=a.mean(),screened=b.mean(),baseline_se=a.std(ddof=1)/np.sqrt(len(sd)),screened_se=b.std(ddof=1)/np.sqrt(len(sd)),delta=d.mean(),low=ci[0],high=ci[1]))
save_rows(rows,OUT/'target_cells.csv');print(rows)
fig,axs=plt.subplots(1,2,figsize=(7.5,3.2),sharey=True,layout='constrained')
for ax,y in zip(axs,[5000,20000]):
 q=[c for c in rows if c['years']==y]
 for k,lab,col in [('baseline','Highest known target','#D55E00'),('screened','Budget-screened target','#0072B2')]:ax.errorbar([v['cap'] for v in q],[v[k] for v in q],yerr=[1.96*v[k+'_se'] for v in q],marker='o',label=lab,color=col)
 ax.set(xlabel='Imposed cap',title=f'{y:,} model years');ax.set_xticks([20,80,160]);ax.spines[['top','right']].set_visible(False)
axs[0].set_ylabel('Mean late held level');axs[0].legend(frameon=False,fontsize=8);save_fig(fig,'target_ceiling')
