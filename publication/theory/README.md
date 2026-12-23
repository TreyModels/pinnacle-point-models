# The Ecology of Cumulative Technological Knowledge

## Current working paper

[Read the paper](manuscript/unified/manuscript_v3.md) · [PDF](manuscript/unified/Ecology_of_Cumulative_Technological_Knowledge.pdf) · [Word](manuscript/unified/Ecology_of_Cumulative_Technological_Knowledge.docx) · [Experiment files](followups/continuity/README.md)

In 200 bands of 40 people, all six crafts were available in 98.7% of the last 500 years on average. Only 40% of the bands had all six every year in that period. The paper asks how access to practice, information about other practitioners and the cost of maintaining a second craft affect the likelihood of an interruption.

## Checking the paper

Use Python 3.10 from this directory on the branch `explore/ecology-acquisition-theory`. The checks use the archived files in the checkout. They leave the original experiment results in place.

```sh
python3 -m venv /tmp/ecology-check
source /tmp/ecology-check/bin/activate
python3 -m pip install -r followups/continuity/requirements.txt
bash check_paper.sh
```

The script checks the earlier manifests, runs 27 unit tests and 24 replays, regenerates the 24,000 founding comparisons and 600 age schedules, and reruns the transfer calculations. It then reruns the six [continuity suites](followups/continuity/) and checks 75,300 history rows. To run only the first part use `bash check_paper.sh archive`. GitHub Actions runs the six continuity suites on pushes that change the package or workflow on this branch.

| Paper | Data and executables |
|---|---|
| Learning and workshop provision | [Prospective models](hidalgo_three_way/) and [workshop](three_way_v3/) contain the simulation drivers. The adult comparisons in section 4 use [delivery and eligibility controls](followups/continuity/controls/). |
| Figure 5 and Tables 2–3 | [Pooling and maintenance](followups/study/), [finer population grid](followups/bands/README.txt) and [paired resampling](followups/dec23/archive.py) |
| Table 1 and founding skills | [Schedules and initial holdings](followups/dec23/study/) |
| Figure 6 | [Grid](followups/continuity/grid/) and [plot](manuscript/unified/timing_figure.py). Install matplotlib 3.10.9 and run `python3 manuscript/unified/timing_figure.py` to redraw. |
| Tutor contacts, practice and information | [Lineages](followups/continuity/lineages/) and [practice and allocation](followups/continuity/main/) |
| Component learning | [Learning rules](followups/continuity/engines/) and [trial costs](followups/continuity/stress/) |
| Archaeological sequences and Figure 8 | [Source data and analysis](empirical/README.md), [craft reconstructions](empirical/directed_chains.py), [transfer](followups/dec23/transfer/) |

Historical suites have separate reproduction instructions and environments. The check above uses their archived outputs and tests. It does not rebuild the original research program or download third-party data. For the Paige and Perreault null tests use the pinned source and checksum in the empirical directory. The document builder described below applies to the older separate manuscript and supplement. The current Word and Markdown files are in manuscript/unified.

## Earlier research program


## Orienting files

- `specs/program.md` and individual dated specifications: scientific decisions, parameter ranges and prospective/retrospective classification.
- `audit/claim_audit.csv` and `audit/model-audit.md`: historical 129-claim audit, implemented model rules and all five byte-identical historical figures. Six analysis replays matched exactly.
- `acquisition/derivation.md`, `acquisition/REPORT.md`: mathematical derivations, analytical and held-out validation, alternative learning mechanisms, independent replays and exact tests.
- `components/report.md`: component graph, economic confound, explicit cue inference, new simulations, held-out network prediction, shock controls.
- `residence/`: independently implemented conditional trace recurrence, fixed-recipe and accumulation simulations, social connectivity, sensitivity and target-selection follow-ups.
- `audit/recovery_report.md`: censor-aware P21/P21b analysis and prospective 300-world confirmation.
- `literature/novelty_matrix.csv` and `literature/archaeological_predictions.md`: prior work and five discriminating empirical hypotheses.
- `review/`: three independent subagent draft reviews covering six requested perspectives and an earlier technical review, plus response matrix and resolution status. Reviews are internal computational/scientific scrutiny by agents, not external peer review.
- `execution_manifest.csv`, `configuration_registry.csv`: file checksums, counts, classification, seed range and example configuration. Each raw JSONL record supplies identity or a cell ID with companion design registry and result. Acquisitions, cues, simulations and duplicate metric replays have different units; the record count is not an independent-population count. Acquisition isolated-guesstimate validation separately summarizes 2.1 million draws in `results/acquisition/isolated_validation.csv`.
- `results/` raw records and aggregate figure data. `figures/` PDF/SVG/PNG. `manuscript/` manuscript, supplement and candidate cover letter.
- `remaining.md` and `changes.md`: scope decisions, incomplete dimensions and differences from original.

## Environment

Use the repository worktree at this branch, including archived results; Python 3.10 with NumPy, Numba, pandas, Matplotlib, Pillow, and python-docx (see `requirements.txt`). Python and package versions tested are frozen in `environment.txt`. Standard-library CSV/JSON utilities handle registry. The DOCX builder uses `python-docx` and Pillow; the final displayed PDFs were produced with the workspace-bundled LibreOffice renderer. A standard local LibreOffice can reproduce the content if it has the same fonts; page breaks may differ. The original environment has the Times New Roman font. No paid computing or internet is needed to regenerate numerical results. Bibliographic metadata, verified during review, is saved in `manuscript/reference_metadata.json` for offline building. The references script optionally refreshes metadata online.

## Verification and reproduction

From `publication/theory/` run:

```
python3 verify.py
```

This runs the acquisition, component/cue and residence unit tests, checks recorded counts, archive replay status and fingerprints of the raw results. It also prints the final reference revision. `bash reproduce.sh figures` regenerates the original figures and tables and all new figures and statistical summaries using the recorded raw data. `bash reproduce.sh full` runs the resumable production programs, then reproduces the figures and aggregate results. It uses existing records and resumes completed configurations. Running without the saved records requires the original archive and sufficient CPU time/storage. Some source follow-ups take longer on a non-Apple workstation than the compiled kernels. The new compiled code uses Numba caching and fixed seed allocations. The main archive can be reproduced with the specific driver commands inventoried in `audit/verify_replays.py`. See each subprogram's registry for precise seed definitions.

Documentation and DOCX source are deliberately versioned. To build documents after figures, run `python3 manuscript/build_docx.py` in an environment with python-docx and Pillow, and render/inspect the DOCX files. The PDF outputs shipped here correspond to the visually inspected DOCX revision. In case of changes to the source, regenerate both formats.

The material renewal recurrence is exact in its controlled binary-state process. The full population model uses state-dependent renewal and normalized search progress. Simulation years do not represent Pleistocene chronological estimates. The proposed acquisition framework is conditional and the tested cross-architecture scalar transfer failed materially. The archival payoff-effect claim was corrected.

## December 20 follow-up studies

[Follow-up experiments and findings](followups/README.md) archive 103,870 simulated histories across earlier controls, a finer band-size sweep, and the pooled production study. The count includes replays. The archive includes source, raw CSVs, summaries, reproduction instructions and SHA-256 checksums. The [cross-model assessment](followups/study/synthesis.md) records the limits of the comparisons, including adult-only scoring, flexible learners, and costly skill maintenance. These results are follow-up simulations under hypothetical assumptions.
