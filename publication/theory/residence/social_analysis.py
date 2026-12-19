from analyze import cells,save_rows,OUT,save_fig
import matplotlib.pyplot as plt
for g in ['hysteresis','social']:
 cs=cells(g);print(g,len(cs),sum(c['n'] for c in cs));save_rows(cs,OUT/f'{g}_cells.csv')
if cs:
 fig,axs=plt.subplots(2,3,figsize=(11,5.5),sharex=True,sharey='row',layout='constrained')
 for j,(n,d) in enumerate([(1,1),(12,1),(12,10)]):
  for i,key in enumerate(['late_fraction','recovered']):
   ax=axs[i,j]
   for p,col in zip([0,.5,1],['#D55E00','#0072B2','#009E73']):
    for mode,ls in [(1,'-'),(2,'--'),(3,':')]:
     common=[c for c in cs if c['sites']==n and c['dwell']==d and c['rho']==.05 and c['clear'] and c['portability']==p]
     a=sorted([c for c in common if c['mode']==mode or c['p_contact']==0],key=lambda c:c['p_contact']);ax.plot([c['p_contact'] for c in a],[c[key] for c in a],color=col,ls=ls,marker='o',ms=2,label=f'{p:.2g} port · {("aggregate" if mode==1 else "swap" if mode==2 else "exchange")}')
   ax.set_ylim(-.03,1.03);ax.set_xlim(-.03,1.03);ax.set_title('Fixed locality' if n==1 else f'{n} sites · {d} yr visits');
   if i==1:ax.set_xlabel('Contact probability per year')
   if j==0:ax.set_ylabel('Late skilled fraction' if i==0 else 'Local recovery by end')
   ax.spines[['top','right']].set_visible(False)
 axs[0,0].legend(fontsize=6,frameon=False,ncol=2)
 save_fig(fig,'mobility_connectivity')
