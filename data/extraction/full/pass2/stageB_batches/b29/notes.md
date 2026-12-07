# Notes, batch b29, pass2

## Disease names without a synonym row
none

## Registered governing sources not available to you, and cells made unlocated
none (stage B writes universe files only; no facts or ratings).

## Sources whose absence made universe cells not_classified
- tuberculosis_other_than_m_bovis: woah_disease_pages / woah_terrestrial_manual have no capture for this id (the WOAH mammalian tuberculosis page and chapter are captured for tuberculosis and may not be cited for another disease), so zoonotic_ref, endemicity, host_stratum, in_scope and exclusion_reason are not_classified.
- endemicity and host_stratum are not_classified for the eight other diseases except trypanosomosis, tuberculosis and tularemia: they are not zoonotic by 9.3 (or a syndrome) and are out of scope under 9.2 whatever endemicity is, so I did not code them.

## Cases where a manual rule did not settle a value
- undiagnosed_haemorrhagic_fevers: named only inside the "Unusual Syndromes NOT Captured Above (Undiagnosed haemorrhagic fevers)" slot of the ToT 2020 list (idsp_tot_manual_2020 p41), an example, not an entry (6.1, R12); on_idsp_p/l = no. Coded in_scope=no, syndrome_or_slot (9.2). Manual 9.3 does not say how to code zoonotic_ref for a syndrome; I wrote woah=no_page;taylor=no.
- tuberculosis (human) vs "Infection with Mycobacterium tuberculosis complex" (WOAH/USDA/EU 2018/1882 lists): the synonym table maps that name to bovine_tuberculosis, so it is not counted as a listing of tuberculosis; flags are eu_hum;us_nndss only. Likewise "Mycobacterium tuberculosis complex" on the Schedule maps to bovine_tuberculosis, so on_animal_schedule=no for tuberculosis.
- trivittatus_virus_disease: named only in footnote 3 (arboviral diseases) of cdc_nndss_nnc_2026 p7; counted as us_nndss per the synonym table.
- turbot_reddish_body_iridovirus_infection: named only inside the Megalocytivirus pagrus 1 entry of usda_nlrad_2026 p5 (us_nlrad); WOAH Aquatic Code lists Megalocytivirus pagrus 1 without naming TRBIV, so woah is not flagged.
- undiagnosed_haemorrhagic_fevers is not matched to IHR Annex 2 "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" or the US/EU viral haemorrhagic fever entries; benchmark_flags = none.
- turkey_rhinotracheitis: USDA 2026 note says it was renamed Avian metapneumovirus and moved to Monitored; the entry is still on the list, so us_nlrad is flagged.
- WOAH disease pages for trypanosomosis and turkey rhinotracheitis are empty stubs (DEV-11); Manual chapters decided woah. tularemia endemicity exotic: WAHIS "No information" in all reports and no locally acquired case in PubMed (9.4).
