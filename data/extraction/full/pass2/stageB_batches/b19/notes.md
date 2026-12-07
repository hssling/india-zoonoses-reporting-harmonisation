## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
Not applicable to this stage (only universe cells are coded; no facts or ratings). Not in my folders: ihip_casedef_manual (no text), the other WOAH disease-page and Manual captures of diseases outside this batch.

## Sources whose absence made universe cells not_classified
No benchmark list was missing (all seven texts were available), so no benchmark_flags cell is not_classified. Some cells are not_classified because no registered source states the value, not because a folder is missing (see the next section):
- host_stratum for marteilia_refringens_infection, marteilioides_chungmuensis_infection (aquatic molluscs; 9.5 names livestock, poultry, companion and working animals and no WOAH Terrestrial Manual chapter or peer-reviewed host review is registered for them).
- host_stratum for measles, meningococcal_disease, meningitis (human-only agents or a syndrome; no source gives a host stratum).
- host_stratum for melioidosis (Terrestrial Manual p001-p002: environmental soil bacterium with a broad host range; 9.5 does not say how an environmental reservoir is classed).
- endemicity for meningitis (syndrome; no literature capture or WAHIS row exists for this id).

## Cases where a manual rule did not settle a value
- marburg_virus_disease, 9.3 / DEV-11: the WOAH page is titled Filovirosis and has one paragraph of text (a non WOAH-listed disease in wildlife reported through the voluntary annual report), no chapter links and no statement that humans are infected. DEV-11 counts a page as a stub if it has "only the site's menus, the disease name and the heading 'Links to Code and Manual' with no chapter link"; this page has more text than that, so I read it as a page: woah=no, taylor=yes (Taylor consulted for S1), and the primary rule (woah=yes, or no_page and taylor=yes) gives not zoonotic, in_scope=no, not_zoonotic. If the page is read as a stub (woah=no_page) the primary rule gives zoonotic and in scope. The manual does not say which reading applies to a page with a one-sentence status note.
- marteilia_refringens_infection, 9.3: same question for the Marteiliosis page (no description, but Aquatic Code and Manual chapter links are present); read as a page, woah=no.
- measles, 9.3: no WOAH page or chapter, and Taylor 2001 lists Measles virus as zoonotic, so the primary rule makes measles zoonotic and in scope. Applied literally; the manual 9.5 host question cannot then be answered from any registered source, so host_stratum is not_classified.
- melioidosis and the other not_classified host_stratum cells: 9.5 "Source order" gives WOAH chapter/page, then a peer-reviewed review; where neither gives the decision-question facts, no value is coded (9.5 does not say what to write for an environmental or human-only agent).
- mange, 9.3: the WOAH page 'Mange' is an empty stub (DEV-11), so woah=no_page; the index also lists separate pages 'Psoroptic mange' and 'Scabies (S. scabiei)', which are not the page of this disease_id. Taylor lists no mite, so taylor=no and mange is not zoonotic. Mange endemicity sporadic rests on animal reports in only 2 calendar years (2020, 2025); the 2016 Knemidokoptes report was not counted because the agent is not among those the Mange entry names (9.4 does not define which agents count for a disease_id).
- marburg_virus_disease benchmark_flags: us_nndss is coded because the CDC text names Marburg virus in footnote 2 to the Viral hemorrhagic fevers condition (cdc_nndss_nnc_2026 p007); ihr because Annex 2 names Marburg inside "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" (who_ihr_2005_consolidated p047, OCR text). eu_hum is not coded: Decision 2018/945 lists "Viral haemorrhagic fevers (VHF)" without naming Marburg.
- meningitis: the ToT 2020 list (p041) names a Meningitis syndrome; the 2024 P/L "Meningitis (Meningococcal disease)" entry maps to meningococcal_disease (8.3 keep-apart rule), so meningitis has on_idsp_p/on_idsp_l = no and is out of scope as syndrome_or_slot (9.2).
- on_priority: none of the ten diseases is in the top-10 list of tiwari_2025_priority_zoonoses (p001 OCR abstract).
