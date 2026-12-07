# Stage B universe, batch b09, pass1: notes

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

- `ihip_casedef_manual` (registered, no file and no text folder). The register records it as resolved: the 2024 P
  and L sets are the current IHIP lists (ruling R68), and both were available, so no `on_idsp_p` / `on_idsp_l` cell
  was left unlocated.
- No section-38 notification is registered; `on_animal_schedule` and `schedule_group` were read from the Schedule
  substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144, checked against
  `indiacode_pcicda_2009_as_on_2026_07_01` pp. 18-22).
- No other cell was unlocated for want of a governing source.

## Sources whose absence made universe cells not_classified

- `covid_19_paediatric_mortality`, `zoonotic_ref`: the WOAH animal-diseases index (`woah_disease_pages__index` p1)
  lists a WOAH page "SARS-CoV-2", a page on the agent, so 9.3 `woah=no_page` cannot be coded; that page's text is not
  among my folders (it is captured under the different id `covid_19`, which this row may not cite). Taylor 2001 has no
  SARS-CoV-2 entry, but the WOAH part decides first.
- `covid_19_paediatric_mortality`, `endemicity`: no PubMed record set or other human-leg reference for this id is
  among my folders, and WAHIS has no row for it; `host_stratum`: no WOAH or review text. `in_scope` and
  `exclusion_reason` are therefore `not_classified` (9.2 needs zoonotic status and, for a benchmark-only disease,
  endemicity). The disease is on no Indian list (P 2024, L 2024, ToT 2020 lists and zoonotic group, Schedule,
  priority list); its only benchmark is `us_nndss`.
- `host_stratum` for `crayfish_plague`, `creutzfeldt_jakob_disease`, `cronobacter_invasive_infection`,
  `cryptosporidiosis`, `cyclosporiasis`, `dactylogyrus_infestation`, `decapod_iridescent_virus_1_infection`: no WOAH
  Terrestrial Manual chapter, and the WOAH disease pages (where they exist) are empty stubs with no host text; no
  peer-reviewed review among my folders states the host role (9.5 source order). For cryptosporidiosis the captured
  reviews (PMIDs 28459011, 34195054, 37016532, 42046141) do not name a domestic species as host or source; the
  primary studies that do report Cryptosporidium in Indian cattle and buffaloes (PMIDs 28316401, 31014895) are not
  reviews. For cyclosporiasis the only animal record is a primary study (PMID 30538360, sheep and goats, Tamil Nadu).

## Cases where a manual rule did not settle a value (manual sections quoted)

1. `crimean_congo_haemorrhagic_fever`, `benchmark_flags` `us_nndss`. CDC lists "Viral hemorrhagic fevers" (p3) with
   footnote 2 (p7): "Viral hemorrhagic fever diseases: Chapare virus, Crimean-Congo, Ebola, ...". 9.1 says
   "the benchmarks that list the disease"; the own-entry test of 6.1 ("The disease must appear as its own entry (its
   own line or numbered item)") is written for the Indian lists of dimension 1. The footnote is an exhaustive
   definition of the notifiable group, not an "e.g." example, so I coded `us_nndss`. If the 6.1 own-entry test is
   applied to benchmarks, drop `us_nndss` for CCHF.
2. `crimean_congo_haemorrhagic_fever`, no `ihr` flag. IHR Annex 2 (`who_ihr_2005_consolidated` p47) is image-only;
   read from `p047.ocr.txt`: "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)". CCHF is not named. The author
   should confirm against the rendered page (register caution).
3. `creutzfeldt_jakob_disease`, no `eu_ah` flag. Reg. (EU) 2016/429 Annex II (p174) lists "Transmissible spongiform
   encephalopathies (TSE)", a group entry that does not name CJD (6.1: a group or syndrome entry "is not a listing of
   any specific disease it may include"). Reg. (EU) 2018/1882 names neither CJD nor any other disease of this batch.
4. `cysticercosis` vs `porcine_cysticercosis`. The Schedule entry (e) 4 "Porcine cysticercosis", WOAH Terrestrial
   Code "Infection with Taenia solium (Porcine cysticercosis)" and USDA NLRAD "Infection with Taenia solium (Porcine
   cysticercosis)" map to `porcine_cysticercosis` in `data/disease_synonyms.csv`, so `cysticercosis` was coded
   `on_animal_schedule=no` with no `woah` or `us_nlrad` flag, and the WAHIS "Taenia solium (Porcine cysticercosis)"
   rows were not used for its endemicity (8.1: map names with that table only).
5. `crayfish_plague` and `decapod_iridescent_virus_1_infection`, `woah=no_page`. 9.3 (DEV-11): "A WOAH disease page
   whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links
   to Code and Manual" with no chapter link) is not a page for this rule". Both pages give no description but do
   carry Aquatic Code and Aquatic Manual chapter links, so the parenthesis does not fit exactly. I coded
   `no_page`: the page states nothing about the disease, DEVIATIONS DEV-11 names both ids among the empty stubs, and
   Aquatic Manual chapters are excluded from 9.3 (P2-R47). Read literally as a non-stub, the code would be
   `woah=no` (still not zoonotic).
6. `cronobacter_invasive_infection`, `taylor=no`. Taylor 2001 has no Cronobacter entry; it lists "Enterobacter
   sakazakii" as zoonotic (`taylor_2001__pathogen_database_bold` p1; appendix p2). No text in my folders states that
   Cronobacter is the former Enterobacter sakazakii, and the prompt forbids outside knowledge, so I applied 9.3
   literally ("`taylor=no` if recorded as not zoonotic or absent") and coded `not_zoonotic`. If the author maps the
   name, the cell becomes `woah=no_page;taylor=yes` (zoonotic), and as a benchmark-only disease with no human or
   animal case report in the captured record set (endemicity `exotic`) it would be `benchmark_only_exotic`.
7. `crimean_congo_haemorrhagic_fever` `taylor=yes` and `cysticercosis` `taylor=not_checked`. 9.3: "`not_checked` if
   WOAH decided the case and Taylor was not consulted". For CCHF I did consult Taylor (CCHF virus, zoonotic yes), so I
   recorded it. For cysticercosis WOAH decided (`woah=yes`) and Taylor's entries are agent-level and split (Taenia
   solium no, Taenia saginata no, Taenia crassiceps yes; bold table p6), so no single Taylor value fits the disease;
   `not_checked` is recorded. S1 is unaffected because `woah=yes`.
8. `cysticercosis`, `host_stratum` `both`. 9.5 asks the question "in India". WOAH chapter 3.10.2 covers all Taenia
   cysticercoses: domestic pigs and cattle are intermediate hosts (T. solium "found principally in ... Asia, including
   India ... with free-ranging, scavenging pigs"), and wild canids, foxes and mustelids maintain other Taenia spp.,
   some of which (T. crassiceps, T. martis) infect humans. The chapter does not place these wildlife cycles in India.
   I coded `both` from the chapter's description of the disease as a whole; restricted to T. solium in India the code
   would be `domestic`.
9. Endemicity, "reports in at least 3 different calendar years of the window" (9.4). I counted the calendar years of
   publication of the reports in the PubMed record sets, which are organised by publication year. For CCHF the case
   years of the cited reports are 2015 (PMID 27809807), 2019 (PMIDs 32286662, 34460819) and 2023 (PMID
   37930137). Read as case years inside the window, CCHF has two years (2019, 2023), so the human leg would be
   sporadic and, with the animal leg also sporadic, the class would be `sporadic`. For the other endemic codes
   (cryptosporidiosis, cyclosporiasis, cysticercosis, CJD, dactylogyrus) the case years were not checked: most
   abstracts do not state them.
10. `creutzfeldt_jakob_disease`, endemicity. 9.4 counts "locally acquired" cases. Sporadic and familial CJD is not
    acquired; I read "locally acquired" as "not imported" and counted Indian patients reported in India (four
    calendar years). The row is out of scope (`not_zoonotic`) either way.
11. `dactylogyrus_infestation`, endemicity. WAHIS has no India row for Dactylogyrus, so peer-reviewed reports decide
    the animal leg (9.4). Several cited reports describe infestations of wild-caught fish found during
    parasitological surveys; I counted them as locally acquired animal cases. The row is out of scope
    (`not_zoonotic`) either way.
12. Exclusion reason for benchmark-only non-zoonoses (`crayfish_plague`, `creutzfeldt_jakob_disease`,
    `cronobacter_invasive_infection`, `decapod_iridescent_virus_1_infection`). 9.2 names `not_zoonotic` for
    non-zoonotic Schedule or IDSP diseases and `benchmark_only_exotic` for exotic benchmark-only zoonoses; it names no
    reason for a benchmark-only disease that is not zoonotic. Zoonotic status is tested first (9.2: "in scope if it
    is zoonotic (9.3) AND ..."), so I wrote `not_zoonotic` (crayfish plague and DIV1 are also `exotic`).
