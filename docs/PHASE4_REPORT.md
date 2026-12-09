# Study 12 Phase 4 report: advanced analyses, sensitivity, Table 1, figures

Date: 9 Dec 2026. Status: **final**. The cut-off was moved to 9 Dec 2026 (DEV-19); the author's State-matrix rulings were applied (DEV-20); the cut-off re-check ran on 9 Dec 2026 and changed no coded provision (DEV-21, `data/cutoff_recheck_2026-12-09.csv`, triage `data/cutoff_recheck_2026-12-09_triage.txt`). Every script listed here was then re-run unchanged and every data output was byte-identical, except the State layer (P4), which reflects DEV-20 (rabies notified 5, not located 31). The sections below were written before the re-check and keep their provisional labels as a record. Plan: `nexus_studies/docs/superpowers/plans/2026-12-09-study12-phase4-advanced-analyses.md`. The frozen
inputs (`docs/ANALYSIS_PLAN.md`, `docs/CODING_MANUAL.md`, `src/zrh/rule.py`) were not edited. No p-values or intervals
are reported (plan section 9).

## 1. What was run

| Analysis | Script | Outputs (`outputs/full/`) | Commit |
|---|---|---|---|
| A4 harmonisation index; S4, S5 | `src/13_index.py` | `a4_index.csv`, `a4_excluded.json`, `a4_summary.json`, `s4_*`, `s5_*` | e5c77a5 |
| A2 silo networks (weighted modularity) | `src/14_silo.py` | `a2_silo.json`, `a2_edges.csv` | e5c77a5 |
| A3 case-definition elements (+ TF-IDF) | `src/15_casedef.py` | `a3_elements.csv`, `a3_ratings_d5_7.csv`, `a3_tfidf.csv`, `a3_summary.json` | e5c77a5 |
| Table 1 (frozen rule) | `src/16_table1.py` | `table1_literal.csv`, `table1_as_wildlife_vector_only.csv`, `table1_summary.json` | e5c77a5 |
| A5, S1a, S1b, S2, S3, S6 | `src/17_sensitivity.py` | `sensitivity_summary.json`, `sens_<variant>_*.csv` | e5c77a5 |
| A6 version timeline | `src/18_timeline.py` | `a6_timeline.csv`, `a6_classes.csv`, `a6_changes.csv`, `a6_disagreements.csv`, `a6_summary.json`, `figures/fig_a6_timeline.png` | 1ee3249 |
| Figures 1-3 | `src/19_figures.py` | `figures/fig1_flow.png`, `fig2_crosswalk_heatmap.png`, `fig3_benchmarks_silos.png` | afdacde |

Fig 4 (the State tracer map) is from Phase 3 (`src/12_state_layer.py`). The test suite has 742 tests, and all pass.

## 2. Results (provisional)

**A4 index.** 51 of the 90 in-scope diseases have at least one scored dimension and are ranked. The other 39 have
none: either G1 (listed on neither side) or G2 / DEV-16 (no established domestic host) puts every dimension out of
scope. The median equal-weight index is 0.05. Four diseases tie at 1.0 on one or two scored dimensions: dengue,
Ebola, KFD and scrub typhus. The full-coverage diseases are led by:
- rabies: 0.60 equal weights, 0.70 rank-order-centroid;
- Japanese encephalitis and Nipah: 0.45 / 0.59;
- anthrax, brucellosis and West Nile fever: 0.40 / 0.56.

No disease is in a "D10-only" list. The 33 neither-side diseases carry no WOAH or IHR flag, so D10 is
not_applicable on both sides (manual 6.10).
- S4 (not_determinable scored 0): 57 ranked, 4 indices changed.
- S5 (no G2): 57 ranked; 5 indices change, by up to 0.94.

**A2 silos.** The structural permutation share is not a sampling inference.
- India: weighted Q = −0.037 (IDSP P–L Jaccard 0.77; human–animal 0.13 and 0.16). One of the three sector
  labellings gives a Q at least as high.
- EU: Q = −0.229; two of three labellings.
- US: two lists, so Q is not defined; NNDSS–NLRAD Jaccard 0.19.
- With three nodes the comparison is near-uninformative (R49, R56). This is stated next to the result.

**A3 case definitions (10 priority zoonoses).** There are 50 element rows:
- 40 score 0;
- 7 score 0.5;
- 1 scores 1;
- 2 are excluded (both sides none).

No rating is inconsistent with the elements. TF-IDF cosine is computable only for avian influenza (0.53) and rabies
(0.58), so it is reported as exploratory.

**Table 1 (the frozen rule, DEV-17).** 90 in-scope diseases.
- **Literal reading (manuscript default):**
  - by rule: R1 notifiable on both sides 39; R2 11; R3 12; no_change 12; host_not_classified 16;
  - by gap: none 49; human side unlisted 23; both sides unlisted 17; animal side unlisted 1.
- **Analogy reading (as wildlife_vector_only):** R2 27; 16 diseases differ between the two readings.
- No author overrides have been made.

**A5 and the sensitivity repeats (DEV-18).** Differences from the primary:

| Variant | In scope | India human–animal Jaccard (primary 0.158) | A4 | Table 1 rows changed |
|---|---|---|---|---|
| A5 endemic only | 55 (−35) | 0.267 | (not repeated) | (not repeated) |
| S1a WOAH-only zoonotic | 56 (−34) | 0.200 | 41 ranked; no index changes; ranks shift by ≤3 | 34 (rows leaving) |
| S1b broad zoonotic | 95 (+5) | 0.145 | 5 entrants listed, not rated | 5 |
| S2 slot examples listed | 91 (+1, chandipura) | 0.155 | entrant listed, not rated | 1 |
| S3 restricted entries folded | 88 (−2) | 0.179 | influenza D1 not_aligned → partly_aligned | 2 |
| S6 leishmaniasis merged | 89 (−1) | 0.179 | merged disease listed, not ranked | 3 |

The S6 tuberculosis pair is not merged, because no national human TB notification instrument is registered.

**A6 version timeline (ADD-11).**
- **Coding.** Four list versions not coded in stage A were coded by two passes: the legacy P-form set (c. 2006), the
  2017 P- and L-form sets, and the Schedule the 15 Dec 2025 draft bill would substitute.
  - Pass 1 (opus): 224 rows. Pass 2 (sonnet): 212 rows. Both self-checks printed OK.
  - 7 in-scope listings were found by one pass only. The controller checked each against the page
    (`a6_resolutions.csv`, `a6_disagreements.csv`), and one further resolution maps a bracketed draft-bill
    trypanosomiasis entry that neither pass mapped:
    - ToT brucellosis: slot example, not listed;
    - legacy "Probable JE": case class inside AES, not listed;
    - draft-bill screwworms and the three equine encephalomyelitides: listed;
    - draft-bill trypanosomiasis: listed.
- **States.** Each state pairs the list versions in force on its date. Both-sides counts over the fixed 90:

| State | Lists in force | Both sides |
|---|---|---|
| 2009 | 2009 Schedule + legacy P set | 1 |
| 2017 | 2017 P/L sets | 5 |
| 2020 | ToT lists | 5 |
| 2024 | IHIP P/L sets | 8 |
| Dec 2025 | draft Schedule (not in force) | 9 |
| Jul 2026 | 2026 Schedule | 9 |

- The last state reproduces P2 exactly (9 / 17 / 31 / 33); the script checks this.
- **Gaps closed:**
  - by the 2017 forms: anthrax, CCHF, JE, rabies;
  - by the 2024 IHIP sets: brucellosis, Nipah, West Nile fever;
  - by the Schedule substitution: MERS.
- **2009 to 2026 Schedule.** Adds MERS, *Aeromonas hydrophila* infection and *Edwardsiella tarda* infection, and drops
  none.
- **Draft bill.** Lists campylobacteriosis, which the enacted 2026 Schedule does not.

**Figures.** All four PNGs were opened and inspected. Label collisions in Fig 1 and Fig 3 were fixed before commit.

## 3. Deviations and addenda recorded in this phase

- **DEV-17.** Table 1 for the 16 in-scope diseases whose host is not classified: two readings are computed, both
  through the frozen rule. The default is literal, and the author chooses.
- **DEV-18.** For the sensitivity repeats:
  - entrants with no ratings are listed, not ranked;
  - under S3, D1 is re-derived by the manual 6.1 rule;
  - the S6 merged disease is listed, not ranked;
  - variant exclusion reasons are accepted only on variant universes.
- **ADD-11.** A6 coding of four list versions, committed before either pass ran (93847f7).

## 4. Open items: the single end-of-phase author hold

1. **State matrix, Nagaland rabies.** One disagreement row:
   - workbook: `data_local/author/full/state_matrix_disagreements.xlsx`;
   - then `src/03_author_agreement.py`, after its TABLES is extended to `state_matrix`, and a re-run of
     `src/12_state_layer.py`.
2. **Table 1 reading (DEV-17).** Literal (default) or as_wildlife_vector_only.
3. **Table 1 overrides (optional, plan section 7).** Each needs a written rationale. Enter them in
   `data/extraction/full/adjudicated/table1_overrides.csv`.

## 5. Before submission

The cut-off re-check (plan section 9) runs on or after 31 Dec 2026:
1. `src/05_cutoff_recheck.py` and the 04d re-run;
2. any source change goes through DEVIATIONS;
3. scripts 10-19 are re-run unchanged.

The journal is not yet chosen.
