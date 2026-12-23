# Learning opportunities and continuity

Run from this directory with Python 3.10 in a fresh environment.

```sh
python3 -m venv /tmp/ecology-replication
source /tmp/ecology-replication/bin/activate
python3 -m pip install -r requirements.txt
bash replicate.sh
```

The replication script makes a temporary working copy, removes the result CSVs there, regenerates the experiments and compares 75,300 rows with the checked-in histories. The GitHub Actions workflow runs the same command on changes to this package on the theory branch. To retain new output in a working copy use `bash run.sh` or select a suite, e.g. `bash run.sh grid`. The latter commands overwrite the corresponding results. The parent theory directory contains the other models. See [the study archive](../dec23/README.md) for the founding distributions and transfer experiments.

| Suite | History rows | Comparison and output |
|---|---:|---|
| controls | 10,800 | Workshop grants, contrasts.csv and exception.txt |
| lineages | 400 | Annual coverage, mortality and possible descent, means.csv |
| main | 19,500 | Dose ledger, matched use and scarcity, matched.txt and scarcity_summary.csv |
| engines | 7,200 | Changes to opaque search and explicit component learning at costs 10 and 40, contrasts.csv in each folder |
| stress | 5,400 | Component trials costing 5 through 30 units, summary.csv |
| grid | 32,000 | Budget, retry and starting age, bmeans and bdiff for the equal offer, mmeans and mdiff for matched use |

Inputs include the archived workshop histories, calibration rates and timing comparison for checks. Counts exclude pilot searches and validation replays. Several suites share seeds or include repeated reference arms. Preserve within-seed pairing. These exploratory designs do not give a pooled sample of independent bands.

Grid budgets are in cost units, with 0.8 per ordinary attempt. Start −1 denotes no offer. In main/scarcity.csv, positive modes denote years of delay, 0 current counts, −1 random, −2 noisy and −3 local. Cap −1 is assigned, 1 or 6 flexible. Schedule 10 charges support to teaching time. See manuscript sections 4–5 and appendices B–C for interpretation.
