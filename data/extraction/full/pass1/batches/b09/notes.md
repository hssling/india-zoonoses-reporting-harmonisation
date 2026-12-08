# Notes, batch b09 (pass1)

## Names without a synonym row

- "Leprosy" (as printed alone in nlep_nsp_roadmap_2023_27, nlep_pep_guidelines and idsp_tot_manual_2020 p12, p204). The synonym table has only "Leprosy (Hansen's disease)" (cdc_nndss_nnc_2026). Under manual 8.1 no facts rows were written from these sources for leprosy. This changes no rating: leprosy is on neither side's list (G1, dimensions 1-9 not_applicable), and no WOAH or IHR obligation applies (dimension 10 not_applicable). H=absent in the leprosy rationales means only that no row was written.
- "Visceral Leishmaniasis", "VL" and "Post-Kala-azar Dermal Leishmaniasis" (ncdc_zdphi_manual_2025 pp155-160). No rows were written under these names. The chapter heading "LEISHMANIASIS" was mapped to leishmaniosis through the row "Leishmaniasis".
- "Kala Azar" (idsp_tot_manual_2020 p179, printed without the hyphen). This is a description of NVBDCP coverage, not a list entry, at rank 4. No row was written.

## Unavailable governing sources and the cells they made unlocated

none. Every registered governing source of either side has a text folder, except ihip_casedef_manual. The register marks that source RESOLVED: the current IHIP case definitions are the 2024 P and L sets, which were read. No cell was made unlocated.

## Sources whose absence made universe cells not_classified

none

## Cases a rule did not settle (manual sections quoted)

- **Single-code conflicts between undated rank-3 sources.** Manual 2.4 C: "if the kept passages give different codes, use the most recent source (register version_date); if still tied, use the code listed first". The register gives no verified version_date for ncdc_nohp_pcz_operational_guidelines or ncdc_technical_guidance_zoonotic_disease. Their dates therefore cannot be ordered against ncdc_sssz_operational_guidelines_2023 (2023). I treated this as a tie and applied the first-listed code.
  - Leptospirosis human dimension 9 = mandatory: NOHP-PCZ p36, "The RC will facilitate ...". The other passages are discretionary: SSSZ p23 ("can play a key role ... joint outbreak investigations") and technical guidance p69 ("may be notified").
  - Leptospirosis human dimension 10 route = international_route: technical guidance p67, notifiable zoonotic diseases "can be reported ... to WHO according to the IHR". The other passage is national_route: SSSZ p30, reports sent to NPMU, NCDC.
  - Neither choice changes a rating. Dimension 9 is partly_aligned with either code, because the animal side is does_not. Dimension 10 is not_applicable, because no obligation applies.
- **"Real time" coded as immediate (6.4).** SSSZ p29 and p25 put entry of cases on IDSP/IHIP "on real time basis". I coded this as `immediate` ("without delay"). This sets the human timeframe for KFD and leptospirosis.
- **Generic reporting passages for KFD and leptospirosis (2.3 M1).** SSSZ and NOHP-PCZ were applied because both diseases are entries on their own lists (SSSZ p12 "Leptospirosis", "KFD Virus"; NOHP-PCZ p40 and p63). The technical guidance was applied to leptospirosis only, through its Box 5 list (p35). KFD appears there only as an example ("Karnataka may consider KFD"), so its generic cross-notification and IHR passages were not carried over to KFD.
- **Specific over generic (2.4 B) for KFD dimension 9.** The KFD CD alert names the disease. p6 states "State & district authority should chalk out responsibilities of various departments", and the p7 table gives Animal Husbandry "Participation in multidisciplinary RRT investigations". I coded this as discretionary. The generic SSSZ and NOHP-PCZ passages were not used for this dimension.
- **Specific over generic (2.4 B) for the leptospirosis unit.** Leptospirosis-specific passages name individual case reporting: advisory 2026 p1, ZDPHI p50 and guidelines p17. The generic aggregate (SSSZ p25) and outbreak (technical guidance p66) streams were therefore not added to the unit. For KFD no disease-specific unit passage exists, so the SSSZ p25 formats were used.
- **Kala-azar RDT (7.5).** The 2024 L form names "Rapid diagnostic test (RDT)" and "Biopsy" without saying whether the RDT detects antigen or antibody, or which test is done on the biopsy. Both were coded `other_test`. "Examination of bone marrow/spleen aspirate for ... LD bodies" was coded `microscopy`.
- **Leishmaniosis human dimension 7.** The only human-side text is the ZDPHI chapter "Leishmaniasis" (rank 3). Its laboratory-diagnosis section is the only laboratory criterion, and it has no case definition (dimensions 5 and 6 absent). All tests and specimens listed under "the diagnosis should be confirmed by laboratory tests" were coded.
- **Host stratum (9.5).** Leprosy: the agent is maintained mainly in humans, which none of the three classes describes. No source names a domestic animal host or source, so the decision question was answered "no" (wildlife_vector_only). Kala-azar: L. donovani is described in the sources as largely anthroponotic. The WOAH leishmaniosis chapter and two Indian reports name dogs as reservoir hosts, so it was coded `both`.
- **Animal Schedule leishmaniosis entries.** The substituted Schedule has both (a)11 "Leishmaniasis" (jan_vishwas_act_2026 p140) and (m)2 "Leishmaniosis" (p144). Only one schedule row is allowed, so it quotes p140. schedule_group is a+m.
