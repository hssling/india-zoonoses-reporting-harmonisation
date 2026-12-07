# Notes: universe stage B, batch b05 (pass1)

## Disease names without a synonym row

Printed names met that are not mapped to any batch disease by `data/disease_synonyms.csv`, so no listing was taken
from them for this batch:
- "Transmissible spongiform encephalopathies (TSE)" (eu_reg_2016_429 p174, Annex II): a group name; not taken as a
  listing of bovine_spongiform_encephalopathy (see the rule cases below).
- "Campylobacteriosis" (eu_reg_2016_429 p174; eu_dir_2003_99 p008 "campylobacteriosis and agents thereof";
  cdc_nndss_nnc_2026 p004): not mapped to bovine_genital_campylobacteriosis.
- "Babesiosis" (cdc_nndss_nnc_2026 p003, human babesiosis): not mapped to bovine_babesiosis.
- "Tuberculosis" (eu_dec_2018_945 p005; cdc_nndss_nnc_2026 p007) and "tuberculosis other than in point A"
  (eu_dir_2003_99 p008): not mapped to bovine_tuberculosis (manual 8.3: a human tuberculosis listing counts only if it
  names Mycobacterium bovis or zoonotic tuberculosis).
- "Creutzfeldt-Jakob disease" (eu_dec_2018_945 p004): not mapped to bovine_spongiform_encephalopathy.
- "Viral haemorrhagic fevers (VHF)" (eu_dec_2018_945 p005; IHR Annex 2 "Viral haemorrhagic fevers (Ebola, Lassa,
  Marburg)", who_ihr_2005_consolidated p047): neither names the Brazilian (Sabia) fever; not mapped.
- "Rabbit haemorrhagic disease" (woah_tahc_ch1_3; WOAH disease-page index; Terrestrial Manual 3.7.2): not mapped to
  calicivirus_infection.
- Taylor 2001 entries "Sabio virus" (mapped, see below) and "Norwalk virus" (not mapped).

## Registered governing sources not available to me, and the cells this made unlocated

- `ihip_casedef_manual` (human, rank 2) and `idsp_pform_casedef_2024_v20240627` (human) are registered but their
  folders were not supplied. Per manual 9.1, `on_idsp_p` / `on_idsp_l` were read from `idsp_pform_casedef_2024` and
  `idsp_lform_casedef_2024`; if `ihip_casedef_manual` proves to be a later version of the lists, those two columns
  must be re-read. No universe cell was left unlocated for this reason.
- No section-38 notification is registered; `on_animal_schedule` and `schedule_group` come from the Schedule
  substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp140-144).
- WOAH disease pages for bovine babesiosis, bovine genital campylobacteriosis, bovine spongiform encephalopathy and
  bovine viral diarrhoea are listed in the WOAH index (woah_disease_pages__index p001) but were not among my
  folders; `zoonotic_ref` for those diseases was coded from the Terrestrial Manual chapters, which were available.

## Sources whose absence made universe cells not_classified

- host_stratum of brazilian_haemorrhagic_fever, calicivirus_infection, california_encephalitis_virus_disease and
  bovine_mycoplasmosis: no WOAH Manual chapter or disease page exists for them (index and contents), and no
  peer-reviewed review addressing their hosts in India was among my folders (the PubMed captures for Brazilian and
  California have 0 records; the calicivirus and mycoplasmosis records do not answer the 9.5 question).
- zoonotic_ref, in_scope and exclusion_reason of bovine_mycoplasmosis: see the rule cases below (not a missing
  source; the agent is not identified by any text).

## Cases where a manual rule did not settle a value

1. bovine_mycoplasmosis, zoonotic_ref = not_classified (manual 9.3; manual preamble "record the value as not
   determinable"). No WOAH page or chapter exists (only avian mycoplasmosis and CBPP), so woah=no_page; the Taylor
   fallback needs the agent, but the Schedule entry is just "Mycoplasmosis" under (b) Bovine diseases
   (jan_vishwas_act_2026 p141) and no registered text names its agent. Taylor records five Mycoplasma species, one
   zoonotic (M. fermentans), none stated to be the bovine agent. The cell is therefore not coded; in_scope and
   exclusion_reason follow as not_classified (prompt: "If 9.2 cannot be decided from them").
2. bovine_mycoplasmosis, endemicity = sporadic: coded from PMID 38032521 (hemoplasma Mycoplasma spp. PCR-positive in
   cattle, Tamil Nadu, 2024), reading "Mycoplasmosis" in the Bovine group as Mycoplasma infection of cattle. If the
   Schedule entry is meant as a particular agent, this report may not count, and the value would be exotic.
3. bovine_genital_campylobacteriosis, woah=no (manual 9.3 "states that the disease or its agent is zoonotic or
   infects humans"). The Manual chapter (p001) names the causal agent as C. fetus subsp. venerealis; it says only
   that C. fetus subsp. fetus "is occasionally diagnosed as an opportunistic pathogen in humans" (p002), while also
   describing Cff infections of cattle in the chapter summary. I read "its agent" as the stated causal agent (Cfv),
   giving woah=no and not_zoonotic. If Cff counts as an agent of BGC, the value is woah=yes and the disease is in
   scope (it is on the Schedule, group b).
4. bovine_babesiosis, woah=yes: the chapter's only statement is in the vaccine precautions (p015): B. bovis and
   B. bigemina vaccines "are not infective for humans. However, cases of B. divergens have been reported in
   splenectomised individuals." B. divergens is named as an agent of bovine babesiosis (p001). Read as a statement
   that an agent infects humans.
5. bovine_genital_campylobacteriosis, endemicity = exotic: WAHIS gives the status "Disease absent" in every semester
   2016-2025, so under manual 9.4 ("WAHIS alone decides this leg") the peer-reviewed report of Cfv isolated from
   Indian cattle (PMID 32867004, 2020) is not used. Recorded because the two sources conflict.
6. brazilian_haemorrhagic_fever, taylor=yes: Taylor prints "Sabio virus" (taylor_2001__pathogen_database p008); the
   benchmark entry is "Sabia- associated (Brazilian)". Matched as a spelling variant of the same agent; if that is
   not accepted, taylor=no, the disease is not zoonotic, and exclusion_reason changes from benchmark_only_exotic to
   not_zoonotic (in_scope stays no either way).
7. calicivirus_infection, taylor=no: Taylor lists species only and has no entry named calicivirus; I did not assign a
   species entry to the family. Endemicity = endemic was coded from norovirus reports (PMIDs 27284939, 34383167,
   37573056, 39486387), relying on PMID 33684818's naming of noroviruses as Caliciviridae. Exclusion_reason
   not_zoonotic is used for a benchmark-only disease that is not zoonotic: manual 9.2 names that reason for Schedule
   or IDSP diseases, and none of the three reasons is written for this case.
8. bovine_spongiform_encephalopathy, eu_ah not flagged: Reg. (EU) 2016/429 Annex II (p174) lists only the group
   "Transmissible spongiform encephalopathies (TSE)", and Reg. (EU) 2018/1882 does not list BSE; a group name was not
   taken as naming the disease (by analogy with manual 6.1 on syndrome entries).
9. us_nndss flags for brazilian_haemorrhagic_fever and california_encephalitis_virus_disease: both are named in the
   footnotes that enumerate the conditions "Viral hemorrhagic fevers" and "Arboviral diseases" (cdc_nndss_nnc_2026
   p007). The footnotes are complete enumerations, not "e.g." examples, so they were taken as naming the diseases.
10. us_nlrad flags include the "Monitored Diseases: Terrestrial" list (usda_nlrad_2026 p004: bovine genital
   campylobacteriosis, bovine viral diarrhea) as well as the notifiable list (p002), both being parts of the NLRAD
   (NAHRS) reportable list (p001).
11. host_stratum (manual 9.5 asks "in India"): the WOAH chapters and pages used for bovine_babesiosis, bovine
   tuberculosis and brucellosis (both) and for BGC, BSE and BVD (domestic) describe host and vector or wildlife
   cycles in general, not in India. For BSE, which WAHIS shows was never reported in India, the stratum describes the
   agent's host as stated by WOAH. For brucellosis the wildlife reservoir is stated for B. suis bv. 2 in Europe
   (p003); if only Indian evidence counts, brucellosis and bovine tuberculosis would be domestic.
12. bovine_tuberculosis, endemicity: the human leg counts M. bovis reports (PMIDs 29110869, 30859795, 41818075) and
   an M. orygis report (37168873), M. orygis being stated there to be a member of the MTBC, which is the entry
   mapped to bovine_tuberculosis. PMID 40777939 (2024) found only M. bovis BCG and was not counted.
