# Notes, pass2 batch b04

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
- ihip_casedef_manual: no text folder. The register note says it is resolved (the 2024 P and L sets are the current IHIP definitions), so I treated it as not a separate source; no cell was made unlocated because of it.
- No NADRS / Bharat Pashudhan list or manual and no section-38 notification is registered, so the animal side was coded from the Act (Jan Vishwas Act serial 65 Schedule, India Code copy, 2009 Act) and the three DAHD plans; animal dimensions 5, 6, 7 for CCHF are absent, not unlocated.
- No State instrument is registered for these diseases; state_matrix.csv holds the header only.

## Sources whose absence made universe cells not_classified
none. One cell is not_classified for another reason: chlamydia_trachomatis_infection host_stratum (see below).

## Cases where a manual rule did not settle a value or rating
- 9.5 for chlamydia_trachomatis_infection: the agent is human-only; no code (domestic, both, wildlife_vector_only) describes it, so host_stratum is not_classified. Note that 9.3 read literally (woah=no_page, taylor=yes from the Taylor bold table) makes it zoonotic and in scope as a benchmark-only endemic disease.
- 9.5 for covid_19: coded both from the WOAH page (farmed mink as a source of human infection; deer and bat cycles); the page has no India-specific host evidence. Author to confirm.
- 9.4 for congenital_toxoplasmosis and congenital_zika_virus_disease: the congenital disease is rated sporadic because no report states three separate case years of congenital cases; maternal or gestational infection reports were not counted as congenital cases.
- 6.4 / 2.4 A for CCHF animal timeframe: coded immediate from the 2009 Act s23(2) ("forthwith"), a report by the Veterinarian after action under s23(1); s4 itself states no time limit. If that is not read as the first-report limit, the code would be none (rating not_aligned).
- 2.4 A / 2.3 M1 for CCHF human dimensions 3, 4, 8, 10 (rank 3): used the SSSZ sentinel-surveillance guidelines (CCHF is one of its listed priority diseases; sentinel-site duty to update lab-confirmed cases on IHIP "on real time basis") and the NCDC technical guidance (CCHF is on its own list of top 10 priority zoonoses, Box 5, p035, so its generic cross-notification and international-route text was applied). The manual does not say whether a sentinel-site or priority-list instrument counts as the reporting rule; flagged for the author. The reporter token laboratory is a judgement (the duty is on the sentinel-site nodal officer for lab-confirmed cases).
- 6.8 data_link for CCHF: only planned links were found (technical guidance p051; NOHP-PCZ p039 and NAPRE p081 say the same); register version_date of the technical guidance is "not verified", so the 2.4 D "most recent source" step could not rank the candidates; I quoted technical guidance p051 (lowest page of that source).
- 6.8 animal unit for CCHF: individual_case+outbreak coded from the 2009 Act s4(1)-(2) (report the fact of an infective animal; village officer reports any outbreak); the Act names no platform.
- 6.5 tier for CCHF human: confirmed taken from the L-form placement although the L-form entry itself opens with the label "presumptive case" (counted as probable); 6.5 does not say which prevails when an L-form entry carries its own label.
- 6.7 specimen: "clinical specimen" names no specimen class, coded other_specimen.
