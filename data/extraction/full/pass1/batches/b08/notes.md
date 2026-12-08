# notes.md — pass1, batch b08 (hepatitis_a, hepatitis_e, influenza, invasive_pneumococcal_disease, japanese_encephalitis)

## Disease names without a synonym row

- "Seasonal Influenza (H1N1)" (IDSP website menu, idsp_outbreak_archive__weekly_outbreaks_index p1), "Influenza A (H1N1)" (ncdc_technical_guidance_zoonotic_disease p35, Haryana example), "H1N1 Influenza": no rows written for these names.

## Registered governing sources not available, and cells this made unlocated

- `ihip_casedef_manual` (human, rank 2) is not among the text folders. Per manual 6.1/9.1 and ruling R68 the current P and L lists are read from the 2024 P- and L-form sets, so no cell was made unlocated. For invasive_pneumococcal_disease the human side is coded absent on the 2024 sets.
- `pcicda_act_2009_gazette` is in the folder list but has OCR-only text; under DEV-9 it was not cited. Untouched provisions (s.4(2)) are cited from `pcicda_act_2009`, and amended ones (s.4(1), s.4(3)) from `indiacode_pcicda_2009_as_on_2026_07_01`.
- No cell is unlocated.

## Sources whose absence made universe cells not_classified

- host_stratum for hepatitis_a and invasive_pneumococcal_disease. No WOAH page or Manual chapter exists (woah_disease_pages__index p1, woah_terrestrial_manual__contents p1). None of the registered peer-reviewed captures among my folders addresses whether a domestic animal is a host or a source of human infection. The 9.5 categories do not fit an agent maintained in humans.

## Cases where a manual rule did not settle a value or rating (judgement calls)

- hepatitis_a / hepatitis_e, dimension 3 and dimension 10 human (manual 2.4 A, 6.3, 6.10): `nvhcp_national_action_plan_2019` p28 (rank 3) states that hepatitis A and E "are reported through IDSP". It names health care workers at the periphery (S form) and the peripheral reporting unit interacting with the DSU, and the central surveillance unit at NCDC. I took it as the rank-3 provision for dimension 3 (practitioner and institution, own_sector_authority) and for the route (national_route). For dimension 3 this displaces the ToT generics at rank 4. The text is descriptive rather than duty-worded.
- hepatitis_a / hepatitis_e, dimension 8 (manual 6.8, M6): NAP p28 names the S/P/L forms without stating a unit or a system. I did not treat it as a dimension-8 provision, so dimension 8 was read from rank 4 (`idsp_tot_manual_2020` pp38, 51, 53, 82). The ToT L list p41 names Hepatitis A, Hepatitis E, Influenza and Japanese Encephalitis as entries (M1).
- hepatitis_a / hepatitis_e, dimension 6 (manual 7.2): `visceral` was coded from the L-form note "testing algorithm for jaundiced patient" (p2). The L entry's "A presumptive case" does not name which P-form definition it refers to, so the P-form Acute Viral Hepatitis definition was not used.
- influenza and japanese_encephalitis, dimension 6 (manual 2.4 D, 6.6): the L-form entries refer to "A presumptive case of ILI or SARI" (influenza) and "Every AES is a Suspect case of JE". The clinical tokens were therefore read from the 2024 P-form ILI (p1) and AES (p2) definitions, which have the same rank.
- japanese_encephalitis animal dimension 4 (manual 6.4): `dahd_lhdcp_operational_guidelines_2025` (rank 3) has real-time outbreak reporting, but its own list does not name JE (M1). No animal governing source states a time limit for the s.4 duty, so the value is `none`.
- japanese_encephalitis animal dimension 3 (manual 6.3): s.4(2) requires the Village Officer to visit the area "for reporting any outbreak" but names no recipient. It was not added as a reporter. Adding `not_stated` to the practitioner element would conflict with `own_sector_authority` (not_stated is alone).
- japanese_encephalitis human dimension 9 (manual 6.9): `ncdc_technical_guidance_zoonotic_disease` p54 ("should take place on real time basis") applies through its Box 5 list (p35, JE entry 3) and gives `discretionary`. The veterinary chapter of `ncdc_sssz_operational_guidelines_2023` concerns animal cases and was not used. `idsp_tot_manual_2020` p181 ("preferably on weekly basis") is a lower rank.
- japanese_encephalitis human dimension 10: technical guidance p67 7.1.1.10 (notifiable zoonotic diseases to WHO) is not shown to apply to JE, so it was not coded. The route is national_route from `ncvbdc_nppcja_operational_guidelines_2014` p25. The human side is skipped anyway (JE is not in IHR Annex 2, who_ihr_2005_consolidated p47 ocr).
- `ncdc_technical_guidance_zoonotic_disease` has version_date "not verified", so its recency against the 2014 NPPCJA guideline cannot be determined (2.4 C/D). It supplies only the JE platform (ihip), data_link (planned_link) and dimension 9 rows, where no other rank-3 source gave a conflicting single code.
- Influenza: "Zoonotic Influenza" (tiwari priority list; technical guidance Box 5) and IHR "Human influenza caused by a new subtype" map to avian_influenza, not influenza. So on_priority = no, and the human obligation is skipped. "Equine Influenza" and avian influenza on the Schedule are kept apart (manual 8.3), so the animal side is absent.
- Universe host_stratum (manual 9.5): influenza = `domestic`, based on the WOAH Manual chapter for influenza A viruses of swine (the chapter registered for this disease_id). hepatitis_e = `domestic`, based on peer-reviewed evidence of pig hosts and meat-borne transmission. Both are judgement calls.
- Universe endemicity (manual 9.4): for hepatitis_a, hepatitis_e, influenza and invasive_pneumococcal_disease, only the human leg was recorded, because it is endemic and decides the class. For invasive_pneumococcal_disease, the two cited reports cover cases in 2016-2022; one of them spans several calendar years.
- zoonotic_ref for influenza and japanese_encephalitis: Taylor 2001 was consulted although WOAH decided the case, so taylor=yes is recorded rather than not_checked.
