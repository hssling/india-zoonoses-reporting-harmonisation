# notes.md - batch b14 (pass1)

Diseases: scrub_typhus, shiga_toxin_producing_e_coli_infection, shigellosis, spotted_fever_rickettsiosis.

## Disease names without a synonym row

No rows were written for these printed names. They are listed here only so the synonym table can be checked.

- "Rikettsiosis" (ncdc_sssz_operational_guidelines_2023 p12, list item "3. Scrub typhus/Rikettsiosis")
- "Spotted Fever caused by Rickettsia" (ncdc_sssz_operational_guidelines_2023 p9; ncdc_nohp_pcz_operational_guidelines p22)
- "Rickettsial Infections (Scrub Typhus, ITT)" (ncdc_nohp_pcz_operational_guidelines p63)
- "Tick typhus" (ncdc_zdphi_manual_2025 p12, under "Rickettsial zoonoses")
- "Verotoxigenic E. coli" (eu_reg_2016_429 p174, Annex II)
- "Verocytotoxigenic Escherichia coli" (WOAH disease page and Terrestrial Manual chapter 3.10.4)
- "Shiga toxin-producing Escherichia coli" in the wording used by tiwari_2025_priority_zoonoses

## Registered governing sources not available to me, and the cells they made unlocated

- ihip_casedef_manual (human, rank 2) has no text folder. Its register note reads "RESOLVED: no separate manual to obtain. The current IHIP case definitions are the registered 2024 P and L form sets" (ruling R68). I treated the 2024 P and L sets as that source, so it made no cell unlocated. No `stronger_rank_unavailable` item was added.
- ncdc_nipah_case_definitions (human, rank 2) has no text folder. It is specific to Nipah and could not contain a provision for these four diseases (manual 2.3), so it made no cell unlocated.
- Every animal-side governing source was available: jan_vishwas_act_2026, the pcicda copies, napre_2021 and the DAHD plans. None names any of the four diseases. The animal side is therefore absent, not unlocated, on every dimension.

## Sources whose absence made universe cells not_classified

None. Every reference source needed for zoonotic_ref and endemicity was among my folders. The two host_stratum cells coded not_classified (shigellosis and spotted_fever_rickettsiosis) were not caused by a missing source; they are explained in the next section.

## Cases a manual rule did not settle, and judgement calls

- **host_stratum, shigellosis: not_classified.** Manual 9.5: "Source order: the WOAH Terrestrial Manual chapter or WOAH disease page (host and epidemiology sections) first; then a peer-reviewed review, preferring Indian evidence." WOAH has no page or chapter for shigellosis. None of the PubMed captures among my folders names a domestic-animal host or a wildlife or vector cycle, so the decision question in 9.5 cannot be answered from my sources. Taylor 2001 records Shigella spp. as zoonotic but gives no host information.
- **host_stratum, spotted_fever_rickettsiosis: not_classified.** No WOAH page or chapter exists. PMID 37736686 (pubmed_india_2016_2026__scrub_typhus p12/p16) reports rickettsial DNA in ticks collected from domestic animals. It does not state that domestic animals maintain the agent or are a source of human infection, so 9.5 does not settle between domestic, both and wildlife_vector_only.
- **host_stratum, scrub_typhus: wildlife_vector_only.** This rests on two peer-reviewed Indian research reports, neither of which is a review: PMID 28934071 ("hosted mainly by rodents") and PMID 41714607 ("require small mammals as maintaining hosts"). No source among my folders names a domestic animal as host or source. Manual 9.5 prefers a review; the one review in the capture, PMID 42498835 ("Mapping Scrub Typhus Across Multiple Hosts in India"), names only rodents/shrews and vectors in its abstract. Treat this cell as lower confidence.
- **Shigellosis, dimension 9: human side unlocated (not_determinable).** Manual 2.3 (M1): "A generic provision applies to a disease only through the list or lists of the provision's OWN instrument". The cross-sector provisions are not transferred to shigellosis because it is not an entry on either zoonoses list: ncdc_technical_guidance_zoonotic_disease Box 5 (p35, priority zoonoses list) and idsp_tot_manual_2020 p180 (zoonoses list under "Animal Husbandry"; p181 holds the joint-investigation and data-sharing items). idsp_tot_manual_2020 p37 ("Veterinary Officer ... to jointly investigate outbreaks due to zoonotic origin") names no list. ncdc_nohp_pcz_operational_guidelines p21 and ncdc_zdphi_manual_2025 p13 name shigellosis only as an example ("diseases like ... shigellosis, etc."), which is not an entry (6.1).
- **Scrub typhus, dimension 4: immediate.** The value comes from "Real time" in ncdc_sssz_operational_guidelines_2023 p25 (Table 3, P form on case enrollment). Manual 6.4 lists "immediately, forthwith, at once, without delay, as soon as possible, or a stated limit shorter than 24 hours"; I read "Real time" as a limit shorter than 24 hours. The wording "real time" is not itself on that list.
- **Scrub typhus, dimension 3: institution.** The SSSZ p29 duty ("To ensure updating of laboratory confirmed cases ... on IDSP/IHIP portal in L form") is placed on the Nodal Officer of the Sentinel Surveillance Site. I coded the reporter as `institution`, reading the Nodal Officer as acting for the site, not as a practitioner who sees the case (6.3).
- **Scrub typhus, dimension 10.** ncdc_technical_guidance_zoonotic_disease p67 (7.1.1.10) says "Notifiable zoonotic diseases and events can be reported by each sector to the appropriate international and regional authorities" (WHO under IHR; WOAH). It names no list of "notifiable zoonotic diseases" on which scrub typhus is an entry, so under M1 I did not code an international_route from it. The rank-3 national_route comes from SSSZ p30. The ToT p33 route is lower rank and was not coded. Neither side carries an obligation: scrub typhus is not named in IHR Annex 2 or in WOAH chapter 1.3, so the rating is not_applicable.
- **Shigellosis, dimension 4.** The weekly cycle is taken from idsp_tot_manual_2020 p38 (lowest page). ToT p81 describes the IHIP module as able to "Capture real-time or daily surveillance data". This describes what the platform can do, not a time limit for reporting, so it was not coded as 24h.
- **shiga_toxin_producing_e_coli_infection, benchmark flag eu_ah not set.** eu_reg_2016_429 p174 (Annex II) prints "Verotoxigenic E. coli", which has no synonym row. The eu_reg_2018_1882 text amends Annex II and its table does not include VTEC. The eu_ah flag is therefore not set.
- **ihip_casedef_manual.** See the second section: treated as covered by the 2024 P and L sets.
