from pathlib import Path
import csv
import matplotlib.pyplot as plt
import numpy as np
p=Path(__file__).resolve().parent
seq=[r for r in csv.DictReader((p/'sequences.csv').open()) if r['start']=='empty' and r['pool']=='global' and r['assembly']=='0']
null=[r for r in csv.DictReader((p/'null_draws.csv').open()) if r['start']=='empty' and r['pool']=='global' and r['assembly']=='0']
age=np.array([float(r['age_ka']) for r in seq]); raw=np.array([int(r['raw_pu']) for r in seq]); mean=np.array([float(r['b_mean']) for r in seq])
fig,ax=plt.subplots(1,2,figsize=(10,4),layout='constrained')
ax[0].scatter(age,raw,label='Procedural units',c='#666666',alpha=.7)
ax[0].vlines(age,[float(r['b_q05']) for r in seq],[float(r['b_q95']) for r in seq],color='#0072b2',alpha=.6)
ax[0].scatter(age,mean,label='Estimated bottleneck',c='#0072b2',s=22)
ax[0].axhline(6,color='#888888',ls=':');ax[0].axvline(600,color='#888888',ls='--')
ax[0].set(xscale='log',xlabel='Age (ka BP)',ylabel='Number of procedural units');ax[0].invert_xaxis();ax[0].legend(frameon=False)
labels=['curveball','temporal','count_temporal']
data=[[float(r['mean_b']) for r in null if r['null']==label] for label in labels]
ax[1].boxplot(data,tick_labels=['Fixed margins','Age shuffle','Count-matched\nage shuffle'])
ax[1].axhline(np.mean([int(r['b_mid']) for r in seq if float(r['age_ka'])<=600]),color='#0072b2',label='Observed')
ax[1].set_ylabel('Mean bottleneck, ≤600 ka');ax[1].legend(frameon=False)
for a in ax: a.spines[['top','right']].set_visible(False)
for ext in ('png','pdf','svg'): fig.savefig(p/f'paige_bottleneck.{ext}',dpi=300)
