# Stage B universe, batch b03, pass1: notes

## Disease names without a synonym row

none. Every name used to code these ten rows maps through data/disease_synonyms.csv. Names met that map to other
disease_ids and were therefore not counted for this batch: "Bovine babesiosis" (Schedule (b)2, WOAH ch. 1.3, USDA
NLRAD, WAHIS; id bovine_babesiosis), "Equine piroplasmosis* (babesiosis, ...)" (USDA NLRAD; id equine_piroplasmosis),
"ILI (Influenza Like Illness)" (2024 P form; id ili, kept apart from ari_ili by manual 8.3), "Influenza" (2024 L form;
id influenza) and "influenza virus" (Directive 2003/99/EC Annex I; id influenza), both kept apart from avian_influenza
by manual 8.3. The WOAH index title "Babesiosis (new or unusual occurrences)" (woah_disease_pages__index p001, index
page 2) was taken as a page for babesiosis by its name (see below).

## Registered governing sources not available to me, and cells this left unlocated

none. Every list source the list columns need was among my folders: tiwari_2025_priority_zoonoses (OCR text),
idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 (Schedule substituted by serial 65(O), Gazette
pp. 140-144) and indiacode_pcicda_2009_as_on_2026_07_01. ihip_casedef_manual has no separate text (register: the
2024 P and L sets are the current IHIP lists). No section-38 notification is registered. All seven benchmark lists of
manual 9.1 were among my folders (woah_tahc_ch1_3, woah_aahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429 with
eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026), so no benchmark_flags cell
is not_classified.

## Sources whose absence made universe cells not_classified

- babesiosis zoonotic_ref: the WOAH animal-diseases index lists a WOAH disease page "Babesiosis (new or unusual
  occurrences)" (woah_disease_pages__index p001, index page 2), but no capture of that page is among my folders, so
  manual 9.3 (woah=yes/no, or no_page under DEV-11 if it is an empty stub) cannot be applied. Taylor 2001 records
  Babesia bovis, B. divergens, B. gibsoni and B. microti as zoonotic (taylor_2001__pathogen_database_bold p006), which
  would give taylor=yes, but the cell is one value and its woah part is undecided.
- babesiosis host_stratum: the same WOAH page comes first in the 9.5 source order and is not available; no
  peer-reviewed review among my folders states the host role in India (the PubMed capture holds abstracts only).
- babesiosis in_scope and exclusion_reason: 9.2 needs the zoonotic status. Babesiosis is on no Indian list (on_priority,
  on_idsp_p, on_idsp_l, on_animal_schedule all no), is listed by one benchmark (us_nndss) and is sporadic, so it enters
  the universe as a benchmark-only zoonosis if it is zoonotic and is otherwise out (not_zoonotic); that cannot be
  decided while zoonotic_ref is not_classified.
- ari_ili endemicity: no PubMed capture and no official surveillance report for ARI/ILI is among my folders, and WAHIS
  has no row for it.
- ari_ili host_stratum: no WOAH page or chapter (woah_disease_pages__index, woah_terrestrial_manual__contents) and no
  peer-reviewed review among my folders.
- argulus_infestation host_stratum: no WOAH page or chapter for Argulus (index and contents), and no peer-reviewed
  review among my folders (the PubMed capture holds three reports, no review). In addition 9.5 does not settle an
  aquatic host: its "domestic animal species" are "livestock, poultry, companion or working animal", and the reports
  concern cultured carps and goldfish.

## Cases where a manual rule did not settle a value (or settled it only on one reading)

1. Manual 9.4, "peer-reviewed reports of locally acquired animal cases in at least 3 different calendar years of the
   window": the rule does not say whether the calendar year is the year of the report (PubMed publication year, the
   unit of the per-year capture) or the year in which the cases occurred. I counted the publication year of each
   report of locally acquired cases in India, and did not count a report whose cases are stated to predate the
   window. Affected cells:
   - avian_mycoplasmosis_m_gallisepticum and avian_mycoplasmosis_m_synoviae endemicity = sporadic (reports in 2021
     and 2022). PMID 36185537 (2022) tested farm samples collected from 2017 to 2021; a case-year reading gives 5
     calendar years and endemic.
   - argulus_infestation endemicity = sporadic (reports in 2016 and 2022). PMID 30187735 (2017) reports Argulus
     striatus in fish sampled in 2008-2009; a pure publication-year reading would count 2017 and give endemic.
2. Manual 9.4, WAHIS "No information": the rule says WAHIS decides the animal leg when it "gives a status". I read
   "No information" (every semester for M. gallisepticum and M. synoviae) as no status, so peer-reviewed reports
   decided the animal leg; reading it as a status would give exotic for both.
3. Manual 9.4, WAHIS "Absent" against Indian reports (settled by the rule, recorded for the author): WAHIS reports
   avian infectious bronchitis, avian infectious laryngotracheitis and avian chlamydiosis "Disease absent" (domestic)
   and Aujeszky's disease "Disease never reported" in every semester 2015-2025, so the animal leg is exotic although
   the PubMed captures hold Indian poultry reports (for example PMID 35716265, ILT outbreaks in Tamil Nadu 2019-2020;
   PMID 38185717, IBV field outbreaks in North East India). Endemicity is exotic for IB, ILT and Aujeszky's disease,
   and sporadic for avian chlamydiosis only through the human leg (PMID 39563134).
4. Manual 9.3 applied to a syndrome (ari_ili): 9.3 is written for a disease or agent. I applied it literally: no WOAH
   page or chapter (woah=no_page) and no entry in the Taylor 2001 agent table (taylor=no). The in_scope decision does
   not depend on it: ARI/ILI is a syndrome entry (idsp_tot_manual_2020 p041, item 13; manual 6.1 and 8.3), so
   exclusion_reason = syndrome_or_slot under 9.2.
5. Manual 9.3 and DEV-11 (avian_mycoplasmosis_m_synoviae): the WOAH disease page gives no description of the disease
   (menus, the title, "Links to Code and Manual" and a link to Terrestrial Manual chapter 3.3.5). DEV-11 describes an
   empty stub as one with no chapter link, so the page is not literally a DEV-11 stub, but it makes no statement on
   humans. The cell does not depend on it: chapter 3.3.5 (woah_terrestrial_manual__avian_mycoplasmosis_m_synoviae p002)
   states that there have been no reports of MG or MS infection in humans, so woah=no.
6. Manual 9.3, taylor=not_checked: I consulted Taylor 2001 wherever woah was not yes (S1(b) needs it then) and wrote
   not_checked where woah=yes (avian_chlamydiosis, avian_influenza), where both S1 readings already give zoonotic.
7. Manual 9.5, "in India" (aujeszkys_disease, avian_chlamydiosis host_stratum = both): the WOAH chapters name wild
   boars (Aujeszky's disease) and wild fowl / about 465 avian species (avian chlamydiosis) as hosts without saying
   whether a wildlife cycle maintains the agent in India; I applied the WOAH chapter, first in the 9.5 source order,
   as written.
8. Manual 9.1 benchmark flags of avian_influenza: ihr from IHR Annex 2 "Human influenza caused by a new subtype"
   (who_ihr_2005_consolidated p047, OCR text only), eu_hum from Decision (EU) 2018/945 "Influenza A/H5N1", us_nndss
   from "Novel influenza A virus infection"; each name is mapped to avian_influenza by its own synonym row. eu_zoo not
   flagged: Directive 2003/99/EC Annex I names "influenza virus", which maps to influenza.
