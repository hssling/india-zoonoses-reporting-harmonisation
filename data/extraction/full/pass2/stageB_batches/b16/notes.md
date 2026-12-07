# Notes, stage B universe, batch b16, pass2

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells this made unlocated
none for the universe columns (no facts, ratings or State rows are coded in this stage). Not among my folders: ihip_casedef_manual (no text), the Aquatic Manual contents, and any WOAH disease page or Manual chapter for infectious pancreatic necrosis, infectious spleen and kidney necrosis, invasive Haemophilus influenzae disease, invasive pneumococcal disease, Jamestown Canyon virus disease and influenza-associated paediatric mortality.

## Sources whose absence made universe cells not_classified
- infectious_spleen_and_kidney_necrosis: zoonotic_ref, in_scope, exclusion_reason, host_stratum. The synonym table maps no WOAH name to this id (WOAH prints "Infection with Megalocytivirus pagrus 1", the WOAH index has a page "Megalocytivirus pagrus1"), and that page's text is not among my folders, so woah=yes/no/no_page cannot be decided. For the same reason I did not give it the woah benchmark flag (the WOAH Aquatic Code list does not print ISKNV); only us_nlrad prints the name.
- influenza_paediatric_mortality: endemicity, host_stratum, in_scope, exclusion_reason (no PubMed capture, WOAH page or Manual chapter for this id among my folders; the influenza folders belong to the id influenza).
- host_stratum for infectious_pancreatic_necrosis, infectious_salmon_anaemia, invasive_haemophilus_influenzae_disease, invasive_pneumococcal_disease, jamestown_canyon_virus_disease and kala_azar: no WOAH Manual chapter or disease-page host text (or peer-reviewed review text) among my folders that settles 9.5 for them.

## Cases where a manual rule did not settle a value
- kala_azar host_stratum (9.5): the WOAH leishmaniosis chapter p002 says VL due to L. donovani in the Indian sub-continent is an exception, humans being the sole reservoir. Section 9.5 offers domestic, both, wildlife_vector_only ("the agent is maintained only in wildlife and/or arthropod vectors"); a human-only reservoir fits none literally, so I wrote not_classified (manual section 1 and 5 G3: do not improvise).
- infectious_salmon_anaemia zoonotic_ref (9.3, DEV-11): the WOAH page has no description of the disease but has chapter links, while DEV-11 describes an empty stub as having "no chapter link". I treated it as a page that makes no statement that humans are infected (woah=no). With taylor=no (agent absent from Taylor) the disease is not zoonotic under either reading.
- kala_azar zoonotic_ref (9.3): the chapter states VL due to L. donovani in India is not zoonotic, but also that Leishmania species infect humans and most leishmanioses are zoonoses; I applied the 9.3 wording ("zoonotic or infects humans") and coded woah=yes.
- influenza_paediatric_mortality zoonotic_ref (9.3): a human mortality outcome has no WOAH page or Taylor entry of its own; I coded woah=no_page and taylor=yes at the level of its agent (Taylor lists influenza A, B and C viruses, all yes). Also invasive_pneumococcal_disease taylor=yes at agent level (Streptococcus pneumoniae).
- Taylor consultation (9.3): I wrote taylor=not_checked wherever woah=yes and consulted Taylor wherever woah was no or no_page.
- Benchmark mapping (8.3, synonym table): human influenza is flagged only eu_zoo and eu_hum; WOAH, USDA and EU animal-health entries for avian and equine influenza, the IHR entry "Human influenza caused by a new subtype" and the CDC "Novel influenza A virus infection" map to other ids. kala_azar gets benchmark_flags none because the WOAH and USDA entries are leishmaniosis/leishmaniasis, kept apart from kala_azar (8.3).
- Animal Schedule (8.3, 6.1): influenza and kala_azar are not on the Schedule (equine influenza, HPAI/LPAI in poultry and Leishmaniosis/Leishmaniasis are separate ids); infectious_spleen_and_kidney_necrosis is not on it (the Schedule has "Red seabream iridoviral disease" only).
- Endemicity (9.4): for infectious_spleen_and_kidney_necrosis the manual does not say whether "calendar years" means publication years or years of the cases; I counted publication years (2021, 2022) and coded sporadic. Endemicity for fish diseases IPN and ISA, and for Jamestown, rests on no WAHIS status or WAHIS absent plus PubMed count 0; PubMed searches are the only report source in my folders.
