# Notes, universe stage, batch b08 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none for this stage (no facts or ratings are coded). All seven benchmark texts, the 2024 P and L sets, the priority paper, the Jan Vishwas Act 2026 Schedule, the WOAH pages and chapters named in the folder list, Taylor 2001 and WAHIS were among my folders.

## Sources whose absence made universe cells not_classified
- host_stratum is not_classified for congenital_oropouche_virus_disease, congenital_rubella_syndrome, congenital_syphilis, congenital_toxoplasmosis, congenital_zika_virus_disease and covid_19. For the first five, no WOAH Terrestrial Manual chapter or usable WOAH disease page (the toxoplasmosis page is an empty stub, DEV-11) and no peer-reviewed review on domestic-animal hosts is among my folders. For covid_19 the WOAH page is available but see the rule gap below.
- No other cell is not_classified.

## Cases where a manual rule did not settle a value
- 9.5 host_stratum, covid_19: the WOAH SARS-CoV-2 page names minks (farming not stated), cats and white-tailed deer; the rule does not say whether this makes a domestic-animal maintenance or amplifying host, or which of domestic and both applies. Left not_classified.
- 9.5 host_stratum, diseases maintained only in humans (rubella, syphilis) or in humans and vectors (Zika, Oropouche): the three codes (domestic, both, wildlife_vector_only) have no value for an agent with no animal host in India. Left not_classified.
- 9.5 host_stratum, contagious_agalactia and contagious_caprine_pleuropneumonia: wild ruminants are reported infected (ibex, wild goats and others) but no wildlife maintenance cycle is stated. Coded domestic on the wording of 9.5 that both requires a wildlife or vector cycle that maintains the agent.
- 9.4 endemicity, congenital_zika_virus_disease: only a case report (PMID 37362378, place not stated in the abstract) and a narrative review (PMID 38961858) support locally acquired congenital cases. Coded sporadic; if the author rejects this evidence the disease is exotic and, being benchmark-only, would be excluded (9.2). The rule does not say what counts as a report of a locally acquired case.
- 9.4 endemicity, congenital_toxoplasmosis: animal leg could only be judged from the registered sources (no WAHIS row, no animal report in the PubMed record set). Human leg gives reports in two calendar years (2020, 2025), so sporadic. Scope (in) does not depend on sporadic versus endemic.
- 9.4 endemicity, contagious_bovine_pleuropneumonia: WAHIS says absent every semester, while PMID 37443948 (2023) is titled "A Passage to India". WAHIS alone decides when it gives a status (9.4), so exotic.
- 9.4 endemicity for diseases that are not zoonotic (CRS, congenital syphilis, agalactia, CBPP, CCPP, CEM): coded from the available evidence although scope does not depend on it (9.2 needs endemicity only for benchmark-only zoonoses).
- 9.3 taylor for the four woah=no animal diseases: coded taylor=no on absence of the agent from the database (9.3 "recorded as not zoonotic or absent") because S1 needs it when WOAH says no; the four are outside the scope under the primary rule either way.
- 9.3 woah for congenital_toxoplasmosis: the WOAH Toxoplasmosis (T. gondii) page is an empty stub, so by DEV-11 it counts as no page; the WOAH index also lists a separate page for toxoplasmosis in wild animals, not available to me.
- 9.1 benchmark_flags: the CDC list has "COVID-19-associated pediatric mortality", which the synonym table maps to covid_19_paediatric_mortality, not covid_19, so covid_19 has only us_nlrad (SARS-CoV-2). The EU Directive 2003/99 lists "toxoplasmosis and agents thereof", not congenital toxoplasmosis, so eu_zoo was not flagged for congenital_toxoplasmosis. The IHR (2005) consolidated text names none of the ten diseases.
- 9.1 on_idsp_p / on_idsp_l: the 2024 P and L sets name "Rubella" and "Zika Virus Disease" (not the congenital forms) and list SARS-CoV-2 only in an ILI/SARI test-kit table, not as an entry; all coded no.
- 9.2 covid_19: not an entry on any Indian list (it appears in the 40 diseases considered by Tiwari 2025, not in the top 10), so it enters only as a benchmark-only zoonosis that is endemic (in_scope yes).
