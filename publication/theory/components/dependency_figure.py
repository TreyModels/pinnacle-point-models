"""Actual shared and matched-disjoint E3b-inspired graphs in the B experiment."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from model import graph,graph_metrics
from pathlib import Path
OUT=Path(__file__).resolve().parent.parent/'results'/'components'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'svg.fonttype':'none'})
fig,axs=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
for ax,variant in zip(axs,['shared','disjoint']):
    net=graph(variant);names=net['names'];prod=net['prod'];pos={}; coords=[]
    targets=[j for j,p in enumerate(prod) if not p and j in set(sum(net['reqs'],[]))]
    products=[j for j,p in enumerate(prod) if p]
    for j,x in zip(targets,__import__('numpy').linspace(.08,.92,len(targets))):pos[j]=(x,.2)
    for j,x in zip(products,__import__('numpy').linspace(.15,.85,len(products))):pos[j]=(x,.8)
    target=net['target']; target_components=net['reqs'][target]
    for j,rr in enumerate(net['reqs']):
        for c in rr:
            x,y=pos[c];a,b=pos[j];col='#0072B2' if c in target_components and j!=target else '#555555';ax.plot([x,a],[y+.055,b-.055],lw=1.5,alpha=.8,color=col,zorder=1)
    for j,(x,y) in pos.items():
        name=names[j].replace('other_',''); shared=(j in target_components and variant=='shared'); col='#BFE2F2' if j==target or shared else '#F2F2F2';w=.15 if len(targets)<7 or prod[j] else .104
        box=FancyBboxPatch((x-w/2,y-.052),w,.104,boxstyle='round,pad=.008',facecolor=col,edgecolor='#333333',lw=.7,zorder=2);ax.add_patch(box)
        ax.text(x,y+.011,name,ha='center',va='center',fontsize=8,zorder=3);ax.text(x,y-.023,f"{net['base'][j]} op"+('s' if net['base'][j]!=1 else ''),ha='center',va='center',fontsize=7,zorder=3)
    met=graph_metrics(net);ax.set(xlim=(0,1),ylim=(0,1),title=f"{'Shared components' if variant=='shared' else 'Separate copies of components'}\nFive-step target; smallest path bottleneck = {met['bottleneck']} steps")
    ax.text(.5,.05,'Nodes: reusable operations (below), completed products (above)',ha='center',fontsize=8)
    ax.axis('off')
for ext in ('svg','pdf','png'):fig.savefig(OUT/f'dependency_paths.{ext}',dpi=300,bbox_inches='tight')
