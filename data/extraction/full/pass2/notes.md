## Batch b01

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

none. This step codes only the universe; no facts or ratings were written. All governing list sources I needed (jan_vishwas_act_2026, indiacode_pcicda_2009_as_on_2026_07_01, idsp_pform_casedef_2024, idsp_lform_casedef_2024, tiwari_2025_priority_zoonoses) and all seven benchmark texts were among my folders. ihip_casedef_manual is registered without a text folder; the 2024 P and L sets were used as the current lists (manual 9.1).

## Sources whose absence made universe cells not_classified

- acute_diarrhoeal_disease, acute_encephalitis_syndrome, acute_flaccid_paralysis, acute_viral_hepatitis (syndromes): zoonotic_ref, endemicity and host_stratum are not_classified. The WOAH disease pages, Terrestrial Manual chapters and Taylor 2001 are agent-level references and these are syndromes with no single agent; no per-disease PubMed capture for them was among my folders (only the IDSP weekly-outbreaks index, which names no diseases), so no human-leg or host evidence was available. in_scope and exclusion_reason are coded (syndrome_or_slot) without these cells (9.2).
- abalone_herpesvirus_infection, acarapisosis, acute_hepatopancreatic_necrosis_disease, acute_viral_necrosis: host_stratum is not_classified. The WOAH pages for abalone herpesvirus and AHPND are empty stubs (DEV-11); the Aquatic Manual is not registered; no peer-reviewed review of host relevance was among my folders (PubMed captures hold 0 records for abalone herpesvirus, acarapisosis and acute viral necrosis, and only shrimp vibriosis research papers for AHPND). For acarapisosis the Terrestrial Manual chapter describes a disease of honey bees only; see the 9.5 point below.

## Cases where a manual rule did not settle a value or rating

- 9.3 (agent-level vs disease-level), acute_hepatopancreatic_necrosis_disease: manual 9.3 says taylor=yes "if the agent is recorded as zoonotic in its pathogen database". The Aquatic Code (Art. 9.1.1, p177) defines AHPND as infection with plasmid-bearing strains of Vibrio parahaemolyticus; Taylor records the species (yes). I coded taylor=yes, so the disease is zoonotic by the primary rule and in_scope=yes (it is on the Schedule, group k). The rule does not say whether a species-level Taylor entry carries over to a plasmid-defined strain; a coder who reads the rule at disease level would code taylor=no and not_zoonotic. Adjudication needed.
- 9.3, acute_viral_necrosis: none of my sources names the agent (acute viral necrosis in scallops); Taylor was searched by disease name and the agent group and has no entry (taylor=no). The rule does not say what to do when the agent is not named.
- 9.3, syndromes: the rule gives no way to code a syndrome (several agents, one of them zoonotic for hepatitis E and others); zoonotic_ref left not_classified.
- 9.5, aquatic and bee hosts: the definition of "domestic animal species (livestock, poultry, companion or working animal)" does not say whether farmed fish, shrimp or honey bees count. For aeromonas_hydrophila_infection I coded `domestic` from the chicken and pork evidence (PMID 40956556, 36532495) as well as farmed fish, and treated the aquatic environment as neither wildlife nor vector. For the other aquatic or bee diseases I left host_stratum not_classified rather than guess.
- 9.5, african_horse_sickness: host_stratum `both` is coded from the WOAH page and chapter (domestic equidae affected, Culicoides vectors, zebra named), although the disease is absent from India; the rule asks about "in India" but names the WOAH chapter or page as the first source.
- 9.4, non-zoonotic diseases (abalone herpesvirus, acarapisosis, AHS, acute viral necrosis): endemicity is coded for completeness although they are out of scope; human leg was coded as no report because no source reports human infection (AHS page and chapter state there is no evidence of human infection).
- 9.4, AHPND human leg: the supplied PubMed records concern V. parahaemolyticus in shrimp and seafood, not human AHPND; coded as no human report. WAHIS decides the animal leg alone (Absent).
- 6.1, acute_flaccid_paralysis: the 2024 P form has a "Polio" entry whose definition includes "weakness and floppiness"; AFP is named as its own entry on neither the 2024 P nor L form (the L form mentions an "AFP case" only in the polio entry's text). on_idsp_p and on_idsp_l are no. AFP is named only on the 2020 ToT list, which 9.1 does not use for these columns.
- 6.1 and 9.1, acute_encephalitis_syndrome, acute_viral_hepatitis: coded on_idsp_p yes from the 2024 P-form entries "Acute Encephalitis Syndrome" and "Acute Viral Hepatitis"; on_idsp_l no (the L form has Japanese Encephalitis, Hepatitis A and Hepatitis E entries, which are not these syndromes, 8.3).
- 9.1 benchmark_flags: EU lists were checked in Regulation (EU) 2016/429 (Art. 5 and Annex II as read) with Implementing Regulation 2018/1882, Directive 2003/99/EC Annex I and Decision (EU) 2018/945. The IHR Annex 2 box text was read from OCR page p047.ocr. Hepatitis A and poliomyelitis entries in the EU and US lists were not counted as listings of acute_viral_hepatitis or acute_flaccid_paralysis (a syndrome is not a listing of a specific disease, 6.1/8.3).

## Batch b02

# Stage B universe notes, pass2, batch b02

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe table. `ihip_casedef_manual` has no text folder in my list and `idsp_pform_casedef_2024_v20240627` is not among my folders, but the universe lists are read from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024` (manual 9.1), both available. No section-38 notification is registered. No cell is unlocated.

## Sources whose absence made universe cells not_classified
- `endemicity` not_classified for antimicrobial_resistance and arboviral_diseases: no PubMed folder, no WAHIS row and no other reference source for these two entries is among my folders (9.4).
- `host_stratum` not_classified for akoya_oyster_disease, anaplasmosis, antimicrobial_resistance, arboviral_diseases and argentine_haemorrhagic_fever: no WOAH disease page or Manual chapter exists for them and no peer-reviewed review in the PubMed folders states a host stratum (9.5). For anaplasmosis the folder holds a canine-anaplasmosis review that does not state that dogs maintain the agent, and I did not infer it.
- All seven benchmark texts were available, so `benchmark_flags` is coded for every row (`none` only for akoya_oyster_disease).

## Cases where a manual rule did not settle a value
- american_foulbrood `zoonotic_ref` (9.3 "states that the disease or its agent is zoonotic or infects humans"): the Manual chapter says there is "generally a low risk of human infection" but that fatal septicaemia "has been reported in drug users injected with honey contaminated with P. larvae spores". I read this as a statement that the agent infects humans (woah=yes), which puts the disease in scope. The rule does not say whether this counts; the author should check.
- american_foulbrood `endemicity` (9.4): WAHIS gives "No information" in every semester, and the only two peer-reviewed records (both 2026) do not report locally acquired AFB in their abstracts. I coded exotic as the literal output of 9.4; a full-text read of PMID 42861007 could change it. The disease is on the Schedule, so `in_scope` does not depend on it.
- american_foulbrood `host_stratum` (9.5): honey bees are not in the list "livestock, poultry, companion or working animal"; I treated managed honey bees as a domestic species. The manual does not say.
- anaplasmosis `zoonotic_ref` (9.3): Taylor 2001 has no Anaplasma entry (it lists Ehrlichia phagocytophila and Ehrlichia equi as zoonotic). Taylor "absent" means taylor=no, so zoonotic_ref is woah=no_page;taylor=no and the disease is out of scope (not_zoonotic). Mapping the old Ehrlichia names to the current agent needs outside knowledge and was not done. The human-leg evidence (PMID 38329335, 2024) states that HGA is a "tick-borne zoonotic" disease, but 9.3 takes zoonosis status only from WOAH or Taylor.
- anaplasmosis `endemicity` (9.4): two calendar years (2021, 2024) of locally acquired human reports; 9.4 does not say whether a systematic review of earlier cases (PMID 41242786, 2025) is a further report. Not counted, so sporadic.
- anisakiasis `endemicity` (9.4): the animal leg has no WAHIS status; I counted peer-reviewed reports of Anisakis in Indian fish as "locally acquired animal cases" (2016, 2024, 2026). 9.4 does not say whether parasite findings in fish count as animal cases of a human disease. No human case is reported in the abstracts.
- anisakiasis `host_stratum` (9.5): marine fish and a dolphin reservoir are wild; no domestic species is named. I coded wildlife_vector_only from that absence; whether wild-caught or farmed fish are "domestic" is not settled by 9.5.
- akabane_disease `host_stratum` (9.5): ruminants are viraemic hosts and Culicoides midges and mosquitoes are the vectors; I coded both (domestic host plus a vector cycle). 9.5 does not say whether obligatory vector transmission alone makes the stratum both.
- anthrax `host_stratum` (9.5): WOAH names domestic and wild herbivores and insect spread; I coded both rather than domestic.
- akabane_disease WOAH disease page: the page capture is an empty stub (counts as no page, DEV-11); the Manual chapter 3.10.1 exists and decides `woah=no`.
- benchmark_flags, akabane_disease: USDA NLRAD lists "Infection with orthobunyaviruses, Simbu serogroup (Akabane virus, Schmallenberg virus)"; I counted the named Akabane virus as listed by `us_nlrad`. argentine_haemorrhagic_fever: CDC NNDSS names "Junín (Argentine)" in footnote 2 to the notifiable viral haemorrhagic fevers entry; I counted it as listed by `us_nndss`. IHR Annex 2 names "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" only, so `ihr` is not flagged. Neither case is settled by 9.1, which says only "the benchmarks that list the disease".
- antimicrobial_resistance and arboviral_diseases (9.2): these are a special health issue and a group heading, not single zoonoses. 9.2 names `not_zoonotic` and `syndrome_or_slot` but not group or non-disease entries; since Taylor lists no such agent (taylor=no) I applied the rule's output, `not_zoonotic`. eu_zoo is flagged for arboviral_diseases ("viruses transmitted by arthropods", Dir. 2003/99/EC Annex I) and not for antimicrobial_resistance (Annex I lists zoonoses; antimicrobial resistance is a separate monitoring chapter); eu_hum is flagged for antimicrobial_resistance (Decision 2018/945 Annex I, "2.2. Antimicrobial resistance").
- akoya_oyster_disease `benchmark_flags`: the WOAH Aquatic Code ch. 1.3 (2024) mollusc list, Reg. 2016/429 Annex II and the USDA list do not name it, so `none`.

## Batch b03

# Stage B universe notes, batch b03 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
The universe table has no located/unlocated status. Governing sources not among my text folders: `ihip_casedef_manual` (registered, no text), NADRS / Bharat Pashudhan list (not registered), section-38 notifications (none registered). They do not change any universe cell; `on_idsp_p`, `on_idsp_l` and `on_animal_schedule` were read from the 2024 P and L sets and from the Schedule substituted by Act 8 of 2026 (`jan_vishwas_act_2026` pp140-143).

## Sources whose absence made universe cells not_classified
- babesiosis, `zoonotic_ref`, `host_stratum`, `in_scope`, `exclusion_reason`: the WOAH index (`woah_disease_pages__index` p1) lists a page "Babesiosis (new or unusual occurrences)", so manual 9.3 `no_page` does not apply, but its text (`woah_disease_pages__babesiosis`) is not among my folders, and no Terrestrial Manual chapter for it is either (`woah_terrestrial_manual__bovine_babesiosis` belongs to the separate id bovine_babesiosis). WOAH's zoonotic statement, and so the zoonotic status, cannot be read; the PubMed 2021 review (PMID 35055971) is not a 9.3 or 9.5 source. `in_scope` and `exclusion_reason` follow as not_classified (prompt: a cell 9.2 needs is not_classified).
- ari_ili and argulus_infestation, `host_stratum`: see the rule cases below (no source or rule settles it).
- ari_ili, `endemicity`: not_classified, because the id is a syndrome with no agent and no WAHIS, case-report or outbreak source applies.

## Cases where a manual rule did not settle a value
- ari_ili is a syndrome (ToT 2020 P list p41, "13. ARI/ILI"); the 2024 P form has "ILI" (a different id, `ili`, manual 8.3 "ari_ili ... vs ili ... Kept apart"), so `on_idsp_p`=no, `on_idsp_l`=no. `zoonotic_ref` coded woah=no_page;taylor=no (no WOAH page, no agent in Taylor) though a syndrome has no agent; `in_scope`=no with `syndrome_or_slot` (9.2). The 9.3 rule does not say how to code a syndrome.
- argulus_infestation `host_stratum`: manual 9.5 defines "domestic" as livestock, poultry, companion or working animals and does not say whether farmed fish count; there is no WOAH page or chapter. Left not_classified.
- 9.4 "at least 3 different calendar years of the window" does not say whether the year of publication or the year of sampling counts. I used the year of publication, but did not count a report whose abstract states sampling before 2016 (PMID 30187735, Argulus striatus, sampled 2008-2009) and did not count PMID 33068825 (2020 MIC study, Asian isolates, India not separated). Argulus, MG and MS therefore have 2 qualifying years each = sporadic.
- 9.4 "WAHIS gives a status": the WAHIS rows "No information" (MG, MS in every semester; the wild-animal rows of the other diseases) were treated as no status; "Disease absent" and "Disease never reported" were treated as a status (animal leg exotic). The union capture holds semesters Jul-Dec-2026 and Jan-Jun-2026; I took Jul-Dec-2026 and Jan-Jun-2026 as the latest reports for avian influenza.
- 9.4 for avian_chlamydiosis: the 2024 psittacosis case report (PMID 39563134) does not state whether the case was acquired locally; I counted it as locally acquired (own sick parrot, no travel stated), giving sporadic.
- 8.3 avian_influenza: `ihr` flagged from the Annex 2 entry "Human influenza caused by a new subtype" (p047.ocr.txt, OCR only; p047.txt has no list text); `eu_zoo` not flagged because Directive 2003/99/EC Annex I lists only "influenza virus" without naming avian, zoonotic or novel influenza A; `eu_hum` flagged from "Influenza A/H5N1"; `us_nndss` from "Novel influenza A virus infection"; `on_priority`=yes from "zoonotic influenza (zoonotic influenza A viruses)". The 2024 L-form entry "Influenza" is the human influenza id, not avian_influenza.
- avian_chlamydiosis `eu_zoo` flagged from "psittacosis and agents thereof" and `us_nndss` from "Psittacosis" (names mapped by the synonym table; the entries were read in the lists).
- aujeszkys_disease `host_stratum`=both because the Manual chapter p1 names wild boars as natural host beside pigs; the WOAH page names only the pig as reservoir. MG/MS `host_stratum`=domestic although the chapter p2 mentions MG in house finches in North America (not taken as a wildlife cycle for India). 9.5 does not settle either case.
- babesiosis `endemicity`=sporadic coded although `zoonotic_ref` is not_classified (endemicity needs no zoonotic status).
- Schedule: the Schedule entry "Bovine babesiosis" ((b)2) belongs to the id bovine_babesiosis, so babesiosis `on_animal_schedule`=no.

## Batch b04

# Notes, stage B pass 2, batch b04

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
Not applicable to this stage (no dimension facts or ratings are written). All benchmark list texts of manual 9.1 (WOAH Terrestrial and Aquatic Code 1.3, IHR 2005, Reg. (EU) 2016/429 with 2018/1882, Dir. 2003/99/EC, Dec. (EU) 2018/945, CDC NNC 2026, USDA NLRAD 2026), the Tiwari priority paper, the 2024 P and L form sets and the Schedule (Jan Vishwas Act 2026, India Code copy) were among my folders, so on_priority, on_idsp_p, on_idsp_l, on_animal_schedule, schedule_group and benchmark_flags are coded for every disease.

## Sources whose absence made universe cells not_classified
- host_stratum is not_classified for bacterial_kidney_disease, batrachochytrium_dendrobatidis_infection, batrachochytrium_salamandrivorans_infection, bolivian_haemorrhagic_fever, bonamia_exitiosa_infection, bonamia_ostreae_infection, borreliosis and botulism. Manual 9.5 takes the stratum from a WOAH Terrestrial Manual chapter or WOAH disease page (host and epidemiology sections) and then a peer-reviewed review. For the aquatic diseases the Aquatic Manual chapters are not among my folders and the WOAH disease pages carry only chapter links; for borreliosis, botulism and Bolivian haemorrhagic fever no WOAH page or Manual chapter gives host or epidemiology text and the PubMed exports hold no review that settles it. Not a finding.
- The WOAH disease page for bovine_anaplasmosis (listed in the WOAH index) is not among my folders; zoonotic_ref and host_stratum for it rest on the Terrestrial Manual chapter 3.4.1 alone.
- Aquatic Manual chapters (2.1.1, 2.1.2, 2.4.2, 2.4.3) are not among my folders; they could change woah=no for the four aquatic diseases only if they state that humans are infected.

## Cases where a manual rule did not settle a value
- 9.3 and DEV-11 (empty WOAH page). The Bd, Bsal, B. exitiosa and B. ostreae pages carry no description of the disease but do carry the heading "Links to Code and Manual" with chapter links. DEV-11 names a page with no chapter link as the stub, while its summary says a page with no description counts as no page. I applied the specific wording (pages with chapter links are pages) and coded woah=no. Taylor 2001 does not list any of the four agents (taylor=no), so under the other reading (woah=no_page;taylor=no) the disease is still not zoonotic and in_scope is unchanged; only the woah= part of zoonotic_ref would differ.
- 9.3 (borreliosis, botulism). The WOAH pages for these non WOAH-listed wildlife diseases make no statement about human infection, so woah=no; Taylor 2001 records Borrelia burgdorferi and Clostridium botulinum as zoonotic (taylor=yes). The primary rule needs woah=yes, or woah=no_page and taylor=yes, so both are not zoonotic (in_scope no, not_zoonotic); S1(b) would count them as zoonotic. Whether a page with no text on human infection is "a page" or "no page" is the same question as the DEV-11 point above.
- 9.4 (batrachochytrium_dendrobatidis_infection). WAHIS gives a status (never reported/Absent, 2016 to Jan-Jun 2018, then No information) so WAHIS alone decides the animal leg and the class is exotic; peer-reviewed reports of Bd in Indian amphibians (PMID 30110422, 29973607; 2018) exist and would give an animal-case count if WAHIS "No information" were read as no status. The manual does not say whether "No information" is a status. Scope is unaffected (not zoonotic).
- 9.4 (botulism). The registered PubMed export holds no report of a locally acquired botulism case, so the class is exotic by the "no report" clause; absence in that export is not evidence that no case occurred. Scope is unaffected (not zoonotic).
- 9.4 (borreliosis). The cases cited are Lyme borreliosis, which has its own id (lyme_disease); the borreliosis id (Dir. 2003/99/EC "borreliosis and agents thereof") was treated as covering Borrelia infection including Lyme borreliosis.
- 9.1 benchmark_flags, ihr. IHR Annex 2 names "Viral haemorrhagic fevers" as a group; Machupo is not named, so ihr is not flagged for bolivian_haemorrhagic_fever. The CDC list names Machupo (Bolivian) in the footnote to its viral hemorrhagic fever entry, so us_nndss is flagged.
- 9.1 schedule membership. bacterial_kidney_disease appears only in the Schedule as enacted in 2009 (pcicda_act_2009 p15), not in the Schedule substituted by Act 8 of 2026, serial 65(O) (DEV-9), so on_animal_schedule is no and schedule_group is empty.
- Endemicity and host_stratum are coded for diseases that fall out of scope as not_zoonotic although 9.2 does not need them; they are given where the folders allow a rule-based value.

## Batch b05

# Notes, batch b05, pass2

## Disease names without a synonym row
none. Two printed names are mapped through an existing row of the same printed name or through the synonym table's own mapping, not a new one: "Brucellosis" in eu_dec_2018_945 (p4) and cdc_nndss_nnc_2026 (p2, p4) has no row of its own for those sources, but is the printed name already mapped to brucellosis; "Bovine viral diarrhoea" and "Bovine genital campylobacteriosis" in eu_reg_2018_1882 (p5) likewise equal the base names. The human "Tuberculosis" entries of eu_dec_2018_945 (p5) and cdc_nndss_nnc_2026 (p7) were not counted as listings of bovine_tuberculosis (manual 8.3: only if they name Mycobacterium bovis or zoonotic tuberculosis; neither does).

## Registered governing sources not available to me
none for the universe cells. The human and animal list sources (idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 pp140-144) and all seven benchmark texts of manual 9.1 (woah_tahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026) were among my folders, so no benchmark_flags cell is not_classified. ihip_casedef_manual is registered without text (the register notes resolve it to the 2024 P and L sets).

## Cells written as not_classified, and why
host_stratum for bovine_mycoplasmosis, brazilian_haemorrhagic_fever, calicivirus_infection and california_encephalitis_virus_disease: no WOAH disease page or Terrestrial Manual chapter exists for them (checked in the index and contents), and the only other source in my folders, the PubMed India records, does not state whether a domestic animal maintains the agent or is a source of human infection (0 records for Sabia and California encephalitis virus; the Mycoplasma and calicivirus records give no such statement). No other cell is not_classified.

## Cases where a manual rule did not settle a value
- 9.3, bovine_genital_campylobacteriosis: the Terrestrial Manual chapter 3.4.4 (p2) says only that "Cff" (C. fetus subsp. fetus) is occasionally a human pathogen; the disease agent is subsp. venerealis. The manual does not say whether a statement on a sibling subspecies counts as "its agent infects humans". I coded woah=no (chapter exists, no statement about the disease agent), which makes the disease not_zoonotic. If the reading is "the agent species infects humans", woah=yes and the disease is in scope.
- 9.3, bovine_babesiosis: chapter 3.4.2 (p15) states only that "cases of B. divergens have been reported in splenectomised individuals", in a vaccine precaution. B. divergens is a named agent of the disease (p1), so I coded woah=yes (agent infects humans).
- 9.3, bovine_mycoplasmosis: the Schedule entry "Mycoplasmosis" (jan_vishwas_act_2026 p141, group (b) bovine diseases) names no agent. I took Mycoplasma bovis from the project's PubMed query and found no bovine Mycoplasma row in the Taylor database, so taylor=no. Another reading of the agent could change this.
- 9.3, brazilian_haemorrhagic_fever: the Taylor database prints "Sabio virus"; I read it as Sabia virus (the agent named by the CDC list "Sabia- associated (Brazilian)"). The manual has no rule for a misprinted agent name.
- 9.4, bovine_genital_campylobacteriosis: the animal leg is decided by WAHIS alone (Disease absent every semester), as 9.4 says, although PubMed has one Indian cattle-farm study of C. fetus subsp. venerealis (PMID 32867004, 2020); I coded exotic. Rule 9.4 gives WAHIS precedence over peer-reviewed reports.
- 9.4, bovine_mycoplasmosis: only one Indian animal report in the window (PMID 38032521, 2024, hemoplasma in cattle: Mycoplasma wenyonii and Candidatus Mycoplasma haemobos); whether haemoplasma counts as "bovine mycoplasmosis" is not settled by the manual. Coded sporadic on that one report; if it does not count the class is exotic.
- 9.4, bovine_tuberculosis: WAHIS reports the disease under two successive disease names ("Bovine tuberculosis (-2018)", present once, Jul-Dec-2017; "Mycobacterium tuberculosis complex (2019-)", absent), so the animal leg is sporadic; the human leg (M. bovis in Indian patients, 2017, 2020, 2024) is endemic and decides the class.
- 9.5, brucellosis and bovine_tuberculosis: coded both because the WOAH pages state a wildlife reservoir; a coder who reads "no wildlife cycle needed in India" would code domestic. The manual does not say whether the wildlife reservoir must exist in India.
- 9.1 schedule: bovine_tuberculosis is on the Schedule only through the multiple-species entry "Mycobacterium tuberculosis complex." (jan_vishwas_act_2026 p140, group (a) 13), which the synonym table maps to bovine_tuberculosis (manual 8.3, DEV-9 note). No other id was matched on the Schedule from the synonym table alone; each Schedule entry used was read on pp140-141.

## Batch b06

# Notes, pass2, batch b06

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none (this stage codes only the universe table; every list source and all seven benchmark texts were among my folders). ihip_casedef_manual has no text and is resolved in the register as the 2024 P and L sets, which I read.

## Sources whose absence made universe cells not_classified
None absent. I wrote not_classified in endemicity and host_stratum for seven diseases that are out of scope as not_zoonotic (caligus_infestation, cancer, candida_auris, candida_auris_screening, caprine_arthritis_encephalitis, carbapenemase_producing_organisms, carbapenemase_producing_organisms_screening) and for host_stratum of california_serogroup_virus_disease (exotic, no host source in my folders). Manual 9.4 and 9.5 apply to zoonoses in the audited universe (9.2); for these rows I did not code them, so the cell is "not yet classified", not a finding.

## Cases where a manual rule did not settle a value
- california_serogroup_virus_disease, zoonotic_ref taylor=yes: Taylor 2001 lists "California encephalitis virus" (zoonotic yes), not the serogroup. Manual 9.3 does not say whether the namesake member stands for the serogroup, and 8.3 has no keep-apart rule for california_serogroup_virus_disease versus california_encephalitis_virus_disease. I coded taylor=yes; if no, the row would be not_zoonotic instead of benchmark_only_exotic (out of scope either way).
- campylobacteriosis host_stratum: manual 9.5 asks whether a wildlife cycle also maintains the agent. PubMed abstracts (PMID 29163646 captive wildlife 0.8 percent; PMID 34260789 crows, hypothesis only) do not show it, so I coded domestic.
- campylobacteriosis benchmark_flags: woah is not set because Terrestrial Code ch. 1.3 text names only bovine genital campylobacteriosis, although the WOAH disease page (an empty stub, DEV-11) is headed "Listed Disease". Manual 9.1 says flags come from the benchmark texts only. eu_ah is set from Reg. (EU) 2016/429 Annex II (eu_reg_2016_429 p174).
- candida_auris_screening and carbapenemase_producing_organisms_screening are surveillance categories of the same agent or trait; manual 9.2 has no rule for them, so I used not_zoonotic (9.3, Taylor and WOAH absent) rather than syndrome_or_slot.
- caligus_infestation (Schedule group i) and caprine_arthritis_encephalitis (group c) are on the Schedule in force but not zoonotic under 9.3; per 9.2 they are out of scope.

## Batch b07

# Notes, pass2, stage B batch b07

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none (stage B codes the universe table only; no facts or ratings were coded). Not in my folders: ihip_casedef_manual (no text registered), idsp_pform_casedef_2024_v20240627 (registered, no text folder); neither is needed for the list columns, which were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (manual 9.1).

## Sources whose absence made universe cells not_classified
No source was missing. Cells are not_classified for a different reason, stated here because it is a coding choice:
- endemicity and host_stratum are not_classified for the six diseases the zoonosis reference (9.3) classes as not zoonotic (chancroid, chapare_haemorrhagic_fever, chickenpox, cholera, chronic_wasting_disease, classical_swine_fever). Manual 9.2 puts them out of scope (not_zoonotic) whatever their endemicity, and 9.5 asks about the host of a zoonosis, so I did not classify them. If the author wants them coded, the sources are in my folders.
- host_stratum is not_classified for chlamydia_trachomatis_infection and coccidioidomycosis: the registered texts I may read state no host for either agent, and no code of 9.5 describes a human-only agent. Rule 9.5 ("Do not infer a domestic-animal host ...") does not settle it, so I left it unclassified. in_scope does not depend on host_stratum (9.2).

## Cases where a manual rule did not settle a value
- chandipura_virus_disease: zoonotic (taylor=yes), not an entry on the P or L lists, the Schedule or the priority list, and on no benchmark list. The ToT manual names it only as an example of the State-specific slot (idsp_tot_manual_2020 p041), and manual 6.1 and 8.2 say an example is not a listing. Manual 9.2 therefore does not let it enter the universe (in_scope = no), but the three exclusion reasons of 9.1 (not_zoonotic, syndrome_or_slot, benchmark_only_exotic) do not describe this case, so exclusion_reason is not_classified. Quote, 9.2: "A disease is in scope if it is zoonotic (9.3) AND named as its own entry in at least one of: (i) the 10 national priority zoonoses; (ii) the IDSP/IHIP P or L lists ... or the IDSP ToT manual's zoonotic-disease group; (iii) the Schedule".
- chikungunya and chandipura_virus_disease host_stratum: manual 9.5 offers domestic, both and wildlife_vector_only; there is no code for "human-to-vector cycle only" or "animal host unknown". I coded wildlife_vector_only (agent maintained in vectors, with humans as the vertebrate host for chikungunya; no domestic animal named as maintenance host or source of human infection). For Chandipura the 2026 scoping review says the animal host species "remain unknown" and reports only antibodies in livestock; I did not treat that as a domestic maintenance host.
- chikungunya, chandipura_virus_disease, chlamydia_trachomatis_infection endemicity: 9.4 says "reports ... in at least 3 different calendar years of the window"; I counted by year of publication of reports of locally acquired human cases (the texts are PubMed abstracts and the NCDC manual, not case registries).
- coccidioidomycosis endemicity (exotic): the only India case report in the window gives a recent travel history (imported); one 2026 systematic review includes coccidioidomycosis cases from India but gives no place of acquisition or year in its abstract. Rule 9.4 counts only locally acquired cases, so I coded exotic (hence in_scope no, benchmark_only_exotic). This is the most debatable cell of the batch.
- chickenpox zoonotic_ref: Taylor 2001 lists the agent as "Human Herpesvirus 3", not as varicella or chickenpox; the identification of Human Herpesvirus 3 with the chickenpox agent (varicella-zoster virus) is nomenclature I supplied, not a statement of a registered text. The value is taylor=no (not zoonotic) either way.
- chapare_haemorrhagic_fever zoonotic_ref: the agent is absent from Taylor 2001 (published 2001); 9.3 codes absent as taylor=no, so the disease is out of scope as not_zoonotic. Absence from a 2001 list is not evidence that the virus is non-zoonotic.
- chlamydia_trachomatis_infection: Taylor 2001 marks Chlamydia trachomatis zoonotic (bold table value yes), so by the 9.3 primary rule (woah=no_page and taylor=yes) it is a zoonosis and, being benchmark-listed (eu_hum, us_nndss) and endemic, in scope. I applied the rule literally.
- cholera: the WOAH index has only "Fowl cholera", a different disease (id fowl_cholera); I did not treat it as a WOAH page for human cholera, and the Schedule entry "Fowl cholera" is not a listing of cholera.
- chronic_wasting_disease: the WOAH disease page has a one-sentence description, so DEV-11 (empty stub counts as no page) does not apply and woah=no (the page makes no statement that humans are infected).
- us_nndss flags for chapare_haemorrhagic_fever (footnote 2 of the CDC list, "Viral hemorrhagic fever diseases: Chapare virus, ...") and chikungunya (also footnote 3, arboviral diseases): both names are printed in the list text, so I flagged them; the synonym table maps both names.
- classical_swine_fever schedule_group is "e" (heading "(e) Swine diseases", Schedule as substituted by Act 8 of 2026, jan_vishwas_act_2026 p142; same entry in indiacode_pcicda_2009_as_on_2026_07_01 p020).

## Batch b08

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

## Batch b09

## Disease names without a synonym row
none (Taylor 2001 prints the former name "Enterobacter sakazakii"; it has no synonym row, so it was not used to write any row, but see the Taylor item below).

## Registered governing sources not available to me, and cells made unlocated
Universe cells only, so no facts or ratings cells. Not among my folders: ihip_casedef_manual (registered, no text folder), idsp_pform_casedef_2024_v20240627, and section-38 notifications (none registered). The current P and L lists were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (manual 9.1), so no on_idsp_p / on_idsp_l cell is affected.

## Sources whose absence made universe cells not_classified
- covid_19_paediatric_mortality: the WOAH disease page and the PubMed capture for COVID-19 are not among my folders (the WOAH index lists a "SARS-CoV-2" page but its text is not available to me, and the disease_id's own name appears only in the CDC list). zoonotic_ref, endemicity, host_stratum, in_scope and exclusion_reason are therefore not_classified (9.1 not_classified; 9.2 cannot be decided).
- host_stratum is not_classified for crayfish_plague, creutzfeldt_jakob_disease, cronobacter_invasive_infection, dactylogyrus_infestation, decapod_iridescent_virus_1_infection (no WOAH Terrestrial Manual chapter or WOAH disease description among my folders; 9.5 source order) and for cyclosporiasis (see rule item below).

## Cases where a manual rule did not settle a value
- 9.5, cyclosporiasis: the agent (Cyclospora cayetanensis) is human-adapted in the PubMed capture and no domestic-animal maintenance host or source of human infection is stated; "wildlife_vector_only" (maintained only in wildlife and/or arthropod vectors) does not fit either. 9.5 offers no value for this case, so host_stratum is not_classified.
- 9.5, cysticercosis: the Terrestrial Manual chapter 3.10.2 covers several Taenia species including wild canid and mustelid cycles; I coded `domestic` from its text on Taenia saginata and T. solium (cattle and pigs). 9.5 does not say which agent of a generic disease_id decides.
- 9.3 Taylor, cronobacter_invasive_infection: Taylor 2001 lists "Enterobacter sakazakii" (zoonotic, bold), the former name of the Cronobacter agent. The synonym table has no row for it. I coded taylor=yes on the registered PubMed capture query for this disease_id, which also searches "Enterobacter sakazakii"; 9.3 does not say how to match a former taxonomic name. With taylor=no the row would be not_zoonotic instead of benchmark_only_exotic.
- 9.3 Taylor, creutzfeldt_jakob_disease: Taylor lists only the "BSE agent" among prions; I coded taylor=no (no CJD entry, 9.3 "absent"). Variant CJD is linked to the BSE agent, but that link is not in my sources.
- 9.3 (DEV-11), crayfish_plague and decapod_iridescent_virus_1_infection: their WOAH pages carry Code and Manual chapter links but no description, so they count as pages and I coded woah=no (page makes no statement that humans are infected). Cryptosporidiosis and cysticercosis pages have the heading but no chapter link and were treated as empty stubs; cysticercosis was decided from the Terrestrial Manual chapter 3.10.2.
- 9.1 benchmark_flags, crimean_congo_haemorrhagic_fever: eu_hum (Decision 2018/945) lists "Viral haemorrhagic fevers (VHF)" as a group without naming CCHF, so I did not flag eu_hum. The CDC NNDSS list names "Crimean-Congo" inside its VHF footnote (cdc_nndss_nnc_2026 p007), so I flagged us_nndss. 9.1 does not say whether a group entry counts.
- 9.1 benchmark_flags, cysticercosis: the WOAH and USDA lists carry "Infection with Taenia solium (Porcine cysticercosis)", which the synonym table maps to the separate id porcine_cysticercosis (manual 8.3, no merge), so woah and us_nlrad were not flagged for cysticercosis; only eu_zoo (Directive 2003/99/EC Annex I "cysticercosis and agents thereof") was.
- 9.4, cysticercosis: WAHIS gives Absent for Taenia solium in pigs, but human reports in India are in 3 calendar years, so the human leg gives endemic (9.4 "WAHIS absent never overrides human cases").
- 9.4, creutzfeldt_jakob_disease: "locally acquired" does not fit sporadic or familial prion disease; I coded endemic from human case reports in India in 3 calendar years.
- 9.2, covid_19_paediatric_mortality: not decidable, both columns not_classified.

## Batch b10

# Notes, stage B universe, batch b10 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
Not applicable to the universe stage (no facts or ratings written). Not among my folders: ihip_casedef_manual (no text registered), idsp_pform_casedef_2024_v20240627 and the other register rows whose folders were not listed. The 2024 P and L sets and the Act 8 of 2026 Schedule, which decide the list columns, were all available.

## Sources whose absence made universe cells not_classified
- endemicity of dog_bite and dysentery: no WAHIS row and no per-disease PubMed folder among my folders (the PubMed folder for shigellosis is not one of mine and the IDSP outbreak archive folder holds only the weekly index page). No source available to me supports a class, so not_classified.
- host_stratum of deformed_wing_virus_variant_c, dengue, diphtheria, dog_bite, dysentery: no WOAH disease page or Manual chapter exists for them, and no peer-reviewed text among the PubMed records states the host question (9.5). not_classified rather than a guess.
- in_scope and exclusion_reason were never left unclassified: every row was decidable from my own cells.

## Cases where a manual rule did not settle a value (manual section quoted)
1. dengue and IHR flag (9.1 `ihr`, 6.10 "named in IHR (2005) Annex 2"). Annex 2 (who_ihr_2005_consolidated p047.ocr, OCR text only) names "dengue fever" only as an example ("e.g. dengue fever, Rift Valley fever, and meningococcal disease") under "Other diseases that are of special national or regional concern". The manual defines no rule for examples in a benchmark list (R12 is stated for Indian lists, 6.1). I treated an example as not a listing, so dengue has no `ihr` flag. Ebola is named in the same box ("Viral haemorrhagic fevers (Ebola, Lassa, Marburg)") and I counted it as named, `ihr` yes. If the author counts examples, dengue gains `ihr`.
2. ebola_virus_disease and eu_hum (9.1 `eu_hum`). Decision (EU) 2018/945 Annex I lists "Viral haemorrhagic fevers (VHF)" as a group; Ebola is not named in it. A group entry is not an own entry for a member (by analogy with 6.1), so no `eu_hum` flag. CDC NNDSS names Ebola in the footnote to the "Viral hemorrhagic fever diseases" entry (cdc_nndss_nnc_2026 p007), which I counted as listed, `us_nndss` yes. Similarly EEE `us_nndss` comes from the "Arboviral diseases" footnote (p007).
3. dysentery and dog_bite exclusion reason (9.2). Both are entries on Indian lists that are syndromes or events, not agents (P-form 2024 entry "Dysentery" is "Any diarrhoeal episode with visible blood in the stool"; "Dog bite" is a ToT 2020 syndrome-list entry under "Animal Bites"). 9.2 says syndromes and slots are `syndrome_or_slot` and also says non-zoonotic diseases are `not_zoonotic`; both would hold under 9.3 (woah=no_page, taylor=no). The manual gives no order. I used `syndrome_or_slot` because it describes the entry itself. Whether "Dog bite" is a syndrome rather than a disease is not settled by 9.2.
4. dysentery and the zoonosis reference (9.3). Taylor lists Shigella dysenteriae and Entamoeba histolytica as zoonotic, but "dysentery" is a syndrome with no single agent. The manual does not say how to apply the Taylor fallback to a syndrome. I coded taylor=no (no entry for the name). Under S1(b) this cell could differ.
5. dog_bite on_idsp_p, on_idsp_l: "Dog bite" is an entry only on the 2020 ToT lists (idsp_tot_manual_2020 p219), not on the 2024 P or L sets, so both are `no` (9.1 reads the 2024 sets); it still counts under 9.2 (ii) but the zoonotic test decides.
6. ebola_virus_disease endemicity (9.4 human leg). PMID 31671094 (2019, filovirus-reactive antibodies in humans in Northeast India) is a serosurvey, not a report of locally acquired cases of Ebola virus disease. 9.4 counts "locally acquired human cases", so I coded exotic. If the author counts the serosurvey as one report the class would be sporadic. PMID 26981772 (follow-up of an Ebola patient, 2014-2015) has a blank abstract in the extract and I could not confirm import; it is not used.
7. duck_virus_hepatitis endemicity (9.4 animal leg). WAHIS says "Disease absent" every semester 2016-2025, so it decides the leg (exotic) even though PubMed holds 3 India records (2023, 2025, 2026). dourine likewise: WAHIS "Disease never reported".
8. echinococcosis endemicity (9.4). Human leg endemic (3 calendar years of Indian human case reports), so endemic regardless of the animal leg (WAHIS 'Present' only 2016-2018 H1, 'No information' since; sporadic).
9. WAHIS rows for E. granulosus are semester rows from "Jan-Jun-2015" to "Jan-Jun-2018" 'Present' (domestic); 9.4 does not say whether a WAHIS 'No information' row is "a status"; I treated 'No information' as no status (peer-reviewed reports then decide), which matters only for eastern_equine_encephalomyelitis (PubMed has 0 records, so exotic either way).
10. deformed_wing_virus_variant_c zoonotic_ref (9.3 DEV-11). The WOAH index has a generic "Diseases of bees" page; I did not treat it as a page for DWV-C, giving woah=no_page.
11. Process note: while listing folders early on I ran two directory-size listings (`ls`/`wc`, no file contents read) that included folder names outside my list (woah_disease_pages__*, pubmed_india_2016_2026__*). No text outside my folder list was read, and no other extraction was opened.

## Batch b11

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
Stage B universe task: no facts or ratings were coded, so no unlocated cells arise. Not among my text folders: ihip_casedef_manual (no text registered), idsp_pform_casedef_2024_v20240627, pubmed_india_2016_2026 (the whole-source folder holds only the index; the per-disease folders were used), woah_disease_pages for diseases outside my list, woah Aquatic Manual.

## Sources whose absence made universe cells not_classified
- host_stratum = not_classified for edwardsiella_tarda_infection, enteric_fever, enteric_septicaemia_of_catfish, enterocytozoon_hepatopenaei_infection, epizootic_haematopoietic_necrosis and epizootic_ulcerative_syndrome. No WOAH Terrestrial Manual chapter or WOAH disease page text gives host information for them (the EHP, EHN and EUS pages have no description; no page exists for the others), and the manual does not settle the two cases below.
- All seven benchmark lists were among my folders, so no benchmark_flags cell is not_classified.

## Cases where a manual rule did not settle a value
- 9.5 (host stratum) for fish and shrimp diseases: the codes are defined for "livestock, poultry, companion or working animal"; the manual does not say whether farmed fish or shrimp are domestic animals. Left not_classified rather than guessed.
- 9.5 for enteric_fever: Salmonella Typhi is a human-restricted agent; none of `domestic`, `both`, `wildlife_vector_only` describes it ("maintained only in wildlife and/or arthropod vectors" is false). Left not_classified.
- 9.3 / DEV-11 for epizootic_haematopoietic_necrosis and epizootic_ulcerative_syndrome: the WOAH pages have no description of the disease but do carry Aquatic Code and Manual chapter links. DEV-11's parenthesis ("with no chapter link") says an empty stub is a page without chapter link, so I treated them as pages making no statement that humans are infected (woah=no). Reading them as no page would give woah=no_page, Taylor 2001 does not record either agent (taylor=no), and the same not_zoonotic result.
- 9.3 for epizootic_haemorrhagic_disease: the WOAH page shows only generic "Terrestrial Code / Terrestrial Manual" links (no chapter named), but the Terrestrial Manual chapter 3.1.7 text is available and states "There is no known risk of human infection with EHDV", so woah=no from the chapter.
- 9.3 for enteric_fever: the WOAH index has "Salmonellosis (S. enterica, all serovars)", which the synonym table ties to non_typhoidal_salmonellosis, not to enteric fever; I coded woah=no_page. If that page were taken as the page for typhoid it would give woah=no or yes without a typhoid statement; the not_zoonotic result stands either way only if it says nothing about S. Typhi infecting animals.
- 9.4 for enzootic_bovine_leucosis: WAHIS reports "Disease absent" for India in every semester, so WAHIS alone decides the animal leg (exotic), although PMID 30044055 (2018) reports BLV genotype 6 in Indian cattle. Rule 9.4 (WAHIS first) followed literally.
- 9.4 for epizootic_haemorrhagic_disease: WAHIS gives No information in every semester; the one PubMed record tested Indian cervids for EHDV and reports only PPRV positive, so no locally acquired case is reported (exotic).
- 9.4 for edwardsiella_tarda_infection: the 2019 and 2021 Indian records (isolate characterisation, laboratory strain) do not state a locally acquired case, so I counted only the 2020 animal report and the 2023 human case (sporadic). Counting 2019 and 2021 would make the animal leg endemic.
- 9.4 for ehrlichiosis: canine Ehrlichia canis infections were counted as animal cases of the disease id; the Taylor zoonotic species are other Ehrlichia species.
- 9.2: ehrlichiosis is listed on no Indian instrument I read (P/L 2024, Schedule, priority list); I did not read the 2020 ToT manual or the NCDC zoonoses manual for it, so in_scope = yes rests on the benchmark-only route (zoonotic, endemic).
- Source tidy-up: the first command I ran listed the folder data/extraction/full/pass2/stageB_batches/b10 (file names only, one file, batch.txt); I did not open any file in it or in any other extraction folder.

## Batch b12

# Notes, pass2, batch b12

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe table. All benchmark, list and reference folders needed for the cells below were among my text folders. (`ihip_casedef_manual` has no text and is not a folder; the current P and L lists were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024 as manual 9.1 says.)

## Sources whose absence made universe cells not_classified
No cell is not_classified because a source folder was missing. The four not_classified cells are for the two non-disease rows and one host stratum, for the reasons under the next heading:
- fever_of_unknown_origin: endemicity, host_stratum.
- foodborne_disease_outbreaks: endemicity, host_stratum.
- flavobacterium_columnare_infection: host_stratum.

## Cases where a manual rule did not settle a value (manual section quoted)
1. fever_of_unknown_origin and foodborne_disease_outbreaks, in_scope / exclusion_reason. Manual 9.2: "Diseases on the Schedule or the IDSP lists that are not zoonotic are out of scope (`not_zoonotic`) ...; syndromes and slots are `syndrome_or_slot`." Both rows also meet the primary zoonosis rule as not zoonotic (woah=no_page, taylor=no), so two reasons fit. I chose `syndrome_or_slot` because FUO is a syndrome entry (idsp_tot_manual_2020 pdf p229, item 14 "Fever of unknown origin (PUO)") and "foodborne disease outbreak" is an event category, not an agent or disease. For both rows, endemicity and host_stratum (9.4, 9.5) are defined for a disease or agent, which neither has; I wrote not_classified rather than guess. on_idsp_p and on_idsp_l are `no`: the 2024 P and L sets do not name either. Foodborne disease outbreaks appears in the ToT manual (pdf p87) only as an example of a cluster, and its only benchmark listing is CDC NNDSS (cdc_nndss_nnc_2026 pdf p4, "Foodborne disease outbreaks"), so benchmark_flags = us_nndss.
2. equine_influenza, zoonotic_ref. Manual 9.3: woah=yes "if a WOAH Terrestrial Manual chapter or WOAH disease page states that the disease or its agent is zoonotic or infects humans". The chapter (pdf p1) says equine influenza "has not been shown to cause disease in humans, serological evidence of infection has been described primarily in individuals with an occupational exposure" and (pdf p2) "little evidence of zoonotic infection of people". I read this as no statement that humans are infected (woah=no). The rule does not say how to treat serological evidence; an author may want to re-check. The Taylor database records "Influenza A virus" (yes, appendix p7) but not equine influenza virus; I did not map it (never infer), so taylor=no. Under S1(b) this cell would flip if that mapping were made.
3. european_foulbrood, endemicity. WAHIS gives only "No information" in every semester (not presence or absence) and the one PubMed record (PMID 42861007, a 2026 review on brood diseases of Apis cerana indica) names no EFB case in its abstract. Manual 9.4 gives `exotic` for "without WAHIS no report"; I applied that literally, but the review's full text may report EFB. The disease is not zoonotic, so the cell does not affect scope.
4. european_foulbrood, host_stratum. Manual 9.5 lists "livestock, poultry, companion or working animal" and does not say whether managed honey bee colonies are a domestic species. I coded `domestic` from the WOAH chapter (infection enzootic within individual colonies, no wildlife or vector cycle described).
5. flavobacterium_columnare_infection, host_stratum. No WOAH Terrestrial Manual chapter or disease page exists (the WOAH Aquatic Manual is not a registered source) and the only Indian report (PMID 42836895, abstract) describes farmed rohu fingerlings but nothing on maintenance hosts or a wildlife cycle; manual 9.5 does not say whether farmed fish are a "domestic animal species". I wrote not_classified. Also for this disease woah=no_page rests on the registered WOAH animal-disease index and Terrestrial Manual contents only.
6. benchmark_flags for us_nlrad: equine_influenza, equine_viral_arteritis and european_foulbrood are on the NLRAD "Monitored Diseases: Terrestrial" page (usda_nlrad_2026 pdf p4), the others on the "Notifiable" page (pdf p2). Manual 9.1 says only "us_nlrad (USDA NLRAD)", so I flagged every disease printed in the NLRAD list on either page. EIA, EVA and FMD are flagged eu_ah from the Annex table of Implementing Regulation 2018/1882 (pdf p4 FMD, p5 EVA and EIA); equine influenza, piroplasmosis, rhinopneumonitis and European foulbrood are not in either EU animal-health text (only American foulbrood is).
7. equine_piroplasmosis, host_stratum. Coded `both` because the WOAH disease page states ticks are transstadial and transovarial vectors and that infected equids act as sources of infection for tick vectors (a vector cycle also maintains the agent, manual 9.5). Equine infectious anaemia (biting flies as mechanical vectors only) was coded `domestic`, since a mechanical vector does not maintain the agent.
8. WAHIS "latest six-monthly report": for these diseases the union file has rows up to Jul-Dec-2025 (the Jul-Dec-2026 and Jan-Jun-2026 rows in the file concern only avian influenza), so Jul-Dec-2025 was taken as the latest report.

## Batch b13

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

## Batch b14

# Notes, stage B batch b14 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
Not applicable to the universe stage (no facts or ratings coded). All sources the universe cells needed were among my folders. Not among my folders: ihip_casedef_manual (no text registered), pcicda_act_2009_gazette is present as OCR only, and the Aquatic Animal Health Manual and Aquatic Code disease pages are not registered, which matters for haplosporidium_nelsoni_infection (see below).

## Sources whose absence made universe cells not_classified
No source was missing for a cell. I wrote not_classified in `endemicity` and `host_stratum` where manual 9.2 does not need them: they decide nothing for an out-of-scope disease (not_zoonotic), and I did not code them to save checking cases that cannot change in_scope. These cells are not findings. Affected: endemicity for hantavirus_pulmonary_syndrome, haplosporidium_nelsoni_infection, heartwater, hepatitis_b, hepatitis_c; host_stratum for the same five and for hepatitis_a.
- hepatitis_a host_stratum: manual 9.5 (domestic / both / wildlife_vector_only) does not settle a human-maintained agent that Taylor 2001 records as zoonotic; no WOAH page or chapter exists and no peer-reviewed source on domestic-animal hosts was found in my folders, so I wrote not_classified.

## Cases where a manual rule did not settle a value or rating
- heartwater, zoonotic_ref (manual 9.3): the WOAH page and Manual chapter say E. ruminantium was "strongly suspected" in several cases of fatal human encephalitis (molecular evidence only) and that isolation is needed before it can be considered a human pathogen. 9.3 gives no rule for suspected human infection. I coded woah=no (no statement that humans are infected), which makes the disease not_zoonotic under the primary rule. If the author reads the text as stating human infection, woah=yes and heartwater (on Schedule group a, serial 65(O) item 9) would be in scope.
- hantavirus_pulmonary_syndrome, zoonotic_ref (9.3): the WOAH page (Hantavirosis) exists and describes a non-listed wildlife disease; it says nothing about human infection, so woah=no and the primary rule (woah=yes, or woah=no_page and taylor=yes) gives not zoonotic although taylor=yes. S1(b) would count it. The agent link (Sin Nombre virus, Andes virus) comes from the PubMed query translation, not from Taylor or WOAH.
- haplosporidium_nelsoni_infection (9.3): coded woah=no_page from the WOAH animal-diseases index and Manual contents; the Aquatic Manual is not registered, so a WOAH aquatic page or chapter cannot be excluded beyond the index. USDA NLRAD lists the disease (flag us_nlrad); WOAH Aquatic Code chapter 1.3 in my folder does not name Haplosporidium nelsoni.
- hendra_virus_disease, host_stratum (9.5): the agent is not reported from India; the question is phrased "in India". I coded `both` from the WOAH text on the agent (horses amplify and infect humans; fruit bats are the reservoir). The WOAH index also lists a separate page "Hendra Virus (HeV) Infection" that is not among my folders.
- hendra_virus_disease, endemicity (9.4): WAHIS India export has no Hendra row, so no WAHIS status; coded exotic from the absence of any peer-reviewed local report.
- hepatitis_a: in scope because woah=no_page and taylor=yes make it zoonotic under the primary rule (9.3) and it is its own entry on the 2024 L-form (idsp_lform_casedef_2024 p002). It is not an entry on the 2024 P form (only the syndrome "Acute Viral Hepatitis" appears, 6.1), so on_idsp_p=no. "Duck virus hepatitis" on the Schedule (group for poultry) and in WOAH/USDA lists is a different disease and was not counted for hepatitis_a.
- benchmark_flags: all seven benchmark texts (woah_tahc_ch1_3, woah_aahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026) were in my folders; flags are from text searches of those pages (hepatitis A: eu_dir_2003_99 p008 Annex I part B; eu_dec_2018_945 p004; cdc p004).

## Batch b15

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe table. (ihip_casedef_manual has no text and is not a list source per the register note; the current P and L lists were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024, manual 9.1.) The WOAH Aquatic Manual chapters are not among my folders; only the empty WOAH disease-page stubs for IHN, IHHN and IMN were.

## Sources whose absence made universe cells not_classified
- ili: zoonotic_ref, endemicity and host_stratum are not_classified. ILI is a syndrome, so there is no agent to look up at WOAH, Taylor 2001 or WAHIS. in_scope=no with exclusion_reason=syndrome_or_slot was decided from manual 9.2 (syndromes are syndrome_or_slot) without the zoonosis cell.
- host_stratum is not_classified for hepatopancreatic_parvovirus_infection, hiv_infection, ichthyophthirius_multifiliis_infection, infectious_bovine_rhinotracheitis, infectious_bursal_disease, infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis and infectious_myonecrosis. All eight are not zoonotic (manual 9.3 primary rule) and so out of scope. I coded host_stratum only for the in-scope zoonosis (hepatitis_e), where the stratum matters. For HIV the three 9.5 classes do not fit a human-only agent; for the farmed aquatic agents 9.5 does not say whether farmed fish and shrimp count as domestic animals.

## Manual rules that did not settle a value
- 9.4 (endemicity), "reports of ... locally acquired animal cases in at least 3 different calendar years": the manual does not say whether the year is the year of publication or of the cases. I used the publication year. For hepatopancreatic_parvovirus_infection the 2017 PubMed record is a review ("Current status of viral diseases in Indian shrimp aquaculture") that names HPV as a significant agent in Indian shrimp, not a case report. I counted it as one report, giving two years (2017, 2025) and `sporadic`. If it is not counted, the result is still `sporadic` (one report, 2025).
- 9.4, "latest six-monthly report available at the cut-off": the WAHIS extract has a Jul-Dec-2026 semester with HPAI rows only. For the other diseases the latest semester with a row is Jul-Dec-2025, and I used that.
- 9.3, hiv_infection: the WOAH index lists a page "Immunodeficiency virus infection" (animal lentiviruses); I did not treat it as a page for HIV (no folder is available and the name is a different disease), so woah=no_page.
- 9.1 benchmark_flags for ili: the EU 2018/945 text uses "ILI" only in its abbreviation list and lists "Influenza" and "Influenza A/H5N1" as diseases; with 8.3 keeping ili apart from influenza, no benchmark names ILI as an entry, so `none`.
- 9.1 benchmark_flags for infectious_bovine_rhinotracheitis: the eu_ah flag rests on Implementing Regulation (EU) 2018/1882 (category C+D+E entry, p005); Regulation 2016/429 Annex II as printed does not name it.
- 9.2 on_idsp_p for hepatitis_e: the 2024 P form has only the syndrome entry "Acute Viral Hepatitis" (6.1: a syndrome is not a listing of a specific disease), so on_idsp_p=no; the L form lists "Hepatitis E" (p002), so on_idsp_l=yes.
- hepatopancreatic_parvovirus_infection: the Schedule entry (k)11 "Hepatopancreatic parvovirus" is mapped to this id by the synonym table; no other source lists it. schedule_group for the Schedule diseases: IBR b, IBD f, IHN i, Ich i, IHHN k, IMN k, HPV k (Jan Vishwas Act 2026, pp141-144).

## Batch b16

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

## Batch b17

# Notes, pass2, batch b17

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells this made unlocated
Not applicable to this stage (universe only; no facts or ratings written). `ihip_casedef_manual` has no text folder, but its register note says the 2024 P and L sets are the current IHIP lists, so on_idsp_p and on_idsp_l were read from those.

## Sources whose absence made universe cells not_classified
No source needed for a cell was missing. Cells marked not_classified are those where no available source states the value:
- host_stratum for keystone_virus_disease, koi_herpesvirus_disease, la_crosse_virus_disease, lassa_fever, lead_in_blood, legionellosis, leprosy: no WOAH Manual chapter or disease page with host text exists in my folders, and the PubMed records read give no host statement that settles 9.5 (for lassa_fever, the one review says only that no human infection is reported in India).
- endemicity for lead_in_blood: not an infectious agent; no WAHIS row, no PubMed capture folder.

## Cases where a manual rule did not settle a value
- 9.2 / 9.3: leprosy is zoonotic only through Taylor 2001 (Mycobacterium leprae = zoonotic yes; woah=no_page). It is on no Indian list, so it is benchmark-only; it is endemic (human leg), so by 9.2 it enters the universe (in_scope=yes). Applied literally; the author may wish to review.
- 9.5 for leprosy: the three codes assume an animal host question; leprosy is maintained in humans, which fits neither `domestic`, `both` nor `wildlife_vector_only` as defined ("maintained only in wildlife and/or arthropod vectors"). Written not_classified.
- 9.5 for kyasanur_forest_disease: cattle are hypothesised (PMID 33793560) to amplify tick populations, not the virus; I coded wildlife_vector_only on that reading. If cattle count as amplifying hosts the value would be `both`.
- 9.1 benchmark_flags: CDC NNC lists "Viral hemorrhagic fevers" and "Arboviral diseases" as conditions and names Lassa virus, Keystone virus disease and La Crosse virus disease only in footnotes 2 and 3 (cdc_nndss_nnc_2026 p007). I counted a footnote-named agent as listed (us_nndss). IHR Annex 2 names Lassa only inside "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" (who_ihr_2005_consolidated p047, OCR text); counted as ihr.
- 9.1 benchmark_flags for koi_herpesvirus_disease: woah taken from the Aquatic Code chapter 1.3 (woah_aahc_ch1_3 p022, "Infection with koi herpesvirus"), as manual 9.1 counts Terrestrial or Aquatic Code chapter 1.3.
- 9.1 schedule_group for leishmaniosis: the substituted Schedule has "Leishmaniasis" (group a, item 11, jan_vishwas_act_2026 p140) and "Leishmaniosis" (group m, item 2, p144); the synonym table maps both names to leishmaniosis, so `a+m`. Human `kala_azar` kept apart (8.3), so on_idsp_p/on_idsp_l = no for leishmaniosis.
- 9.4 for koi_herpesvirus_disease: WAHIS reports read "Disease never reported" (2025) while PMID 35490338 (2022) reports CyHV-3 in koi in India; manual 9.4 says WAHIS alone decides the animal leg when it gives a status, so `exotic`. WAHIS 'No information' semesters (2018 Jul-Dec to 2024) were not read as a status.
- 9.3 for keystone_virus_disease and la_crosse_virus_disease: absent from Taylor 2001 and without a WOAH page, so taylor=no and not zoonotic by the primary rule, whatever other literature says.
- 9.3 DEV-11: the WOAH disease pages for koi herpesvirus disease, leishmaniosis and leptospirosis are empty stubs (no description), so they count as no page; leishmaniosis and leptospirosis are decided by their Terrestrial Manual chapters (woah=yes).
- 9.2 for lead_in_blood (not an infectious agent; benchmark-only on CDC NNC): written not_zoonotic, as 9.2 requires a zoonosis and gives no separate reason for non-infectious conditions.

## Batch b18

# Notes, stage B universe, batch b18, pass2

## Disease names without a synonym row
none (all ten diseases are in data/disease_synonyms.csv). Printed name "borreliosis and agents thereof" (Directive 2003/99/EC Annex I B, eu_dir_2003_99 p008) maps to the separate id `borreliosis`, not to lyme_disease, so it is not counted in lyme_disease benchmark_flags (eu_zoo not flagged).

## Registered governing sources not available to me, and cells made unlocated
none for the universe stage. No registered list source was missing: the 2024 P and L sets, the ToT manual, the Schedule (jan_vishwas_act_2026 pp140-144, citation copy indiacode p018-022) and the Tiwari paper were all available. ihip_casedef_manual has no text and is resolved in the register as the 2024 P/L sets.

## Sources whose absence made universe cells not_classified
- host_stratum = not_classified for lernaea_infestation, loose_shell_syndrome, lujo_haemorrhagic_fever and lymphogranuloma_venereum: no WOAH page or Terrestrial Manual chapter exists (or none among my folders), and the Indian peer-reviewed records in my folders state no host range (Lernaea: no records; Lujo: no records; loose shell: a shrimp review only; LGV: human STI reports only). Manual 9.5 gives no code for an agent maintained only in humans (LGV) and I did not guess.
- The WOAH Aquatic Manual and the WOAH page "Herpesvirosis (infection with Alcelaphine herpesvirus 1 or Ovine herpesvirus)" are not among my folders; this matters only for the no_page calls on lernaea_infestation, loose_shell_syndrome and malignant_catarrhal_fever.
- Every other classification cell was coded; all seven benchmark texts of manual 9.1 were among my folders (WOAH Terrestrial and Aquatic ch. 1.3, IHR Annex 2 read from p047.ocr.txt, Reg. 2016/429 Annex II with Reg. 2018/1882, Directive 2003/99 Annex I, Decision 2018/945 Annex I, CDC NNC 2026, USDA NLRAD 2026).

## Cases where a manual rule did not settle a value (or where I applied it literally with a consequence)
1. lyme_disease and malaria, woah value (9.3 and DEV-11). The WOAH pages "Borreliasis" and "Malaria" give no description of the disease, but they hold text beyond the stub items DEV-11 lists ("only the site's menus, the disease name and the heading 'Links to Code and Manual' with no chapter link"): a sentence that the disease is "a non WOAH-listed disease in wildlife reported by Members". I treated them as pages that make no statement that humans are infected, so woah=no, not zoonotic by the primary rule, in_scope=no / not_zoonotic. If the author reads DEV-11 by its heading ("gives no description of the disease") they count as no page, then taylor=yes would make both zoonotic: malaria (on the IDSP P and L lists) would be in scope, and lyme_disease (benchmark-only, endemic) would be in scope. The author should adjudicate.
2. lymphogranuloma_venereum, taylor=yes (9.3). Taylor 2001 records the species Chlamydia trachomatis as zoonotic (bold table p001); the manual codes at agent level, so with woah=no_page the primary rule gives zoonotic, and with a sporadic human leg LGV is in scope. This is a literal result that the author may not intend (LGV is a human STI); not changed by me.
3. malaria, taylor=yes (9.3): Taylor records P. knowlesi, P. malariae and P. simium as zoonotic and P. falciparum, P. vivax, P. ovale as not; "Plasmodium" as an agent group has no single value in the manual. I coded yes (some species of the agent are recorded zoonotic) and kept the species in the note of universe_sources.csv. It affects only sensitivity S1(b).
4. lujo_haemorrhagic_fever, benchmark_flags (9.1). The CDC list names Lujo virus only in footnote 2 of the "Viral hemorrhagic fever diseases" condition (cdc_nndss_nnc_2026 p007), and IHR Annex 2 and Decision 2018/945 name the group without Lujo. I flagged us_nndss only; ihr and eu_hum are not flagged because Lujo is not named.
5. lumpy_skin_disease, host_stratum (9.5). LSD is spread predominantly by blood-feeding arthropods, but the WOAH page says no wildlife reservoir role is established. Manual 9.5 does not say whether mechanical arthropod transmission is a "vector cycle that maintains the agent"; I coded domestic (cattle and buffalo). The choice between domestic and both does not change rule G2.
6. lernaea_infestation, loose_shell_syndrome, lujo_haemorrhagic_fever, endemicity = exotic (9.4). The window evidence is an absence of records (PubMed India 2016-2026 gives 0 records for Lernaea and Lujo, and for loose shell syndrome only a 2017 review that dates the Indian occurrence to 1998); WAHIS has no row for any of them. 9.4 says exotic when no report exists, so I applied it; the PubMed query may have missed Indian aquaculture literature.
7. lymphogranuloma_venereum, endemicity (9.4). I counted only reports whose captured text shows locally diagnosed LGV (2020, 2024: 2 years, so sporadic). PMID 32436888 (2019) has an empty abstract and PMID 28631649 (2017) is C. trachomatis proctitis treated as LGV; had either counted, the human leg would reach 3 years and be endemic.
8. malignant_catarrhal_fever, endemicity (9.4): 2 Indian calendar years (2021, 2024) of animal reports, so sporadic; the J&K 2024 paper is subclinical OvHV-2 infection, counted as an animal report.
9. malaria and lyme_disease, host_stratum (9.5): coded wildlife_vector_only from the WOAH page wording "disease in wildlife" plus the tick or Anopheles vector in the Indian records; no domestic host is stated anywhere in my folders, and 9.5 says a stratum rests on a stated basis.

## Batch b19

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

## Batch b20

## Disease names without a synonym row
none

## Governing sources not available to me, and cells this made unlocated
none for the universe table. All seven benchmark texts (woah_tahc_ch1_3, woah_aahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026) and the lists (jan_vishwas_act_2026, idsp_pform_casedef_2024, idsp_lform_casedef_2024, tiwari_2025_priority_zoonoses) were available. ihip_casedef_manual has no text folder (register: no separate manual); on_idsp_p/on_idsp_l were read from the 2024 P and L sets as manual 9.1 says.

## Universe cells that are not_classified, and why
endemicity and host_stratum are not_classified for the eight diseases that fail the zoonosis test (mikrocytos_mackini_infection, milky_haemolymph_disease_of_spiny_lobster, monodon_slow_growth_syndrome, mumps, myxobolus_infection, myxomatosis, nairobi_sheep_disease, necrotising_hepatopancreatitis). The sources exist, but 9.2 puts these diseases out of scope (not_zoonotic) without those cells, and 9.4 is needed only for benchmark-only zoonoses; I did not code them. This is a choice, not a missing source.
in_scope and exclusion_reason are decided for all ten rows.

## Cases where a manual rule did not settle a value
- nairobi_sheep_disease zoonotic_ref: 9.3 says woah=no if a Terrestrial Manual chapter or disease page exists and makes no statement that humans are infected, and woah=no_page if WOAH has neither. The WOAH disease page is an empty stub (DEV-11: counts as no page), but Manual chapter 3.8.6 exists and only says "See Chapter 3.10.1. Bunyaviral diseases of animals", which is not among my folders. DEV-11 covers disease pages only, so I coded woah=no. If the stub chapter should count as no page the code would be woah=no_page. Either way taylor=no (agent absent from Taylor) and the disease is not zoonotic, so in_scope is unchanged.
- necrotising_hepatopancreatitis zoonotic_ref: the WOAH page links an Aquatic Manual chapter, but 9.3 names only the Terrestrial Manual and WOAH disease pages and the Aquatic Manual is not registered; I coded woah=no_page (DEV-11).
- taylor=no for agents absent from the Taylor appendix follows 9.3 ("recorded as not zoonotic or absent").
- mpox endemicity: 9.4 requires locally acquired human cases in 3 different calendar years for endemic. The records read show locally acquired cases in 2022 (PMID 36271515) and one local case in the Sep 2024-Mar 2025 Kerala series (PMID 41558442, year not stated), so I coded sporadic. A coder who dates further local cases could reach endemic.
- mpox host_stratum: 9.5 does not say whether pet prairie dogs and a pet dog count as domestic hosts; the WOAH page presents them as incidental (imported rodents; human-to-animal spillback), so I coded wildlife_vector_only.
- new_world_screwworm host_stratum: 9.5 does not say whether wildlife cases (Manual p003) make `both` or whether a fly that infests wounds is a "vector cycle"; I coded both. Endemicity is exotic, so the stratum only matters in A5.
- mikrocytos_mackini_infection: the EU Regulation 2016/429 Annex II spells it "Microcytos mackini"; I counted it as the same disease (flag eu_ah, with eu_reg_2018_1882 p008 "Mikrocytos mackini").

## Batch b21

# Notes, stage B universe, batch b21 (pass2)

## Disease names without a synonym row
- "Salmonellosis (zoonotic salmonella)" in `eu_reg_2016_429` p174 (Annex II, list of diseases) has no synonym row for that source. The same printed name in `eu_dir_2003_99` p007 ("Salmonellosis (zoonotic salmonella) and agents thereof") is mapped to non_typhoidal_salmonellosis. I counted the Annex II entry as the `eu_ah` flag of non_typhoidal_salmonellosis (a generic salmonellosis entry, not the S. abortusovis one). If the author reads the missing row as "not mapped", the flags for that disease become `eu_zoo;eu_hum;us_nndss`.
- "Newcastle disease" in `eu_reg_2016_429` p174 also has no synonym row for that source (rows exist for `eu_reg_2018_1882`); it is the same disease and the flag `eu_ah` rests on both.
- No other unmapped names met in the 10 diseases.

## Registered governing or reference sources not available to me
- `ihip_casedef_manual` (human, rank 2) has no text (register: resolved, the 2024 P and L sets are the current IHIP definitions, R68). No universe cell of this batch depends on it: `on_idsp_p` and `on_idsp_l` were read from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024`, as 9.1 says.
- No folder exists for woah_disease_pages, woah_terrestrial_manual or pubmed_india captures of nosocomial_infections; for oropouche_virus_disease, ostreid_herpesvirus_infection and perinatal_hepatitis_b only the PubMed capture exists (no WOAH page or chapter was captured; I took `woah=no_page` from the WOAH index `woah_disease_pages__index` and the Manual contents `woah_terrestrial_manual__contents`, which list none of them).
- Ratings and facts are not part of this stage, so no rating cell is unlocated.

## Cells written as not_classified, and why
- nosocomial_infections `endemicity` and `host_stratum`: no WAHIS row, no PubMed capture and no WOAH page exist for it (it is a category of healthcare-associated infection, not an agent), so no source in my folders supports either value.
- oropouche_virus_disease `host_stratum`: no WOAH page or chapter; the only two peer-reviewed records are a review and a niche model whose abstracts name the midge vector but no animal host or maintenance cycle. 9.5 needs a statement of the host cycle, so I did not infer one.
- ostreid_herpesvirus_infection `host_stratum`: no WOAH page or chapter and no peer-reviewed record in my folders.
- perinatal_hepatitis_b `host_stratum`: no WOAH page or chapter; Taylor records Hepatitis B virus as not zoonotic but gives no host cycle, and none of the three options of 9.5 is stated by any source.

## Cases where a manual rule did not settle a value
- 9.5 (`both`): "`both` - yes, and a wildlife or vector cycle also maintains the agent or infects humans." The manual does not say how many wild hosts named in a source make `both`. I coded `both` where the source names wild species as infected or carrying the agent alongside the domestic hosts (newcastle_disease: wild birds carry the virus and caused poultry outbreaks; nipah_virus_disease: bats; non_typhoidal_salmonellosis: reptiles, amphibians, rodents; paratuberculosis: wild ruminants, stoats, foxes, weasels), and `domestic` where none is named (old_world_screwworm, ovine_epididymitis).
- 9.3 Taylor leg for paratuberculosis: Taylor 2001 lists "Mycobacterium avium" (zoonotic yes) at species level; the agent of this disease is M. avium subsp. paratuberculosis, not listed. The registered note says "preserve agent-level scope", so I wrote `taylor=no`; 9.3 does not say how a species entry covers a subspecies. The primary rule is unaffected (woah=no).
- 9.4 human leg for paratuberculosis: WOAH says "has not been demonstrated as a zoonosis", yet peer-reviewed reports of human MAP infection in India exist in 2016, 2017, 2021 and 2026; 9.4 ("an endemic leg decides; a WAHIS status alone decides the animal leg") gives `endemic` through the human leg, while the animal leg alone gives `sporadic` (WAHIS Present 2017-2018 only, latest report no information).
- 9.4 for ovine_epididymitis: PMID 38608221 (2024) reports Brucella ovis in 2.85% of human brucellosis cases in Meghalaya, against the WOAH statement that no human cases are reported; I counted it as a human-leg report (sporadic).
- 9.4 for old_world_screwworm: PMID 33579081 (2016) is a case report of human wound myiasis by Chrysomya bezziana "from India"; the abstract does not state where the larvae were acquired, and 9.4 counts only locally acquired cases. I took it as local (patient in India, no travel stated) and coded `sporadic`; if it is not accepted as local the class is `exotic` (WAHIS: never reported).
- 9.4 for perinatal_hepatitis_b: only two calendar years (2021: PMID 34583333; 2023: PMID 37491930) carry reports of mother-to-child hepatitis B in India, so `sporadic`; "locally acquired" and "case" are not defined for a cord-blood or genotype-concordance study.
- 9.4 for newcastle_disease: the "latest six-monthly report available at the cut-off" was taken as Jul-Dec-2025, because the table's Jan-Jun-2026 and Jul-Dec-2026 rows hold only avian influenza (the 2026 six-monthly reports are not in the capture); the manual does not say how to treat semesters present for some diseases only.
- 9.2 for nosocomial_infections: it is on no Indian list and has no agent, so zoonotic_ref gives `woah=no_page;taylor=no` (not zoonotic) and I wrote `not_zoonotic`; 9.2 also says "syndromes and slots are `syndrome_or_slot`", which could fit a healthcare-associated-infection category. Not settled by the manual.
- 9.2 for non_typhoidal_salmonellosis: it is not on the 2024 L list (on_idsp_l = no), but it is on the 2020 ToT L list (`idsp_tot_manual_2020` p41, item 17), which 9.2 (ii) accepts, so it is in scope.
- 9.3 for non_typhoidal_salmonellosis: the WOAH disease page captured for it is the wildlife-report page (S. enterica, all serovars) with no statement on humans; the zoonotic status rests on Terrestrial Manual chapter 3.10.3 p001. Taylor was not consulted (woah=yes).
- Benchmarks: all seven benchmark lists were available. The IHR Annex 2 decision instrument is an image; I read `who_ihr_2005_consolidated` p047.ocr.txt and none of the 10 diseases is named there. `woah_aahc_ch1_3` is the 2024 edition (footer 26/06/2024); `woah_tahc_ch1_3` is a browser print dated 12/6/26. `eu_hum` for nosocomial_infections rests on the "Special health issues" entry 2.1 (`eu_dec_2018_945` p005); "Hepatitis B" in the same Decision is the id hepatitis_b, kept apart from perinatal_hepatitis_b (listed only by `us_nndss`, p004).
- Schedule: nipah_virus_disease has two entries in the substituted Schedule ((a) 15 "Nipah Virus infection." and (e) 3 "Nipah virus encephalitis"), so `schedule_group` is `a+e`. The Schedule entry "Salmonellosis (S. abortusovis)" is the keep-apart disease (8.3), so non_typhoidal_salmonellosis is not on the Schedule.

## Batch b22

# Notes, pass2, batch b22

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
Not applicable to this universe stage (no facts or ratings are written). Not among my folders: ihip_casedef_manual (registered, no text), idsp_pform_casedef_2024_v20240627 (text folder not supplied; the 2024 P-form folder idsp_pform_casedef_2024 was used for on_idsp_p). No universe cell is left unlocated for this reason.

## Sources whose absence made universe cells not_classified
- endemicity and host_stratum are written `not_classified` for nine diseases (all except pigeon_fever). The reference sources exist among my folders; I did not code these two cells because manual 9.2 puts each of these nine out of scope already on its zoonosis cell (or, for pneumonia, as a syndrome), so neither cell can change in_scope, and 9.4 and 9.5 apply to the in-scope universe. This is a choice not to code, not a missing source; the author may want them coded if the plague call below is reversed.
- No other cell is not_classified. All seven benchmark texts (WOAH Terrestrial and Aquatic Codes, IHR, EU Reg 2016/429 with 2018/1882, Directive 2003/99/EC, Decision 2018/945, CDC NNDSS, USDA NLRAD) were among my folders, so benchmark_flags is coded for every row.

## Cases where a manual rule did not settle a value, or where I applied a rule at its edge
1. plague, zoonotic_ref (manual 9.3). A WOAH disease page exists for plague (Yersiniosis pestis; "a non WOAH-listed disease in wildlife reported by Members to the WOAH"), and it makes no statement that humans are infected, so woah=no. Taylor records Yersinia pestis as zoonotic (taylor=yes). 9.3 primary rule: "zoonotic if woah=yes, or woah=no_page and taylor=yes", so plague is NOT zoonotic under the primary rule (woah=no), and I coded in_scope=no, exclusion_reason=not_zoonotic although plague is on the national priority list and on the P and L lists. Under S1(b) (broad) it would be zoonotic. I did not treat the page as an empty stub (DEV-11), because it carries a descriptive paragraph, not only menus, the name and the "Links to Code and Manual" heading. The author should review this cell. If it were zoonotic, 9.2 would put plague in scope (on_priority, on_idsp_p, on_idsp_l all yes) and endemicity and host_stratum would need coding.
2. pigeon_fever, endemicity (manual 9.4). The disease name is the equine form (ulcerative lymphangitis), but the only Indian record in the window (PMID 41553525, 2026) concerns Corynebacterium pseudotuberculosis in small ruminants (caseous lymphadenitis, biovar ovis). 9.4 does not say whether a report on the agent in another host counts for a disease entry that names the agent in brackets. I counted it (one report, 2026) and coded sporadic; if only equine cases count, the class is exotic and in_scope would be no, benchmark_only_exotic. WAHIS has no row for this disease, so the peer-reviewed route applies. host_stratum domestic rests on the same abstract (a research paper, not a review; 9.5 says "a peer-reviewed review, preferring Indian evidence").
3. pneumonia, zoonotic_ref and exclusion_reason (9.2, 9.3). Pneumonia is a syndrome (the IDSP ToT list entry is "SARI (including pneumonia)"); it has no agent for 9.3. I wrote woah=no_page;taylor=no (no WOAH page, no pathogen database entry) and gave exclusion_reason syndrome_or_slot, not not_zoonotic, because 9.2 names syndromes as syndrome_or_slot. Same for pesticide_related_illness: not an infection, no agent; zoonotic_ref woah=no_page;taylor=no, exclusion not_zoonotic (no 9.2 category fits better).
4. perinatal_hepatitis_c, benchmark_flags (9.1). The EU Decision 2018/945 lists "Hepatitis C" (acute and chronic), a different entry from CDC's "Hepatitis C, perinatal infection". I did not count the EU entry as a listing of perinatal_hepatitis_c (a syndrome-level or other entry is not a listing, 6.1 by analogy); the flag is us_nndss only.
5. peste_des_petits_ruminants, benchmark_flags. Reg (EU) 2016/429 Annex II names "Sheep and goat plague" (the old name of the disease); I coded eu_ah from 2018/1882, which prints "Infection with peste des petits ruminants virus" (p005). Same outcome either way.
6. Perkinsus marinus and P. olseni, zoonotic_ref (9.3, DEV-11). Both WOAH disease pages are stubs (heading and Aquatic Code and Manual links only), so woah=no_page; the Aquatic Manual is not a registered source. Taylor has no Perkinsus entry (taylor=no). Both are therefore not zoonotic and out of scope although on the Schedule (group j).
7. Plague on USDA NLRAD: the only "plague" there is crayfish plague (Aphanomyces astaci), a different disease; us_nlrad is not set for plague. Likewise "Sheep and goat plague" and "Rinderpest (cattle plague)" in EU 2016/429 and "Crayfish plague" in WOAH lists are not Yersinia pestis.
8. woah=no_page for pertussis, polio, perinatal hepatitis C, pigeon fever, pesticide-related illness and pneumonia rests on their absence from the WOAH disease index (woah_disease_pages__index) and the Terrestrial Manual contents (woah_terrestrial_manual__contents).
9. Taylor page numbers: appendix page = PDF page of the text folder (taylor_2001__pathogen_database); the zoonotic yes/no marks (bold in the appendix) are read from the derived table taylor_2001__pathogen_database_bold, whose appendix_page column matches.

## Batch b23

# Notes, universe stage B, pass2, batch b23

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none. Every list source the universe cells need was among my folders (the 2024 P and L sets, Act 8 of 2026, the India Code copy, the Tiwari priority paper, the ToT manual 2020 and all seven benchmark lists). Facts, ratings and State rows are not coded in this stage, so no cell is unlocated.

## Sources whose absence made universe cells not_classified
- host_stratum is not_classified for powassan_virus_disease, ranavirus_infection and red_sea_bream_iridoviral_disease: no WOAH Terrestrial Manual chapter exists for them, the WOAH disease pages of the two aquatic diseases are empty stubs (DEV-11), and the Aquatic Manual and any peer-reviewed host review are not among my folders or give no host statement (the two Powassan PubMed records are a distribution review and a tick PCR-RFLP study).
- host_stratum is not_classified for rabbit_haemorrhagic_disease: the WOAH page and the Manual chapter name the European rabbit (Oryctolagus cuniculus) as the susceptible host but never say whether domestic rabbits maintain the virus or whether a wildlife cycle does; 9.5 asks a domestic/wildlife question the text does not answer, and I did not infer it.
- No other cell is not_classified. All 7 benchmark texts were available, so benchmark_flags is coded for every row.

## Cases where a manual rule did not settle a value (manual section quoted)
1. IHR Annex 2 and rift_valley_fever (9.1 benchmark_flags; 6.10 "named in IHR (2005) Annex 2"). Annex 2 (who_ihr_2005_consolidated p047, OCR text) names Rift Valley fever only in the box "Other diseases that are of special national or regional concern, e.g. dengue fever, Rift Valley fever, and meningococcal disease". I applied 8.2/6.1 ("An example is not a listing"; "Membership comes only from reading the lists themselves into the universe table") and did not write `ihr`. If the author reads "named" in 6.10 literally, `ihr` should be added to rift_valley_fever.
2. Directive 2003/99/EC Annex I (eu_zoo). Rabies is its own entry (Part B, viral zoonoses) and is flagged. "cysticercosis and agents thereof" is mapped by the synonym table to the separate id `cysticercosis`, so I did not flag porcine_cysticercosis; "viruses transmitted by arthropods" is a group heading, not an entry for Powassan or Rift Valley fever (6.1 syndrome/slot rule applied by analogy); "salmonellosis and agents thereof" maps to non_typhoidal_salmonellosis, so pullorum_disease is not flagged.
3. CDC NNDSS (us_nndss). Powassan virus disease and Rift Valley fever virus are named only in table footnotes (3: arboviral diseases; 2: viral hemorrhagic fever diseases) that enumerate the diseases each notifiable condition comprises, and the synonym table has rows for both names. I read these as the conditions named by the list and flagged `us_nndss` for both, not as "examples" (cdc_nndss_nnc_2026 p007).
4. Reg. (EU) 2016/429 Annex II (p174-175) and Reg. 2018/1882 Annex table (eu_ah): I took the union of both texts as 9.1 says ("2016/429 with Implementing Reg. 2018/1882"). Annex II names rabies and Rift Valley fever; the 2018/1882 table names PRRS, Pullorum, Q fever, rabies and Rift Valley fever.
5. woah=yes for porcine_cysticercosis (9.3): the WOAH page says the metacestodes are of "the human cestodes Taenia solium" and that the adult stages occur in the intestine of humans; the Manual chapter 3.9.5 is a one-line cross-reference. 9.3 asks whether the page states the agent "is zoonotic or infects humans"; I judged the agent-in-humans statement sufficient. Taylor 2001 lists Taenia solium as not zoonotic (not consulted for the code, as woah=yes decides; shown as not_checked).
6. woah=no for pullorum_disease (9.3): the Manual chapter says S. Gallinarum and S. Pullorum "are considered to pose a minimal zoonotic risk"; 9.3 does not say how to treat "minimal zoonotic risk". It is not a statement that humans are infected, so I coded woah=no (and Taylor has no entry, taylor=no). Not zoonotic follows.
7. Taylor entries (9.3): for the woah=no and woah=no_page rows I consulted Taylor because sensitivity S1 needs it; "absent" from the pathogen database is coded taylor=no as 9.3 says (PRRS virus, Salmonella Pullorum, RHDV, ranavirus, red sea bream iridovirus are not in it).
8. Endemicity when WAHIS and peer-reviewed reports differ (9.4 "WAHIS alone decides this leg"). Followed literally: PRRS sporadic (WAHIS present only in 2016 to Jan-Jun 2018, absent in the latest report, although PubMed records PMID 41281987 and 42046691 describe circulation); ranavirus exotic (WAHIS "never reported" Jan-Jun-2016 to Jan-Jun-2017 and "No information" afterwards, although PMID 29291228 reports a ranavirus isolate from fish in India; 9.4 does not say whether "No information" in later semesters leaves the leg to the literature); porcine cysticercosis animal leg exotic (WAHIS never reported, although pig cysticercosis studies exist), but the human leg is endemic so the class is endemic. Q fever: WAHIS "Disease absent" gives animal exotic, human leg endemic (3 years), class endemic, as 9.4 says a WAHIS absent never overrides human cases.
9. red_sea_bream_iridoviral_disease endemicity (9.4): WAHIS is Present in 2018, Jan-Jun-2019, Jan-Jun-2024 and Jul-Dec-2024, but the 2025 reports under the new name Megalocytivirus pagrus 1 give "No information"; "the latest six-monthly report available" is taken as Jul-Dec-2025, so not endemic, sporadic.
10. Human leg for porcine cysticercosis (9.4): the cases cited are human neurocysticercosis (larval T. solium infection) in India (PMIDs 32204672, 33795818, 38152476); I took these as locally acquired human cases of the disease's agent. The manual does not say whether human cysticercosis counts for the porcine-named disease id.
11. host_stratum for porcine_reproductive_and_respiratory_syndrome (9.5): the Manual names domestic pigs, feral swine and wild boars as the only naturally infected species; no wildlife or vector cycle is described, so I coded `domestic`, not `both`.
12. Schedule groups are from serial 65(O) (jan_vishwas_act_2026 p140-144). porcine_cysticercosis and PRRS are in group (e) swine, pullorum in (f) avian, rabbit haemorrhagic disease in (g) lagomorph, red seabream iridoviral disease in (i) fish, ranavirus in (l) amphibian; Q fever, rabies and Rift Valley fever are in (a) multiple species. Powassan is on no list. Only rabies is on the 2024 IDSP P (entry 20, idsp_pform_casedef_2024 p006) and L (Human Rabies, idsp_lform_casedef_2024 p010) lists and on the Tiwari top-10 priority list (tiwari_2025_priority_zoonoses p001); Q fever and cysticercosis appear in the Tiwari paper only among the 40 diseases ranked, not among the top 10.
13. in_scope (9.2): powassan_virus_disease is zoonotic (taylor=yes, woah=no_page) and on no Indian list; it is `exotic` under 9.4, so `no` / `benchmark_only_exotic`. The non-zoonotic scheduled diseases are `no` / `not_zoonotic`.

## Batch b24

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

## Batch b25

# Notes, pass2, batch b25

## Disease names without a synonym row
none (every printed name met in this batch mapped through data/disease_synonyms.csv). One abbreviated spelling has no row of its own: Reg. (EU) 2016/429 Annex II prints "Verotoxigenic E. coli" (eu_reg_2016_429 p174), while the table has "verotoxigenic Escherichia coli" (eu_dir_2003_99). I counted it as the same name for the eu_ah flag of shiga_toxin_producing_e_coli_infection.

## Registered governing sources not available to me, and the cells this made unlocated
none for the universe cells. All sources needed for the list columns were available (tiwari_2025_priority_zoonoses, idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026), and all seven benchmark texts were available. ihip_casedef_manual has no text folder and is not a separate source (register note).

## Sources whose absence made universe cells not_classified
- silicosis endemicity and host_stratum: no pubmed_india_2016_2026 folder and no WOAH page or chapter exists for silicosis, so no registered reference source (9.4, 9.5) is among my folders.
- slot_any_other, slot_national_or_regional_concern, slot_other_zoonoses, slot_state_specific_disease, slot_unusual_syndromes: zoonotic_ref, endemicity and host_stratum are not_classified because a slot is not a disease and no reference source applies. in_scope and exclusion_reason are coded (no, syndrome_or_slot) from 9.2, which classes slots as syndrome_or_slot without needing the zoonosis reference.
- shigellosis host_stratum: no WOAH page or chapter exists, and none of the registered reference folders states that a domestic animal is a maintenance host or a named source of human infection, or that the agent is maintained only in wildlife or vectors (see the rule that did not settle below).

## Cases where a manual rule did not settle a value
- Manual 9.1 (benchmark_flags) and 6.1 ("Slot entries ... are never diseases"): the IHR Annex 2 box and Directive 2003/99/EC Annex I print slot lines ("national or regional concern", "Other zoonoses and zoonotic agents"). I coded `none` for all five slot rows, because a slot is not a disease named by a benchmark list. The manual does not say how a slot is flagged.
- Manual 9.4 ("latest six-monthly report available at the cut-off"), sheep_pox_and_goat_pox: the WAHIS export has Jan-Jun-2026 and Jul-Dec-2026 reports for India holding only three high pathogenicity avian influenza rows each, and no sheep pox row. I took Jul-Dec-2025 as the latest report that gives a status for the disease (Present in zones, as in every earlier semester) and coded `endemic`. If the 2026 semesters count as the latest report, the same data give `sporadic`.
- Manual 9.4 ("locally acquired cases in the window"), simbu_serogroup_orthobunyavirus_infection: the 2016 and 2018 PubMed reports (PMID 27374486, 30149496) describe Oya, Cat Que and Balagodu viruses (Simbu serogroup) isolated before 2016 (a 1986 pig and human sample). The manual does not say whether the window applies to the report date or to the date of the case. I used the report date and coded `sporadic`. No Akabane or Schmallenberg virus report for India, and no WAHIS status, was found.
- Manual 9.5 (host stratum), shigellosis: the agent is neither maintained only in wildlife or vectors nor stated as maintained in a domestic animal host in any text I may read, and the three codes have no value for a human-adapted agent. I wrote `not_classified` rather than guess.
- Manual 9.5, simbu_serogroup_orthobunyavirus_infection: the Manual chapter says cattle, sheep and goats are affected and vectors transmit, but does not use the words maintenance or amplifying host. I coded `both` from the viraemia in ruminants plus vector transmission.
- Manual 9.3 (agent-level against disease-level evidence), simbu_serogroup_orthobunyavirus_infection: Taylor 2001 lists Oropouche virus as zoonotic (bold table p7), but the Taylor texts do not say it belongs to the Simbu serogroup, and woah=no was decided by the WOAH Manual chapter, so the fallback did not apply. I coded taylor=no because Akabane and Schmallenberg virus, the agents named in the disease entry, are absent. Also, ncdc_zdphi_manual_2025 p19 lists "Simbu Group" among bunyavirus groups; that manual is not a reference source of 9.3 and not a list of 9.2, so it did not change in_scope.
- Manual 9.3 and DEV-11: the WOAH disease pages for shiga_toxin_producing_e_coli_infection and simbu_serogroup_orthobunyavirus_infection have no description of the disease and count as no page. For both a Terrestrial Manual chapter exists and decided woah=yes (STEC) and woah=no (Simbu), so woah=no_page was not used.
- Manual 9.2: shiga_toxin_producing_e_coli_infection is on no Indian list I read (not in the 10 priority diseases, the P and L lists, or the Schedule; the ToT manual has no entry), so it is a benchmark-only zoonosis. It is in scope because 9.4 gives `endemic` (human reports in 2016, 2017, 2019, 2026). sheep_pox_and_goat_pox is on the Schedule (group c, item 11) but is not zoonotic under 9.3, so it is `not_zoonotic`. shigellosis is on the L list (item 3) and the P list has only the Dysentery syndrome, so on_idsp_p is no.

## Batch b26

# Notes, pass2, batch b26 (universe stage B)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and the cells this made unlocated
none (this stage writes only universe cells; every registered list source needed for the list columns was among my folders: tiwari_2025_priority_zoonoses, idsp_pform_casedef_2024, idsp_lform_casedef_2024, idsp_tot_manual_2020, jan_vishwas_act_2026, indiacode_pcicda_2009_as_on_2026_07_01).

## Sources whose absence made universe cells not_classified
No source was missing. All seven benchmark list texts were among my folders (woah_tahc_ch1_3 and woah_aahc_ch1_3 for woah; who_ihr_2005_consolidated; eu_reg_2016_429 with eu_reg_2018_1882; eu_dir_2003_99; eu_dec_2018_945; cdc_nndss_nnc_2026; usda_nlrad_2026), so benchmark_flags is coded for all ten diseases.
The not_classified cells are not caused by a missing source but by a missing basis (see the next heading):
- host_stratum, all ten diseases: not_classified.
- endemicity, snake_bite: not_classified.

## Cases where a manual rule did not settle a value
1. host_stratum (manual 9.5) for all ten. 9.5 asks whether a domestic animal species ("livestock, poultry, companion or working animal") is a maintenance or amplifying host, or is named as a source of human infection. For five diseases the host is honey bees, farmed fish or farmed shrimp (small_hive_beetle_infestation, slow_bee_paralysis_virus, spring_viraemia_of_carp, soft_shell_syndrome, spherical_baculovirosis); the manual does not say whether bees, fish and crustaceans are "domestic animal species". For spotted_fever_rickettsiosis the Indian papers in my folders show the agent in ticks collected from cattle, goats and sheep and in fleas from domestic pets, but none states that a domestic animal acts as a maintenance or amplifying host or is a source of human infection, and none states the opposite. For smallpox, snake_bite, snowshoe_hare_virus_disease and st_louis_encephalitis no WOAH page or chapter and no review in my folders speaks to the question. Written as not_classified, not guessed. (Nine of the ten are non-zoonotic or exotic and out of scope anyway.)
2. endemicity for snake_bite (9.4). Snake bite is an injury, not an agent, no PubMed capture or other reference exists for it, and 9.4 speaks of a disease's occurrence by locally acquired cases. Written as not_classified.
3. zoonotic_ref for spring_viraemia_of_carp (9.3 and DEV-11). The WOAH page for the disease has no description of the disease but does carry chapter links (Aquatic Code Chapter 10.9, Aquatic Manual Chapter 2.3.9). The DEV-11 stub is defined as a page with "no chapter link", so I counted the page as existing and coded woah=no. The Aquatic Manual chapter text is not among my folders. If the author counts it as no page, the cell becomes woah=no_page;taylor=no and the zoonosis result (not zoonotic) is unchanged.
4. zoonotic_ref for small_hive_beetle_infestation. The WOAH page that covers it is the group page "Diseases of bees" (capture woah_disease_pages__small_hive_beetle_infestation); it states "None of the disease of bees is infectious to humans". Coded woah=no on that basis.
5. Taylor 2001 (9.3) is a list of human pathogen species. For snowshoe hare virus (the database has California encephalitis virus but not snowshoe hare virus), for agents that are not human pathogens, and for snake bite, "absent" was coded taylor=no, as 9.3 says ("recorded as not zoonotic or absent").
6. Snowshoe hare virus disease and St. Louis encephalitis are named on the CDC NNC protocol only in footnote 3 of the Arboviral diseases entry (cdc_nndss_nnc_2026 p007), not as separate rows. I counted a name printed in the benchmark text in that list as the benchmark naming the disease and set us_nndss. Rickettsiosis, Spotted Fever has its own row (p006).
7. smallpox on IHR Annex 2: the Annex 2 decision instrument is an embedded image; I read "Smallpox" from p047.ocr.txt (OCR, flagged in the register note as needing a check against the rendered page). Flag ihr set on that reading. smallpox on EU Decision 2018/945 is the list entry on p005.
8. snake_bite appears as a condition in the "List of 33+ condition" slide of idsp_tot_manual_2020 p082 (an IHIP condition list, not the P list or L list of pp40-41, and not the 2024 P/L sets). on_idsp_p and on_idsp_l are no (own entry on the current P/L list, 6.1); 9.2(ii) does not say whether that slide list counts as an IDSP list, but the disease is not zoonotic (woah=no_page, taylor=no), so in_scope=no, not_zoonotic either way.
9. soft_shell_syndrome and spherical_baculovirosis: the substituted Schedule prints "Soft shell syndrome." and "Monodon baculovirus." (jan_vishwas_act_2026 p144, group (k) items 14 and 12; identical in indiacode_pcicda_2009_as_on_2026_07_01 p022). The synonym table maps the second name to spherical_baculovirosis; membership was taken from the Schedule text itself (8.2). small_hive_beetle_infestation is group (h) item 4 and spring_viraemia_of_carp group (i) item 3 (p143). Neither slow_bee_paralysis_virus nor any other of my diseases is on the Schedule.
10. endemicity "exotic" for soft_shell_syndrome and small_hive_beetle_infestation although both are printed on the Indian Schedule: 9.4 decides from WAHIS or from peer-reviewed reports only, and the PubMed capture counts are 0 (WAHIS has no status for small hive beetle infestation, "No information" in every semester). The cell records the rule's result, not a statement that the disease is absent from India.
11. endemicity for smallpox: 39 PubMed records; none reports a locally acquired case in the window. PMID 34362412 (osteomyelitis variolosa; patients from India) is a sequela of past smallpox, not a case acquired in the window; counted as no locally acquired case.
12. spherical_baculovirosis endemicity sporadic: one report of locally acquired animal infection (PMID 34914968, mud crab, India); fewer than 3 calendar years. PubMed's year field for it is 2022 (the capture lists it under the 2021 and 2022 searches); either year is in the window.
13. in_scope for slow_bee_paralysis_virus (benchmark-only, USDA NLRAD): both not_zoonotic and exotic apply; 9.2 reserves benchmark_only_exotic for zoonoses, so not_zoonotic was written.

## Batch b27

# Notes, batch b27 (pass2, universe only)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none (no dimension ratings or facts were requested in this task). All seven benchmark texts of manual 9.1, the 2024 P and L sets, the Schedule sources (jan_vishwas_act_2026, indiacode copy) and the Tiwari priority paper were among my folders.

## Sources whose absence made universe cells not_classified
- streptococcal_toxic_shock_syndrome: zoonotic_ref, endemicity, host_stratum, in_scope and exclusion_reason are not_classified. The only registered text naming it (cdc_nndss_nnc_2026 p006) does not name the agent, and the Taylor 2001 lookup needs an agent species; I did not infer one. WOAH has no page or chapter for it (index and manual contents).
- endemicity and host_stratum are not_classified for the out-of-scope diseases (streptococcus_iniae_infection, syphilis, taura_syndrome): they are excluded as not_zoonotic (9.2), so neither column affects scope, and I did not code them.

## Cases where a manual rule did not settle a value (judgement calls)
- 9.3 / DEV-11, Taura syndrome: the WOAH disease page (woah_disease_pages__taura_syndrome p001) has no description but does carry Aquatic Code and Aquatic Manual chapter links, so it is not the empty stub DEV-11 describes. I coded woah=no (page exists, makes no statement that humans are infected). The Aquatic Manual chapter is not among my folders. If the author reads the page as a stub, the value is woah=no_page;taylor=no, still not zoonotic (same scope result).
- 9.3, surra and swine vesicular disease: the WOAH disease pages are empty stubs (DEV-11), so I used the Terrestrial Manual chapters. Surra chapter p003 says "some rare human cases have been described" (woah=yes). The SVD chapter p002 reports seroconversion in laboratory workers and mild human disease, never the word zoonotic; I coded woah=yes on "infects humans" (9.3).
- 9.3, VISA and VRSA: the disease names do not state the agent; cdc_nndss_nnc_2026 p006 prints them as sub-entries under "Staphylococcus aureus infection". I mapped them to S. aureus for the Taylor lookup (taylor=yes). Manual 8 does not say how to map an agent for the Taylor lookup.
- 9.3, syphilis: agent Treponema pallidum taken from the case definitions in eu_dec_2018_945 p044; Taylor records it as not zoonotic.
- 9.4, VISA: the 2016 and 2023 records are heterogeneous VISA (hVISA); only the 2020 report (PMID 32140317) finds VISA proper. Manual 9.4 does not say whether hVISA counts. Endemic holds with the three years cited.
- 9.4, strangles: strangles is absent from the WAHIS India file, so the animal leg rests on peer-reviewed reports (2025 and 2026 only, so sporadic). The 2022 PubMed hit is a Korean study and the 2025 BMJ hit is unrelated.
- 9.4, swine vesicular disease: no WAHIS row and no Indian report, so exotic, although the disease is on the Indian Schedule; 9.2 admits it on the Schedule entry.
- 9.4, surra: the WAHIS file has no surra rows for 2026; the latest report with a surra status is Jul-Dec-2025 (present).
- 9.5, surra: coded both because the WOAH chapter says wild animals can be a reservoir (p002); the chapter does not say this for India.
- 9.1 benchmark_flags: Staphylococcus aureus appears in eu_dec_2018_945 only in a footnote on antimicrobial resistance (p002), not as an own entry on the disease list, so no eu_hum flag. Reg. (EU) 2016/429 Annex II (p174) lists swine vesicular disease and Taura syndrome in crustaceans; Reg. (EU) 2018/1882 (p004) lists surra and (p008) Taura syndrome virus; both read as eu_ah.
- 9.2: staphylococcus_aureus_infection, _visa, _vrsa and strangles are on no Indian list or priority list, so they are benchmark-only and enter because they are endemic or sporadic and zoonotic by the primary rule.

## Batch b28

# Notes, batch b28, pass2

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells this made unlocated
Not applicable: this stage codes the universe table only (no facts or ratings). `ihip_casedef_manual` is registered but has no text folder; I read the current P and L lists from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024` as manual 9.1 says. The section-38 notifications and the NADRS list are not registered, so `on_animal_schedule` rests on the Schedule substituted by serial 65(O) only (`jan_vishwas_act_2026` pp140-144).

## Sources whose absence made universe cells not_classified
- toxic_shock_syndrome, endemicity and host_stratum: no PubMed folder and no WAHIS row exist for this disease, so no registered source in my folders supports either cell. `in_scope` and `exclusion_reason` are therefore not_classified (prompt rule: 9.2 cannot be decided when a needed cell is not_classified).
- toxic_shock_syndrome, zoonotic_ref: the registered texts do not name the agent of non-streptococcal toxic-shock syndrome, so the Taylor 2001 agent lookup cannot be made without outside knowledge. Left not_classified (WOAH has no page or chapter for it).
- host_stratum for tetanus, tetrahedral_baculovirosis and tilapia_lake_virus_infection: see the rule cases below.

## Cases where a manual rule did not settle a value
- Manual 9.3 and DEV-11 (tick_borne_encephalitis): the WOAH page has text but only about voluntary reporting ("a non WOAH-listed disease in wildlife reported by Members to the WOAH"), no description of the disease. DEV-11 defines an empty stub as a page with only menus, the name and the "Links to Code and Manual" heading. I read it literally, so the page counts as a page that makes no statement that humans are infected: woah=no, and with Taylor yes the disease is out of scope as not_zoonotic. If the author reads the page as a stub (no_page), the primary rule makes it zoonotic, and it would be benchmark-only exotic (exclusion_reason benchmark_only_exotic). In_scope is "no" either way.
- Manual 9.3 and DEV-11 (tilapia_lake_virus_infection, toxoplasmosis): the WOAH pages carry only the name and (for toxoplasmosis) the heading "Links to Code and Manual" with no chapter link, or nothing but "Technical Disease Card"; both coded as no page (woah=no_page).
- Manual 9.1 (`benchmark_flags`, toxoplasmosis): Decision (EU) 2018/945 lists "Congenital toxoplasmosis", which the synonym table maps to a different id (congenital_toxoplasmosis), so `eu_hum` is not set for toxoplasmosis; `eu_zoo` is set from Directive 2003/99/EC Annex I B ("toxoplasmosis and agents thereof"). Directive 2003/99/EC lists trichinellosis in Annex I A.
- Manual 9.1 (`benchmark_flags`, trichomonosis): Reg. (EU) 2016/429 Annex II as printed in the folder has no trichomonosis line, but Implementing Reg. (EU) 2018/1882 (p5) lists "Trichomonosis" in its table of listed diseases by category (D+E); `eu_ah` is set from it, as 9.1 pairs the two texts.
- Manual 9.1 (`schedule_group`, tetrahedral_baculovirosis, tilapia_lake_virus_infection): the Schedule has "Monodon baculovirus" and "Infection with Streptococus iniae in Tilapia" but no entry for Baculovirus penaei or tilapia lake virus, so neither is on the Schedule (an entry is not carried over by agent group, 6.1). Theileriosis is printed twice (b item 13, c item 12), group b+c.
- Manual 9.4 (endemicity): (a) the Jan-Jun-2026 and Jul-Dec-2026 WAHIS semesters hold only 3 rows each, none for these diseases, so I took Jul-Dec-2025 as the latest report. (b) For tilapia_lake_virus_infection, the latest report is "No information" after Present in earlier semesters; I read that as not endemic (sporadic). (c) For trichomonosis, WAHIS says "No information" in every semester, which I read as no status, so peer-reviewed reports decide; the registered PubMed search returned 0 records, so exotic. (d) For tick_borne_encephalitis, PubMed records are about Kyasanur Forest disease (a separate disease_id) or laboratory work; none is a locally acquired TBE case. (e) Trichinellosis human leg: one 2021 report (11 cases, clinic in North India); the 2024 pig study only mentions "recent outbreaks in humans" in its background and the 2026 serosurvey is not a case report, so neither was counted.
- Manual 9.5 (host_stratum): tetanus is an environmental (spore) infection, which fits none of domestic, both or wildlife_vector_only as defined; not_classified. For tilapia_lake_virus_infection the manual does not say whether farmed fish count as "domestic animal species" and the WOAH page is empty; not_classified. tick_borne_encephalitis wildlife_vector_only rests only on the WOAH page wording "disease in wildlife", a weak basis. toxoplasmosis domestic rests on peer-reviewed Indian pig studies (PMID 38377066); wild felids and rodents are infected (PMIDs 31274177, 38114841) but not shown to be needed to maintain the agent.
- Manual 9.3 Taylor lookup: for tetanus, I took the agent from the disease epithet (Clostridium tetani); Taylor 2001 records it zoonotic=yes.

## Batch b29

# Notes, batch b29, pass2

## Disease names without a synonym row
none

## Registered governing sources not available to you, and cells made unlocated
none (stage B writes universe files only; no facts or ratings).

## Sources whose absence made universe cells not_classified
- tuberculosis_other_than_m_bovis: woah_disease_pages / woah_terrestrial_manual have no capture for this id (the WOAH mammalian tuberculosis page and chapter are captured for tuberculosis and may not be cited for another disease), so zoonotic_ref, endemicity, host_stratum, in_scope and exclusion_reason are not_classified.
- endemicity and host_stratum are not_classified for the eight other diseases except trypanosomosis, tuberculosis and tularemia: they are not zoonotic by 9.3 (or a syndrome) and are out of scope under 9.2 whatever endemicity is, so I did not code them.

## Cases where a manual rule did not settle a value
- undiagnosed_haemorrhagic_fevers: named only inside the "Unusual Syndromes NOT Captured Above (Undiagnosed haemorrhagic fevers)" slot of the ToT 2020 list (idsp_tot_manual_2020 p41), an example, not an entry (6.1, R12); on_idsp_p/l = no. Coded in_scope=no, syndrome_or_slot (9.2). Manual 9.3 does not say how to code zoonotic_ref for a syndrome; I wrote woah=no_page;taylor=no.
- tuberculosis (human) vs "Infection with Mycobacterium tuberculosis complex" (WOAH/USDA/EU 2018/1882 lists): the synonym table maps that name to bovine_tuberculosis, so it is not counted as a listing of tuberculosis; flags are eu_hum;us_nndss only. Likewise "Mycobacterium tuberculosis complex" on the Schedule maps to bovine_tuberculosis, so on_animal_schedule=no for tuberculosis.
- trivittatus_virus_disease: named only in footnote 3 (arboviral diseases) of cdc_nndss_nnc_2026 p7; counted as us_nndss per the synonym table.
- turbot_reddish_body_iridovirus_infection: named only inside the Megalocytivirus pagrus 1 entry of usda_nlrad_2026 p5 (us_nlrad); WOAH Aquatic Code lists Megalocytivirus pagrus 1 without naming TRBIV, so woah is not flagged.
- undiagnosed_haemorrhagic_fevers is not matched to IHR Annex 2 "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" or the US/EU viral haemorrhagic fever entries; benchmark_flags = none.
- turkey_rhinotracheitis: USDA 2026 note says it was renamed Avian metapneumovirus and moved to Monitored; the entry is still on the list, so us_nlrad is flagged.
- WOAH disease pages for trypanosomosis and turkey rhinotracheitis are empty stubs (DEV-11); Manual chapters decided woah. tularemia endemicity exotic: WAHIS "No information" in all reports and no locally acquired case in PubMed (9.4).

## Batch b30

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

## Batch b31

# Notes, batch b31 (pass2)

## Disease names without a synonym row
none

## Registered governing sources not available to me, and cells made unlocated
none (universe only; no facts or ratings were coded in this task). ihip_casedef_manual is registered but has no text folder; the lists were read from the 2024 P and L sets as manual 9.1 says.

## Universe cells that are not_classified, and the missing source
host_stratum is not_classified for white_spot_disease, white_tail_disease, xenohaliotis_californiensis_infection, yellowhead_disease, yellow_fever, yersiniosis, zika_virus_disease: the WOAH disease pages are empty or give no host section, no WOAH Terrestrial Manual chapter is registered for them, and no peer-reviewed review on host role was read for them (manual 9.5). All other cells were classified.

## Cases where a manual rule did not settle a value
- 9.3 / DEV-11, yellow_fever and yersiniosis: the WOAH pages say only that the disease is a non WOAH-listed wildlife voluntary report and carry a technical disease card; they give no description of the disease but are not the exact stub of the DEV-11 parenthesis (menus, name and the heading Links to Code and Manual only). I applied the operative words "gives no description of the disease" and coded woah=no_page, taylor=yes (Taylor: Yellow fever virus, Yersinia enterocolitica). If the pages count as pages, woah=no, the primary rule gives not zoonotic, and in_scope for yellow_fever would be no (not_zoonotic) and yersiniosis unchanged (excluded).
- 9.4, white_tail_disease: WAHIS gives Suspected (Jan-Jun-2018 to Jul-Dec-2023, some semesters) and Absent (2025) but never Present. 9.4 defines sporadic as presence or immediate notification, and exotic as absent, never reported or last occurrence before 2016; Suspected-only is not named. I coded exotic. The disease is not zoonotic, so in_scope is unaffected.
- 9.4, yersiniosis and yellow_fever: no WAHIS row; the PubMed India record held no report of locally acquired cases; coded exotic from that absence. For yersiniosis this makes it benchmark_only_exotic.
- 9.4, west_nile_fever: WAHIS "No information" was treated as no status, so the animal leg was not used; the human leg alone gives endemic.
- 9.4 "3 different calendar years": counted by publication year of reports; also met by case years for west_nile_fever and zika_virus_disease.
- Yellow fever and Zika have no WOAH page text (WOAH index has no Zika page), so zoonotic status rests on Taylor 2001 (taylor_2001__pathogen_database_bold, zoonotic=yes).
- benchmark_flags: the CDC list (cdc_nndss_nnc_2026 p007) names West Nile virus and Western equine encephalitis virus disease only inside footnote 3 (arboviral diseases); counted as listed (us_nndss). eu_ah for white_tail_disease and xenohaliotis_californiensis_infection is absent from 2016/429 and 2018/1882; eu_zoo for yersiniosis is Annex I list B.
