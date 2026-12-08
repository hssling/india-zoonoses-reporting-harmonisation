# Batch b03 notes (extractor pass1)

Diseases: bovine_tuberculosis, brucellosis, camelpox, campylobacteriosis, chikungunya.

## Names without a synonym row

- "Zoonotic tuberculosis" (ncdc_zdphi_manual_2025, chapter pp234-238; also in the PubMed capture query). It has no row in data/disease_synonyms.csv, so I did not map it to bovine_tuberculosis. The chapter is descriptive only (no case definition, criteria or reporting duty), so the mapping would not have changed any facts row.
- "Tuberculosis" (cdc_nndss_nnc_2026 p7; eu_dec_2018_945 p5 and p47) has no row for bovine_tuberculosis. I did not set the us_nndss or eu_hum flag for bovine_tuberculosis.
- "Bovine tuberculosis", "Bovine brucellosis (B. abortus)", "Ovine and caprine brucellosis (B. melitensis)" and "Campylobacteriosis" (eu_reg_2016_429 Annex II p174) have no source-specific row for eu_reg_2016_429. I matched "Bovine tuberculosis" and "Campylobacteriosis" through name variants registered for other sources. I read the two brucellosis entries as brucellosis.
- "Camelpox" (woah_tahc_ch1_3 p5) has no woah_tahc_ch1_3 row. I matched it through the variant "Camelpox" (pcicda_act_2009).

## Governing sources not available and the cells they left unlocated

- ihip_casedef_manual (rank 2, human) has no text folder. Its register note records it as resolved (R68): there is no separate manual, and the current IHIP case definitions are the registered 2024 P and L form sets. I read idsp_pform_casedef_2024 and idsp_lform_casedef_2024 as those sets. It left no cell unlocated.
- No section-38 notification is registered, so no animal cell depends on one.
- No State sources were available, so state_matrix.csv holds the header only.

## Sources whose absence made universe cells not_classified

none

## Manual rules that did not settle a value

- Human brucellosis, dimension 4: ncdc_sssz_operational_guidelines_2023 p25 and p29 give the P/L-form and CRF reporting frequency as "Real time" / "on real time basis". Section 6.4 does not list "real time", so I read it as `immediate` (without delay).
- Human brucellosis, dimension 9: ncdc_sssz_operational_guidelines_2023 is the dated rank-3 source. Its p39 passage ("to be shared with State and District Animal Husbandry and Health department") sits in section 7.3, which places the duty on veterinary sentinel sites, not on human-health actors. I did not use it. Its p23 AIIMS list ("it is envisaged", "can play a key role") is a plan. I coded `mandatory` from ncdc_technical_guidance_zoonotic_disease p69 ("may be notified and shall be requested to visit the premises"). There the notification is "may" but the other sector "shall be requested" to join the investigation. 6.9 does not settle mixed wording within one sentence.
- Human brucellosis, dimension 10 route: ncdc_technical_guidance_zoonotic_disease p67 says "Notifiable zoonotic diseases and events can be reported by each sector to the appropriate international and regional authorities", including "for human health events: to WHO according to the IHR (2005)". Two things are unsettled: whether brucellosis is one of the "notifiable zoonotic diseases" it means, and whether "can be reported" is a route. ncdc_sssz_operational_guidelines_2023 p30 gives `national_route`. By 2.4 C I used the source with a known version_date (2023), because the technical guidance's version_date is "not verified". The human side is skipped for D10 either way.
- Human brucellosis, dimension 8 `data_link`: both candidate passages are plans, so the value is `planned_link` either way. They are ncdc_nohp_pcz_operational_guidelines p39 (proposed NADRS-IDSP integration "could not be formalized as yet") and ncdc_technical_guidance_zoonotic_disease p51 ("Efforts are ongoing"). Neither source has a verified version_date, so 2.4 D could not pick the quote by date. I quoted NOHP-PCZ p39.
- Animal side, dimension 3: section 30 (indiacode copy p13) also binds "Any Village Officer" to give immediate information. 6.3 does not say which reporter token a Village Officer takes, so I did not add a recipient from section 30 to `owner_or_public`. Its practitioner part, own_sector_authority, is already coded.
- Universe, campylobacteriosis `eu_ah`: the registered eu_reg_2016_429 text is the original 2016 version. Its Annex II "LIST OF DISEASES" (p174) names "Campylobacteriosis", which eu_reg_2018_1882 does not list. Per 9.1 ("only from the benchmark texts themselves") I set `eu_ah`. The manual does not say whether the original Annex II, as amended since, still counts.
- Universe, campylobacteriosis `zoonotic_ref`: the WOAH disease page shows only menus, the disease name and the "Links to Code and Manual" heading with the labels "Terrestrial code" and "Terrestrial manual". The text extract does not show whether these are chapter links. I treated the page as an empty stub (DEV-11, `woah=no_page`), and the Terrestrial Manual contents list no chapter for it.
- Universe, camelpox `endemicity`: for camelpox, peer-reviewed reports decide the animal leg (WAHIS gives "No information"). I counted calendar years by publication year (2017, 2018, 2021, 2023). The isolate or outbreak year is printed only for PMID 37826888 (2022). 9.4 does not say which year counts.
- Animal dimensions 5-7 (all three scheduled diseases): no governing animal source has a case definition. dahd_brucellosis_vaccination_sop_2026 and dahd_lhdcp_operational_guidelines_2025 only describe testing of "suspected" samples, which is not a case definition. I recorded these dimensions as absent.
