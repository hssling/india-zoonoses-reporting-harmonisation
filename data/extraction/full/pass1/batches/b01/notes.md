# pass1 b01 notes

## Disease names without a synonym row
none

## Registered governing sources not available, and cells made unlocated
none. `ihip_casedef_manual` has no text folder, but the register records it as resolved (no separate manual; the current lists are the 2024 P/L sets), so no cell was made unlocated by it.

## Sources whose absence made universe cells not_classified
- host_stratum of aeromonas_hydrophila_infection and anisakiasis: no WOAH Terrestrial Manual chapter or WOAH disease page exists for either (woah_disease_pages__index; woah_terrestrial_manual__contents), and no peer-reviewed review that answers the 9.5 question is among my folders (the PubMed captures are occurrence reports).

## Cases where a manual rule did not settle a value or rating
1. Human side of aeromonas_hydrophila_infection, american_foulbrood and avian_chlamydiosis (and both sides of anisakiasis), dimensions 2-9: coded absent, not unlocated. No human governing source names these diseases and none of them is an entry on any human list. Manual 2.3 M1 ("The side is then unlocated ... never absent") was read as covering a disease that is an entry on another list of the same side (the brucellosis example); for a disease on no list of the side, 6.10 R30 ("no national route provision applies ... every side to which the obligation applies is does_not") treats the side as absent. Ratings: G4 (dimensions 1-4, 8), G5 (5-7), D9 does_not/does_not.
2. Dimension 1 listed_restricted (6.1): "Avian chlamydiosis" (Schedule group f) is restricted because the variant "Psittacosis" (cdc_nndss_nnc_2026) carries no avian host limit; "American foulbrood of honey bees" (group h) is restricted because the variant "American foulbrood" (eu_reg_2018_1882) carries no host limit. The rating is G4 either way.
3. Dimension 9, anthrax human side: ncdc_sssz_operational_guidelines_2023 p39 is mandatory ("to be shared with State and District Animal Husbandry"); ncdc_technical_guidance_zoonotic_disease (undated) uses "should"/"may" wording. 2.4 C (most recent source) cannot order an undated source; both the date reading and the tie-break (first code listed) give mandatory.
4. Dimension 10, anthrax human route: ncdc_technical_guidance_zoonotic_disease p67 says "Notifiable zoonotic diseases and events can be reported by each sector to the appropriate international and regional authorities", but that instrument's only list (Box 5, p35) is of priority zoonoses, not notifiable ones, so by 2.3 M1 the passage was not applied to anthrax; the route was coded national_route from ncdc_sssz_operational_guidelines_2023 p39 (data shared with Programme Division, NCDC). The human side is skipped (anthrax is not in IHR Annex 2), so the rating does not depend on this.
5. Dimension 4, anthrax human side: "Real time" (SSSZ p25, P form on case enrollment) was read as immediate (6.4: "a stated limit shorter than 24 hours").
6. Dimension 3, anthrax human side: SSSZ p29 (duty of the Nodal Officer of the sentinel surveillance site to update laboratory-confirmed cases on IDSP/IHIP) was coded as the institution reporter; NOHP p35 (State Level Laboratories: "Upload the outcome of testing in the National portal") as the laboratory reporter. Rank 3 was used because the rank 1 human Act is enabling-only (R24 (i)) and the rank 2 P/L sets place no reporting duty.
7. Dimension 8, anthrax: no animal platform at rank 1 (the Act names none); the NDLM portal of dahd_lhdcp_operational_guidelines_2025 p38 is a weaker rank and is only mentioned as lower_rank. The outbreak unit on the animal side comes from s.4(2), which serial 65 does not touch, so it is cited from pcicda_act_2009 p3 (not the India Code copy), per the DEV-9 paragraph of 2.2.
8. zoonotic_ref of american_foulbrood: woah=yes rests on the Manual chapter statement that fatal septicaemia has been reported in drug users injected with contaminated honey (a reported human infection, though the chapter calls the risk low); borderline under 9.3.
9. Endemicity of anisakiasis: only records naming Anisakis were counted (2016, 2024, 2026); records of Contracaecum and other anisakid genera were not counted.
