# Stage B universe, pass1, batch b22: notes

## Disease names without a synonym row

- "Sheep and goat plague" (Regulation (EU) 2016/429, Annex II, eu_reg_2016_429 p174). It has no row in
  data/disease_synonyms.csv, so no row was written for it and it was not mapped to any disease_id. It did not
  change the b22 cells: the eu_ah flag of peste_des_petits_ruminants comes from the mapped entry "Infection with
  peste des petits ruminants virus" in Implementing Regulation (EU) 2018/1882 (eu_reg_2018_1882 p5).

## Registered governing sources not available, and the cells this made unlocated

none (stage B writes no facts or ratings; every list source the universe cells need was available: tiwari_2025,
idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026, and the seven benchmark list texts).
No section-38 notification is registered, so on_animal_schedule was read from the Schedule substituted by Act 8
of 2026, serial 65(O) (jan_vishwas_act_2026 pp140-144) alone.

## Sources whose absence made universe cells not_classified

- pesticide_related_illness and pneumonia, endemicity: no pubmed_india_2016_2026 capture folder for these two
  diseases is among the text folders, and no other registered reference source (WAHIS, IDSP outbreak archive)
  reports them, so neither leg of manual 9.4 could be read.
- host_stratum (manual 9.5) is not_classified for 8 of the 10 diseases, because no source in the 9.5 source
  order states the host relation:
  - perkinsus_marinus_infection, perkinsus_olseni_infection: the WOAH disease pages have no host or
    epidemiology text (only links to the Aquatic Code and Manual chapters, whose texts are not among the
    folders as reference sources), and no peer-reviewed review is among the captured PubMed records.
  - pigeon_fever: no WOAH page or Terrestrial Manual chapter; the captured PubMed records are primary studies
    (PMIDs 34028337, 39337862, 41553525), not reviews.
  - pertussis, poliomyelitis, perinatal_hepatitis_c, pesticide_related_illness, pneumonia: no WOAH page or
    chapter and no review stating any animal host; in addition the three 9.5 codes (domestic, both,
    wildlife_vector_only) all describe an agent with an animal or vector host, and none fits an agent with no
    animal host or a non-infectious condition (see the next section).

## Cases where a manual rule did not settle a value

1. Manual 9.5 ("Decision question: in India, does a domestic animal species ... act as a maintenance or
   amplifying host of the agent ...? domestic / both / wildlife_vector_only"): the codes have no value for an
   agent without an animal host (pertussis, poliomyelitis, perinatal_hepatitis_c) or for a non-infectious
   condition or syndrome (pesticide_related_illness, pneumonia). Written not_classified, not guessed.
2. Manual 9.3 ("taylor=no if recorded as not zoonotic or absent"; the rule speaks of "the agent"):
   pesticide_related_illness (non-infectious) and pneumonia (a syndrome with many agents) have no single agent.
   Coded literally as absent from the Taylor 2001 database, taylor=no. The author may prefer a different
   treatment; pneumonia is out of scope as syndrome_or_slot in any case (manual 6.1, 9.2), and
   pesticide_related_illness as not_zoonotic.
3. Manual 9.3 and DEV-11 (a WOAH page counts as no page only when it gives "only the site's menus, the disease
   name and the heading 'Links to Code and Manual' with no chapter link"): the Perkinsus marinus and Perkinsus
   olseni pages give no description of the disease but DO link to Aquatic Code and Aquatic Manual chapters, so
   they are not empty stubs under DEV-11 as worded. They were counted as pages that make no statement that
   humans are infected (woah=no); Taylor was consulted for S1 (agent absent, taylor=no).
4. Manual 9.3 ("woah=yes if a WOAH Terrestrial Manual chapter or WOAH disease page states that the disease or
   its agent is zoonotic or infects humans"): the WOAH page for plague (Yersiniosis pestis) states only that
   the voluntary wildlife report shares "information about possible threats to animal and public health"; it
   does not state that the disease or Y. pestis infects humans. Coded literally woah=no; Taylor records Yersinia
   pestis as zoonotic (taylor=yes). Under the 9.3 primary rule (zoonotic if woah=yes, or woah=no_page and
   taylor=yes) plague is therefore NOT zoonotic, and 9.2 gives in_scope=no, not_zoonotic, although plague is
   on the priority list and on the 2024 P and L lists. S1(b) (broad) would count it as zoonotic. Flagged for
   the author: the linked WOAH "Technical disease card" is not captured, and the result follows only from the
   generic page text.
5. Manual 9.4 animal leg ("present in India ... in the latest six-monthly report available at the cut-off"):
   the WAHIS export has 2026 semesters only for HPAI rows; for every b22 disease the latest semester with a
   row is Jul-Dec-2025, which was read as the latest report. For perkinsus_olseni_infection that report says
   "No information" (domestic and wild) although earlier reports show it present (e.g. Jan-Jun-2025), so the
   endemic test was not met and the leg is sporadic. If the author reads "latest report" as the latest report
   that gives a status for the disease, the class would be endemic.
6. Manual 9.4 human leg ("reports ... of locally acquired human cases in India"): for poliomyelitis the only
   locally acquired human infections reported in the window are vaccine-derived (VDPV3 excretion, 2017; iVDPV1,
   2023; iVDPV1 with spillover to a household contact, 2024). The synonym table maps the CDC entry "Poliovirus
   infection, nonparalytic" to poliomyelitis, so poliovirus infection was counted; three calendar years give
   endemic. No wild poliovirus case is reported. The author may decide that vaccine-derived excretion is not a
   "case" for 9.4; the class would then be exotic.
7. Manual 9.4 for pigeon_fever: the only Indian report is Corynebacterium pseudotuberculosis isolated from
   caseous lymphadenitis in small ruminants in Tamil Nadu (PMID 41553525, 2026). The US NLRAD entry names the
   disease by its agent ("Pigeon fever (Corynebacterium pseudotuberculosis, ulcerative lymphangitis)"), so this
   was counted as a locally acquired animal case: sporadic, and pigeon_fever enters the universe as a
   benchmark-only zoonosis (9.2). If the author limits pigeon fever to the equine form (biovar equi), there is
   no Indian report and the class would be exotic (benchmark_only_exotic).
8. Manual 9.4 for perinatal_hepatitis_c: exotic was coded because none of the 11 captured PubMed records
   reports a perinatally infected infant in India (they report antenatal maternal HCV prevalence; PMID 37908870
   found no infected infant). This rests on the captured search only.
9. Manual 9.2 for pneumonia: it is both a syndrome entry (ToT 2020 list, idsp_tot_manual_2020 p41 "SARI
   (including pneumonia)" and p229 "16. Pneumonia") and coded not zoonotic; the more specific reason
   syndrome_or_slot was written.
10. Manual 9.1 benchmark_flags for perinatal_hepatitis_c: Decision (EU) 2018/945 lists "Hepatitis C", which the
    synonym table maps to hepatitis_c, not to perinatal_hepatitis_c, so eu_hum was not flagged; only the CDC
    entry "Hepatitis C, perinatal infection" (us_nndss) names this disease_id.
