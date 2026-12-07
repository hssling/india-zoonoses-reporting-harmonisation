# Notes: universe stage B, pass1, batch b13

Diseases: fowl_cholera, fowl_typhoid, gaffkemia, giardiasis, glanders, gonorrhoea, grouper_iridoviral_disease,
gyrodactylosis, haemolytic_uraemic_syndrome, haemorrhagic_septicaemia.

## Disease names without a synonym row

- "Pasteurellosis" (title of a WOAH disease page in woah_disease_pages__index p1, index page 10). It has no synonym
  row, so it was not used for fowl_cholera or haemorrhagic_septicaemia. No row was written for it.

## Registered governing sources not available to me, and the cells this made unlocated

- ihip_casedef_manual has no text folder; the register says it is resolved (the 2024 P and L sets are the current
  IHIP lists), so on_idsp_p and on_idsp_l were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024.
- No section-38 notification is registered, so on_animal_schedule and schedule_group were read from the Schedule
  substituted by Act 8 of 2026, serial 65(O) (jan_vishwas_act_2026 pp. 140-144).
- This stage writes no facts, so no fact cell was made unlocated.

## Sources whose absence made universe cells not_classified

- gaffkemia zoonotic_ref: WOAH has no disease page (woah_disease_pages__index) and no Terrestrial Manual chapter
  (woah_terrestrial_manual__contents), and no text in my folders names the agent of gaffkemia (the Schedule entry
  is "Gaffkemia." only; the PubMed India capture holds 0 records), so Taylor 2001 could not be read without outside
  knowledge. in_scope and exclusion_reason are therefore not_classified (9.2 needs the zoonotic status; the disease
  is on the Schedule, group k).
- haemolytic_uraemic_syndrome endemicity: no PubMed India capture exists for this disease_id (no folder
  pubmed_india_2016_2026 capture for it), WAHIS gives no status, and the IDSP outbreak archive capture is only an
  index of week links with no disease content. One record in another disease's capture
  (pubmed_india_2016_2026 giardiasis capture, PMID 29795200, 2018) reports HUS patients in India, but without the
  disease's own search the endemic threshold (3 report years) cannot be tested, so the cell is not_classified.
- host_stratum not_classified for: fowl_cholera (the WOAH page is an empty stub, there is no Terrestrial Manual
  chapter, and my folders hold no peer-reviewed review of its hosts; the PubMed capture holds primary studies
  only); gaffkemia and grouper_iridoviral_disease (no WOAH page or chapter, no review); giardiasis (no WOAH page
  or chapter; the PubMed capture holds primary studies of Giardia in goats, bovines, dogs and macaques but no
  review, which 9.5 requires after WOAH); gyrodactylosis (the WOAH page gives no host or epidemiology text; the
  Aquatic Manual chapter is not a registered source and 9.5 names the Terrestrial Manual or a WOAH page);
  gonorrhoea and haemolytic_uraemic_syndrome (see the rules not settled below).
- benchmark_flags: none; all seven benchmark texts were in my folders.

## Cases where a manual rule did not settle a value

1. haemolytic_uraemic_syndrome, benchmark_flags `eu_hum`. Decision (EU) 2018/945 Annex I prints HUS inside
   another entry: "Shiga toxin/verocytotoxin-producing E. coli infection (STEC/VTEC), including Haemolytic-uraemic
   syndrome (HUS)" (eu_dec_2018_945 p5; case definition 3.40, p41, gives HUS its own clinical criteria). Manual 9.1
   ("the benchmarks that list the disease") does not say whether the own-entry rule of 6.1 applies to benchmark
   lists. The entry names HUS expressly as covered (not as an example of a slot), so I coded eu_hum. CDC NNDSS lists
   "Hemolytic uremic syndrome, post-diarrheal" as its own line (us_nndss).
2. haemolytic_uraemic_syndrome, zoonotic_ref not_classified; in_scope no, exclusion_reason syndrome_or_slot.
   Manual 9.3 tests "the disease or its agent"; HUS is a syndrome with no single agent in my texts (WOAH has no HUS
   page or chapter; the EU text ties the HUS it covers to STEC/VTEC; Taylor lists agents only). 9.3 does not settle
   which agent Taylor should be read for, so the cell is not_classified. 9.2 says "syndromes and slots are
   syndrome_or_slot"; that sentence follows the one on Schedule and IDSP entries, and 9.2 does not say whether it
   also applies to a benchmark-only name, but it needs no zoonotic status, so I applied it.
3. fowl_typhoid, benchmark_flags without eu_ah. Implementing Regulation (EU) 2018/1882 lists "Infection with
   Salmonella Pullorum, S. Gallinarum, S. arizonae" (eu_reg_2018_1882 p6). The synonym table maps that printed name
   to pullorum_disease only, and fowl_typhoid has no synonym row for it, so I did not flag eu_ah for fowl_typhoid
   (8.1: map printed names with the table; never invent a mapping). The entry names S. Gallinarum, the fowl typhoid
   agent; the synonym table, not a coding rule, decides this cell.
4. fowl_typhoid, woah=no. The WOAH page and Terrestrial Manual chapter 3.3.7 (p2) say S. Gallinarum and S. Pullorum
   are "considered to pose a minimal zoonotic risk". 9.3 asks whether the text "states that the disease or its agent
   is zoonotic or infects humans"; a minimal risk is not a statement that humans are infected, so woah=no. If the
   phrase were read as a statement of zoonotic status, the cell would be woah=yes and in_scope yes.
5. haemorrhagic_septicaemia, woah=no. The WOAH page and Manual chapter 3.4.10 (p2) say "There are no confirmed
   reports of human infections with P. multocida B:2 and E:2; however, other serotypes do cause human infections".
   The disease is defined by those serotypes, so I read no statement that the disease agent infects humans (woah=no).
   Read at species level (Pasteurella multocida) it would be woah=yes. Taylor records P. multocida as zoonotic at
   species level (taylor=yes, consulted for S1).
6. gyrodactylosis, woah=no rather than no_page. DEV-11 counts as no page a WOAH page "whose text gives no
   description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual"
   with no chapter link)". The gyrodactylosis page gives no description but does carry chapter links (Aquatic Code
   10.3, Aquatic Manual 2.3.3), so it is not that stub; I coded a page that makes no statement on humans (woah=no).
   With no_page the result is the same (Taylor has no Gyrodactylus: not zoonotic). The fowl cholera page has no
   description and no chapter link, so it counts as no page.
7. fowl_cholera, endemicity sporadic. WAHIS gives no status, so peer-reviewed reports decide (9.4). The capture's
   Indian records report Pasteurella multocida isolated from avian species in India (PMID 25209973, 2016; PMID
   34813899, 2021) without the words "fowl cholera"; the capture's PMID 39948418 states that P. multocida is
   incriminated in fowl cholera in poultry. I counted the avian isolates as animal cases (2 report years: sporadic).
   If they are not counted as cases, no report remains and the leg would be exotic.
8. Agent identification for Taylor 2001 (9.3 fallback and S1), from texts in my folders: fowl_cholera Pasteurella
   multocida (PMID 39948418); giardiasis Giardia duodenalis (Taylor's only Giardia species; the capture names human
   giardiasis isolates in India G. duodenalis, PMID 37682345, while Decision 2018/945 p20 writes Giardia lamblia);
   gonorrhoea Neisseria gonorrhoeae (eu_dec_2018_945 p21); fowl_typhoid S. Gallinarum (WOAH page); gyrodactylosis
   Gyrodactylus salaris (WOAH page); grouper_iridoviral_disease an iridovirus, from its printed name only (Taylor
   lists no iridovirus at all, so taylor=no whatever the species). 9.3 does not say where the agent is to be taken
   from.
9. taylor= where WOAH decided with woah=no (fowl_typhoid, gyrodactylosis, haemorrhagic_septicaemia): 9.3 says
   "consult it whenever S1 needs it"; S1(b) needs it when woah=no, so Taylor was consulted and coded rather than
   not_checked. For glanders (woah=yes) S1 does not need it: not_checked.
10. host_stratum for gonorrhoea and haemolytic_uraemic_syndrome: 9.5 has three codes (domestic, both,
    wildlife_vector_only), all for an agent with an animal host; none fits a human-only agent, and no WOAH page or
    review gives host evidence, so not_classified.
11. endemicity was coded for diseases that are not zoonotic or are out of scope (fowl_typhoid, gonorrhoea,
    grouper_iridoviral_disease, gyrodactylosis, haemorrhagic_septicaemia), as the prompt asks for every
    classification column. 9.4 counts locally acquired cases; for human-leg records I took reports of infection in
    patients or residents in India as locally acquired (no record states importation).
12. host_stratum domestic for fowl_typhoid: the Manual chapter says red mites "may be involved in the transmission of
    disease and persistence in poultry houses". I did not read this hedged statement as a vector cycle that
    maintains the agent (9.5 `both`).
