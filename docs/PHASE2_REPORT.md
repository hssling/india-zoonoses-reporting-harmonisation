# Phase 2 report: national audit of human and animal zoonosis reporting rules in India (study 12)

Date: 9 December 2026. Author: Siddalingaiah H S (single author). This report is required by the Phase 2 plan
(Task 7). It records the universe of candidate diseases, the reliability of the two AI extraction passes, the
author's blind check and adjudication, the primary analyses P1-P3, every author hold with its dates and entry
method, and every DEVIATIONS entry made in Phase 2.

**Status: provisional.** All figures below come from sources as captured on 6-8 December 2026. The plan's
cut-off is 31 December 2026. On or after that date, `src/05_cutoff_recheck.py` re-fetches every archived source
and reference capture, and `src/04d_capture_literature.py` re-runs the literature queries (Task 6 step 5). Any
changed source gets a DEVIATIONS entry, and the rows that cite it are re-extracted by both passes, after which
P1-P3 are re-run. The sensitivity analyses (S1-S5), A1-A5 and the harmonised-list rule (Table 1) belong to
Phase 3 and are not reported here.

Commits: adjudication 91059d7; DEV-16 8b40428; Task 6 code cc96ede; provisional P1-P3 c3ddc7b; endemicity check
and re-ask e8b7bb1; final universe and P1 a789e77. Nothing from Phase 2 has been pushed (section 9).

## 1. Methods in brief

- **Passes.** Two AI extraction passes, run separately from the same coding manual and prompts and blind to each
  other: pass 1 `claude-opus-5-5`, pass 2 `claude-sonnet-5-5` (plan section 6, R54). The universe was coded in
  stage A (candidate listing; ADD-2) and stage B (universe columns; ADD-3, ADD-5). Facts and ratings were coded in
  19 batches per pass for the in-scope diseases (`data/extraction/full/pass{1,2}/batches/`).
- **Comparison.** Pass-vs-pass percent agreement and Krippendorff's alpha were computed before any adjudication.
  A cell coded by one pass only counts as a disagreement (DEV-1).
- **Author check.** A seeded random 20% of the units on which the passes agreed (seed 20261206, stratified) went
  to the author blind, followed by every disagreement and every flagged re-check. Because the blind sample is drawn
  from agreed units, author-vs-pass-1 and author-vs-pass-2 agreement are identical by construction.
- **Analyses.** `python -I src/10_primary.py --run full` computes P1 (universe flow and crosswalk), P2 (coverage of
  in-scope diseases by the human and animal lists) and P3 (ten-dimension heat map, with rule G2 applied). The
  outputs are in `outputs/full/`.

## 2. Universe flow (P1)

`outputs/full/p1_flow.json`, `p1_crosswalk.csv`.

| Step | n |
|---|---|
| Candidates (stage A union, after synonym mapping, DEV-10) | 306 |
| on the national priority zoonoses list | 10 |
| on the IDSP/IHIP P list | 34 |
| on the IDSP/IHIP L list | 35 |
| on the animal Schedule (Act 27 of 2009 as substituted by Act 8 of 2026; DEV-9) | 145 |
| on a benchmark list only (no Indian list) | 113 |
| entered by another route (e.g. IDSP ToT zoonotic group; no list column) | 16 |
| Excluded: not zoonotic (manual 9.3) | 172 |
| Excluded: syndrome or reporting slot | 27 |
| Excluded: benchmark-only and exotic in India (manual 9.2) | 17 |
| **In scope** | **90** |

The list rows overlap: a candidate can be on several lists.

In-scope diseases by list: priority 10 (all 10), IDSP P 20, IDSP L 26, animal Schedule 40, benchmark-only 33.
Endemicity (manual 9.4): endemic 55, sporadic 17, exotic 18. Host stratum (manual 9.5): domestic 29, both 25,
wildlife or vector only 19, not classified 17 (section 6, DEV-16).

A final check of all 306 rows against the entry rule of manual 9.2 (zoonotic, and on an Indian list or
benchmark-only and endemic or sporadic) finds no mismatch (section 7, items 5 and 6).

## 3. Pass-vs-pass reliability (before adjudication)

`outputs/full/reliability_{universe,facts,ratings}.json`.

| Table | Cells | Percent agreement | Nominal alpha | Ordinal alpha | One pass only |
|---|---|---|---|---|---|
| Universe (compared columns) | 2,519 | 0.929 | 0.904 | endemicity 0.985 (229 cells) | 100 |
| Facts | 746 | 0.787 | 0.775 | timeframe 0.248 (56 cells) | 99 |
| Ratings (90 diseases x 10 dimensions) | 900 | 0.961 | 0.936 | 0.950 (514 cells) | 0 |

Rows coded: facts 724 (pass 1) and 669 (pass 2); ratings 900 per pass.

The facts table agrees least. Most of the gap comes from facts one pass coded and the other did not (99 of
746 cells). The ordinal alpha for the timeframe element is low (0.248) and rests on 56 cells.

`exclusion_reason` is not a compared universe column (ruling P2-R83). Pass agreement therefore excludes it, and
a pass-1 value could reach the adjudicated table unexamined. One such case was found and corrected (section 7,
item 6).

## 4. Author check: agreement, blinding status, adjudication

`outputs/full/author_agreement_{universe,facts,ratings}.json`.

### 4.1 Blind sample (author vs AI)

| Table | Units | Percent agreement | Nominal alpha | Ordinal alpha | `blinding_documented` |
|---|---|---|---|---|---|
| Universe | 468 | 0.936 | 0.912 | endemicity 0.986 (45) | **false**: author-attested, not blinded |
| Facts | 88 | 0.898 | 0.893 | timeframe 0.619 (9) | **true**: blinded |
| Ratings | 173 | 0.936 | 0.894 | 0.938 (96) | **true**: blinded |

The status is stated exactly as the code records it (plan section 6, R60):

- **Universe: not documented as blinded.** All entries carry `decision_entry = sidda_entered` (the author's own
  label), not `author_direct`. In addition, the controller's Hold B handoff message named diseases (plague,
  malaria and others on the P2-R76 sheet) with their pass-agreed coding before the blind entry. The first seven
  cells filled after that message (plague `zoonotic_ref`, `in_scope` and `on_idsp_p`; yellow fever; botulism;
  borreliosis; Marburg), and any cell of a disease named on that sheet, cannot be reported as blind (ruling
  P2-R78). The universe author-vs-AI figures are therefore author-attested agreement, not independent blinded
  validation.
- **Facts and ratings: blinded.** All entries are `author_direct`, and the release log shows each blind workbook
  returned, and unchanged since, before its disagreements were released. Three qualifications:
  - DEV-15: the ratings blind sheet showed pass-1 citations as evidence. These are the pages a rating rests on,
    not pass values.
  - P2-R94: some coder hand-back messages (pass 2 b02, b03 before DEV-14, b04, b08; a pass-1 b02 OCR note)
    summarised codes into the session conversation the author could see. The author made no statement on whether
    they were read; this is reported as "not stated".
  - The first return of both workbooks (8 Dec) had `author_note` blank in the facts workbook, because the
    controller's instructions wrongly called it optional, and `decision_entry = sidda_entered`. The author
    re-returned both workbooks at 15:27 IST the same day with notes filled and `decision_entry = author_direct`,
    stating: "filled check. its my decisino. continue."

### 4.2 Disagreements adjudicated by the author

| Table | Disagreements | Author chose pass 1 | Author chose pass 2 | Other |
|---|---|---|---|---|
| Universe | 180 | 75 | 103 | 2 `not_classified` |
| Facts | 159 | 122 | 37 | 0 |
| Ratings | 35 | 17 | 18 | 0 |

In the facts disagreement workbook, 23 quotes found only by OCR were confirmed by the author (all `yes`;
`decision_entry = tool_entered`, the author's own label, reported as written).

### 4.3 Cells changed by the author after adjudication (re-checks)

- **Universe:** 131 re-check cells over five cycles; 77 values changed (`decision_entry`: `sidda_entered` 123,
  `author_direct` 8). Final universe rows: agreed 126, author 104, author_recheck 76.
- **Ratings:** 47 ratings flagged by check I7 (rationale vs facts); 14 changed by the author (`author_direct`).
  Final ratings: agreed 833, author 20, author_recheck 47.
- **Facts:** none changed after adjudication. Final facts: agreed 587, author 159 (746 rows, 63 diseases).

## 5. Coverage (P2)

`outputs/full/p2_coverage.json`. Human side = IDSP P or L list; animal side = animal Schedule. No intervals are
computed (plan R42).

| In-scope diseases | n | Both sides | Human only | Animal only | Neither |
|---|---|---|---|---|---|
| All | 90 | 9 (10.0%) | 17 (18.9%) | 31 (34.4%) | 33 (36.7%) |
| National priority zoonoses | 10 | 6 (60%) | 3 (30%) | 1 (10%) | 0 |

## 6. Dimension heat map (P3)

`outputs/full/p3_heatmap.csv` (disease x dimension), `p3_counts.csv`, `p3_g2_diseases.csv`.

| Dimension | Aligned | Partly aligned | Not aligned | Not determinable | Not applicable |
|---|---|---|---|---|---|
| 1 | 9 | 0 | 33 | 0 | 48 |
| 2 | 0 | 10 | 32 | 0 | 48 |
| 3 | 0 | 5 | 35 | 2 | 48 |
| 4 | 6 | 0 | 34 | 2 | 48 |
| 5 | 1 | 1 | 40 | 0 | 48 |
| 6 | 0 | 1 | 41 | 0 | 48 |
| 7 | 0 | 2 | 40 | 0 | 48 |
| 8 | 0 | 9 | 32 | 1 | 48 |
| 9 | 5 | 9 | 34 | 9 | 33 |
| 10 | 2 | 35 | 0 | 2 | 51 |

`not_applicable` on dimensions 1-8 comes from two rules:

- **G1** (manual 5): diseases listed on neither side, applied by the extractors and checked in code.
- **G2** (manual 10), applied in code to 31 diseases with no domestic-animal host that the animal Schedule does
  not list:
  - 15 classified `wildlife_vector_only`;
  - 16 under **DEV-16**, where the author found no domestic host established and left the host stratum
    `not_classified`: borreliosis, *Chlamydia trachomatis* infection, COVID-19, cyclosporiasis, dengue,
    giardiasis, hepatitis A, invasive pneumococcal disease, leprosy, lymphogranuloma venereum, measles,
    melioidosis, shigellosis, spotted fever rickettsiosis, tetanus, vibriosis.

These 31 are the "no sector owns the reservoir" group. Sensitivity S5 (Phase 3) scores the same cells
`not_aligned`. Fowl cholera is `not_classified` but on the animal Schedule, so it is rated normally.

**Hand check (plan Task 7 step 1).** The heat-map rows of three diseases were checked against
`adjudicated/ratings.csv` and the universe row, one per route:

- **Rabies** (both lists, stratum `both`): all ten cells equal the adjudicated ratings.
- **Scrub typhus** (`wildlife_vector_only`, not on the Schedule; G2): dimensions 1-8 `not_applicable`;
  D9 = aligned from `H_conf=conforms`; D10 = `not_applicable` from `H_conf=skipped`.
- **Measles** (DEV-16): dimensions 1-8 `not_applicable`; D9 = not aligned from `H_conf=does_not`;
  D10 = `not_applicable`.

All three match.

## 7. Problems found and how they were handled

1. **Host stratum unclassified for 20 in-scope diseases (8 Dec).** The first full run stopped (plan section 7).
   Sixteen had been left `not_classified` by the author in Hold C2. Four had never had a host-stratum item,
   because they came into scope in later re-check cycles. The author decided DEV-16 for the 16 and classified the
   four in re-check cycle 4. No P1-P3 output existed at that point.
2. **Endemicity stop not implemented.** Plan section 7 says an in-scope row with a blank endemicity stops the run,
   but `zrh.primary` checked only the host stratum (a Task 3 gap). It was added on 9 Dec (e8b7bb1).
3. **The provisional P1-P3 had been seen before item 2 was found.** The controller ran and read P1-P3 (c3ddc7b)
   with VRSA in scope and its endemicity blank. The author was not shown those figures before re-coding VRSA.
   The author coded VRSA `sporadic`, so VRSA stays in scope and P2 and P3 are unchanged.
4. **VRSA basis outside the capture set.** The author's VRSA endemicity basis cites Gitanjali et al., *Journal of
   Pure and Applied Microbiology* 2025 (doi:10.22207/JPAM.19.4.24). The controller verified the DOI against
   Crossref; the paper is not among the captured sources. The babesiosis host-stratum basis cites the
   `pubmed_india_2016_2026__bovine_babesiosis` capture. Both are recorded as the author wrote them.
5. **Re-asking a cell.** The re-check code asked each universe cell only once. `03b --reask <csv>` was added, and
   the cells re-asked in cycle 5 are listed in `data/extraction/full/adjudicated/universe_reask_cycle5.csv`.
6. **Cronobacter exclusion reason.** Cronobacter kept pass 1's `not_zoonotic` although the author coded it
   zoonotic (Taylor) in Hold C, because `exclusion_reason` is not a compared column (P2-R83). Corrected by the
   author in cycle 5 to `benchmark_only_exotic`; P1 not-zoonotic 173 -> 172, benchmark-only-exotic 16 -> 17.
7. **Re-used hold letters.** The controller used the letters G and H twice in Phase 2 (section 8). Commit
   messages 8b40428 and c3ddc7b call re-check cycle 4 "Hold G". Section 8 names every hold by date and subject.

## 8. Author holds

Times are IST, from `data/extraction/full/author_release_log.csv` where the hold went through a workbook,
otherwise from the controller's ledger. "Entry" is the `decision_entry` value as found, or how the decision was
given.

| Hold | Subject | Opened | Returned | Entry |
|---|---|---|---|---|
| A | Author downloads: 7 WOAH pages, Taylor 2001, WAHIS India view (P2-R59) | 6 Dec | 6 Dec ~23:10 | author files, read before ingest |
| H (1st) | Six consolidation differences, Act 27/2009 texts (DEV-9) | 6 Dec | 6 Dec | option selected in the session |
| B | Universe blind sample (468 cells) | 7 Dec 18:37 | 7 Dec 20:49 | `sidda_entered` (see 4.1, P2-R78) |
| C | Universe disagreements (180) | 7 Dec 20:49 | 7 Dec 21:38 | `sidda_entered`; author rulings -> DEV-13 |
| C2 | Universe re-check cycle 1 (80 cells) | 7 Dec 21:57 | 7 Dec 22:42 | `sidda_entered` |
| C3 | Universe re-check cycle 2 (14 cells, scope gate) | 7 Dec 22:42 | 7 Dec 22:52 | `sidda_entered` |
| C4 | Universe re-check cycle 3 (30 cells, WOAH disease cards; ADD-7) | 7 Dec 23:07 | 8 Dec 00:09 | `sidda_entered` |
| G (1st) | Step-6 gap documents (NVHCP 2018/2019, MoHFW mpox 2022) | 6 Dec | 8 Dec ~01:07 | author files, read before ingest |
| H (2nd) | Governing status of 43 national instruments (DEV-14) | 8 Dec | 8 Dec | option selected in the session |
| D | Facts and ratings blind samples (88 + 173) | 8 Dec 13:50 | 8 Dec 15:29 | `author_direct` (after re-return; 4.1) |
| — | Evidence on the ratings blind sheet (DEV-15) | 8 Dec | 8 Dec | option selected in the session |
| E | Facts and ratings disagreements (159 + 35; 23 OCR quotes) | 8 Dec 15:29 | 8 Dec 20:48 | `author_direct`; OCR `tool_entered` |
| F | I7 re-check of 47 ratings | 8 Dec | 8 Dec 21:11 | `author_direct` |
| — | Host-stratum rule (DEV-16) | 8 Dec | 8 Dec | option selected in the session |
| cycle 4 | Host stratum of 4 diseases (called "Hold G" in two commit messages) | 8 Dec 23:27 | 8 Dec 23:50 | `author_direct` |
| — | VRSA and Cronobacter handling | 9 Dec | 9 Dec | option selected in the session |
| cycle 5 | VRSA endemicity/scope, Cronobacter exclusion reason | 9 Dec 00:03 | 9 Dec 00:20 | `author_direct` |

## 9. DEVIATIONS entries made in Phase 2

Full text in `docs/DEVIATIONS.md`. DEV-1 to DEV-8 and ADD-1 were recorded on 6 December 2026, at the close of
Phase 1 and before any Phase 2 cell was coded.

| Entry | Date | Subject | Results seen |
|---|---|---|---|
| DEV-9 | 6 Dec | Animal side governed by Act 27/2009 as amended by the Jan Vishwas Act 8/2026 | no full-run results |
| DEV-10 | 6 Dec | Synonym step for the stage A candidates (498 rows added) | candidate lists only |
| DEV-11 | 6 Dec | Manual 9.3: an empty WOAH page counts as no page | no universe cell coded |
| ADD-2 | 6 Dec | Stage A candidate-listing prompt | no |
| ADD-3 | 6 Dec | Stage B universe prompt; PubMed literature capture | no |
| ADD-4 | 6 Dec | Derived reference tables (Taylor bold flags, WAHIS union) | no |
| ADD-5 | 7 Dec | Stage B in batches; whole-source citations | no |
| ADD-6 | 7 Dec | WOAH indexes as citable evidence of "no page"; stage B re-run | coder notes only |
| DEV-12 | 7 Dec | WEE synonym for the EU 2018/1882 entry | yes |
| DEV-13 | 7 Dec | Author's Hold C rulings on manual 9.1-9.5 | yes; reported with and without (S1(b), Phase 3) |
| ADD-7 | 7 Dec | WOAH disease cards as a reference source | yes; DEV-13-only result reported beside it |
| DEV-14 | 8 Dec | Governing status of the 43 step-6 instruments; all facts batches re-run | no comparison run |
| DEV-15 | 8 Dec | Evidence shown on the ratings blind sheet | pass-vs-pass statistics only |
| DEV-16 | 8 Dec | In-scope `not_classified` host stratum treated as G2 (full run) | no |

The cycle 5 corrections (section 7, items 3-6) re-code cells under existing rules and need no DEVIATIONS entry.
Item 3 is disclosed here.

## 10. Limitations specific to Phase 2

1. **Universe blinding.** The universe author check is author-attested, not documented as blinded (4.1).
2. **Facts reliability** is moderate (alpha 0.775), driven by facts coded by one pass only. The author
   adjudicated all 159 facts disagreements.
3. **Post-hoc rulings.** DEV-12, DEV-13 and ADD-7 were made after universe results were seen. Phase 3 reports
   the affected results with and without them.
4. **Provisional status.** All results are provisional until the cut-off re-check (31 December 2026).
5. **One assistant session.** The controller and both AI passes ran inside one assistant session that the author
   could see. The passes were blind to each other's outputs, but not every coder message was hidden from the
   author (P2-R94).

## 11. Next

1. **On or after 31 Dec 2026:** run `python -I src/05_cutoff_recheck.py` and the literature re-run (04d). Record
   each changed source in DEVIATIONS, re-extract its affected rows through the Task 5 loop, re-run P1-P3 and
   update this report.
2. **Phase 3:** sensitivity analyses S1-S5, A1-A5, the State tracer layer, the harmonised-list rule (Table 1),
   figures and the manuscript.
3. **Push:** nothing from Phase 2 is pushed until the author says so (Global Constraints; P2-R68).
