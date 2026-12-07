## Disease names without a synonym row
none

## Governing sources not available to me, and cells this made unlocated
none for the universe table. All seven benchmark texts (woah_tahc_ch1_3, woah_aahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026) and the lists (jan_vishwas_act_2026, idsp_pform_casedef_2024, idsp_lform_casedef_2024, tiwari_2025_priority_zoonoses) were available. ihip_casedef_manual has no text folder (register: no separate manual); on_idsp_p/on_idsp_l were read from the 2024 P and L sets as manual 9.1 says.

## Universe cells that are not_classified, and why
endemicity and host_stratum are not_classified for the eight diseases that fail the zoonosis test (mikrocytos_mackini_infection, milky_haemolymph_disease_of_spiny_lobster, monodon_slow_growth_syndrome, mumps, myxobolus_infection, myxomatosis, nairobi_sheep_disease, necrotising_hepatopancreatitis). The sources exist, but 9.2 puts these diseases out of scope (not_zoonotic) without those cells, and 9.4 is needed only for benchmark-only zoonoses; I did not code them. This is a choice, not a missing source.
in_scope and exclusion_reason are decided for all ten rows.

## Cases where a manual rule did not settle a value
- nairobi_sheep_disease zoonotic_ref: 9.3 says woah=no if a Terrestrial Manual chapter or disease page exists and makes no statement that humans are infected, and woah=no_page if WOAH has neither. The WOAH disease page is an empty stub (DEV-11: counts as no page), but Manual chapter 3.8.6 exists and only says "See Chapter 3.10.1. Bunyaviral diseases of animals", which is not among my folders. DEV-11 covers disease pages only, so I coded woah=no. If the stub chapter should count as no page the code would be woah=no_page. Either way taylor=no (agent absent from Taylor) and the disease is not zoonotic, so in_scope is unchanged.
- necrotising_hepatopancreatitis zoonotic_ref: the WOAH page links an Aquatic Manual chapter, but 9.3 names only the Terrestrial Manual and WOAH disease pages and the Aquatic Manual is not registered; I coded woah=no_page (DEV-11).
- taylor=no for agents absent from the Taylor appendix follows 9.3 ("recorded as not zoonotic or absent").
- mpox endemicity: 9.4 requires locally acquired human cases in 3 different calendar years for endemic. The records read show locally acquired cases in 2022 (PMID 36271515) and one local case in the Sep 2024-Mar 2025 Kerala series (PMID 41558442, year not stated), so I coded sporadic. A coder who dates further local cases could reach endemic.
- mpox host_stratum: 9.5 does not say whether pet prairie dogs and a pet dog count as domestic hosts; the WOAH page presents them as incidental (imported rodents; human-to-animal spillback), so I coded wildlife_vector_only.
- new_world_screwworm host_stratum: 9.5 does not say whether wildlife cases (Manual p003) make `both` or whether a fly that infests wounds is a "vector cycle"; I coded both. Endemicity is exotic, so the stratum only matters in A5.
- mikrocytos_mackini_infection: the EU Regulation 2016/429 Annex II spells it "Microcytos mackini"; I counted it as the same disease (flag eu_ah, with eu_reg_2018_1882 p008 "Mikrocytos mackini").
