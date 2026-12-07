# Notes, pass2, batch b17

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells this made unlocated
Not applicable to this stage (universe only; no facts or ratings written). `ihip_casedef_manual` has no text folder, but its register note says the 2024 P and L sets are the current IHIP lists, so on_idsp_p and on_idsp_l were read from those.

## Sources whose absence made universe cells not_classified
No source needed for a cell was missing. Cells marked not_classified are those where no available source states the value:
- host_stratum for keystone_virus_disease, koi_herpesvirus_disease, la_crosse_virus_disease, lassa_fever, lead_in_blood, legionellosis, leprosy: no WOAH Manual chapter or disease page with host text exists in my folders, and the PubMed records read give no host statement that settles 9.5 (for lassa_fever, the one review says only that no human infection is reported in India).
- endemicity for lead_in_blood: not an infectious agent; no WAHIS row, no PubMed capture folder.

## Cases where a manual rule did not settle a value
- 9.2 / 9.3: leprosy is zoonotic only through Taylor 2001 (Mycobacterium leprae = zoonotic yes; woah=no_page). It is on no Indian list, so it is benchmark-only; it is endemic (human leg), so by 9.2 it enters the universe (in_scope=yes). Applied literally; the author may wish to review.
- 9.5 for leprosy: the three codes assume an animal host question; leprosy is maintained in humans, which fits neither `domestic`, `both` nor `wildlife_vector_only` as defined ("maintained only in wildlife and/or arthropod vectors"). Written not_classified.
- 9.5 for kyasanur_forest_disease: cattle are hypothesised (PMID 33793560) to amplify tick populations, not the virus; I coded wildlife_vector_only on that reading. If cattle count as amplifying hosts the value would be `both`.
- 9.1 benchmark_flags: CDC NNC lists "Viral hemorrhagic fevers" and "Arboviral diseases" as conditions and names Lassa virus, Keystone virus disease and La Crosse virus disease only in footnotes 2 and 3 (cdc_nndss_nnc_2026 p007). I counted a footnote-named agent as listed (us_nndss). IHR Annex 2 names Lassa only inside "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" (who_ihr_2005_consolidated p047, OCR text); counted as ihr.
- 9.1 benchmark_flags for koi_herpesvirus_disease: woah taken from the Aquatic Code chapter 1.3 (woah_aahc_ch1_3 p022, "Infection with koi herpesvirus"), as manual 9.1 counts Terrestrial or Aquatic Code chapter 1.3.
- 9.1 schedule_group for leishmaniosis: the substituted Schedule has "Leishmaniasis" (group a, item 11, jan_vishwas_act_2026 p140) and "Leishmaniosis" (group m, item 2, p144); the synonym table maps both names to leishmaniosis, so `a+m`. Human `kala_azar` kept apart (8.3), so on_idsp_p/on_idsp_l = no for leishmaniosis.
- 9.4 for koi_herpesvirus_disease: WAHIS reports read "Disease never reported" (2025) while PMID 35490338 (2022) reports CyHV-3 in koi in India; manual 9.4 says WAHIS alone decides the animal leg when it gives a status, so `exotic`. WAHIS 'No information' semesters (2018 Jul-Dec to 2024) were not read as a status.
- 9.3 for keystone_virus_disease and la_crosse_virus_disease: absent from Taylor 2001 and without a WOAH page, so taylor=no and not zoonotic by the primary rule, whatever other literature says.
- 9.3 DEV-11: the WOAH disease pages for koi herpesvirus disease, leishmaniosis and leptospirosis are empty stubs (no description), so they count as no page; leishmaniosis and leptospirosis are decided by their Terrestrial Manual chapters (woah=yes).
- 9.2 for lead_in_blood (not an infectious agent; benchmark-only on CDC NNC): written not_zoonotic, as 9.2 requires a zoonosis and gives no separate reason for non-infectious conditions.
