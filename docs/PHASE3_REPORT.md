# Phase 3 report: benchmark concordance (A1) and the State tracer layer (P4), study 12

Date: 9 December 2026. Author: Siddalingaiah H S (single author). This report is required by the Phase 3 plan
(`nexus_studies/docs/superpowers/plans/2026-12-09-study12-phase3-benchmarks-state-layer.md`, Task 6).

**Status: provisional.** All figures come from sources captured on 6-9 December 2026, before the cut-off of
31 December 2026. The State matrix is also pending the author check (section 5): the one unit on which the passes
disagree is shown as `pending_adjudication`. Nothing from Phase 3 has been pushed.

Commits: A1 8fe1e13; ADD-8 c3e41a4; ADD-9 ef735f8; State tooling e5c4592; State-stage checker c57229b; search,
archive and ADD-10 55ba4a3; ADD-10 output folders bb753e2; passes, comparison, P4 and this report in the commit
that adds this file.

## 1. A1: list-level concordance with the benchmarks

`src/11_benchmarks.py`; outputs `outputs/full/a1_overlap.csv`, `a1_conformity.csv`, `a1_conformity_summary.json`.
Denominator: the 90 in-scope diseases of the Phase 2 universe. India's human list is the IDSP P or L list; India's
animal list is the animal Schedule (Act 27 of 2009 as substituted by Act 8 of 2026, DEV-9).

**Human list versus animal list, within each jurisdiction**

| Jurisdiction | human n | animal n | on both | Jaccard | Sorensen |
|---|---|---|---|---|---|
| India (IDSP P/L vs Schedule) | 26 | 40 | 9 | 0.158 | 0.273 |
| EU (Decision 2018/945 vs Reg. 2018/1882) | 34 | 26 | 11 | 0.224 | 0.367 |
| USA (NNDSS vs NLRAD) | 49 | 40 | 14 | 0.187 | 0.315 |

**India's lists versus each benchmark (Jaccard / Sorensen)**

| Benchmark | India human list | India animal list |
|---|---|---|
| WOAH listed diseases | 0.154 / 0.267 | 0.850 / 0.919 |
| IHR Annex 2 | 0.185 / 0.313 | 0.045 / 0.087 |
| EU human (2018/945) | 0.333 / 0.500 | 0.156 / 0.270 |
| EU animal (2018/1882) | 0.130 / 0.231 | 0.500 / 0.667 |
| EU zoonoses directive (2003/99) | 0.122 / 0.217 | 0.132 / 0.233 |
| US human (NNDSS) | 0.316 / 0.480 | 0.187 / 0.315 |
| US animal (NLRAD) | 0.138 / 0.242 | 0.818 / 0.900 |

Reading: India's human and animal lists overlap less than the EU's or the USA's (Jaccard 0.158 against 0.224 and
0.187). India's animal list closely follows WOAH (34 of its 40 diseases are WOAH-listed; WOAH lists none of the
in-scope diseases that the Schedule omits) and the US NLRAD. India's human list is closest to the EU and US human
lists (Jaccard about 0.32-0.33). Conformity counts (both / India only / benchmark only / neither) per benchmark are
in `a1_conformity_summary.json`.

## 2. State search (Task 3)

Three tracers (rabies, brucellosis, scrub typhus) x 36 States/UTs = 108 units, under `docs/SEARCH_PROTOCOL.md`,
manual 11.2 and addenda ADD-8, ADD-9 and ADD-10. Log: `data/state_search_log.csv` (516 rows); candidates:
`data/state_candidates.csv` (56 rows: 8 located-instrument rows, 37 `doubtful:` rows, 11 cross-checks).

**Outcomes by step (one row per State x disease x step run)**

| Step | instrument located | nothing relevant | site unavailable | no search function | cross-check only | rows |
|---|---|---|---|---|---|---|
| 1 e-gazette | 4 | 47 | 42 | 15 | 0 | 108 |
| 2 health department | 2 | 76 | 26 | 0 | 0 | 104 |
| 3 NHM site | 1 | 75 | 26 | 0 | 0 | 102 |
| 4 PIB/Parliament | 0 | 97 | 0 | 0 | 4 | 101 |
| 5 fixed web search | 2 | 99 | 0 | 0 | 0 | 101 |
| total | 9 | 394 | 94 | 15 | 4 | 516 |

The search named a document as an instrument for 9 units: Goa x3 (one State-wide list), rabies in Jammu and
Kashmir, Ladakh, Meghalaya, Himachal Pradesh and Madhya Pradesh, and brucellosis in Madhya Pradesh. The coders
then decided from the documents which of these are in-force State instruments that settle a status (section 3).
Many official sites could not be used: 94 step rows are `site_unavailable` (DNS failures, refused or reset
connections, certificate errors, script-only pages) and 15 e-gazettes have no keyword search.

**How the search departed from the protocol** (all in ADD-10):
- The web-search tool allowed 200 searches per controller turn, shared by every agent in that turn. It ran out
  during the main run, so a completion run (same procedure, same day) added the missing steps for 47 units in 17
  States/UTs and searched Punjab from the start.
- In Manipur (rabies) step 5 was run before step 4. Neither step located anything, so the stop rule was not
  affected.
- In Tamil Nadu and Telangana, the step-4 rows for brucellosis and scrub typhus rest on a query that named rabies
  only.
- One ad hoc Nagaland search, outside the fixed steps, is set aside unused. The fixed step 4 later found the same
  document.
- `results_examined` is each agent's own tally (27,314 in all; median 15.5 per row). It is approximate: agents
  counted listed results, plus pages or listing rows scanned where the `where` cell says so.
- The engine is not Google. It ignores `site:` and returns at most 10 results per query (ADD-9). Several Parliament
  PDFs (`eparlib.nic.in`) could not be reached at all.

**Archive.** 33 documents (every non-cross-check candidate URL) were registered as `state` sources. 27 were
fetched by the script and 4 by `curl` with the project user agent (incomplete certificate chains; `controller_curl`,
ADD-10). Two could not be archived and could not be read by the coders: a third-party copy of the Telangana
Infectious Diseases Act (HTTP 403) and a Nagaland news item. Image-only pages were OCR'd.

## 3. State matrix: the two passes

Inputs and rules: `docs/STATE_STAGE_PROMPT.md` (ADD-10). Pass 1 `claude-opus-5-5` and pass 2 `claude-sonnet-5-5`,
run separately; both self-checks (`02b --stage state`) print OK; every quote is on its cited page.

| status | pass 1 | pass 2 |
|---|---|---|
| notified | 5 | 6 |
| not_notified | 0 | 0 |
| not_located | 103 | 102 |

**Reliability** (`outputs/full/reliability_state_matrix.json`): 108 units, percent agreement 0.991, Krippendorff's
alpha (nominal) 0.905. The five units both passes coded `notified` cite the same source, page and instrument date
in both passes.

**The one disagreement:** Nagaland, rabies. Pass 2 coded `notified`. It took the State notification reproduced as
Annexure I of the State rabies action plan (HFW-17/B-2/RAB/2014, 30 March 2022) as the located instrument. Pass 1
coded `not_located`: the copy says the notification comes into force on publication in the Official Gazette, and
no archived source shows that publication.

Both passes reported the same unsettled questions in `notes.md`. These are candidates for the manuscript's
limitations:
- whether a list extended by later separate notifications (Goa 1996, extended in 2020 and 2021) is "the State's
  complete list" (both coded Goa brucellosis and scrub typhus `not_located`, so there are no `not_notified` rows);
- whether a defined "infectious disease" (M.P. Public Health Act 1949 s. 50) is "notifiable";
- whether a programme reporting-format circular declares a disease reportable (Tripura 2019 memo);
- third-party and undated web copies (Madhya Pradesh, Rajasthan, Tamil Nadu, Puducherry).

## 4. P4: State matrix and map (provisional)

`src/12_state_layer.py`; outputs `outputs/full/p4_state_matrix.csv`, `p4_status_counts.csv`, `p4_basis.txt`
("provisional (pass-agreed; disagreements pending author adjudication)"), `figures/fig_p4_state_map.png/.pdf`.

| tracer | notified | not_notified | not_located | pending |
|---|---|---|---|---|
| rabies | 5 (Goa, Himachal Pradesh, Jammu and Kashmir, Ladakh, Meghalaya) | 0 | 30 | 1 (Nagaland) |
| brucellosis | 0 | 0 | 36 | 0 |
| scrub typhus | 0 | 0 | 36 | 0 |

`not_located` is not a legal absence (manual 11.1). It is a separate map class (hatched), and the legend says so.
The cross-check material, which is never the basis of a status, says human rabies is notifiable in 23 to 26 States/UTs
(PIB, 2025). State documents also mention notifications that the search did not locate, for Karnataka (5 Dec 2022),
Odisha (Sept 2023), Tamil Nadu (Public Health Act 1939 s. 62), Delhi (Jan 2026), Jharkhand (Oct 2023), Rajasthan (2024
regulation, aggregator only), Maharashtra and Arunachal Pradesh (news only). The gap between 5 located and about
25 reported is itself a finding about how accessible State instruments are. It must be reported with the search
record, not as non-notification.

Map: the LGD official-boundary district file of study 01, dissolved to the 36 States/UTs, EPSG:7755; copied to
`data_raw/boundaries/districts_lgd.geojson` (sha256 f74d5a49634d9f28750b6dabc9c39a426cc3db9267aa85c7b000c40aa21896f9;
`data_raw/` is not committed). The figure was inspected before this report: classes and legend are correct. Like
study 01, it draws India's official boundary and does not hatch disputed areas separately.

## 5. Author check (the one end-of-phase batch)

- Blind workbook: `data_local/author/full/state_matrix_blind.xlsx`, 21 units (a seeded, stratified 20% of the 107
  agreed units), logged `blind_written` (2026-12-08T20:37:29Z UTC). Instructions:
  `data_local/author/full/STATE_MATRIX_CHECK_INSTRUCTIONS.md`.
- **This check is not blind.** The workbook's `cited` column shows the passes' cited page, which reveals a
  `notified` code. The controller's progress messages of 9 Dec 2026 also named the located instruments and the
  Nagaland disagreement before the workbook went out. The author-vs-pass agreement is therefore reported as an
  unblinded verification (as P2-R94 did for Phase 2), not as blind agreement.
- After the workbook is returned, the one disagreement (Nagaland, rabies) is released in its own one-row workbook
  (`02c_release_disagreements.py`; the release log requires the blind sample first). Then
  `03_author_agreement.py --run full --table state_matrix` writes the adjudicated matrix, and `12_state_layer.py`
  re-runs P4 from it.

## 6. Deviations and addenda in Phase 3

| id | what |
|---|---|
| ADD-8 | How the State search steps are run with the available tools (before any search). |
| ADD-9 | ADD-8 corrected after the Tamil Nadu pilot: no `site:`, at most 10 results, `curl` with the project user agent, one query may name three diseases, Tamil Nadu re-searched. |
| ADD-10 | Search completion after the budget cut-off and its three departures; Nagaland relabel; archiving (33 sources, `controller_curl`, 2 not archivable, `sniff_kind` fix); controller synonym step (`undulant fever` mapped to brucellosis; `typhus` not mapped to scrub typhus); the State-stage prompt, passes and output folders. |

No DEV entry was needed in Phase 3: the frozen plan, manual and rule code are unchanged.

## 7. Still to do

1. Author check (section 5), then the one-row disagreement workbook; adjudicated P4.
2. On or after 31 Dec 2026: `src/05_cutoff_recheck.py` (re-fetches every archived source, now including the 31
   archived State sources) and the 04d literature re-run; re-extract any changed source; re-run P1-P4 and A1.
3. Phase 4: A2-A6, S1-S5 and the harmonised-list rule (Table 1). Phase 5: audit and manuscript.
