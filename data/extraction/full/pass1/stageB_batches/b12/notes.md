# Stage B universe, batch b12 (pass1): notes

## Disease names without a synonym row

No row was written for any name outside the batch. Printed names of batch diseases that were met in reference
captures and have no exact row in data/disease_synonyms.csv (they were used only as the evidence named in
universe_sources.csv, under the WOAH name the synonym table already holds in another word order):

- WAHIS India export (wahis_animal_reports__india_six_monthly_2016_2026): "Equine arteritis virus (Inf. with)";
  "Equine influenza virus (Inf. with)"; "Theileria equi and Babesia caballi (Inf. with) (Equine piroplasmosis)";
  "Equid herpesvirus-1 (Inf. with) (Equine rhinopneumonitis) (2014-)"; "Melissococcus plutonius (Inf. of honey
  bees with) (European foulbrood)"; "Foot and mouth disease virus (Inf. with)".
- WOAH disease page title (woah_disease_pages__equine_rhinopneumonitis): "Equine viral rhinopneumonitis (caused by
  EHV-1)".
- Taylor 2001 pathogen database (agent name): "Foot and mouth disease virus".
- idsp_tot_manual_2020 p229 (tally sheet): "Fever of unknown origin (PUO)" (the synonym row has "Fever of Unknown
  Origin (PUO)", capitals differ only).

## Registered governing sources not available, and cells made unlocated

- ihip_casedef_manual: registered, no text folder. Its register row says it is resolved to the 2024 P and L sets
  (idsp_pform_casedef_2024, idsp_lform_casedef_2024), which were read; no cell depends on it.
- No NADRS / Bharat Pashudhan list and no section-38 notification is registered, so on_animal_schedule rests on the
  Schedule substituted by Act 8 of 2026, serial 65(O) (jan_vishwas_act_2026 pp. 140-144) alone.
- Stage B has no facts or ratings, so no dimension cell was made unlocated.

## Sources whose absence made universe cells not_classified

- endemicity, fever_of_unknown_origin and foodborne_disease_outbreaks: no PubMed capture
  (pubmed_india_2016_2026__<disease>) and no official Indian surveillance report naming the condition is among my
  folders (idsp_outbreak_archive__weekly_outbreaks_index is a list of weekly report links with no disease content);
  neither is a WAHIS disease. Manual 9.4 human leg cannot be applied.
- host_stratum, fever_of_unknown_origin and foodborne_disease_outbreaks: no WOAH page or Manual chapter and no
  peer-reviewed review among my folders (manual 9.5 source order).
- host_stratum, flavobacterium_columnare_infection: no WOAH disease page or Terrestrial Manual chapter (the WOAH
  Aquatic Manual is not registered) and the PubMed capture holds no review (PMID 42836895 is a primary study);
  manual 9.5.
- host_stratum, european_foulbrood: the WOAH Manual chapter is available, but see the next section: manual 9.5 does
  not settle whether honey bees are a "domestic animal species (livestock, poultry, companion or working animal)",
  so the cell is not_classified rather than a guess.

## Cases where a manual rule did not settle a value (judgement recorded)

1. equine_influenza, zoonotic_ref woah=yes (manual 9.3: "`woah=yes` if a WOAH Terrestrial Manual chapter or WOAH
   disease page states that the disease or its agent is zoonotic or infects humans; `woah=no` if such a chapter or
   page exists and states that it is not zoonotic or makes no statement that humans are infected"). Chapter 3.6.6
   p1 says "serological evidence of infection has been described primarily in individuals with an occupational
   exposure to the virus" (a statement that humans are infected), but also "has not been shown to cause disease in
   humans" and (p2) "there is currently little evidence of zoonotic infection of people". I coded yes because the
   chapter states human infection and does not state that the disease is not zoonotic; woah=no is the alternative
   reading. This decides in_scope (yes) for equine_influenza. Taylor was not consulted (WOAH decided).
2. foot_and_mouth_disease, zoonotic_ref woah=no (manual 9.3 as above). The WOAH page says "FMD is not readily
   transmissible to humans and is not a public health risk" and the Manual chapter "FMD is considered a negligible
   zoonotic risk". Neither states that the disease is zoonotic or that humans are infected, so woah=no; Taylor 2001
   records FMD virus as zoonotic (taylor=yes), so FMD is zoonotic only under S1 (b) and is out of scope
   (not_zoonotic) in the primary rule. woah=yes is the alternative reading of "negligible zoonotic risk".
3. endemicity, WAHIS "latest six-monthly report available at the cut-off" (manual 9.4). The India export has
   Jan-Jun-2026 and Jul-Dec-2026 rows only for avian influenza; no batch disease has a row after Jul-Dec-2025. I
   took the latest semester in which WAHIS gives India a status for the disease (Jul-Dec-2025) as the latest
   report. If the 2026 semesters were read as the latest report, equine_influenza, equine_piroplasmosis and
   foot_and_mouth_disease would be sporadic, not endemic.
4. endemicity, european_foulbrood: WAHIS gives "No information" in every semester; I read that as no WAHIS status
   (manual 9.4: "only if it gives none, peer-reviewed reports ... decide it"). The one PubMed record (PMID 42861007,
   a 2026 review of brood diseases of Apis cerana indica in India) is captured as an abstract only and the abstract
   reports no case of European foulbrood, so no report = exotic. The full text was not available to me.
5. endemicity, flavobacterium_columnare_infection: sporadic from one report of locally acquired fish cases (PMID
   42836895, 2026); I did not count PMID 35859219 (2022, sequence detection in the gut microbiome of river fish) as a
   report of cases. Counting it would still give 2 calendar years, so sporadic either way.
6. host_stratum (manual 9.5): the definitions of `domestic` ("no wildlife or vector cycle is needed") and `both` ("a
   wildlife or vector cycle also maintains the agent") overlap when domestic animals maintain the agent and a
   wildlife cycle also exists. foot_and_mouth_disease coded `both` because WOAH states that African buffalo carry
   and maintain FMD virus; WOAH does not say whether that cycle exists in India (the 9.5 question is "in India").
   equine_piroplasmosis coded `both` (tick vector cycle stated). equine_infectious_anaemia coded `domestic`: WOAH
   names biting flies as mechanical vectors only, which I did not read as a vector maintenance cycle.
7. fever_of_unknown_origin and foodborne_disease_outbreaks, exclusion_reason (manual 9.2). Both fail the zoonosis
   test (woah=no_page; taylor=no, as neither is an agent in the Taylor database). fever_of_unknown_origin is a
   fever syndrome (manual 6.1 names fever syndromes) and appears only as an entry of the P-form tally sheet and
   weekly Form P appendices of idsp_tot_manual_2020 (pp. 227, 229), not on the current 2024 P or L lists or the
   ToT P/L lists of pp. 40-41: coded `syndrome_or_slot`. foodborne_disease_outbreaks is listed only by the CDC
   benchmark (cdc_nndss_nnc_2026 p4) and by no Indian instrument: coded `not_zoonotic`. The manual does not rank
   the two reasons when both could apply; `syndrome_or_slot` is the alternative for foodborne_disease_outbreaks.
8. benchmark_flags, foodborne_disease_outbreaks: Directive 2003/99/EC deals with food-borne outbreaks in its
   Chapter IV (eu_dir_2003_99 p5) but its Annex I (p8) does not list them, so no `eu_zoo` flag (manual 9.1 names
   Annex I). equine_influenza: the human "Influenza"/"influenza virus" entries of eu_dec_2018_945 and eu_dir_2003_99
   are not listings of equine_influenza (manual 8.3 keep-apart).
9. The WOAH index lists a second equine influenza page (equine-influenza-2) that is not captured; the captured page
   is the wildlife card. The Manual chapter decided zoonotic_ref, so no cell depended on it.
