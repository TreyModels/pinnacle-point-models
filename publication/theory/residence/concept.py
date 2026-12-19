from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
F=Path(__file__).resolve().parents[1]/'figures'
fig,axes=plt.subplots(1,5,figsize=(12,3.2),layout='constrained')
labels=['Opaque search','Teaching','Reusable components','Informative traces','Persistent places']
sub=['125 candidates','125 candidates\nmore tests per year','25 candidates\none operation known','25 candidates\ncorrect trace found','25 while accessible;\n125 when absent']
for i,ax in enumerate(axes):
 ax.set(xlim=(0,1),ylim=(0,1));ax.axis('off');ax.set_title(labels[i],fontsize=10,fontweight='bold')
 for j,x in enumerate([.05,.365,.68]):
  clr='#0072B2' if j==0 and i in [2,3,4] else '#E7E7E7'
  ax.add_patch(Rectangle((x,.53),.25,.21,fc=clr,ec='#555555',lw=1))
  ax.text(x+.125,.635,'5' if clr=='#E7E7E7' else '1',ha='center',va='center',fontsize=12,color='white' if clr=='#0072B2' else '#222222',weight='bold')
  if j<2:ax.add_patch(FancyArrowPatch((x+.25,.635),(x+.315,.635),arrowstyle='->',mutation_scale=8,color='#555555'))
 ax.text(.5,.39,sub[i],ha='center',va='top',fontsize=10)
 if i==1:ax.text(.5,.14,'Progress × m',ha='center',color='#D55E00',weight='bold',fontsize=9)
 if i==4:ax.text(.5,.14,'Renewal ↔ decay',ha='center',color='#D55E00',weight='bold',fontsize=9)
 if i in (2,3):ax.text(.5,.14,'Information changes rank',ha='center',color='#0072B2',fontsize=8)
for ext in ['png','svg','pdf']:fig.savefig(F/f'acquisition_concept.{ext}',dpi=300,bbox_inches='tight')
