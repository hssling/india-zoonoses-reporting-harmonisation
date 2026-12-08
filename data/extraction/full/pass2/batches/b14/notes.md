# Notes, batch b14 (pass2): scrub_typhus, shiga_toxin_producing_e_coli_infection, shigellosis, spotted_fever_rickettsiosis

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
- ihip_casedef_manual (human, rank 2): registered with no local file; its register note says no separate manual exists and the 2024 P and L sets are the current IHIP definitions. I treated it as not a missing source; no cell was made unlocated by it.
- No animal-side governing source was missing for these four diseases (the 2009 Act, Act 8 of 2026 and the India Code copy, napre_2021 and the DAHD plans were all available). None of the four diseases is on the substituted Schedule or named in any animal-side source, so the animal side is absent for dimensions 1-9.
- who_ihr_2005_consolidated (IHR Annex 2) was not among my folders: the human-side obligation of dimension 10 is undetermined, so all four dimension-10 ratings are not_determinable (6.10; D10: any non-skipped side undetermined). WOAH Code chapter 1.3 (terrestrial) was available and names none of the four diseases (animal side skipped).
- shigellosis, dimension 9: human side unlocated by manual 2.3 M1. ncdc_nohp_pcz_operational_guidelines has a generic zoonoses data-sharing provision (p36 of the PDF) but names shigellosis only as an example in a sentence (p21); idsp_tot_manual_2020 has zoonosis provisions (p105, p180-181) but its zoonotic-disease group (p39) does not include shigellosis. Rated not_determinable with not_transferred items.

## Sources whose absence made universe cells not_classified
- benchmark_flags is not_classified for all four rows: who_ihr_2005_consolidated (flag ihr) is not among my folders (9.1).
- in_scope and exclusion_reason are not_classified for shiga_toxin_producing_e_coli_infection and spotted_fever_rickettsiosis: neither is on any Indian list, so 9.2 turns on benchmark-only status, which needs the benchmark_flags cell (not_classified).
- host_stratum is not_classified for shigellosis and spotted_fever_rickettsiosis: no registered reference source in my folders states the host relevance (no WOAH page or chapter; the PubMed record sets hold abstracts only and none states whether a domestic animal maintains or is a named source of the agent).
- Taylor 2001 was not consulted for STEC (woah=yes decided).

## Cases where a manual rule did not settle a value or rating
- extractor: the prompt says to use the last folder name of .../pass2/batches/b14, which is b14, but also says the value is pass1 or pass2 and the schema allows only those; I wrote pass2.
- Dimension 2 (6.2): the 2024 P and L form entries carry no duty words; I coded executive_instrument from the rank-2 listing in the case-definition set ("the reporting duty or listing rests only on a ... case-definition set"). 12 rule 5 (decisive words) is therefore not met by the quote in the strict sense for dimension 2.
- Dimension 3 scrub typhus (6.3): the rank-3 sentinel-site guideline (ncdc_sssz_operational_guidelines_2023 p29, role 6) puts the duty on the site's Nodal Officer; 6.3 gives no class for a nodal officer of a sentinel site, so I coded institution (reporting site) with recipient own_sector_authority (IDSP/IHIP portal, NPMU NCDC). A reading of laboratory or practitioner is possible.
- Dimension 4 scrub typhus (6.4): "real time basis" (SSSZ p29) is not a listed phrase; I coded it immediate (without delay).
- Dimension 8 scrub typhus (6.8): unit aggregate_count rests on the sentinel site's quarterly consolidated report (SSSZ p25), individual_case on the P form, L form and Case Reporting Form at enrolment.
- Dimension 8 data_link (6.8): only plans were found (ncdc_technical_guidance_zoonotic_disease p67 "developing an API to integrate zoonoses reporting from IDSP/IHIP and NADRS"; ncdc_nohp_pcz_operational_guidelines p40), so planned_link; no existing arrangement was found in any governing source.
- Dimension 9 scrub typhus (6.9): the rank-3 provision is ncdc_nohp_pcz_operational_guidelines p36 ("The RC will facilitate data sharing between the health, veterinary sector, and other stakeholders on zoonotic diseases"); it is generic to zoonotic diseases and its fit to "a report of this disease is passed to the other sector" is arguable. I coded mandatory (will, with a named actor, 6.9). Without it the side would be absent and the rating not_aligned.
- Dimension 9 scrub typhus, other candidates not coded: idsp_tot_manual_2020 p105 (rank 4, names scrub typhus) and ncdc_technical_guidance_zoonotic_disease p35 (cross-reporting "is essential", no duty wording) and SSSZ p34 ("will be linked appropriately", a plan).
- Dimension 10 route (6.10, M3): national_route coded for both human rows from the SSSZ portal/NPMU NCDC wording (scrub typhus) and idsp_tot_manual_2020 p33 (shigellosis); the generic statement in ncdc_technical_guidance_zoonotic_disease p67 (notifiable zoonotic diseases can be reported to WHO under IHR) was not applied because the text does not say scrub typhus or shigellosis is notifiable.
- Dimension 5 scrub typhus (6.5): tier confirmed+probable from the L-form and P-form entries (no own labels); the single quote supports probable only, so confirmed is cited in the rationale.
- Dimension 6 scrub typhus: no epi_link row (the P-form entry has no epidemiological criterion); 7.2 M7 applied to "Multi-organ involvement like liver, lung or kidney" (other_sign).
- Dimension 7 scrub typhus: the "Other: Isolation and Validated PCR" line was coded (culture, nucleic_acid) as an alternative criterion (7.1, M4).
- Dimension 3 shigellosis: the practitioner row has recipient not_stated because the quoted duty sentence names none; the next sentence of the page names the District.
- Dimension 8 shigellosis: individual_case and ihip are not supported by the row quotes and are cited in the rationale.
- Shigellosis dimension 6: the P-form "Dysentery" entry is a syndrome entry, not a shigellosis definition (6.1), so only the L-form wording was used.
- idsp_pform_casedef_2024_v20240627 (register: superseded version-check copy, not in the analysis set) was not used.
- Spotted fever rickettsiosis and STEC: no human or animal list names them, so dimensions 1-9 are not_applicable (G1) and no facts rows were written; spotted fever is named only in narrative lists of zoonoses of public health importance (ncdc_nohp_pcz_operational_guidelines p9, p22; SSSZ p9; ZDPHI p11), which I did not treat as list entries.
