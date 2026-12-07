# Notes: universe stage B, batch b27 (pass1)

## Disease names without a synonym row

I did not write rows for these names. I matched each one to a disease in this batch only through an alternative name that does have a synonym row, as stated below.

- "Taura syndrome in crustaceans" (eu_reg_2016_429 p174, Annex II). It has no synonym row. The `eu_ah` flag for taura_syndrome rests on eu_reg_2018_1882 p8, "Infection with Taura syndrome virus", which does have a synonym row.
- "Trypanosoma evansi (Inf. with) (Surra)" (WAHIS India exports, used for the surra endemicity basis). It has no synonym row. It names the same agent as the Schedule entry "Surra (Trypanosoma evansi)".
- "Taura syndrome virus (Inf. with)" (WAHIS India exports, used for the taura_syndrome endemicity basis). It has no synonym row.

## Registered governing sources not available to me, and the cells this affected

- `ihip_casedef_manual` (human, rank 2) has no text folder. As manual 9.1 says, I read `on_idsp_p` and `on_idsp_l` from the 2024 P- and L-form sets. If the IHIP manual turns out to be a later version of these lists, these cells may change.
- `idsp_pform_casedef_2024_v20240627` is registered but has no text folder. I read `on_idsp_p` from `idsp_pform_casedef_2024`.
- No section-38 notification and no NADRS or Bharat Pashudhan list is registered. `on_animal_schedule` comes from the substituted Schedule only (`jan_vishwas_act_2026` pp. 140-144).
- No facts are coded at this stage, so no cell is unlocated.

## Sources whose absence made universe cells `not_classified`

- streptococcal_toxic_shock_syndrome, `zoonotic_ref`: there is no WOAH page or chapter, so manual 9.3 sends the case to the Taylor 2001 fallback. Taylor classifies agents. No text among my folders names the causative species of "Streptococcal toxic-shock syndrome": the CDC entry gives only the syndrome name. Taylor records Streptococcus species both ways (some zoonotic, some not), so I could not choose a Taylor entry without outside knowledge.
- streptococcal_toxic_shock_syndrome, `endemicity`: no PubMed capture (`pubmed_india_2016_2026__streptococcal_toxic_shock_syndrome`) is among my folders, and WAHIS gives no status. Neither leg can be assessed.
- streptococcal_toxic_shock_syndrome, `in_scope` and `exclusion_reason`: manual 9.2 needs zoonotic status and endemicity. Both are `not_classified`.
- `host_stratum` is `not_classified` for eight diseases: staphylococcus_aureus_infection, staphylococcus_aureus_visa, staphylococcus_aureus_vrsa, strangles, streptococcal_toxic_shock_syndrome, streptococcus_iniae_infection, syphilis and taura_syndrome.
  - None of them has a WOAH Terrestrial Manual chapter or a WOAH disease page with a description among my folders.
  - The only other material is the per-disease PubMed record sets made for 9.4. I found no peer-reviewed review in them that states the host role in India. Manual 9.5 names a review as the second source, so I did not code the stratum from primary reports.

## Cases where a manual rule did not settle a value

1. **surra `zoonotic_ref` (manual 9.3).**
   - The chapter text: woah_terrestrial_manual__surra p3 says "Surra is not known as a zoonotic disease, however, some rare human cases have been described, notably in India".
   - The conflict: under 9.3, "states that ... infects humans" gives `woah=yes`, but "states that it is not zoonotic" gives `woah=no`.
   - What I coded: `woah=yes`, because the chapter reports human infection and "not known as" is not a statement that it is not zoonotic.
   - Effect: under `woah=no`, surra would be out of scope (`not_zoonotic`), because Taylor has no T. evansi entry.
   - Adjudication is needed.
2. **taura_syndrome WOAH page (manual 9.3, DEV-11).**
   - What the page shows: woah_disease_pages__taura_syndrome p1 gives no description of the disease. Under the heading "Links to Code and Manual" it shows Aquatic Code and Aquatic Manual chapter links.
   - The ambiguity: the DEV-11 sentence describes an empty page as one "with no chapter link". However, the DEV-11 record in docs/DEVIATIONS.md lists taura_syndrome among the stub-only aquatic ids that are `woah=no_page`.
   - What I coded: `woah=no_page`, with Taylor deciding.
   - The surra and swine vesicular disease pages are also stubs. Their Terrestrial Manual chapters decide those cases.
3. **Taylor recorded although WOAH decided (manual 9.3).** I consulted Taylor for surra and swine vesicular disease and recorded the result (`taylor=no` and `taylor=yes`) rather than `not_checked`. 9.3 reserves `not_checked` for "Taylor was not consulted". The result does not change either decision.
4. **Taylor agent-level matches (manual 9.3).**
   - strangles was matched through the species "Streptococcus equi". Taylor gives no subspecies, while the disease agent is S. equi subsp. equi.
   - staphylococcus_aureus_visa and staphylococcus_aureus_vrsa were matched through "Staphylococcus aureus". Taylor does not record resistance phenotypes.
5. **swine_vesicular_disease `eu_ah` (manual 9.1).**
   - The conflict: eu_reg_2016_429 p174 (Annex II as published in OJ L 84) lists "Swine vesicular disease", but eu_reg_2018_1882 p1 says Annex II was amended by Delegated Regulation (EU) 2018/1629. That amending text is not registered or available to me. The 2018/1882 annex does not list swine vesicular disease.
   - What I coded: `eu_ah`, from the literal text of 2016/429 that I have.
   - Under a reading that uses only the amended list, the flag would be dropped, and only `us_nlrad` would remain.
6. **staphylococcus_aureus_infection `us_nndss` (manual 6.1, 9.1).**
   - What the list shows: cdc_nndss_nnc_2026 p6 prints "Staphylococcus aureus infection" on its own line as a condition heading. Below it come the notifiable sub-items "Vancomycin-intermediate (VISA)" and "Vancomycin-resistant (VRSA)".
   - What I coded: I counted the heading line as the entry for staphylococcus_aureus_infection, and each sub-item for its own id.
   - The other reading: if the heading is only a group heading, staphylococcus_aureus_infection is on no benchmark list. It would then not belong in the universe, and no exclusion reason fits that case.
7. **S. aureus in eu_dec_2018_945 (manual 6.1).**
   - Where it appears: S. aureus is named only in the case definition "Blood stream infection due to specific pathogens" (p71) and in the antimicrobial-resistance reporting text (p72). Both belong to the special health issues of Annex I, not to an Annex I disease entry.
   - What I coded: no `eu_hum` flag for the three S. aureus ids.
8. **Latest WAHIS six-monthly report (manual 9.4).**
   - What the export shows: the India exports contain rows for Jan-Jun 2026 and Jul-Dec 2026, but only for high-pathogenicity avian influenza.
   - What I coded: for surra and taura_syndrome I took Jul-Dec 2025 as the latest six-monthly report that gives these diseases a status.
9. **Calendar years of reports (manual 9.4).**
   - What I did: I counted each PubMed record once, by its `year` field.
   - Where this matters: for strangles, PMID 40655359 appears in both the 2024 and 2025 bins of the capture (year field 2025). Counted once, strangles has reports in 2 years (2025, 2026), which gives `sporadic`.
10. **What counts as a locally acquired case (manual 9.4).**
    - staphylococcus_aureus_vrsa animal leg: I counted reports of VRSA isolated from animals in India as animal cases, including:
      - the 2017 buffalo skin and nasal swabs (PMID 28717308)
      - the 2025 milk, nasal and wound swabs (PMID 40750650)
      - the 2026 raw bovine milk (PMID 42700875)
    - If only clinical cases count, the animal leg has fewer qualifying years. The human leg alone (2016, 2023) would then give `sporadic`.
    - streptococcus_iniae_infection: the human case report (PMID 39390880) describes "an elderly male from India" without stating where he acquired the infection. I counted it as locally acquired.
    - I did not count the 2022 fish gut-microbiome record (PMID 35859219) as a report of a case.
11. **Non-zoonotic diseases out of scope (manual 9.2).**
    - streptococcus_iniae_infection and taura_syndrome are on the Schedule but have `woah=no_page;taylor=no`. syphilis is benchmark-only with `woah=no_page;taylor=no`.
    - I coded all three `in_scope=no`, `exclusion_reason=not_zoonotic`. For syphilis, 9.2 does not name the reason for a non-zoonotic benchmark-only disease; `not_zoonotic` is the only reason that fits.
