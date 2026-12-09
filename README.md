# Same pathogen, different rulebooks: a harmonisation audit of India's human and animal zoonosis reporting rules against international benchmarks

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** complete (release v1.0.0, 9 December 2026, the version submitted with the manuscript). The analysis
plan (`docs/ANALYSIS_PLAN.md`) is v1.0, frozen on 2026-12-06 after the coding-manual pilot and released, with
`docs/SEARCH_PROTOCOL.md`, before any dimension rating of the full universe or any State search (pre-registration
release v0.1.0). Every later change is logged in `docs/DEVIATIONS.md` (DEV-1 to DEV-21, ADD-1 to ADD-11), with its
date, whether results had been seen and its commit. The full run, its reliability and author-agreement outputs and
every analysis are reported in `docs/PHASE2_REPORT.md`, `docs/PHASE3_REPORT.md` and `docs/PHASE4_REPORT.md`; the
source cut-off was 9 December 2026 (DEV-19), and the cut-off re-check changed no coded provision (DEV-21).

## Data

The sources are published Indian human and animal disease-reporting instruments (Acts, Schedules, case-definition
sets, surveillance manuals, programme guidelines) and international benchmark lists (WOAH, WHO IHR, EU, US). The
source documents themselves are not redistributed: `data/source_register.csv` identifies each one by URL, access
date, SHA-256 hash of the archived file and, where one exists, a Wayback archive link. The repository keeps code,
the extraction tables (with short verbatim quotes and page numbers) and aggregate outputs.

The governing animal-side text is the Prevention and Control of Infectious and Contagious Diseases in Animals Act,
2009 (27 of 2009) as amended by the Jan Vishwas (Amendment of Provisions) Act, 2026 (8 of 2026), Schedule serial 65,
in force from 1 July 2026; its substituted Schedule is the animal-side disease list. The 2009 text as enacted is kept
as the historical version (`docs/DEVIATIONS.md`, DEV-9).

## Layout

| Folder | Content |
|---|---|
| `docs/` | Analysis plan, search protocol, deviations log, coding manual, extraction prompt |
| `src/` | Analysis code |
| `outputs/` | Aggregate results tables (no unit-level data) |
| `tests/` | Checks of the data build and of the results |

## Licence

Code: MIT (`LICENSE`). Derived aggregate outputs: CC BY 4.0 (`LICENSE-DATA`).

## Citation

See `CITATION.cff`. Pre-registration release v0.1.0 (analysis plan v1.0, coding manual v1, pilot): doi:[10.5281/zenodo.24887574](https://doi.org/10.5281/zenodo.24887574). All versions: doi:[10.5281/zenodo.24887573](https://doi.org/10.5281/zenodo.24887573). v0.1.1 (6 Dec 2026) corrects the pilot facts reliability (Krippendorff's alpha 0.761, not 0.865: cells coded in one pass only now count as disagreements) and adds the post-freeze checks and author rulings logged in `docs/DEVIATIONS.md` (DEV-1 to DEV-8); the frozen analysis plan and `src/zrh/rule.py` are unchanged. v0.1.2 (6 Dec 2026) adds the author's re-check of six pilot ratings (all kept; rationales restated), resolves the IHIP case-definition source (the 2024 P and L form sets are the current IHIP definitions), and registers the reference sources for the universe columns as addendum ADD-1 (`docs/REFERENCE_SOURCES.md`), before any universe classification. v0.1.1 has no separate Zenodo record (Zenodo was unavailable); its changes are deposited with v0.1.2 (doi:[10.5281/zenodo.24903747](https://doi.org/10.5281/zenodo.24903747)). v0.1.3 (7 Dec 2026) records the Phase 2 protocol changes made before any universe-classification (stage B) result: the animal side is governed by the 2009 Act as amended by the Jan Vishwas (Amendment of Provisions) Act, 2026, in force from 1 July 2026 (DEV-9); the synonym rows for the 306 stage A candidate diseases (DEV-10); an empty WOAH disease page counts as no page (DEV-11); the stage A candidate listing (ADD-2); the stage B instruction and the PubMed literature design with its committed search terms (ADD-3); derived reference tables from the Taylor et al. (2001) appendix and the WAHIS India exports (ADD-4); and stage B in batches with whole-source citations (ADD-5). It adds the reference-capture register (245 captures: URL, access date, sha256, archive link) and the code and tests for these steps. The frozen analysis plan and `src/zrh/rule.py` are unchanged; no stage B, facts or rating result of the full run is included. v0.1.3: doi:[10.5281/zenodo.24903857](https://doi.org/10.5281/zenodo.24903857).

v1.0.0 (9 Dec 2026) is the complete study as submitted: the full disease universe (306 candidates, 90 in scope), both extraction passes, the adjudicated facts, ratings, universe and State matrix with their reliability and author-agreement outputs, the State search log, the version timeline, every analysis output and figure (`outputs/full/`), the cut-off re-check with its triage, and the deviations log through DEV-21. The frozen analysis plan and `src/zrh/rule.py` are unchanged. Source documents, captured pages and the author's working files are not redistributed. v1.0.0: doi:[10.5281/zenodo.24996850](https://doi.org/10.5281/zenodo.24996850).
