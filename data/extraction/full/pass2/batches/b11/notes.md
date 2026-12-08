# Notes (pass2, batch b11)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
- `ihip_casedef_manual` (human, rank 2) has no text folder; the register marks it RESOLVED (no separate manual; the current IHIP definitions are the registered 2024 P and L sets), so I did not treat it as an unavailable source and made no cell unlocated because of it.
- No NADRS / Bharat Pashudhan list or manual and no section-38 notification is registered, so none was available or needed; animal side coded from the Act as amended (jan_vishwas_act_2026 / indiacode copy / pcicda_act_2009) and the three DAHD rank-3 plans, all of which I read for the five diseases.
- `idsp_pform_casedef_2024_v20240627` is not listed in manual 2.2; I did not use it (its zoonosis entries are the same as the 2024 copy per the register note).
- Unlocated cells (manual 2.3, M1): human side of `mers` dimensions 3, 4 and 8 (the ToT generic reporters, weekly cycle and reporting units are not carried over because MERS is not an entry of the ToT lists, idsp_tot_manual_2020 p41; no MERS-specific reporting provision exists); human side of `mpox` dimension 3 (the mpox provisions name no reporter, so the wording fits no code).

## Universe cells that are not_classified
- `measles` host_stratum: manual 9.5 offers no value that fits a human-only agent (no domestic host, no wildlife or vector cycle); WOAH has no page for it. Not a missing source; rule 9.5 does not settle it.
- No other cell is not_classified. benchmark_flags were coded because all seven benchmark texts (woah_tahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026) were among my folders. woah_aahc_ch1_3 was also searched; no hit.

## Cases where a manual rule did not settle a value or rating
- Manual 2.3 / M1 for animal-side absence: for `measles`, `mpox` and `melioidosis` the animal Act's generic provisions apply only to Schedule diseases and these diseases are not on the Schedule; I coded the animal side absent for dimensions 2-9 (no governing animal source names them), not unlocated. Read literally, M1 ("never absent") could make these cells unlocated.
- Dimension 2 human, `measles`, `mers`, `mpox`: no statute or reporting-duty text names the disease at rank 1-2; I coded `executive_instrument` from the P-form entry (6.2: the listing rests only on a case-definition set) rather than from a duty passage.
- Dimension 4 animal (`mers`, `new_world_screwworm`): Act s.4 states no time limit; s.23(2) says the Veterinarian shall "forthwith" give a detailed report to the Veterinary Officer after acting under s.23(1). I coded `immediate` from s.23(2) (6.4: shortest limit that applies to a reporter); 6.4 does not say whether a second-stage report counts as the "first report".
- Dimension 3 human `measles`: ToT reporters coded from p51/p53 (MO in charge, laboratory in charge, reporting unit as `institution`); the ToT gives the recipient as the District Surveillance Unit / "the respective District", coded `own_sector_authority`.
- Dimension 6 `mers` human epi_link: "Exposure during travel" (a bullet under the link to a confirmed patient) not coded as `area_or_travel`, because 7.3 order and the 5-word quote rule left it as part of the human-case link; the clinical token `other_sign` is for leucopenia/thrombocytopenia.
- Dimension 8 data_link: only generic plans to integrate NADRS and IDSP/IHIP exist (ncdc_nohp_pcz_operational_guidelines p39, ncdc_technical_guidance_zoonotic_disease p67); they are not about these diseases, so I wrote no data_link row and `link=none_located`.
- Dimension 7 human `melioidosis` (ZDPHI chapter, no case definition): coded specimens and tests from the laboratory-diagnosis text; dimensions 5 and 6 not coded (no case definition or clinical criteria for classification). All melioidosis dimensions 1-9 are `not_applicable` by G1.
- `mpox` and `mers` dimension 10: IHR Annex 2 names neither (only smallpox, polio, SARS, new influenza subtype), so the human side is skipped; mpox is not in the WOAH list text (woah_tahc_ch1_3), so both sides are skipped and the rating is not_applicable.
- Universe host_stratum `melioidosis` coded `domestic` by judgement (9.5 and DEV-13); endemicity event years for melioidosis approximated by publication year.
