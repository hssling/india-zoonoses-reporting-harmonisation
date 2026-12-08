## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none. `ihip_casedef_manual` has no text folder, but its register note records that no separate manual exists (the 2024 P and L sets are the current IHIP lists), so it was not treated as an unavailable source.

## Sources whose absence made universe cells not_classified
- tetanus host_stratum is `not_classified`: no WOAH page or chapter exists and no registered reference text in my folders states whether a domestic animal maintains the agent (manual 9.5).

## Cases the manual did not settle, or where I made a judgement
- Human side absent, not unlocated, for swine_vesicular_disease, trichinellosis, trichomonosis, tetanus, toxoplasmosis: none is an entry on the 2024 P or L sets or the ToT lists, so no generic IDSP provision applies (2.3, M1). M1 (2.3) speaks of a disease named on a different instrument's list; it does not say whether a disease named on no human list at all is absent or unlocated. I read it as absent.
- toxoplasmosis and tetanus: listed on neither side, so dimensions 1-9 are `not_applicable` by G1. The ZDPHI manual (ncdc_zdphi_manual_2025 pp224-228) has a toxoplasmosis chapter with a laboratory diagnosis section (specimens and tests) but no case definition; manual 2.4 A requires a case definition or laboratory criterion for dimensions 5-7 and 6.7 refers to criteria for confirming a case, so I wrote no dimension 5-7 rows for it.
- Section 4(2) Village Officer (visits an area "for reporting any outbreak") coded neither as a reporter nor as a recipient: 6.3 does not settle whether a duty to visit for reporting is a duty to originate a report.
- Dimension 8 `unit` for the three scheduled diseases is `individual_case+outbreak` from s.4(1) (report of an animal believed infective) and s.4(2) (reporting any outbreak); the Act names no platform, so no `platform` row. No `data_link` row: the only link passages (napre_2021 pp81, 99; ncdc_nohp_pcz_operational_guidelines p39) are plans or concern rabies/zoonoses generally, not a documented link; manual 6.8 does not say whether a generic pair-level link passage must be repeated for diseases it does not name.
- Dimension 10 route for the animal side: s.4(3) of the Act (report to the Veterinary Officer, State Government and Central Government) is coded `national_route`; the Act's preamble naming the OIE is a general statement and is not enough (6.10).
- Animal quotes for provisions that serial 65 amended (ss.4, 30) and for the Schedule entries are from `indiacode_pcicda_2009_as_on_2026_07_01` (2.4 D most recent copy; DEV-9).
- Trichomonosis `woah=yes`: the WOAH disease page says Tritrichomonas foetus has been reported to cause infections in humans (9.3 primary rule), so the disease is zoonotic and in scope although it is generally not considered a zoonosis.
- Endemicity of swine_vesicular_disease and trichomonosis is `exotic` only because no source in my folders reports a locally acquired case; WAHIS gives no status for either (9.4 exotic definition).
- Toxoplasmosis `benchmark_flags` is `eu_zoo` only: Decision (EU) 2018/945 lists "Congenital toxoplasmosis", which is a separate disease_id in the synonym table.
