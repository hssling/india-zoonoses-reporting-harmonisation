# Stage B universe, pass1, batch b07 - notes

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

none. Every source a universe cell of this batch needs was among my folders: the 10-disease priority list
(tiwari_2025_priority_zoonoses), the 2024 P and L sets, the 2020 ToT manual lists, the Schedule substituted by
Act 8 of 2026 serial 65(O) (jan_vishwas_act_2026 pp140-144), the seven benchmark lists, the WOAH index and
Terrestrial Manual contents, the WOAH pages for chronic wasting disease and classical swine fever, the CSF Manual
chapter, Taylor 2001, the WAHIS India export and the PubMed India captures of all ten diseases. No section-38
notification is registered. idsp_pform_casedef_2024_v20240627 (not among my folders) is a superseded version-check
copy (register note, ruling R61) and governs nothing.

## Sources whose absence made universe cells not_classified

none. The not_classified cells below are not caused by a missing source; they are cases the manual does not settle
(next section).

## Cases where a manual rule did not settle a value

1. host_stratum = not_classified for chancroid, chandipura_virus_disease, chapare_haemorrhagic_fever, chickenpox,
   chlamydia_trachomatis_infection, cholera and coccidioidomycosis. Manual 9.5 takes the stratum from the WOAH
   chapter or page, then a peer-reviewed review. None of these diseases has a WOAH page or chapter, and no
   reference text among my folders says whether a domestic animal is a maintenance or amplifying host or a source
   of human infection. For chandipura_virus_disease the scoping review in the capture (PMID 43019368, 2026,
   pubmed_india_2016_2026__chandipura_virus_disease p003) states "Animal host species involved in natural
   transmission remain unknown". For cholera the captured reviews name environmental reservoirs (water,
   chironomids; PMIDs 33362241, 33264464), which fit none of the three 9.5 categories. For the human-only agents no
   text addresses animal hosts. The manual gives no code for "no animal host"; not_classified is written rather than
   a guess (manual section 1 preamble: do not improvise).

2. chandipura_virus_disease exclusion_reason = not_classified (in_scope = no). It is zoonotic under 9.3 (woah=no_page;
   taylor=yes). It is not an own entry on any Indian list: the ToT manual names it only as an example of the
   State-specific slot ("For e.g. Brucellosis/Chandipura virus disease", idsp_tot_manual_2020 p41, both lists; 6.1
   and 8.2: an example is not a listing), and it is absent from the 2024 P and L sets, the Schedule and the 10
   priority zoonoses. No benchmark lists it (benchmark_flags = none), so it is not a benchmark-only zoonosis either.
   It is endemic (9.4). Manual 9.2 therefore leaves it out of the universe, but none of the 9.1 exclusion codes
   (not_zoonotic, syndrome_or_slot, benchmark_only_exotic) describes "zoonotic, named only as a slot example, listed
   by no benchmark". Sensitivity S2 (examples counted as listed) would bring it in.

3. us_nndss flag for chapare_haemorrhagic_fever and chikungunya. In cdc_nndss_nnc_2026 these names are printed in
   footnotes that enumerate the conditions of the table entries "Viral hemorrhagic fevers" (footnote 2, "Chapare
   virus") and "Arboviral diseases" (footnote 3, "Chikungunya virus disease"), p7. The enumeration is exhaustive
   (not "e.g."), so I counted the disease as named by the list. Manual 9.1 says only "the benchmarks that list the
   disease"; the own-entry rule of 6.1 is written for the Indian lists. If the footnote names are not counted as
   listing, chapare_haemorrhagic_fever has benchmark_flags = none and chikungunya has eu_hum only (chikungunya's
   in_scope is unchanged, being on the P and L lists; chapare's is unchanged, being not zoonotic).

4. Group entries not counted as naming the disease: IHR Annex 2 "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)"
   (who_ihr_2005_consolidated p47, OCR) does not name Chapare, so chapare_haemorrhagic_fever has no ihr flag; Reg.
   (EU) 2016/429 Annex II "Transmissible spongiform encephalopathies (TSE)" (eu_reg_2016_429 p174) does not name
   chronic wasting disease, so it has no eu_ah flag; Directive 2003/99/EC Annex I "viruses transmitted by
   arthropods" and "vibriosis and agents thereof" (eu_dir_2003_99 p8) do not name chikungunya or cholera, so neither
   has an eu_zoo flag. These group names map to other disease_ids in the synonym table (viral_haemorrhagic_fevers,
   vibriosis).

5. Taylor 2001 for chickenpox and chapare_haemorrhagic_fever (9.3 fallback). The database has no entry named
   varicella, varicella-zoster or Chapare. Its "Human Herpesvirus 1" to "8" entries are all recorded not zoonotic
   (p7). Identifying the chickenpox agent with one of them would need outside knowledge; it is not needed, because
   "absent" and "recorded as not zoonotic" both give taylor=no under 9.3. For chapare_haemorrhagic_fever "absent"
   gives taylor=no and so not zoonotic under the primary rule.

6. Taylor 2001 for chlamydia_trachomatis_infection. The derived table (taylor_2001__pathogen_database_bold p001)
   records Chlamydia trachomatis as zoonotic, and the captured PDF prints it in bold (font Arial-BoldItalicMT,
   checked in the PDF). Applied literally, 9.3 makes it zoonotic, and as a benchmark-only disease (eu_hum, us_nndss)
   that is endemic in India it enters the universe (in_scope = yes). The author may wish to confirm this, as it is
   the only sexually transmitted human-only pathogen of this batch that Taylor marks zoonotic.

7. chronic_wasting_disease zoonotic_ref woah=no. The WOAH page (woah_disease_pages__chronic_wasting_disease p001)
   gives one sentence ("Agent causing chronic wasting disease (CWD) is a non WOAH-listed disease in wildlife
   reported by Members to the WOAH, through the voluntary annual report...") and a "Technical disease card" link,
   but no "Links to Code and Manual" heading. DEV-11's empty-stub example is a page with only menus, the name and
   that heading; this page has a description, so I counted it as a page that makes no statement that humans are
   infected (woah=no), not as no page. If it were judged a stub, woah=no_page and taylor=no give the same
   "not zoonotic". Its host_stratum (wildlife_vector_only) rests on the same sentence ("disease in wildlife"),
   which is a reporting category rather than a statement about maintenance hosts in India.

8. classical_swine_fever endemicity: the WAHIS export has 2026 rows (Jan-Jun-2026 and Jul-Dec-2026) for HPAI only.
   I took Jul-Dec-2025 as the latest six-monthly report with a status for the disease (manual 9.4 "the latest
   six-monthly report available at the cut-off"). If the 2026 semester reports are complete and omit CSF, the
   endemic test would need the author's reading; CSF was "Present" in every semester 2016-2025, so sporadic at
   least holds either way. Its host_stratum: the WOAH page says the wild boar population "may play a role" in parts
   of Europe; that is not a statement that a wildlife cycle maintains the agent, so I coded domestic, not both.

9. chikungunya host_stratum wildlife_vector_only: the review in the capture (PMID 37307983) says the virus is
   mosquito-borne and "Humans serve as the primary reservoir"; no domestic animal is named as host or source. The
   answer to the 9.5 decision question is "no", whose only code is wildlife_vector_only, although the maintaining
   cycle described is human-vector, not wildlife.

10. Endemicity "locally acquired" and the window. Manual 9.4 counts "reports ... in at least 3 different calendar
    years of the window"; I counted report (publication) years and chose reports whose cases fall in the window
    where possible. For coccidioidomycosis the only Indian case report (PMID 37463776, 2023) states a recent travel
    history and the 2026 review (PMID 41923891) gives no in-window locally acquired case, so no human report
    qualifies: exotic, hence benchmark_only_exotic. For chancroid the two 2020 reports (STI clinic patients in North
    and Western India; one covers 2013-2017) are the only case reports: one calendar year, so sporadic.
