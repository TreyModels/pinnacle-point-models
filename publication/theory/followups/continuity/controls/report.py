import csv,collections,math
from pathlib import Path
p=Path(__file__).resolve().parent
with (p/'contrasts.csv').open() as f:rows=list(csv.DictReader(f))
with (p/'adult_worlds.csv').open() as f:worlds=list(csv.DictReader(f))
assert len(rows)==192 and len(worlds)==9600
for r in worlds:
 assert float(r['used'])<=float(r['granted'])+1e-5
 assert float(r['slots_spent'])<=float(r['slots_capacity'])
 assert float(r['max_provider_use'])<=3
lines=['# Corrected adult controls: exploratory results','', (p/'timing.txt').read_text().strip(), '', 'All 96 original validation configurations, 50 seeds each, C1 and C2 (9,600 worlds). 5,000 paired seed bootstrap resamples. Youth comparison and C1 rates come from archived v3; archive SHA-256 checks passed, and 12 cross-model/cost/scaffold youth replays agree exactly. All 9,600 worlds pass grant, slot and provider bounds. Results are outcome-informed and not independently preregistered.','', '## Focal free-support cells, constant life, N=25','']
def fmt(r):
 f=lambda k:float(r[k]); return (f"{r['benchmark']} {r['scaffold']} dwell={r['dwell']} rho={r['rho']} C{r['arm']}: youth {f('youth_late'):.4f}, adult {f('adult_late'):.4f}; youth − adult {f('diff_late'):+.4f} [{f('late_lo'):+.4f}, {f('late_hi'):+.4f}]; interior grants/birth {f('youth_cohort_grants_per_birth'):.2f}/{f('adult_cohort_grants_per_birth'):.2f}; interior use/birth {f('youth_cohort_used_per_birth'):.2f}/{f('adult_cohort_used_per_birth'):.2f}.")
for r in rows:
 if r['N']=='25' and r['cost']=='0' and r['life']=='constant' and (r['benchmark']=='A' or (r['dwell']=='1' and float(r['rho'])==.5)):lines.append('- '+fmt(r))
lines += ['', '## All cells by benchmark, cost and control','', 'Counts indicate 95% paired percentile intervals entirely above zero / spanning zero / entirely below zero; no multiple-comparison adjustment.']
for bench in 'AB':
 for cost in '012':
  for arm in '12':
   a=[r for r in rows if r['benchmark']==bench and r['cost']==cost and r['arm']==arm]
   sign=[sum(float(r['late_lo'])>0 for r in a),sum(float(r['late_lo'])<=0<=float(r['late_hi']) for r in a),sum(float(r['late_hi'])<0 for r in a)]
   ratios=[float(r['adult_cohort_grants_per_birth'])/float(r['youth_cohort_grants_per_birth']) for r in a if float(r['youth_cohort_grants_per_birth'])>0]
   lines.append(f"- {bench}, cost {cost}, C{arm}: {sign} of {len(a)} cells; adult/youth interior grant ratio range {min(ratios):.3f}–{max(ratios):.3f}." if ratios else f'- {bench}, cost {cost}, C{arm}: {sign} of {len(a)} cells; youth grants zero throughout.')
lines+=['','## Interpretation','','C1 pays per supported adult-year, including after mastery, and may be denied or capped; archived grant calibration did not anticipate this rationing. C2 is limited to unskilled adults with an eligible active or new episode; it stops after ten supported years or mastery. Neither guarantees matched grants or use, so these are adult support policy comparisons, not isolated timing effects. In A, C2 may work on auxiliary products. B counts a whole allocated annual block as used when an episode is active; A counts attempts actually consumed. Starts with target holders, and all parameters and support slot costs are hypothetical. Shared seed IDs pair simulations but random paths can diverge. Interior cohort right censoring persists, and grant rates use aggregate births as denominators. Full cell-level prevalence, persistence, adult prevalence, paired intervals and grant/use accounting are in contrasts.csv; raw worlds in adult_worlds.csv. The archived youth, tau=0, interaction and calibration results remain as reported in v3; these new runs only replace the adult controls.']
(p/'REPORT.md').write_text('\n'.join(lines)+'\n')
print('\n'.join(lines))
