# Notes, batch b31 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none (universe only; no facts or ratings were coded in this task). ihip_casedef_manual is registered but has no text folder; the lists were read from the 2024 P and L sets as manual 9.1 says.

## Universe cells that are not_classified, and the missing source
host_stratum is not_classified for white_spot_disease, white_tail_disease, xenohaliotis_californiensis_infection, yellowhead_disease, yellow_fever, yersiniosis, zika_virus_disease: the WOAH disease pages are empty or give no host section, no WOAH Terrestrial Manual chapter is registered for them, and no peer-reviewed review on host role was read for them (manual 9.5). All other cells were classified.

## Cases where a manual rule did not settle a value
- 9.3 / DEV-11, yellow_fever and yersiniosis: the WOAH pages say only that the disease is a non WOAH-listed wildlife voluntary report and carry a technical disease card; they give no description of the disease but are not the exact stub of the DEV-11 parenthesis (menus, name and the heading Links to Code and Manual only). I applied the operative words "gives no description of the disease" and coded woah=no_page, taylor=yes (Taylor: Yellow fever virus, Yersinia enterocolitica). If the pages count as pages, woah=no, the primary rule gives not zoonotic, and in_scope for yellow_fever would be no (not_zoonotic) and yersiniosis unchanged (excluded).
- 9.4, white_tail_disease: WAHIS gives Suspected (Jan-Jun-2018 to Jul-Dec-2023, some semesters) and Absent (2025) but never Present. 9.4 defines sporadic as presence or immediate notification, and exotic as absent, never reported or last occurrence before 2016; Suspected-only is not named. I coded exotic. The disease is not zoonotic, so in_scope is unaffected.
- 9.4, yersiniosis and yellow_fever: no WAHIS row; the PubMed India record held no report of locally acquired cases; coded exotic from that absence. For yersiniosis this makes it benchmark_only_exotic.
- 9.4, west_nile_fever: WAHIS "No information" was treated as no status, so the animal leg was not used; the human leg alone gives endemic.
- 9.4 "3 different calendar years": counted by publication year of reports; also met by case years for west_nile_fever and zika_virus_disease.
- Yellow fever and Zika have no WOAH page text (WOAH index has no Zika page), so zoonotic status rests on Taylor 2001 (taylor_2001__pathogen_database_bold, zoonotic=yes).
- benchmark_flags: the CDC list (cdc_nndss_nnc_2026 p007) names West Nile virus and Western equine encephalitis virus disease only inside footnote 3 (arboviral diseases); counted as listed (us_nndss). eu_ah for white_tail_disease and xenohaliotis_californiensis_infection is absent from 2016/429 and 2018/1882; eu_zoo for yersiniosis is Annex I list B.
