# Notes: universe stage B, batch b29 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available, and cells left unlocated

none. The list sources for every list column were available: tiwari_2025_priority_zoonoses (on_priority, OCR text pp1 and 10),
idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (on_idsp_p, on_idsp_l), jan_vishwas_act_2026 pp140-144 (on_animal_schedule,
schedule_group; no section-38 notification is registered), idsp_tot_manual_2020 pp39 and 41 (ToT lists and zoonotic-disease
group, for 9.2 (ii)). The texts of all seven benchmark lists of 9.1 were available.

## Sources whose absence made universe cells not_classified

- tuberculosis_other_than_m_bovis, zoonotic_ref and host_stratum: no WOAH capture (disease page or Manual chapter) exists for
  this disease_id among my folders. The Mammalian tuberculosis page and chapter (woah_disease_pages__tuberculosis,
  woah_terrestrial_manual__tuberculosis) were captured for `tuberculosis` (and `bovine_tuberculosis`), and the own-disease
  capture rule does not let me cite them for this id; whether "tuberculosis other than in point A" (eu_dir_2003_99 p8) is
  covered by that page is not stated in any text. Hence in_scope and exclusion_reason are not_classified (9.2 needs
  zoonotic_ref; the disease is benchmark-only, eu_zoo, and endemic).
- turbot_reddish_body_iridovirus_infection, zoonotic_ref and host_stratum: the WOAH index lists a "Megalocytivirus pagrus1"
  disease page (woah_disease_pages__index p001), and usda_nlrad_2026 p5 prints TRBIV inside the entry "Infection with
  Megalocytivirus pagrus 1"; that page's text (captured for red_sea_bream_iridoviral_disease) is not among my folders, so
  woah cannot be coded yes/no/no_page. Taylor has no iridovirus entry. Hence in_scope and exclusion_reason are
  not_classified, as the prompt requires; note that in_scope would be `no` under either outcome (benchmark-only, us_nlrad,
  and exotic: benchmark_only_exotic if zoonotic, not_zoonotic otherwise); only the exclusion reason is open.
- undiagnosed_haemorrhagic_fevers, endemicity: no PubMed capture exists for this id (no
  pubmed_india_2016_2026__undiagnosed_haemorrhagic_fevers folder); host_stratum: no WOAH page or chapter and no review.

## Cases where a manual rule did not settle a value

- host_stratum for non-zoonotic agents (tropilaelaps_infestation, varroosis, turkey_rhinotracheitis,
  trivittatus_virus_disease) and for turbot_reddish_body_iridovirus_infection: manual 9.5 asks whether "a domestic animal
  species (livestock, poultry, companion or working animal) act[s] as a maintenance or amplifying host of the agent, or is
  it named as a source of human infection". For honey bees (Tropilaelaps, Varroa) and farmed fish (TRBIV) the manual does
  not say whether they are a "domestic animal species" in its list; for aMPV (turkey rhinotracheitis), the Manual chapter
  names poultry hosts and other birds (pheasants, gulls, parakeets; p001) but does not state whether a wild-bird cycle
  maintains the agent (domestic vs both); for Trivittatus virus no WOAH text or review is available. Written
  not_classified (no guess). For all of these except TRBIV the disease is out of scope (not_zoonotic or no list), so the
  stratum is not used.
- WAHIS "No information" (manual 9.4, animal leg "WAHIS first"): for tularemia, tropilaelaps_infestation, varroosis,
  turkey_rhinotracheitis and Megalocytivirus pagrus 1 every India row 2015-2025 reads "No information / No information". I
  read this as WAHIS giving no status, so peer-reviewed reports decide the leg (none found: all exotic). 9.4 does not
  define whether "No information" is a status.
- tropilaelaps_infestation endemicity: the only PubMed record (PMID 42180038, 2026) reports Tropilaelaps mites on an Apis
  dorsata swarm intercepted on a ship bound for the USA whose bee lineage traced to southern India. It is not a report of a
  locally acquired case in India (9.4); counting it would be an inference, so the class is exotic.
- trypanosomosis endemicity: WAHIS changed the disease name in 2022 ("Trypanosomosis (tsetse-transmitted) (-2021)", Present
  2015-2021, to "Trypanosoma Brucei, T. Congolense, T. Simiae and T. Vivax (Inf. with) (2022-)", Absent 2023-2025). I read
  both as the same disease (both match the WOAH and USDA names mapped to trypanosomosis). The latest report (Jul-Dec-2025)
  is absent, so sporadic, not endemic.
- tuberculosis and tuberculosis_other_than_m_bovis, WAHIS: the Schedule entry and WAHIS rows "Mycobacterium tuberculosis
  complex" are mapped to bovine_tuberculosis by data/disease_synonyms.csv (8.3), so they were not used for these two ids
  (tuberculosis on_animal_schedule = no; endemicity from PubMed). The tuberculosis WOAH reference is the Mammalian
  tuberculosis page captured for `tuberculosis`. With these mappings `tuberculosis` is a benchmark-only (eu_hum;us_nndss)
  endemic zoonosis and therefore in scope (9.2); "Zoonotic tuberculosis" in tiwari_2025 is ranked 11th (p10), not in the
  top 10 (p1).
- trivittatus_virus_disease benchmark_flags: Trivittatus virus disease is printed only in footnote 3 of cdc_nndss_nnc_2026
  (p7), which lists the conditions of the "Arboviral diseases" entry; coded us_nndss (the footnote defines the entry, it is
  not an "e.g." example). turbot_reddish_body_iridovirus_infection: TRBIV is printed with its own emergency-incident mark
  inside the usda_nlrad_2026 entry "Infection with Megalocytivirus pagrus 1" (p5); coded us_nlrad. Manual 9.1 does not
  say whether the own-entry rule of 6.1 applies to benchmark lists.
- undiagnosed_haemorrhagic_fevers: printed only in brackets after the ToT slot "Unusual Syndromes NOT Captured Above"
  (idsp_tot_manual_2020 p41), not on the 2024 P/L lists or any benchmark list; it is a syndrome, so in_scope = no,
  exclusion_reason = syndrome_or_slot (9.2), although it is also not zoonotic under 9.3.
- trypanosomosis on the Schedule: entry (a)23 is printed "Trypnosomiasis" (jan_vishwas_act_2026 p141), mapped to
  trypanosomosis by the synonym table (DEV-9 note in 8.3). The ToT manual p180 sentence naming "Trypanosomiasis" among
  major zoonoses is narrative, not the ToT zoonotic-disease group (p39), and was not used.
