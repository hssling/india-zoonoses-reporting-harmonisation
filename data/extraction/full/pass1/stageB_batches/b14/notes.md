# Stage B universe notes - pass1, batch b14

Diseases: hantavirus_pulmonary_syndrome, haplosporidium_nelsoni_infection, heartwater, hendra_virus_disease,
hepatitis_a, hepatitis_b, hepatitis_c.

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

- none. Every registered governing source this stage needs is among my text folders (ihip_casedef_manual is
  resolved in the register as the 2024 P/L sets; it has no text of its own). No facts or ratings are written in this
  stage, so no dimension cell was made unlocated.
- What idsp_tot_manual_2020 shows for manual 9.2 (ii) (read after a coordinator correction; my first version of this
  file wrongly said the folder was not among mine): the ToT lists are on p40-41 (Presumptive surveillance list
  1-24; Lab surveillance list 1-23) and the core-condition groups on p39 ("Zoonotic diseases: Scrub Typhus,
  Anthrax, Kyasanur Forest Disease, Crimean Congo Haemorrhagic Fever and Leptospirosis"). Of my seven diseases only
  hepatitis_a is named: Lab surveillance entry "8. Hepatitis A" (p41) and the p39 "Water borne diseases" group (not
  the zoonotic group). The Presumptive list has only the syndrome "4. Acute Hepatitis" (p40), which is not a listing
  of hepatitis A, B or C (6.1, 8.3). Hantavirus pulmonary syndrome, Haplosporidium nelsoni infection, heartwater,
  Hendra virus disease, hepatitis B and hepatitis C are on neither ToT list nor in its zoonotic group. Result: no
  universe cell changes. hepatitis_a was already in scope through the 2024 L list; hendra_virus_disease stays
  in_scope = no, benchmark_only_exotic; the others fail 9.2 on the zoonosis test whatever the lists say.
- pcicda_act_2009 / pcicda_act_2009_gazette are among my folders but were not needed: the Schedule in force was
  read from jan_vishwas_act_2026 (pp. 140-144) and checked against indiacode_pcicda_2009_as_on_2026_07_01
  (pp. 18-22) (DEV-9). No section-38 notification is registered.

## Sources whose absence made universe cells not_classified

- host_stratum of haplosporidium_nelsoni_infection, hepatitis_a, hepatitis_b and hepatitis_c: manual 9.5 takes the
  stratum from a WOAH Terrestrial Manual chapter or WOAH disease page, then a peer-reviewed review. WOAH has no page
  or chapter for these diseases (woah_disease_pages__index, woah_terrestrial_manual__contents), and no record in
  their PubMed captures (pubmed_india_2016_2026__<disease_id>; 0 records for Haplosporidium nelsoni) states the
  host range of the agent. No source among my folders answers the 9.5 question, so the cells are not_classified.
  For hepatitis_a (in scope) this cell matters for rule G2.

## Cases where a manual rule did not settle a value cleanly (reported, not settled silently)

1. hantavirus_pulmonary_syndrome, zoonotic_ref woah=. Manual 9.3 with DEV-11: "A WOAH disease page whose text gives
   no description of the disease (only the site's menus, the disease name and the heading "Links to Code and
   Manual" with no chapter link) is not a page for this rule". The captured Hantavirosis page is not that stub (no
   "Links to Code and Manual" heading; it has a text paragraph), but its only text is a reporting-status statement
   ("Hantavirosis is a non WOAH-listed disease in wildlife reported by Members to WOAH, through the voluntary annual
   report."), with no description of the disease's hosts or human infection. Read literally, 9.3 gives woah=no
   ("such a chapter or page exists and ... makes no statement that humans are infected"), so under the primary rule
   HPS is not zoonotic and in_scope = no (not_zoonotic), although Taylor 2001 records its agents (Sin Nombre, Andes
   virus) as zoonotic. If the page were treated as no page, woah=no_page;taylor=yes would make HPS zoonotic; it is
   on no Indian list, so it would then be a benchmark-only zoonosis decided by endemicity (sporadic here, so in
   scope). Coded woah=no; flagged for the author.
2. heartwater, zoonotic_ref woah=. The WOAH page and Manual chapter 3.1.9 (p2) say E. ruminantium "has been strongly
   suspected in several cases of rapidly fatal encephalitis in humans", that isolation "is necessary before E.
   ruminantium can be considered an emerging pathogen in ... humans", and that "no other clinical human case
   associated with heartwater has been observed". Manual 9.3 does not say how a suspected but unconfirmed human
   infection is coded. I read it as no statement that humans are infected: woah=no; Taylor 2001 has no
   E. ruminantium entry (taylor=no); heartwater is therefore not zoonotic and out of scope (not_zoonotic) although
   it is on the Schedule ((a) 9).
3. hantavirus_pulmonary_syndrome, endemicity (human leg). Manual 9.4 counts reports of locally acquired human
   cases of the disease. Only PMID 27688634 (2016) reports a case labelled hantavirus pulmonary syndrome in India;
   PMID 29063892 (2017, hantavirus infection with pleural effusion and oliguria in a Mumbai child) and PMID 41437794
   (2026, anti-orthohantavirus IgM/IgG in febrile patients, Kochi) report hantavirus infection without naming HPS.
   Counted strictly for HPS the leg is sporadic (coded); counting any hantavirus infection would give 3 calendar
   years (2016, 2017, 2026) and endemic. The manual does not say whether reports of the agent's infection count for
   a syndrome-named disease_id.
4. hantavirus_pulmonary_syndrome, host_stratum. 9.5 asks for a WOAH page or chapter, then a peer-reviewed review.
   The WOAH page only classes hantavirosis as a disease "in wildlife"; the host statement used (rodents and
   insectivores carry the virus; humans are infected from rodents) is from the background of an Indian case report
   (PMID 29063892), not a review; the one review in the capture (PMID 28681802) does not name hosts in its record.
   Coded wildlife_vector_only on that basis; flagged.
5. heartwater and hendra_virus_disease, host_stratum. 9.5 asks whether "in India" a domestic species is a host or
   source. Neither disease occurs in India (heartwater: WAHIS "Disease never reported" every semester 2016-2025;
   Hendra: no Indian report). The stratum was coded from WOAH's general host description (heartwater: domestic
   ruminant carriers plus Amblyomma ticks and wild reservoirs = both; Hendra: Pteropus bats as natural hosts and
   horses as the amplifier host infecting humans = both). The manual does not say how "in India" applies to an
   exotic disease.
6. hepatitis_b and hepatitis_c, exclusion_reason. 9.2 gives not_zoonotic for "Diseases on the Schedule or the IDSP
   lists that are not zoonotic"; these two are on no Indian list (benchmark-only: eu_hum, us_nndss) and are not
   zoonotic (woah=no_page, taylor=no). None of the three reasons is written for this case; not_zoonotic is the only
   one that fits (benchmark_only_exotic applies to zoonoses, and both are endemic). Same reasoning for
   hantavirus_pulmonary_syndrome (benchmark-only, us_nndss) and haplosporidium_nelsoni_infection (benchmark-only,
   us_nlrad).
7. haplosporidium_nelsoni_infection, benchmark_flags us_nlrad. The disease is printed under "Monitored Diseases:
   Aquatic", Mollusk (usda_nlrad_2026 p6), not under the notifiable diseases. The document is titled the
   "Reportable Diseases, Infections, and Infestations List" and its definitions (p1) cover both notifiable and
   monitored diseases, so I counted it as named on the NLRAD list. Manual 9.1 does not distinguish the two parts.
8. Endemicity, reading of "reports in at least 3 different calendar years": I used the publication year of each
   PubMed record (the capture's per-year search). Some cited reports describe cases from before the year of
   publication (for example PMID 33062977, published 2020, blood donors 2012-2014); for each hepatitis disease at
   least three cited reports fall in different publication years, and further in-window reports exist in the
   captures.
9. hepatitis_a, zoonotic_ref taylor=yes. The Taylor 2001 PDF text layer has no bold marking; the zoonotic status
   (Hepatitis A virus = yes; Hepatitis B and C viruses = no) is read from the registered derived table
   taylor_2001__pathogen_database_bold (p7). Under the primary rule (woah=no_page, taylor=yes) hepatitis A is
   zoonotic and, being an own entry on the 2024 L-form list (idsp_lform_casedef_2024 p2, entry 5), in scope. The
   2024 P-form list has only the syndrome entry "Acute Viral Hepatitis" (p2, entry 6), which is not a listing of
   hepatitis A (6.1), so on_idsp_p = no.
