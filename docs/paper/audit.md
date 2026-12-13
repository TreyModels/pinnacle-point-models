# Audit of the results ledger

Audit date: 13 Dec 2026. Scope: `docs/paper/ledger.md` and, through it, `docs/paper/break_even.md` and `docs/paper/outline.md`. No model was run. No source file was changed.

## Method

1. Every source file was re-opened after the ledger was written: the 14 results files and the 11 pre-registration or plan files that carry numbers, plus the two design notes.
2. Mechanical check. A script read every row of the ledger. For each row it took every number in four cells (effect size, 95% interval, n, bar and verdict) and looked for that exact number in the text of the row's cited results file and its pre-registration file. Numbers were matched as written, with no rounding.
3. Pairing check by hand. A number can exist in a source and still be put against the wrong label. For the multi-number rows listed below, each value was compared with its label in the source table.
4. Hash check. Each file's last commit hash in the "Source files" table, and each pre-registration hash, was re-read with `git log -1 --format=%h -- <file>`.
5. Not audited as numbers: the near-miss column, the "pre-registered or post hoc" column and the one-line claims. These are readings. They follow the source's own wording where it gives a label ([R], [PH], "near-miss", "post hoc").

## Result

| Check | Count | Mismatches |
|---|---|---|
| Ledger rows | 165 | not applicable |
| Numeric tokens matched against sources | 2,083 | 0 |
| Hashes re-read (14 results files, 2 design notes, 11 pre-registration or plan files; the brief file 0509587 also re-read) | 27 | 0 |
| Rows with a hand pairing check | 63 (listed below) | 0 |
| Conflicts logged | 16 (C1 to C16) | not applicable |

The script flagged 20 rows. All 20 were false alarms from cross-references inside cells, such as "as P16-01" and "(P20-02)", which the script read as the numbers 01, 02, 05 and 09. No real number was missing from its source.

## Rows by source

| Key | Rows | Key | Rows |
|---|---|---|---|
| RR (review reruns) | 31 | E1 | 11 |
| P16 | 7 | E2 | 10 |
| P17 | 12 | E3 | 13 |
| P18 | 13 | ST (shell tide) | 6 |
| P19 | 9 | EA (effort absence) | 8 |
| P20 | 7 | BE (people experiment, draft) | 1 |
| P21 | 17 | Total | 165 |
| P21b | 8 | | |
| P22 | 12 | | |

## Rows given a hand pairing check

RR-E1, RR-E2, RR-01, RR-04, RR-06, RR-07, RR-10, RR-12, RR-13, RR-P10a, RR-P10b, RR-P16a, RR-P16d, RR-P16e, RR-P16f, P16-01, P16-03, P16-06, P17-03, P17-05, P17-07, P17-09, P17-10, P18-03, P18-05, P18-06, P18-07, P18-08, P18-09, P18-10, P18-11, P19-01, P19-05, P19-08, P20-07, P21-01, P21-06, P21-07, P21-11, P21-13, P22-02, P22-08, P22-09, P22-10, P22-11, E1-01, E1-09, E2-01, E2-02, E2-04, E2-05, E2-06, E3-01, E3-03, E3-06, E3-07, E3-08, E3-09, E3-13, ST-02, ST-03, EA-01, EA-02.

## Edits made during the audit

| Row | What was changed | Why |
|---|---|---|
| P18-10 | Replaced "Flickers called right 59% to 69%" with the five values in row order (59%, 63%, 69%, 61%, 64%) | The range was my summary of a table column, not a number in the source |
| EA-03 | Removed an author name and year from the n cell | Wording rule (no names) |
| All rows | No source value was altered | The mechanical check found nothing to fix |

## Points the audit raised that are not mismatches of copying

These are disagreements inside or between the sources. They are in the ledger's Conflicts section and were not resolved.

- C1: RESULTS_review_reruns.md gives 0.042 in a table and 0.040 in the sentence under it (4.5x earned best rule).
- C2: the "11 to 19 points" range for spring against neap does not cover the 4.5x cell (67% against 44%).
- C3, C4: P16 stage 1 and the rerun disagree on the animal control, and on talk at 3x (45% against 42%) and counting at 2 days (91% against 90%).
- C5, C6: P20's partial-grid text and its full-grid update differ, and the update does not restate rule 4.
- C7: E2 gives M1 0.83 with no clock where P19 and E2's own pre-registration give 0.65.
- C8, C9: P21 and P21b disagree on uninformative marks (8 years, 0.89, against 11 years, 1.22); P17 and P21 disagree on lore.
- C10: E3's near-miss bullet labels f = 0 for numbers that come from the f = 1 sensitivity table.
- C11, C12: small text-against-table differences in P18 (67 to 68 percent against 67%) and P17 (37 against 9 years, ratio 4.2).
- C13: P22 uses an undefined unit W in one table.
- C14: the effort-absence source flags a disagreement with the review on the first bead date.
- C15, C16: a promised literature section was dropped (P21b); the two dig filters are not comparable.

## What this audit does not show

- It shows the ledger copies the sources. It does not show the sources are right.
- Source-side issues the sources themselves flag (partial grids, post hoc readings, summaries read in place of full texts) are carried into the ledger as written.
- The near-miss column is a reading of each source against our own bars. A different reader could mark some rows differently.
