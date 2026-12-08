# Notes (pass2, batch b02: avian_influenza, babesiosis, borreliosis, bovine_babesiosis, bovine_spongiform_encephalopathy)

## Disease names without a synonym row
- "Lyme disease" and "Lyme neuroborreliosis" map to the separate id lyme_disease (not in this batch). The ZDPHI 2025 chapter "Lyme disease (Borreliosis)" (pp173-178) was therefore coded under lyme_disease, not under borreliosis. borreliosis (EU Directive 2003/99 entry "borreliosis and agents thereof") has no passage naming it as a disease of its own in any governing source, so both sides are absent and G1 applies. If the author reads the ZDPHI chapter as naming borreliosis, human dimensions 2-9 for borreliosis would need coding.

## Registered governing sources not available to me, and cells made unlocated
- ihip_casedef_manual (human, rank 2) has no text folder; the register notes (ruling R68) say no separate manual exists and the 2024 P and L sets are the current IHIP definitions. I treated it as not a source and did not mark any human cell unlocated. No section-38 notification and no NADRS list is registered, so none was used.
- idsp_pform_casedef_2024_v20240627 is not a governing source (manual 2.2 does not list it) and was not used.
- All other governing sources of both sides were available. No cell was coded unlocated.

## Universe cells that are not_classified
- none (all seven benchmark lists and the WOAH, WAHIS and PubMed reference texts were available; Taylor was not consulted because WOAH decided each case).

## Cases where a manual rule did not settle a value or rating
- 2.4 A rank rule applied literally: for the three animal diseases the Act (rank 1) supplies dimension 8 `unit` only (s.4(2), outbreak) and dimension 10 `route` (s.4(3), national_route); the avian influenza action plan (rank 3, which has fax/e-mail reporting and WOAH notification) is therefore not read for those elements (cited as lower_rank).
- Dimension 4: the Act has no time limit for the first report (s.4); s.23(2) says the Veterinarian shall "forthwith" give a detailed report after action under s.23(1). I coded immediate from s.23(2). 6.4 does not say whether a duty conditional on s.23(1) action counts as the first report of a case.
- Dimension 3 (animal): the s.4(1) reporters were substituted by Act 8 of 2026 (items B(i)); the bracketed substituted words cannot be quoted (no brackets, manual 12), so the duty clause after the substituted words is quoted.
- Dimension 5 (animal, avian influenza): the action plan has no tiered case definition; per 6.5 M2 the labels "suspected avian influenza outbreak" (p15) and "confirmed outbreak" (p21) were coded as suspected and confirmed. 6.5 does not say whether an outbreak label is a case label.
- Dimension 6 (animal, avian influenza): the plan lists clinical signs of AI (p40) only in a public-awareness section, not in a case definition; no row written, side absent.
- Dimension 7 (animal, avian influenza): the OIE definition of AI in the plan (p4: IVPI, intravenous lethality test, sequencing) was taken as the laboratory criterion; cloacal swab mapped to faeces (rectal swab class). 7.4/7.5 do not say how to map a pathogenicity test.
- Dimension 7 (human): aspirates and bronchoalveolar lavage mapped to secretion_or_swab; 7.4 class 3 mentions "aspirate" without saying which aspirate.
- Dimension 9 (human, avian influenza): the CD alert p8 "Cross-sectoral notification to health and health related sectors, industry and farmers" names no animal-health authority, so it was not counted as a provision (6.9).
- Dimension 1: the L-form entry "Influenza" is not an avian influenza listing (8.3); the animal Schedule entry (f)9 is restricted to poultry (6.1).
- Dimension 10 (human, avian influenza): obligation quote is the OCR of IHR Annex 2 (image page, p47; the words "Human influenza" and "caused by a new subtype" are separated by one other entry in the OCR order); needs author confirmation (ok_ocr).
- Endemicity of bovine_babesiosis: WAHIS rows exist for 2015 to Jul-Dec-2025 only; 9.4 does not say whether "latest report available" is disease-specific when the export has 2026 reports without a row for the disease. Coded endemic on the latest report in which the disease appears.
- zoonotic_ref of bovine_babesiosis: the chapter only says B. divergens cases occurred in splenectomised people; coded woah=yes (agent infects humans), borderline.
- host_stratum babesiosis, bovine_babesiosis: coded `both` because a tick vector cycle is needed (9.5).
