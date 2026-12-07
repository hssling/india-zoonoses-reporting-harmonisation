# Batch b15 notes (pass1, universe stage B)

## Disease names without a synonym row

- "Immunodeficiency virus infection" (WOAH animal-diseases index, woah_disease_pages index p001). No synonym row, so under manual 8.1 it is not mapped to hiv_infection or to any other id. No row was written for it. Its page text is not among the supplied folders.
- "Parvovirosis" (WOAH animal-diseases index, p001). No synonym row, so it is not mapped to hepatopancreatic_parvovirus_infection or to any other id. No row was written for it.

## Registered governing sources not available, and cells left unlocated

- None for this stage. Only universe cells were coded. Every list source these cells need was among the folders: the 2024 P and L sets, the Schedule substituted by Act 8 of 2026 serial 65(O) (jan_vishwas_act_2026 pp. 140-144), the priority paper, and all seven benchmark lists.
- ihip_casedef_manual is registered with no file. Its register note says it resolves to the 2024 P and L sets.

## Sources whose absence made universe cells not_classified

- ili endemicity: there is no PubMed capture for ili. The IDSP outbreak archive capture is an index page with no disease content. No human-leg or animal-leg source for ILI is among the folders.
- ili host_stratum: no WOAH page, no Terrestrial Manual chapter and no peer-reviewed capture for ILI. Also, ILI is a syndrome, not an agent.
- infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis and infectious_myonecrosis host_stratum: the WOAH disease pages give no host or epidemiology text, only links to Aquatic Code and Aquatic Manual chapters. The Aquatic Manual is not registered and its chapters are not among the folders. See also the 9.5 case below.
- hepatopancreatic_parvovirus_infection and ichthyophthirius_multifiliis_infection host_stratum: there is no WOAH page or chapter, and the PubMed captures hold no review that states the host cycle. See also the 9.5 case below.
- hiv_infection host_stratum: see the 9.5 case below.

## Cases where a manual rule did not settle a value

1. Manual 9.3 and 8.1, WOAH page identity (hiv_infection, hepatopancreatic_parvovirus_infection).
   - 9.3 says "woah=no_page if WOAH has neither" a Terrestrial Manual chapter nor a disease page. The index has the pages "Immunodeficiency virus infection" and "Parvovirosis", but neither title is a name variant of these ids in the synonym table.
   - I coded woah=no_page for both, by applying 8.1 ("Never invent an id or a mapping").
   - If the author decides either page is the WOAH page for the disease, its text must be captured and read. Neither page was among the folders. With taylor=no, the outcome is still not zoonotic unless that page states that humans are infected.
2. Manual 9.3 / DEV-11, pages with chapter links but no description (infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis, infectious_myonecrosis).
   - DEV-11 treats as no page "A WOAH disease page whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link)".
   - These pages give no description but do carry Aquatic Code and Aquatic Manual chapter links, so they do not match the parenthetical. I coded woah=no ("such a chapter or page exists and ... makes no statement that humans are infected").
   - The alternative, woah=no_page with taylor=no, gives the same not-zoonotic result.
3. Manual 9.2, precedence of exclusion reasons (ili).
   - ILI is its own entry on the 2024 P list (entry 1), so on_idsp_p=yes. It is not zoonotic by 9.3 (woah=no_page, and ILI is absent from Taylor).
   - 9.2 gives both "not zoonotic are out of scope (not_zoonotic)" and "syndromes and slots are syndrome_or_slot", with no order between them. I used syndrome_or_slot because 8.3 calls ILI a syndrome.
4. Manual 9.4, case date versus publication year (ichthyophthirius_multifiliis_infection).
   - 9.4 says "Window: 1 Jan 2016 to the cut-off ... reports ... in at least 3 different calendar years of the window". PMID 26802521 was published in 2016 but reports fish sampled Oct 2013 to Mar 2015, before the window. I did not count it.
   - The remaining reports are from 2022 and 2025, which gives sporadic. Counting by publication year would give 3 years and endemic.
   - The disease is out of scope (not_zoonotic) either way.
5. Manual 9.5, aquatic animals and the "domestic" classes (infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis, infectious_myonecrosis, hepatopancreatic_parvovirus_infection, ichthyophthirius_multifiliis_infection).
   - 9.5 defines domestic species as "livestock, poultry, companion or working animal". It does not say whether farmed fish or crustaceans, or aquarium fish, are domestic, so I coded host_stratum not_classified.
   - WAHIS uses a "Domestic" category for farmed aquatic animals, but WAHIS is not a source for 9.5.
6. Manual 9.5, no class fits (hiv_infection).
   - 9.5 offers domestic, both and wildlife_vector_only. None fits an agent that no source here describes as having any animal host, so I coded not_classified.
7. Manual 9.5, domestic versus both (infectious_bovine_rhinotracheitis).
   - The WOAH page says "is a disease of domestic and wild cattle" and does not say that wild cattle maintain the agent. I coded domestic.
   - "both" would require a wildlife cycle that "also maintains the agent", which no source read states.
8. Manual 9.4, latest six-monthly report.
   - The WAHIS export has 2026 rows only for avian influenza (3 rows per semester), so I took Jul-Dec 2025 as the latest six-monthly report available for these diseases.
