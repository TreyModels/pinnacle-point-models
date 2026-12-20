# The Ecology of Cumulative Technological Knowledge

Publication research program, branch `explore/ecology-acquisition-theory`, based on archived revision `a78cb7f`. The branch is local and has not been pushed. The manuscript is in `manuscript/`, with its editable text source and generated DOCX/PDF. The supplement is also available as text, DOCX and PDF. Figures are exported in PNG, SVG and PDF and their underlying data can be regenerated.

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

The material renewal recurrence is exact in its controlled binary-state process. The full population model uses state-dependent renewal and normalized search progress. Simulation years do not represent Pleistocene chronological estimates. The proposed acquisition framework is conditional and the tested cross-architecture scalar transfer failed materially. The archival payoff-effect claim was corrected. None of the work has been submitted to a journal or released publicly.

## December 20 follow-up studies

[Follow-up experiments and findings](followups/README.md) archive 103,870 simulated histories across earlier controls, a finer band-size sweep, and the latest sensitivity study. The count includes replays. The archive includes source, raw CSVs, summaries, reproduction instructions and SHA-256 checksums. The [cross-model assessment](followups/study/synthesis.md) records the limits of the comparisons, including adult-only scoring, flexible learners, and costly skill maintenance. These results are follow-up simulations under hypothetical assumptions.
