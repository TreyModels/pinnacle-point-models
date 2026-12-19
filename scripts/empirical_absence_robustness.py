"""Sensitivity of the archived effort-conditioned absence to preservation and reference rate."""
from pathlib import Path
import csv
from scipy.stats import betabinom

ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results/robustness'
with (OUT/'absence_sensitivity.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n'); writer.writerow(['case','reference','preservation_factor','effort','P_at_most','threshold_effort'])
    for name,k,e in [('earliest beads',1,1.29),('rich beads',48,7.77),('earliest marine shell',4,1.29)]:
        for p in (1.,.5,.25,.1):
            for v in (.5,1.,2.,4.,6.9):
                threshold=e*(.05**(-1/(k+.5))-1)/p
                writer.writerow(['Panga ya Saidi',name,p,v,(e/(e+p*v))**(k+.5),threshold])
    for site,count,n,ref,k,e in [('Apollo 11',2,4081,'Diepkloof late',112,10539),('Apollo 11',2,4081,'Diepkloof early',4,1359),('Apollo 11',2,4081,'Klipdrift all',95,2490),('Diepkloof early',4,1359,'Diepkloof late',112,10539),('Klipdrift PCA',1,282,'Klipdrift later',94,2208)]:
        for p in (1.,.5,.25,.1):
            # Scale effective opportunities as a sensitivity, not an estimated correction.
            writer.writerow([site,ref,p,n,betabinom.cdf(count,int(n*p),k+.5,e-k+.5),''])
