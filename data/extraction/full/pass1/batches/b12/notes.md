Disease names without a synonym row

- eu_reg_2016_429 Annex II p174: "Salmonellosis (zoonotic salmonella)". No synonym row maps it to
  non_typhoidal_salmonellosis, so no eu_ah flag was set for that disease.

Registered governing sources not available, and the cells this made unlocated

none. ihip_casedef_manual is registered as resolved (no separate manual; the 2024 P and L case-definition
sets are the current lists), so it was not counted as an unavailable source.

Sources whose absence made universe cells not_classified

- pigeon_fever host_stratum: there is no WOAH disease page or Terrestrial Manual chapter, and none of the
  allowed peer-reviewed sources in this batch describes the host range of the agent in India.

Cases where a manual rule did not settle a value or rating

- nipah_virus_disease, animal side, dimension 10 (route): the indiacode copy of Act 27 of 2009 also carries
  a Statement of Objects and Reasons/preamble line about OIE obligations. It was not coded as an
  international_route because it is not an operative reporting provision (Manual 2.4: rank and operative
  passages); only s.4(3) "Central Government" was coded (national_route). The same applies to
  newcastle_disease and old_world_screwworm.
- non_typhoidal_salmonellosis and nipah_virus_disease, human side: the NOHP-PCZ operational guidelines
  p063 list names "Food Borne and Parasitic Zoonosis (Salmonellosis, Neurocysticercosis)". Salmonellosis
  is a bracketed example, not an entry, so under M1 the NOHP-PCZ generic provisions were not transferred to
  non_typhoidal_salmonellosis. "Nipah Virus Infection" is an entry on that list, so the NOHP-PCZ platform
  (p036) and planned NADRS-IDSP integration (p039) were taken for Nipah.
- nipah_virus_disease, human dimension 3: the frontline workers guideline p087 says "Alert health
  facilities promptly". "Health facilities" was coded own_sector_authority (Manual dimension 3 recipient
  codes); it could also be read as other. Source is an OCR page (ok_ocr).
- nipah_virus_disease, human dimension 10: the IDSP ToT manual 2020 p033 routing (district to
  State/Central unit) was not transferred, because Nipah is not an entry on the ToT P or L lists (pp040-041);
  the ToT p180 zoonoses list includes Nipah but feeds only that section's integration mechanism (M1).
  Human route therefore not located; D10 rated with H_conf=skipped.
- non_typhoidal_salmonellosis: neither side has it on its current list (2024 P/L sets, priority list,
  animal Schedule), so dimensions 1-9 are G1 not_applicable. Human facts were still written from the IDSP
  ToT manual 2020 (rank 4), whose L list p041 has "Non Typhoidal Salmonellosis" as an entry. No case
  definition exists in that manual, so no dimension 5-7 facts; NTS is not on the ToT zoonoses list, so no
  dimension 9 fact.
- nipah_virus_disease host_stratum: WOAH says pigs and horses were intermediate hosts in Malaysia and the
  Philippines, but outbreaks in India came from bats without an intermediate host. Coded
  wildlife_vector_only because the stratum is read for India (Manual 9.5).
- pigeon_fever endemicity: the single Indian report (PMID 41553525) describes C. pseudotuberculosis from
  suspected caseous lymphadenitis in small ruminants, not the equine pigeon-fever syndrome. Counted at
  agent level (Manual 9.4), giving sporadic.
- old_world_screwworm host_stratum: WOAH page describes livestock infestation and gives no wildlife or
  vector cycle; coded domestic (Manual 9.5).
