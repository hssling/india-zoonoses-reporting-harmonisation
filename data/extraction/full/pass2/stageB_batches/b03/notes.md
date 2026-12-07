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
