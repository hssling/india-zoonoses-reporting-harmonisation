# Notes (pass2, batch b01)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none. Every governing source of manual 2.2 had a text folder in my list (ihip_casedef_manual is resolved: no separate manual; the NADRS list or manual is not registered, so it is not a source that could contain a provision). No cell is unlocated.

## Universe cells made not_classified by a missing source
none

## Cases a manual rule did not settle, or where I made a judgement
- Human dimension 2 (anthrax): no statute names the disease (the Epidemic Diseases Acts are enabling-only, 6.2). I coded executive_instrument at rank 2 from the P-form entry (the listing rests only on a case-definition set); the P and L forms state no reporting duty, so 2.4 A and 6.2 (anchor quote = provision imposing the duty) do not say which passage to quote.
- Human dimensions 3 and 4 (anthrax): the P and L forms name no reporter or time limit, so rank 3 applies. The only generic rank-3 duty I found is ncdc_sssz_operational_guidelines_2023 p29 item 6 (laboratory confirmed cases updated on IDSP/IHIP in L form "on real time basis"). Whether "real time" is `immediate` (6.4 lists no "real time") and whether a sentinel-site duty is a duty to report cases (6.3) are not settled by the manual; I coded laboratory / immediate. Anthrax is an entry on the SSSZ list (p12, "Cutaneous Anthrax").
- Human dimension 9 (anthrax): rank 3, passage naming the disease (2.4 B): ncdc_zdphi_manual_2025 p69 "There is a need to strengthen the collaborative ... surveillance ... between allied health departments by involving veterinary and medical professionals". 6.9 does not say whether a "need to" recommendation is `discretionary` or no provision; I coded discretionary. Generic rank-3 cross-sector text exists (ncdc_technical_guidance_zoonotic_disease p68 cross notification; ncdc_nohp_pcz_operational_guidelines p36) and was set aside under 2.4 B.
- Human dimension 10 route (anthrax): ncdc_technical_guidance_zoonotic_disease p67 (7.1.1.10), a generic statement on notifiable zoonotic diseases, applies through the Box 5 priority list (p35) that names anthrax; coded international_route. Ignored by D10 because anthrax is not named in IHR Annex 2.
- Dimension 1 `listed_restricted` (6.1): coded for "Avian chlamydiosis" (avian = birds; variant "Psittacosis" carries no limit) and "American foulbrood of honey bees" (host named; variant "American foulbrood" carries none). Whether a bird class or a host word in a standard disease name is a "particular animal host species" is not settled by 6.1.
- Dimension 3 animal practitioner row quotes s.23(2) (p11), not s.4(3) (p7), because the s.4(3) wording that names the recipients sits inside a bracketed amendment that cannot be quoted without brackets (12.3); 2.4 D then prefers the passage that supports more tokens.
- Dimension 4 animal: s.23(2) "forthwith" and s.30(a) "immediate information" both give `immediate`; s.4(3) leaves the time to rules ("form, manner and time ... as may be prescribed").
- Dimension 8: no `platform` row for the animal side (the Act names no system); the data_link row is `planned_link` from napre_2021 p81 ("The possibility of linking ... is to be explored"); no passage describes an existing arrangement. I wrote the pair-level data_link row for the four scheduled diseases, not for anisakiasis (G1). Manual 6.8 does not say whether the row is written when the human side has no dimension-8 row.
- Dimension 8 human unit (anthrax): I coded individual_case only (SSSZ P form on case enrollment); the SSSZ quarterly consolidated report is a programme monitoring report, not a disease report, so I did not code aggregate_count (6.8 M6 is silent on this).
- Dimensions 5-7 human anthrax: tiers confirmed+probable (P-form placement gives probable; the L-form "presumptive case" label gives probable and the L-form placement gives confirmed); specimen coded other_specimen ("relevant samples", "clinical sample" name no specimen class).
- Idsp_pform_casedef_2024_v20240627 not used: the register marks it superseded and not in the analysis set; the 2024 copy (24 Jul 2024) is the coded P list.
- Universe endemicity: american_foulbrood coded exotic because no retrieved report shows a locally acquired case in India (the 2026 review PMID 42861007 abstract does not name American foulbrood); anisakiasis coded sporadic counting only Anisakis reports (2024, 2026), not other anisakid genera; 9.4 does not say whether parasite occurrence in fish counts as an "animal case" of anisakiasis.
- Universe american_foulbrood zoonotic_ref woah=yes rests on one sentence in the Manual chapter (septicaemia in drug users injected with honey); 9.3 does not say whether "low risk" counts as stating that the agent infects humans.
- Universe host_stratum for aeromonas_hydrophila_infection, american_foulbrood (managed honey bees) and anisakiasis (fish are not livestock, poultry, companion or working animals in 9.5): judgement calls on 9.5's list of domestic species.
