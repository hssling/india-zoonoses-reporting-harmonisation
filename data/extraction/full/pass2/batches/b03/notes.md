# Notes (pass2, batch b03)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none. ihip_casedef_manual is treated as non-existent (the register records that no separate manual exists, ruling R68); every other governing source of manual 2.2 had a text folder. No cell is unlocated.

## Universe cells made not_classified by a missing source
none

## Cases a manual rule did not settle, or where I made a judgement
- Human timeframe for brucellosis: ncdc_sssz_operational_guidelines_2023 p29 says "on real time basis"; 6.4 lists no "real time" value, so I coded immediate (same reading as batch b01 anthrax).
- Animal dimension 4 (brucellosis, bovine tuberculosis, camelpox): s.23(2) "forthwith" (p11) gives immediate; s.4(3) leaves the time to rules. The LHDCP (rank 3) also gives immediate reporting for brucellosis and is cited as lower_rank only.
- Bovine tuberculosis and camelpox, human side: no IDSP P or L entry and no governing provision names them; the ZDPHI zoonotic tuberculosis chapter and the NOHP-PCZ list are descriptive and are not provisions, so the human side is absent on every dimension (G4/G5).
- Chikungunya: the generic ToT manual provisions (weekly surveillance, P and L form duties, IHIP) apply because chikungunya is an entry on the ToT lists; they are rank 4 and used only for dimensions 4, 8 and 10 where ranks 2 and 3 are silent. Brucellosis is only an example in the ToT (p41), so by M1 those generic provisions do not apply to it: not_transferred=idsp_tot_manual_2020 p41.
- Human dimension 9 (brucellosis): ncdc_technical_guidance_zoonotic_disease p54 says cross-sector data sharing "should" take place on a real time basis; I coded discretionary. The mixed may/shall wording of 7.1.1.11 and 7.1.1.12 was not used.
- Human dimension 10 route (brucellosis): SSSZ p29 "designated portal or format provided by the NPMU, NCDC" coded national_route. Ignored by D10 because brucellosis is not named in IHR Annex 2.
- Human data_link row written for each scheduled disease from napre_2021 p81 (planned link NADRS/NADRES to IHIP), as in batch b01.
- Dimension 3 animal practitioner row quotes s.23(2) (p11), because the s.4(3) wording naming the recipients sits inside a bracketed amendment that cannot be quoted without brackets.
- Chikungunya dimension 7 quote includes the private-use bullet glyph that the PDF text layer prints; it matches the page.
- Campylobacteriosis: the only Animal Schedule entry is "Bovine genital campylobacteriosis" (a different disease_id), so campylobacteriosis is not scheduled. Benchmark flag eu_ah is no: the 2016/429 Annex II entry was amended by 2018/1629 and is not in 2018/1882.
- bovine_tuberculosis: Schedule entry "Mycobacterium tuberculosis complex" mapped to this disease; endemicity rests on the human leg because WAHIS records the complex as absent and a WAHIS absence does not override reports (9.4).
- Camelpox host_stratum domestic and endemicity from peer-reviewed animal reports because WAHIS has no status.
