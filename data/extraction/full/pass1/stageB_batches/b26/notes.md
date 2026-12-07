# Stage B universe, batch b26 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

- `idsp_pform_casedef_2024_v20240627` (superseded version-check copy, not in the analysis set; register note) and
  `ihip_casedef_manual` (register: resolved, no separate manual; the 2024 P and L sets are the current lists) have no
  text folder. Neither is the current list (manual 9.1), so no `on_idsp_p` / `on_idsp_l` cell was affected.
- No section-38 notification is registered; `on_animal_schedule` is read from the Schedule substituted by Act 8 of
  2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).
- No universe cell was made unlocated by a missing list source.

## Sources whose absence made universe cells not_classified

- `snake_bite` `endemicity`: no PubMed India 2016-2026 capture (`pubmed_india_2016_2026__snake_bite`) is among my
  folders, and WAHIS has no row; no peer-reviewed or official Indian surveillance text was available for either leg
  (the `idsp_outbreak_archive__weekly_outbreaks_index` capture is only a list of weekly links, with no report text).
  Manual 9.4 is also written for infections ("locally acquired cases"), which snake bite is not.
- `host_stratum` (all 10 diseases): no WOAH Terrestrial Manual chapter or WOAH disease page with host or
  epidemiology text, and no peer-reviewed review addressing the 9.5 decision question, is among my folders for 9 of
  the 10 diseases. See also the next section.

## Cases where a manual rule did not settle a value

1. `host_stratum` (manual 9.5). For the bee, fish and crustacean diseases (`slow_bee_paralysis_virus`,
   `small_hive_beetle_infestation`, `spring_viraemia_of_carp`, `soft_shell_syndrome`, `spherical_baculovirosis`)
   the 9.5 list of domestic animals ("livestock, poultry, companion or working animal") does not say whether managed
   honey bees, farmed fish or farmed crustaceans count, and the decision question is asked "in India", where WAHIS
   and the PubMed captures show no occurrence of most of them. For `small_hive_beetle_infestation` the WOAH page
   (p001: "Honey bees were domesticated before recorded history") and Terrestrial Manual chapter 3.2.4 describe
   colonies of honey bees as the host, but 9.5 does not settle whether that makes the host "domestic". For
   `smallpox`, `snowshoe_hare_virus_disease`, `st_louis_encephalitis` and `snake_bite` no source text addresses
   hosts in India. For `spotted_fever_rickettsiosis` (in scope) the PubMed abstracts report spotted fever group
   rickettsiae in ticks and fleas collected from domestic animals (PMIDs 34994782, 43061635, 37512886) and in
   rodents (PMID 42573341), and dog ticks as the vector of Boutonneuse fever (PMID 32809749, an archived reference entry), but no text
   states that a domestic animal species is a maintenance or amplifying host or a named source of human infection,
   nor that domestic infection is incidental; `both` and `wildlife_vector_only` cannot be told apart without
   outside knowledge. All 10 cells are `not_classified`.
2. `zoonotic_ref` of `spring_viraemia_of_carp` (manual 9.3, DEV-11). The captured WOAH page has no description of
   the disease, but it is not the literal stub of 9.3: under "Links to Code and Manual" it links Aquatic Code
   chapter 10.9 and Aquatic Manual chapter 2.3.9, whereas 9.3 describes the stub as having "no chapter link".
   docs/DEVIATIONS.md DEV-11 lists `spring_viraemia_of_carp` among the 32 aquatic stub-only ids that are
   `woah=no_page`, and its rationale is the empty description; coded `woah=no_page` (then `taylor=no`, agent absent).
   Read literally the other way it would be `woah=no`; the result (not zoonotic) is the same.
3. `zoonotic_ref` of `slow_bee_paralysis_virus` (manual 9.3). WOAH has a general "Diseases of bees" page (captured
   as `woah_disease_pages__small_hive_beetle_infestation`) stating "None of the disease of bees is infectious to
   humans", but it names only the six WOAH-listed bee diseases, not slow bee paralysis virus, and the WOAH index has
   no page for that virus. Coded `woah=no_page;taylor=no`; read as a page for all bee diseases it would be
   `woah=no`. Either way not zoonotic.
4. `zoonotic_ref` of `spotted_fever_rickettsiosis` and `snowshoe_hare_virus_disease` (manual 9.3, agent matching in
   Taylor 2001). Spotted fever rickettsiosis is a group with several agents; every Rickettsia species in the Taylor
   appendix (12 species, including Rickettsia conorii and R. rickettsii, p003) is recorded zoonotic, so `taylor=yes`
   whichever species is taken; the captured abstracts link R. conorii to spotted fever in India (PMID 32134015). Snowshoe hare virus has no entry (only California encephalitis virus is listed), so
   absence gives `taylor=no` under 9.3.
5. `benchmark_flags` `us_nndss` for `snowshoe_hare_virus_disease` and `st_louis_encephalitis` (manual 9.1). The CDC
   list names them in footnote 3 to its "Arboviral diseases" entry (`cdc_nndss_nnc_2026` p007; entry p003), an
   enumeration of the arboviral conditions rather than an "e.g." example, so they were counted as named by the list.
   Manual 6.1's own-entry rule is written for the Indian lists; 9.1 does not say whether a benchmark footnote
   enumeration counts.
6. `endemicity` of `small_hive_beetle_infestation` (manual 9.4). WAHIS reports India as "No information" in every
   semester; 9.4 does not say whether "No information" is a WAHIS status. Both readings give `exotic` (no WAHIS
   presence; PubMed 2016-2026 capture has 0 records).
7. `endemicity` of `smallpox` (manual 9.4). PMID 34362412 (2021) describes osteomyelitis variolosa in Indian
   patients, a sequela of smallpox infection from before eradication; it is not a locally acquired case in the
   2016-2026 window, so the human leg is exotic.
8. `endemicity` window (manual 9.4) for `spotted_fever_rickettsiosis`: 9.4 counts reports "in at least 3 different
   calendar years of the window" without saying whether publication year or case year counts. The reports used
   (PMIDs 32134015, 36636298, 40693676, 43142109; 2020, 2022, 2025, 2026) are published in the window and,
   where dates are stated, describe cases in the window (43142109: Oct 2019 to Oct 2024), so either reading gives
   `endemic`. PMIDs 27514949 and 30139305 were not used because their cases date from 2010-2012 and 2006-2008.
9. `spherical_baculovirosis` endemicity is `sporadic` from one animal-leg report (PMID 34914968, 2022, wild mud crab
   in India). On the Schedule as "Monodon baculovirus." ((k)12), mapped by the synonym table.
