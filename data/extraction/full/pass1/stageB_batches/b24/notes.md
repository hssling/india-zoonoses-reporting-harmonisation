# Notes: stage B batch b24 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available, and the cells this made unlocated

none. This stage codes universe cells only. Every list source the list columns need was among my folders: tiwari_2025_priority_zoonoses, idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 (Schedule substituted by serial 65(O), Gazette pp. 140-144) and all seven benchmark lists. No section-38 notification is registered.

## Sources whose absence made universe cells not_classified

- sari endemicity: there is no literature capture for sari (no pubmed_india_2016_2026__sari folder). WAHIS does not cover it, and the IDSP outbreak archive capture holds only the index page, with no disease content. So no human-leg or animal-leg source of manual 9.4 was available.
- host_stratum for sari, rubella, sars, salmonellosis_abortusovis, salmonid_alphavirus_infection and saprolegnia_parasitica_infection: no WOAH Terrestrial Manual chapter or WOAH disease page with host or epidemiology text, and no peer-reviewed review among my folders states the host cycle (manual 9.5).
  - salmonellosis_abortusovis: the disease page is an empty stub, the chapter 3.8.9 capture is only a cross-reference to Chapter 3.10.3 (not captured), and the literature capture has 0 records.
  - salmonid_alphavirus_infection: the disease page gives no description, and the literature capture has 0 records. Its Aquatic Code chapter 10.5 (in woah_aahc_ch1_3) is not a source that 9.5 names.
  - saprolegnia_parasitica_infection: no WOAH page or chapter. The only literature record (PMID 41028389) is a field study, not a review, and concerns S. aenigmatica.
  - sars: the literature capture has no review stating the host cycle. PMID 40965989 (a modelling study) names bats as SARS-CoV-1 hosts but says nothing about domestic animals.
  - rubella and sari: see the next section.

## Cases where a manual rule did not settle a value

- host_stratum for rubella and sari. Manual 9.5 asks whether "a domestic animal species (livestock, poultry, companion or working animal) act[s] as a maintenance or amplifying host of the agent". `wildlife_vector_only` requires that "the agent is maintained only in wildlife and/or arthropod vectors". No source among my folders names an animal or vector host for rubella virus. SARI is a syndrome with no single agent. None of the three codes is supported, so I wrote not_classified.
- salmonellosis_abortusovis zoonotic_ref. Manual 9.3 says "`woah=no` if such a chapter or page exists and states that it is not zoonotic or makes no statement that humans are infected". Applied literally, this gives woah=no: Terrestrial Manual chapter 3.8.9 exists, and its whole text is "See Chapter 3.10.3. Salmonellosis". That chapter (3.10.3, listed in woah_terrestrial_manual__contents p001) is not among my folders. The disease page is an empty stub with only a generic "Manual Chapter on Diseases" link (DEV-11). If the adjudicator reads chapter 3.8.9 as standing for chapter 3.10.3, woah may change, and with it in_scope (the disease is on the Schedule, group c).
- salmonid_alphavirus_infection zoonotic_ref. DEV-11 counts as no page a WOAH page "whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link)". This page gives no description but carries chapter links (Aquatic Code 10.5, Aquatic Manual 2.3.8). I counted it as a page that "makes no statement that humans are infected" (woah=no). Reading it as no page gives woah=no_page with taylor=no, so the classification (not zoonotic) is the same either way.
- sars zoonotic_ref and in_scope. The primary rule of 9.3 ("zoonotic if `woah=yes`, or `woah=no_page` and `taylor=yes`") makes sars not zoonotic. WOAH has no SARS page or chapter (its index has a SARS-CoV-2 page, which maps to a different disease_id), and Taylor 2001 has no SARS-associated coronavirus entry. Benchmark text outside 9.3 (eu_dec_2018_945 p039: "persons with exposure to wildlife or other animals considered a reservoir of SARS-CoV") was not used. The author may wish to check this result under S1 or by rule.
- sari zoonotic_ref: taylor=no is recorded because a syndrome has no agent entry in the database (9.3 "absent"). Exclusion is syndrome_or_slot (9.2), which does not depend on the zoonosis reference.
- Exclusion reason for benchmark-only non-zoonoses (salmonid_alphavirus_infection, schmallenberg_virus_infection). Manual 9.2 names `not_zoonotic` for non-zoonotic diseases "on the Schedule or the IDSP lists", and `benchmark_only_exotic` for exotic benchmark-only zoonoses. It names no reason for a benchmark-only non-zoonosis. I used `not_zoonotic`.
- benchmark_flags, schmallenberg_virus_infection: usda_nlrad_2026 p002 prints "Infection with orthobunyaviruses, Simbu serogroup† (Akabane virus, Schmallenberg virus)". Schmallenberg is named in brackets within a group entry. Manual 6.1 (examples in brackets are not entries) governs the Indian lists. Manual 9.1 asks only for "the benchmarks that list the disease" and does not say whether a name in brackets counts. I counted it as listed (us_nlrad).
- benchmark_flags, scrapie: eu_reg_2016_429 Annex II (p174) lists only the group "Transmissible spongiform encephalopathies (TSE)" and does not name scrapie. eu_reg_2018_1882 does not name it either. I did not flag eu_ah.
- benchmark_flags, salmonellosis_abortusovis: the generic salmonellosis entries in eu_dir_2003_99 ("salmonellosis and agents thereof") and cdc_nndss_nnc_2026 map to non_typhoidal_salmonellosis in the synonym table, which keeps it apart (manual 8.3). I did not flag them.
- endemicity, saprolegnia_parasitica_infection: the only literature record (PMID 41028389, 2025) reports a saprolegniasis outbreak in Eastern India whose agent was identified as Saprolegnia aenigmatica, not S. parasitica. I did not count it as a report of this disease, so the code is exotic.
- host_stratum, rinderpest: WOAH Chapter 3.1.21 calls rinderpest a disease of domestic cattle, yaks and buffaloes, and says wild ungulates "might also be affected". It states no wildlife cycle maintaining the agent, so I coded `domestic`.
- endemicity window: I counted human-leg reports by publication year within 2016-2026, and chose reports whose cases also fall in the window where the abstract dates them.
