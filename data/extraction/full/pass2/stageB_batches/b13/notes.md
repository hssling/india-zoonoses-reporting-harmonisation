## Disease names without a synonym row

- eu_reg_2018_1882 p006 prints "Infection with Salmonella Pullorum, S. Gallinarum, S. arizonae" as one entry; no synonym row maps it to fowl_typhoid, so it was not used: `eu_ah` is not set for fowl_typhoid (the cell may be incomplete).
- eu_dec_2018_945 p005 lists "Shiga toxin/verocytotoxin-producing E. coli infection (STEC/VTEC), including Haemolytic-uraemic syndrome (HUS)"; the synonym table maps the HUS variant to haemolytic_uraemic_syndrome, so `eu_hum` is set for it on that basis.
- "Pullorum disease" (Schedule, WOAH, USDA) has no disease_id in this batch; not coded.

## Governing sources not available to me, and cells made unlocated

- None for this stage: the universe cells need only the lists (Schedule via jan_vishwas_act_2026, IDSP P and L 2024 sets, Tiwari 2025, the seven benchmark texts) and all were among my folders.

## Sources whose absence made universe cells not_classified

- haemolytic_uraemic_syndrome: endemicity not_classified (no PubMed or other India folder for the disease among mine); in_scope and exclusion_reason not_classified (9.2 needs endemicity for a benchmark-only zoonosis). host_stratum not_classified.
- gaffkemia: zoonotic_ref not_classified (no source among my folders names the agent, so Taylor cannot be consulted); in_scope and exclusion_reason not_classified (9.2 needs zoonosis); host_stratum not_classified.
- fowl_cholera endemicity: not_classified. No WAHIS row exists; the six PubMed records (2016, 2021 x2, 2022, 2023, 2025, 2026) are mostly general Pasteurella multocida or E. coli papers, and I could not show locally acquired fowl cholera cases in 3 calendar years from the titles and abstracts. host_stratum for fowl_cholera: not_classified (no WOAH page description; no review read).
- host_stratum not_classified for giardiasis, gonorrhoea, grouper_iridoviral_disease, gyrodactylosis (no source among my folders states the host relevance in the form 9.5 needs).

## Cases where a manual rule did not settle a value

- 9.3 for haemorrhagic_septicaemia: the WOAH page and Manual chapter say "There are no confirmed reports of human infections with P. multocida B:2 and E:2; however, other serotypes do cause human infections". I read this as no statement that humans are infected with the disease agent, so woah=no, which makes the disease not zoonotic under the primary rule (9.3). If the second clause counts as "agent infects humans", it would be woah=yes. Section 9.3 does not settle this.
- 9.3 for fowl_typhoid: WOAH page and Manual say S. Gallinarum "is considered to pose a minimal zoonotic risk". Read as no statement that humans are infected (woah=no); 9.3 does not settle whether "minimal zoonotic risk" counts as zoonotic.
- 9.3 and DEV-11 for gyrodactylosis: the WOAH page is an empty stub (counts as no page), but it links an Aquatic Manual chapter that is not among my folders. I coded woah=no_page per DEV-11.
- 9.3 for haemolytic_uraemic_syndrome: HUS is a syndrome, not an agent. Taylor was consulted through the E. coli named in the EU STEC/HUS entry (taylor=yes); 9.2 "syndrome_or_slot" was not applied. 9.3 does not say how to map a syndrome to a Taylor agent.
- 9.3 for gonorrhoea, grouper_iridoviral_disease, gyrodactylosis: Taylor lists pathogen species, not diseases; the agent was taken from the printed name (Neisseria gonorrhoeae in eu_dec_2018_945 p021; "Gyrodactylus salaris"; grouper iridovirus not in Taylor). Absence from Taylor was coded taylor=no, as 9.3 says.
- 9.4 for fowl_typhoid: WAHIS shows Present in 2016-2017 and "Disease absent" from 2018; coded sporadic (any presence in the window without meeting endemic).
- 9.4 for gaffkemia, grouper_iridoviral_disease: no WAHIS status and no PubMed record; coded exotic ("without WAHIS no report").
- 9.2 for benchmark-only giardiasis: zoonotic (taylor=yes) and endemic (human leg), so in_scope=yes.
- benchmark_flags `ihr`: the IHR Annex 2 text (page 47 is OCR only) names none of the ten diseases.
