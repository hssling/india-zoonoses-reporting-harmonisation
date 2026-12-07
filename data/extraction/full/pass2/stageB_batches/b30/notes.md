## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
Not applicable to this stage (universe only). ihip_casedef_manual has no text folder (register: no separate manual); the P/L lists were read from the 2024 sets.

## Sources whose absence made universe cells not_classified
- host_stratum: not_classified for all diseases except venezuelan_equine_encephalomyelitis (WOAH chapter p001). For vesicular_stomatitis the chapter says the transmission mechanism is unclear and names no maintenance or amplifying host (manual 9.5 does not settle it); for the others no WOAH Terrestrial Manual chapter or peer-reviewed host review is in my folders.
- endemicity: not_classified for viral_encephalopathy_and_retinopathy (WAHIS gives no status; the only PubMed record is a general nodavirus review stating outbreaks "in India" without year-specific cases), viral_haemorrhagic_fevers (a group, no literature capture) and waterborne_disease_outbreaks (an outbreak category, no WAHIS or literature capture).

## Cases where a manual rule did not settle a value
- 9.3/DEV-11, viral_haemorrhagic_septicaemia: the WOAH page names Aquatic Code and Manual chapters but gives no description of the disease. DEV-11 says "no chapter link" but its controller analysis lists this id as a stub; I coded woah=no_page (page gives no description) and let Taylor decide (taylor=no).
- 9.3, welders_anthrax: WOAH has an Anthrax page under another disease_id; I coded woah=no_page for this name and taylor=yes through the anthrax agent (CDC p007 footnote lists welder's anthrax as an anthrax subclassification). Agent-level evidence.
- 9.3, viral_haemorrhagic_fevers and waterborne_disease_outbreaks: a group or outbreak category has no species entry; taylor=no means absent. 9.2 does not say whether such an entry is syndrome_or_slot or not_zoonotic: I used syndrome_or_slot for VHF (a haemorrhagic fever syndrome group) and not_zoonotic for waterborne outbreaks.
- 9.4, welders_anthrax: the only PubMed record (PMID 31211665) is neonatal B. cereus anthrax-like infection and does not name welder's anthrax; coded exotic (no report under the name).
- 9.4, venezuelan_haemorrhagic_fever and vesicular_stomatitis, vibrio_anguillarum_infection: exotic on "no report" (no WAHIS status, zero relevant PubMed records).
- 9.1 benchmark_flags: eu_ah taken from Reg. (EU) 2016/429 Annex II (p174) for vesicular stomatitis, VEE and VHS; venezuelan_haemorrhagic_fever flagged us_nndss because the CDC footnote 2 names Guanarito (synonym table maps it).
- Taylor consulted (taylor=yes/no) only where woah was not yes; woah=yes rows carry taylor=not_checked.
