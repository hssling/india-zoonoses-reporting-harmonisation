# Same pathogen, different rulebooks: a harmonisation audit of India's human and animal zoonosis reporting rules against international benchmarks

Code and derived outputs for a study by Siddalingaiah H S.

**Status:** in preparation. The analysis plan (`docs/ANALYSIS_PLAN.md`) is a draft, v1.0-rc; it is frozen as v1.0
after the coding-manual pilot and released here, with `docs/SEARCH_PROTOCOL.md`, before any dimension rating of the
full universe or any State search. That release carries a Zenodo DOI and serves as the pre-registration. Later
changes are logged in `docs/DEVIATIONS.md`. Code and outputs follow in later releases.

## Data

Published Indian human and animal disease-reporting instruments (Acts, Schedules, surveillance manuals, programme guidelines) and international benchmark lists (WOAH, WHO IHR, EU, US). Unit-level survey files are not redistributed; obtain them from the original provider.
Only code and aggregate outputs are kept here.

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

See `CITATION.cff`. The DOI is added at the first release.
