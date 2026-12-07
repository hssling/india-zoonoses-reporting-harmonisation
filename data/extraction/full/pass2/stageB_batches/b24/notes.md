# Notes, stage B universe, pass2, batch b24

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe columns. ihip_casedef_manual has no text folder in my list, so on_idsp_p and on_idsp_l are read from the 2024 P and L sets (manual 9.1). No universe cell is "unlocated".

## Sources whose absence made universe cells not_classified
- Aquatic Manual chapter for salmonid alphavirus infection: not registered; the WOAH disease page was used.
- sari: zoonotic_ref, endemicity and host_stratum are not_classified because SARI is a syndrome with no single agent, so no WOAH page, Taylor entry, WAHIS status or PubMed query applies. in_scope is coded no / syndrome_or_slot from manual 9.2 (syndromes), which does not need the zoonosis reference.
- host_stratum not_classified for rubella (human-only virus), salmonellosis_abortusovis (WOAH page and manual chapter 3.8.9 are stubs, no host text), salmonid_alphavirus_infection and saprolegnia_parasitica_infection (fish, no source states a domestic or wildlife maintenance host), sars (no source in my folders states a host).

## Cases where a manual rule did not settle a value
- 9.3 / DEV-11 (stub WOAH page): the WOAH disease pages for salmonellosis_abortusovis and salmonid_alphavirus_infection give no description but do show chapter-link text ("Manual Chapter on Diseases"; Aquatic Code/Manual chapters). DEV-11 says an empty stub has "no chapter link". I read them as pages and coded woah=no; the reading woah=no_page would give the same zoonotic result (not zoonotic).
- 9.3: sars gives woah=no_page and taylor=no (Taylor 2001 predates SARS), so the primary rule makes it not zoonotic and in_scope is no / not_zoonotic, not benchmark_only_exotic. I record this as the literal result of the rule.
- 9.5: host_stratum has no code for a human-only agent (rubella); left not_classified. For scrub typhus, wildlife_vector_only rests on the absence of any named domestic host in the Indian evidence (rodents, shrews, chigger mites), a negative finding.
- 9.2: for non-zoonotic diseases that are on no Indian list and no benchmark-only endemic status (salmonid_alphavirus_infection, schmallenberg_virus_infection, sars) I used exclusion_reason not_zoonotic, because the zoonotic test fails before the benchmark-only test applies.
- benchmark_flags us_nlrad for schmallenberg_virus_infection: the USDA NLRAD entry is "Infection with orthobunyaviruses, Simbu serogroup (Akabane virus, Schmallenberg virus)" (p002). I read the bracket as naming the agents the entry covers, not as an "e.g." example, and flagged it.
- benchmark_flags eu_ah for rinderpest: Reg (EU) 2018/1882 p004 table ("Infection with rinderpest virus") and the Annex II list of the 2016/429 text file (p174) both name it.
- 9.4 for rinderpest, scrapie, salmonid alphavirus: WAHIS "Disease absent" / "Disease never reported" is taken as a WAHIS status that decides the animal leg alone (exotic). For salmonellosis_abortusovis WAHIS says "No information" for every report, taken as no status, so the animal leg rests on PubMed (0 records, exotic).
- 9.4 for sars, exotic rests on the absence of any PubMed report of SARS-CoV-1 cases in India, since the records returned concern SARS-CoV-2 and SARI.
