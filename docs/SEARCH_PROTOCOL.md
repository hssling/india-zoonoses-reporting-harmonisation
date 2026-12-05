# Search protocol: State tracer layer (study 12)

Companion to `docs/ANALYSIS_PLAN.md` (section 8). **Version 1.0-rc (draft, 6 December 2026); frozen and deposited
with the analysis plan.** The rules restate `docs/CODING_MANUAL.md` section 11 (manual v0, commit cfbecbf — *to be
replaced by the manual v1 commit (pilot-revised) at the freeze commit*); if the two ever differ, the frozen manual
decides and the difference is logged in `docs/DEVIATIONS.md`.

No State search is run before the plan and this protocol are frozen and deposited on Zenodo (spec section 7).

National and benchmark instruments are not searched under this protocol: they are the sources in
`data/source_register.csv`, and an instrument enters the audit only by being registered and archived (manual 1).

---

## 1. What is searched

Three tracer zoonoses (spec 4.3) x 36 States/UTs = 108 State-disease searches. The question for each is the HUMAN
notification status of the disease in that State or UT at the cut-off **2026-12-31**.

| disease_id | Search name (as printed on the IDSP P-form case-definition list, 2024) | Why it is a tracer |
|---|---|---|
| `rabies` | Rabies | legal duty on both sides |
| `brucellosis` | Brucellosis | animal legal duty, human optional |
| `scrub_typhus` | Scrub Typhus | human-only reporting; no animal counterpart |

## 2. The 36 States and Union Territories

The current official names, in the Government of India spelling: 28 States and 8 Union Territories, after the 2020
merger of Dadra and Nagar Haveli and Daman and Diu into one Union Territory, with Ladakh a Union Territory separate
from Jammu and Kashmir (since 31 October 2019). The `state` column of `state_matrix` and `state_search_log` uses the
name exactly as in the "Name" column; the `SL-` reference uses the name in lower case with spaces as underscores
(manual 11.2).

| # | Type | Name | search_log_ref stem |
|---|---|---|---|
| 1 | State | Andhra Pradesh | `SL-andhra_pradesh-` |
| 2 | State | Arunachal Pradesh | `SL-arunachal_pradesh-` |
| 3 | State | Assam | `SL-assam-` |
| 4 | State | Bihar | `SL-bihar-` |
| 5 | State | Chhattisgarh | `SL-chhattisgarh-` |
| 6 | State | Goa | `SL-goa-` |
| 7 | State | Gujarat | `SL-gujarat-` |
| 8 | State | Haryana | `SL-haryana-` |
| 9 | State | Himachal Pradesh | `SL-himachal_pradesh-` |
| 10 | State | Jharkhand | `SL-jharkhand-` |
| 11 | State | Karnataka | `SL-karnataka-` |
| 12 | State | Kerala | `SL-kerala-` |
| 13 | State | Madhya Pradesh | `SL-madhya_pradesh-` |
| 14 | State | Maharashtra | `SL-maharashtra-` |
| 15 | State | Manipur | `SL-manipur-` |
| 16 | State | Meghalaya | `SL-meghalaya-` |
| 17 | State | Mizoram | `SL-mizoram-` |
| 18 | State | Nagaland | `SL-nagaland-` |
| 19 | State | Odisha | `SL-odisha-` |
| 20 | State | Punjab | `SL-punjab-` |
| 21 | State | Rajasthan | `SL-rajasthan-` |
| 22 | State | Sikkim | `SL-sikkim-` |
| 23 | State | Tamil Nadu | `SL-tamil_nadu-` |
| 24 | State | Telangana | `SL-telangana-` |
| 25 | State | Tripura | `SL-tripura-` |
| 26 | State | Uttar Pradesh | `SL-uttar_pradesh-` |
| 27 | State | Uttarakhand | `SL-uttarakhand-` |
| 28 | State | West Bengal | `SL-west_bengal-` |
| 29 | Union Territory | Andaman and Nicobar Islands | `SL-andaman_and_nicobar_islands-` |
| 30 | Union Territory | Chandigarh | `SL-chandigarh-` |
| 31 | Union Territory | Dadra and Nagar Haveli and Daman and Diu | `SL-dadra_and_nagar_haveli_and_daman_and_diu-` |
| 32 | Union Territory | Delhi | `SL-delhi-` |
| 33 | Union Territory | Jammu and Kashmir | `SL-jammu_and_kashmir-` |
| 34 | Union Territory | Ladakh | `SL-ladakh-` |
| 35 | Union Territory | Lakshadweep | `SL-lakshadweep-` |
| 36 | Union Territory | Puducherry | `SL-puducherry-` |

Note on Delhi: the official long name is "National Capital Territory of Delhi"; the data and the search string use
the short form `Delhi`, as in the Name column [R54]. The full reference is `SL-<stem><disease_id>`, for example
`SL-tamil_nadu-scrub_typhus`.

## 3. Search sequence (per State x disease; manual 11.2)

| Step | Where | How |
|---|---|---|
| 1 | State e-gazette (for UTs, the UT or national e-gazette) | site search for the disease name and for "notifiable"; if the site has no search, record `no_search_function` |
| 2 | State health department website | notifications, orders and circulars pages, then site search for the disease name |
| 3 | National Health Mission State website | as step 2 |
| 4 | PIB and Parliament (Lok Sabha and Rajya Sabha questions) | search for the disease name with "notifiable" and the State name |
| 5 | Fixed web search | Google Web Search, exact string `"<State>" notifiable disease <disease> notification` (State name as in section 2; disease name as in section 1), no date filter, first 20 results examined |

## 4. Stop rule

Run the steps in order and stop after the first step that locates an in-force State instrument; the status is then
`notified` or `not_notified` from that instrument. Step 4 results can lead to an instrument (for example by citing its
number and date), but the instrument must itself be located. If steps 1-5 locate none, the status is `not_located`.
If several State instruments exist, the latest in force at the cut-off decides.

A located instrument is archived and registered in `data/source_register.csv` (side `state`) before a `state_matrix`
row cites it, so that its quote can be verified (manual 12).

## 5. Status and the "not located" rule (manual 11.1)

- `notified` — a located State instrument in force at the cut-off (a regulation under the Epidemic Diseases Act, a
  notification under a State public health Act, a State Act itself, or an executive order, G.O. or circular)
  declares the human disease notifiable or reportable in that State. Quote the declaring words.
- `not_notified` — a located State instrument in force at the cut-off is the State's complete list of notifiable
  diseases and does not include the disease, or expressly removes it. Quote the words that enact the list (or remove
  the disease).
- `not_located` — the search sequence ended without locating an in-force State instrument either way. `instrument` is
  empty; `search_log_ref` is required.

**`not_located` never means `not_notified`.** It is reported in its own column and map class, with the search record,
and is never counted as a legal absence.

Parliament answers and PIB releases are cross-checks, never the sole basis of a status: if only such a statement is
found, the status is `not_located` and the statement is logged as a cross-check finding (reported separately). Where a
statement conflicts with a located State instrument, the instrument decides and the conflict is logged.

## 6. Search log

Every step is logged in `data/state_search_log.csv` with columns
`search_log_ref, state, disease_id, step, date, where, results_examined, outcome`, where `outcome` is one of
`instrument_located`, `nothing_relevant`, `cross_check_only`, `site_unavailable`, `no_search_function`.
The log is released with the data.

## 7. Re-check at the cut-off

At 2026-12-31 every archived State instrument is re-fetched and re-hashed; a change is logged in `docs/DEVIATIONS.md`
and the affected State-disease cells are re-extracted.
