# Stage B notes, batch b01 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and cells this made unlocated

- `ihip_casedef_manual`: no folder (register: resolved, no separate manual; the 2024 P and L sets are the current
  IHIP lists, ruling R68). No universe cell depends on it.
- `idsp_pform_casedef_2024_v20240627`: no folder; it is the superseded 27 Jun 2024 copy (register, ruling R61), not
  governing. No universe cell depends on it.
- No facts are written at this stage, so no cell is unlocated.

## Sources whose absence made universe cells `not_classified`

- `endemicity` of `acute_diarrhoeal_disease`, `acute_encephalitis_syndrome`, `acute_flaccid_paralysis`,
  `acute_viral_hepatitis`: no `pubmed_india_2016_2026__<disease_id>` capture among my folders for these ids, no WAHIS
  rows (human syndromes), and `idsp_outbreak_archive__weekly_outbreaks_index` is only the index page of weekly
  reports (no disease-level content), so no 9.4 human-leg source was available.
- `host_stratum` of all 10 diseases: manual 9.5 needs the host/epidemiology section of a WOAH Terrestrial Manual
  chapter or WOAH disease page, then a peer-reviewed review. None of the available texts answers the 9.5 question
  (domestic animal as maintenance or amplifying host in India, or named as a source of human infection):
  - `abalone_herpesvirus_infection`, `acute_hepatopancreatic_necrosis_disease`: WOAH pages are empty stubs; no
    Terrestrial Manual chapter; no review answering the question among the captured PubMed records.
  - `acute_viral_necrosis`: no WOAH page or chapter; PubMed 0 records.
  - `acarapisosis`: Manual chapter 3.2.1 names the honey bee as host, but 9.5 does not say whether a honey bee is a
    "domestic animal species (livestock, poultry, companion or working animal)", and no review is available.
  - `african_horse_sickness`: page and chapter 3.6.1 say the disease affects all equidae and is transmitted by
    Culicoides, but state no maintenance or amplifying host role in India (the disease is absent in India).
  - `aeromonas_hydrophila_infection`: no WOAH page or chapter; the reviews in the PubMed capture (PMID 32088285,
    42573755) describe A. hydrophila as a pathogen of cultured fish but do not answer the 9.5 question, and 9.5
    does not say whether farmed fish count as livestock.
  - the four syndromes: no WOAH page, chapter or review.

## Cases where a manual rule did not settle a value

1. Manual 9.3 / DEV-11 (empty WOAH disease page): the 9.3 sentence describes a stub as having "no chapter link",
   but the stubs for `abalone_herpesvirus_infection` and `acute_hepatopancreatic_necrosis_disease` show Aquatic Code
   and Aquatic Manual chapter links and no description. DEVIATIONS.md DEV-11 names both ids among the aquatic
   stub-only ids that are `woah=no_page` (Aquatic Manual chapters excluded, ruling P2-R47), so I coded
   `woah=no_page` and consulted Taylor.
2. Manual 9.3 (Taylor fallback) for `acute_hepatopancreatic_necrosis_disease`: the WOAH Aquatic Code (woah_aahc_ch1_3
   p177) defines AHPND as infection with strains of Vibrio parahaemolyticus carrying the Pir-toxin plasmid; Taylor
   records the species V. parahaemolyticus as zoonotic (bold), not the AHPND strains. 9.3 ("the agent is recorded
   as zoonotic") does not say whether a species record covers a disease defined by a strain subset. I coded
   `taylor=yes` (the agent species is recorded), which makes the disease zoonotic under the primary rule and in
   scope (Schedule (k) 10). Flagged for adjudication; with `taylor=no` it would be out of scope (`not_zoonotic`).
3. Manual 9.3 for the four syndromes (`acute_diarrhoeal_disease`, `acute_encephalitis_syndrome`,
   `acute_flaccid_paralysis`, `acute_viral_hepatitis`): Taylor records pathogen species, not syndromes, so a
   syndrome has no "agent" to look up. I applied the rule literally (no entry = absent = `taylor=no`); WOAH has no
   page or Terrestrial Manual chapter for these names (`woah=no_page`). The exclusion (`syndrome_or_slot`, 9.2) does
   not depend on this cell.
4. Manual 6.1 / 9.2 (`syndrome_or_slot`): 6.1 names encephalitis, fever, respiratory, diarrhoeal and hepatitis
   syndromes as examples; acute flaccid paralysis is not named there. I treated "Acute Flaccid Paralysis < 15 Years
   of Age" (ToT 2020 list) as a syndrome entry because the entry names a clinical syndrome, not a disease or agent.
5. Manual 9.3 `taylor=not_checked`: for `acarapisosis` and `african_horse_sickness` WOAH decides the case
   (`woah=no`), but 9.3 says to consult Taylor "whenever S1 needs it" and S1 (b) needs it for every `woah=no`
   case, so I consulted it and coded `taylor=no` (agent absent) rather than `not_checked`.
6. Manual 9.4 (endemicity): "the latest six-monthly report available at the cut-off" was taken per disease as the
   latest semester with a row for that disease in the WAHIS India export (Jul-Dec 2025 for the diseases of this
   batch; 2026 semesters hold rows for other diseases only). A WAHIS "No information" semester was not read as a
   status; `acarapisosis` has only "No information" rows, so its animal leg was decided by peer-reviewed reports
   (none). For the peer-reviewed legs, "calendar year" was taken as the record's publication year in the capture.
7. Manual 9.4 for `acute_hepatopancreatic_necrosis_disease`: WAHIS gives India "Absent (Disease never reported)",
   so WAHIS alone decides the animal leg (exotic) although the PubMed capture holds Indian shrimp-farm studies of
   V. parahaemolyticus; no human-case report is in the capture, so the class is `exotic` (the disease stays in scope
   because it is on the Schedule; only benchmark-only exotic diseases are excluded, 9.2).
8. Benchmark flags (9.1): "acute flaccid paralysis" appears in Decision (EU) 2018/945 only inside the acute
   poliomyelitis case definition and the abbreviation list, and "acute hepatitis A" / "Hepatitis A, acute" are
   entries of the separate id `hepatitis_a`; neither is an entry for a disease of this batch, so those rows are
   `none`.
