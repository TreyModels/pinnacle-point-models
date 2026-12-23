"""Render the two paired contrasts from the grid summaries."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
home = Path(__file__).resolve().parent
grid = home.parent.parent / 'followups/continuity/grid'
fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.1), layout="constrained")
for ax, prefix, label in zip(axes, ['b','m'], ['A    Equal offers','B    Similar average use']):
    data = pd.read_csv(grid / (prefix+'diff.csv'))
    a = data.pivot(index='budget',columns='retry', values='alldiff') * 100
    ax.imshow(a, vmin=0, vmax=85, cmap='Blues',aspect='auto')
    for (y,x), val in np.ndenumerate(a.values):
        ax.text(x,y,f'{val:.1f}'.replace('-','−'),ha='center',va='center',
                color='white' if val>47 else '#102938',fontsize=13)
    ax.set_xticks(range(4), a.columns)
    ax.set_yticks(range(5), a.index)
    ax.set_title(label,loc='left',fontweight='bold',pad=11)
    ax.set_xlabel('Years before a retry',fontsize=12)
    ax.tick_params(length=0,pad=6,labelsize=11)
    ax.spines[:].set_visible(False)
axes[0].set_ylabel('Budget per learning episode',fontsize=12)
fig.savefig(home/'figures_v3/image8.png',dpi=260)
