## Batch b01

# Stage B notes, batch b01 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and cells this made unlocated

- `ihip_casedef_manual`: no folder (register: resolved, no separate manual; the 2024 P and L sets are the current
  IHIP lists, ruling R68). No universe cell depends on it.
- `idsp_pform_casedef_2024_v20240627`: no folder; it is the superseded 27 Jun 2024 copy (register, ruling R61), not
  governing. No universe cell depends on it.
- No facts are written at this stage, so no cell is unlocated.

## Sources whose absence made universe cells `not_classified`

- `endemicity` of `acute_diarrhoeal_disease`, `acute_encephalitis_syndrome`, `acute_flaccid_paralysis`,
  `acute_viral_hepatitis`: no `pubmed_india_2016_2026__<disease_id>` capture among my folders for these ids, no WAHIS
  rows (human syndromes), and `idsp_outbreak_archive__weekly_outbreaks_index` is only the index page of weekly
  reports (no disease-level content), so no 9.4 human-leg source was available.
- `host_stratum` of all 10 diseases: manual 9.5 needs the host/epidemiology section of a WOAH Terrestrial Manual
  chapter or WOAH disease page, then a peer-reviewed review. None of the available texts answers the 9.5 question
  (domestic animal as maintenance or amplifying host in India, or named as a source of human infection):
  - `abalone_herpesvirus_infection`, `acute_hepatopancreatic_necrosis_disease`: WOAH pages are empty stubs; no
    Terrestrial Manual chapter; no review answering the question among the captured PubMed records.
  - `acute_viral_necrosis`: no WOAH page or chapter; PubMed 0 records.
  - `acarapisosis`: Manual chapter 3.2.1 names the honey bee as host, but 9.5 does not say whether a honey bee is a
    "domestic animal species (livestock, poultry, companion or working animal)", and no review is available.
  - `african_horse_sickness`: page and chapter 3.6.1 say the disease affects all equidae and is transmitted by
    Culicoides, but state no maintenance or amplifying host role in India (the disease is absent in India).
  - `aeromonas_hydrophila_infection`: no WOAH page or chapter; the reviews in the PubMed capture (PMID 32088285,
    42573755) describe A. hydrophila as a pathogen of cultured fish but do not answer the 9.5 question, and 9.5
    does not say whether farmed fish count as livestock.
  - the four syndromes: no WOAH page, chapter or review.

## Cases where a manual rule did not settle a value

1. Manual 9.3 / DEV-11 (empty WOAH disease page): the 9.3 sentence describes a stub as having "no chapter link",
   but the stubs for `abalone_herpesvirus_infection` and `acute_hepatopancreatic_necrosis_disease` show Aquatic Code
   and Aquatic Manual chapter links and no description. DEVIATIONS.md DEV-11 names both ids among the aquatic
   stub-only ids that are `woah=no_page` (Aquatic Manual chapters excluded, ruling P2-R47), so I coded
   `woah=no_page` and consulted Taylor.
2. Manual 9.3 (Taylor fallback) for `acute_hepatopancreatic_necrosis_disease`: the WOAH Aquatic Code (woah_aahc_ch1_3
   p177) defines AHPND as infection with strains of Vibrio parahaemolyticus carrying the Pir-toxin plasmid; Taylor
   records the species V. parahaemolyticus as zoonotic (bold), not the AHPND strains. 9.3 ("the agent is recorded
   as zoonotic") does not say whether a species record covers a disease defined by a strain subset. I coded
   `taylor=yes` (the agent species is recorded), which makes the disease zoonotic under the primary rule and in
   scope (Schedule (k) 10). Flagged for adjudication; with `taylor=no` it would be out of scope (`not_zoonotic`).
3. Manual 9.3 for the four syndromes (`acute_diarrhoeal_disease`, `acute_encephalitis_syndrome`,
   `acute_flaccid_paralysis`, `acute_viral_hepatitis`): Taylor records pathogen species, not syndromes, so a
   syndrome has no "agent" to look up. I applied the rule literally (no entry = absent = `taylor=no`); WOAH has no
   page or Terrestrial Manual chapter for these names (`woah=no_page`). The exclusion (`syndrome_or_slot`, 9.2) does
   not depend on this cell.
4. Manual 6.1 / 9.2 (`syndrome_or_slot`): 6.1 names encephalitis, fever, respiratory, diarrhoeal and hepatitis
   syndromes as examples; acute flaccid paralysis is not named there. I treated "Acute Flaccid Paralysis < 15 Years
   of Age" (ToT 2020 list) as a syndrome entry because the entry names a clinical syndrome, not a disease or agent.
5. Manual 9.3 `taylor=not_checked`: for `acarapisosis` and `african_horse_sickness` WOAH decides the case
   (`woah=no`), but 9.3 says to consult Taylor "whenever S1 needs it" and S1 (b) needs it for every `woah=no`
   case, so I consulted it and coded `taylor=no` (agent absent) rather than `not_checked`.
6. Manual 9.4 (endemicity): "the latest six-monthly report available at the cut-off" was taken per disease as the
   latest semester with a row for that disease in the WAHIS India export (Jul-Dec 2025 for the diseases of this
   batch; 2026 semesters hold rows for other diseases only). A WAHIS "No information" semester was not read as a
   status; `acarapisosis` has only "No information" rows, so its animal leg was decided by peer-reviewed reports
   (none). For the peer-reviewed legs, "calendar year" was taken as the record's publication year in the capture.
7. Manual 9.4 for `acute_hepatopancreatic_necrosis_disease`: WAHIS gives India "Absent (Disease never reported)",
   so WAHIS alone decides the animal leg (exotic) although the PubMed capture holds Indian shrimp-farm studies of
   V. parahaemolyticus; no human-case report is in the capture, so the class is `exotic` (the disease stays in scope
   because it is on the Schedule; only benchmark-only exotic diseases are excluded, 9.2).
8. Benchmark flags (9.1): "acute flaccid paralysis" appears in Decision (EU) 2018/945 only inside the acute
   poliomyelitis case definition and the abbreviation list, and "acute hepatitis A" / "Hepatitis A, acute" are
   entries of the separate id `hepatitis_a`; neither is an entry for a disease of this batch, so those rows are
   `none`.

## Batch b02

# Notes: stage B universe, pass1, batch b02

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

- `ihip_casedef_manual` has no text folder. Its register row says it is resolved: there is no separate manual, and the current IHIP lists are the 2024 P and L sets, which are available. No universe cell depends on it.
- `idsp_pform_casedef_2024_v20240627` has no text folder. It is a superseded version-check copy and not a governing source, so no cell depends on it.
- No section-38 notification is registered, so `on_animal_schedule` and `schedule_group` come from the Schedule substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).
- No universe cell was left unlocated because a governing source was missing.

## Sources whose absence made universe cells `not_classified`

- `antimicrobial_resistance` and `arboviral_diseases`, `endemicity`: neither id has a PubMed literature capture (`pubmed_india_2016_2026__<id>`) in my folders, and WAHIS gives no status for either. Neither leg of manual 9.4 can be read, so the cell is `not_classified`. Because of this, and because `zoonotic_ref` is not settled (see below), `in_scope` and `exclusion_reason` are `not_classified` too (manual 9.2).
- `host_stratum` for `akoya_oyster_disease` and `argentine_haemorrhagic_fever`: there is no WOAH disease page or Terrestrial Manual chapter (woah_disease_pages__index; woah_terrestrial_manual__contents), and the captured literature holds no peer-reviewed review (0 records in each capture). Manual 9.5 cannot be applied.
- `host_stratum` for `antimicrobial_resistance` and `arboviral_diseases`: there is no WOAH page or chapter and no literature capture.

## Cases where a manual rule did not settle a value (with the manual section)

1. `antimicrobial_resistance`, `zoonotic_ref` = `not_classified`. Manual 9.3 tests whether "the disease or its agent" is zoonotic. Antimicrobial resistance is listed by Decision (EU) 2018/945, Annex I, under "2. SPECIAL HEALTH ISSUES", "2.2. Antimicrobial resistance". It is neither a disease nor a single agent. WOAH has no page for it (the index shows none), and Taylor 2001 lists only pathogen species. 9.3 cannot give `taylor=` a value, and 9.2 has no `exclusion_reason` for a health issue that is not a disease. So `in_scope` and `exclusion_reason` are also `not_classified`.
2. `arboviral_diseases`, `zoonotic_ref` = `not_classified`. This is a group entry: CDC NNDSS "Arboviral diseases", with footnote 3 naming the member diseases, and Directive 2003/99/EC Annex I B "viruses transmitted by arthropods". WOAH has no page or chapter for the group. Taylor 2001 records individual virus species, some zoonotic and some not, so 9.3 cannot give `taylor=` one value for the group. Manual 9.2 `syndrome_or_slot` covers syndromes and slots on the Indian lists. It does not say whether a benchmark group entry counts as one.
3. `akabane_disease`, `benchmark_flags` = `us_nlrad`. USDA NLRAD lists "Infection with orthobunyaviruses, Simbu serogroup† (Akabane virus, Schmallenberg virus)" (`usda_nlrad_2026` p2). Akabane virus is named only in the brackets after a group entry. Manual 6.1 says a name in brackets after a slot is an example, not a listing. That rule is written for the Indian lists, and a Simbu-serogroup entry is not a slot. Manual 9.1 says only "the benchmarks that list the disease". NLRAD uses brackets to name each entry's agents (for example "Anthrax (Bacillus anthracis)", "Mycobacterium tuberculosis complex* (M. bovis, M. caprae, M. tuberculosis)"). I therefore read the brackets as naming the covered agents and coded `us_nlrad`. If they are read as examples, the flag is `none`.
4. `argentine_haemorrhagic_fever`, `benchmark_flags` = `us_nndss`. CDC NNDSS names "Junín (Argentine)" only in footnote 2, which lists the "Viral hemorrhagic fever diseases" of the entry "Viral hemorrhagic fevers" (`cdc_nndss_nnc_2026` p7). I counted this closed list of subclassifications as listing the disease (manual 9.1). Two benchmarks were not counted. IHR (2005) Annex 2 names "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)", and Decision (EU) 2018/945 lists "Viral haemorrhagic fevers (VHF)". Neither names Argentine haemorrhagic fever, so neither `ihr` nor `eu_hum` was coded.
5. `american_foulbrood`, `zoonotic_ref` = `woah=yes;taylor=no`, so `in_scope` = `yes`. WOAH Terrestrial Manual ch. 3.2.2 p2 says: "While there is generally a low risk of human infection with AFB organisms, it should be noted that fatal bacterial septicaemia has been reported in drug users injected with honey contaminated with P. larvae spores". Under the literal 9.3 rule, a chapter that "states that the disease or its agent ... infects humans" gives `woah=yes`. The infection was by injection, not natural transmission, and the 9.3 wording does not separate the two. The author may wish to confirm.
6. `american_foulbrood`, `endemicity` = `exotic`. In WAHIS India, AFB is "No information" in every semester 2015-2025. I read that as WAHIS giving no status, so the animal leg falls to peer-reviewed reports (manual 9.4: "only if it gives none"). Of the 2 captured records, neither reports an AFB case acquired in India. PMID 42180038 found AFB in bees from a swarm intercepted on a cargo vessel arriving in the USA; the swarm was of southern India lineage. I did not count this as a locally acquired case in India.
7. `american_foulbrood` and `akabane_disease`, `host_stratum` = `not_classified`. For AFB, manual 9.5 defines a domestic animal as "livestock, poultry, companion or working animal". It does not say whether kept honey bees count. For Akabane, the WOAH chapter (3.10.1, p3) says AKAV "affects mainly cattle, sheep and goats", with a 3- to 7-day viraemia and Culicoides and mosquito isolations. It does not say whether any species is a maintenance or amplifying host. For both diseases, 9.5 cannot be decided without inference.
8. `anaplasmosis`, `zoonotic_ref` = `woah=no_page;taylor=no`, so `in_scope` = `no` (`not_zoonotic`). WOAH has only a "Bovine anaplasmosis" page and chapter, which belong to the separate id `bovine_anaplasmosis`. Taylor 2001 has no Anaplasma entry, so under the literal 9.3 rule ("absent") the value is `taylor=no`. Taylor does record "Ehrlichia phagocytophila" and "Ehrlichia equi" as zoonotic (bold table p1). No text in my folders says these are earlier names of Anaplasma phagocytophilum, the agent of human granulocytic anaplasmosis (PMID 38329335), so I did not make that link. If the author accepts the taxonomic identity, the value becomes `taylor=yes`. The disease would then be zoonotic and, being benchmark-only and `sporadic`, in scope.
9. `anaplasmosis`, `endemicity` = `sporadic`. The human leg has peer-reviewed reports in 2021 (PMID 34216802) and 2024 (PMID 38329335, which states the cases are autochthonous). A 2025 systematic review (PMID 41242786) states "49 human cases of granulocytic anaplasmosis in India" but reports no new cases. Manual 9.4 does not say whether such a review counts as a further report year. If it does, the human leg has 3 years and the class is `endemic`.
10. `anisakiasis`, `endemicity` = `endemic`, from the animal leg. I counted anisakid larvae or adults (Anisakis, Contracaecum) found in fish and fish-eating birds in India as "animal cases" (manual 9.4). The capture's query terms include these genera, and "anisakiasis and agents thereof" is the benchmark entry. With the Anisakis genus only, and the 2016 catfish report excluded because its fish were collected in 2012-2015, the report years are 2024 and 2026, which gives `sporadic`. In that case the disease, being benchmark-only, still stays in scope.
11. `anisakiasis`, `host_stratum` = `wildlife_vector_only`. There is no WOAH source, so the basis is peer-reviewed literature (manual 9.5, second source). The texts name only wild fish, fish-eating birds and mammals (dolphins) and copepods. They name no livestock, poultry, companion or working animal. Manual 9.5 does not say whether farmed fish count as domestic animals, and none of the texts names a farmed-fish host.
12. `anthrax`, `host_stratum` = `domestic`. The WOAH texts name domestic herbivores as hosts and as the source of human infection. They also name wild herbivores as affected, and say that biting insects "possibly" spread infection between animals. Neither text says that a wildlife or vector cycle maintains the agent, so I did not code `both`.
13. WAHIS "latest six-monthly report available at the cut-off" (manual 9.4). The WAHIS India union export has 2026 rows only for avian influenza (6 rows). For African swine fever and anthrax I therefore took Jul-Dec-2025 as the latest six-monthly report.

## Batch b03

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

## Batch b04

# Stage B universe notes: pass1, batch b04

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells made unlocated

- `ihip_casedef_manual`: registered with no file and no text folder. The register marks it RESOLVED: the 2024 P and L sets are the current IHIP lists (ruling R68). It made no cell unlocated. `on_idsp_p` and `on_idsp_l` were read from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024`.
- `idsp_pform_casedef_2024_v20240627`: no text folder supplied. The register marks it a superseded version-check copy that is not governing, so it made no cell unlocated.
- No section-38 notification is registered. `on_animal_schedule` and `schedule_group` come from the Schedule substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).

## Sources whose absence made universe cells not_classified

No cell is `not_classified` because a source was missing. Every list and benchmark text was available. `host_stratum` is `not_classified` for 8 diseases (bacterial_kidney_disease, both Batrachochytrium infections, bolivian_haemorrhagic_fever, both Bonamia infections, borreliosis and botulism). The reason is that the 9.5 sources I had do not answer the 9.5 question:
- The WOAH disease pages for the aquatic diseases are empty stubs.
- The borreliosis and botulism pages carry only the non-listed wildlife-disease boilerplate.
- None of the 8 has a Terrestrial Manual chapter.
- The captured PubMed records contain no review stating whether a domestic species maintains the agent in India.

`not_classified` was used here instead of a guess (prompt: "not_determinable is always better than a guess"). For borreliosis, the review PMID 39936171 names only Ixodes ticks as the probable vector, and PMID 42573341 names wild and synanthropic rodents as hosts. Neither states that a domestic animal does or does not maintain the agent, so wildlife_vector_only was not coded.

## Cases where a manual rule did not settle a value

1. **Aquatic WOAH stub pages (manual 9.3, DEV-11).** Bd, Bsal, Bonamia exitiosa and Bonamia ostreae are affected. Their WOAH pages give no description of the disease, but the page text does list "Aquatic Code Chapter ..." and "Aquatic Manual Chapter ..." links. Read literally, DEV-11's parenthesis ("with no chapter link") would make these real pages, which gives `woah=no`. `docs/DEVIATIONS.md` DEV-11 names these four ids as stub-only ids, which are `woah=no_page`, and says Aquatic Manual chapters are excluded (ruling P2-R47). I coded `woah=no_page`. With `taylor=no`, the zoonotic status (not zoonotic) is the same under either reading.
2. **Non-listed wildlife-disease pages (manual 9.3, DEV-11).** The borreliosis ("Borreliasis") and botulism pages have only one sentence beyond the menus: "... is a non WOAH-listed disease in wildlife reported by Members to the WOAH, through the voluntary annual report ... possible threats to animal and public health". They have no "Links to Code and Manual" heading. They do not fit DEV-11's stub description, and DEV-11 does not list them as stubs, so I coded `woah=no`, because the page makes no statement that humans are infected. Under the primary rule both are therefore not zoonotic and out of scope (`not_zoonotic`), even though `taylor=yes`. If these pages were counted as stubs, both would be `woah=no_page;taylor=yes`, which makes them zoonotic. Borreliosis (endemic) would then be an in-scope benchmark-only zoonosis. Botulism (exotic on the captured evidence) would be `benchmark_only_exotic`. This needs adjudication.
3. **Bd endemicity, WAHIS leg (manual 9.4).** In the window, WAHIS gives India "Absent (disease never reported)" from Jan-Jun 2016 to Jan-Jun 2018 and "No information" from Jul-Dec 2018 to Jul-Dec 2025. I read "If WAHIS gives a status ... WAHIS alone decides" literally: a status was given, so the animal leg is exotic. However, peer-reviewed reports in the captured search show Bd in Indian amphibians in 2018 (PMID 30110422, PMID 29973607). If "No information" semesters are treated as giving no status, those reports would decide the leg, which would then be at least sporadic. I treated "No information" as no status. This decides Bsal (only "No information", so the literature decides, and it is exotic) and the 2016-2024 semesters of Bonamia exitiosa.
4. **Latest six-monthly report (manual 9.4).** The WAHIS export has Jan-Jun 2026 and Jul-Dec 2026 semesters with only 3 avian influenza rows each. I took Jul-Dec 2025 as the latest six-monthly report with a status for bluetongue and bovine anaplasmosis. Both are Present in that semester and in every semester from 2016 to 2025, so both are endemic either way.
5. **Borreliosis versus Lyme disease (manual 8.3, DEV-10).** `borreliosis` (EU 2003/99 "borreliosis and agents thereof") is kept apart from `lyme_disease`. I therefore did not credit the CDC "Lyme disease" or the EU 2018/945 "Lyme neuroborreliosis" entries to borreliosis in `benchmark_flags`, because the synonym table maps them to `lyme_disease`. For endemicity I counted the Indian Lyme case reports as reports of borreliosis, because Lyme disease is a Borrelia infection and the borreliosis PubMed capture retrieves them.
6. **Bolivian haemorrhagic fever in benchmark lists (manual 9.1).** The CDC list prints "Viral hemorrhagic fevers" with footnote 2: "Viral hemorrhagic fever diseases: ... Machupo (Bolivian) ...". This is a closed enumeration of the conditions the entry covers, not an "e.g." example, so I flagged `us_nndss`. The synonym table maps "Machupo (Bolivian)" from this list. IHR Annex 2 prints "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)" and does not name Bolivian haemorrhagic fever, so I did not flag `ihr`. The disease is out of scope either way (`benchmark_only_exotic`).
7. **USDA NLRAD "Monitored Diseases" (manual 9.1).** Bd appears under "Monitored Diseases: Aquatic" rather than among the notifiable diseases. I counted the whole NLRAD as the benchmark list and flagged `us_nlrad`.
8. **Anaplasmosis in the CDC list.** I did not credit the CDC "Anaplasmosis" entry to `bovine_anaplasmosis`, because the synonym table maps it to the separate id `anaplasmosis`.
9. **Botulism endemicity.** The `exotic` class rests only on the captured PubMed India search (12 records, none a locally acquired human or animal case) and on the absence of WAHIS rows. The IDSP weekly-outbreak capture is an index page with no disease content.
10. **Human legs not assessed.** For bluetongue and bovine anaplasmosis I did not assess the human leg, because the animal leg is endemic and fixes the class (the class is the higher of the two legs).

## Batch b05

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

## Batch b06

# Stage B universe notes: batch b06 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and cells made unlocated

This stage writes universe rows only. It writes no facts, so no facts cell is unlocated. Registered sources with no
text folder among mine: `ihip_casedef_manual` (register: resolved, no separate file; the 2024 P and L sets are the
current lists) and `idsp_pform_casedef_2024_v20240627` (superseded copy, not a list for 6.1). Neither changed a
universe cell. No section-38 notification is registered, so `on_animal_schedule` is read from the Schedule
substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).

## Sources whose absence made universe cells not_classified

- `endemicity`: cancer, candida_auris_screening and carbapenemase_producing_organisms_screening. None of them has
  a `pubmed_india_2016_2026__<disease_id>` capture among my folders, and they are not in WAHIS. The
  candida_auris and carbapenemase_producing_organisms captures cannot be cited for the screening ids, because a
  capture counts only for its own disease.
- `host_stratum`: california_serogroup_virus_disease, caligus_infestation, campylobacteriosis, cancer,
  candida_auris, candida_auris_screening, carbapenemase_producing_organisms and
  carbapenemase_producing_organisms_screening. Manual 9.5 takes the stratum from the host and epidemiology sections
  of a WOAH Terrestrial Manual chapter or WOAH disease page first, then a peer-reviewed review. None of these
  diseases has such a WOAH chapter or page with content among my folders (the campylobacteriosis page is an empty
  stub). No peer-reviewed review text is among my folders: the PubMed captures are abstract record sets for the
  9.4 endemicity legs. So the stratum was not coded. For cancer, Candida auris and CPO the 9.5 question (a
  domestic-animal host) may also not apply. The three codes do not cover a non-animal agent.

## Cases where a manual rule did not settle a value (for adjudication)

1. **campylobacteriosis, `zoonotic_ref` (9.3, DEV-11).** The text of the WOAH disease page
   `woah_disease_pages__campylobacteriosis` p1 has no description of the disease. It shows the menus, the disease
   name, "Listed Disease", and the heading "Links to Code and Manual" with the labels "Terrestrial code" and
   "Terrestrial manual". 9.3 counts a page as an empty stub when it has "no chapter link". The text extract cannot
   show whether those labels are chapter links, and the Terrestrial Manual contents list no Campylobacter
   jejuni/coli chapter. I applied DEV-11 (the page gives no description): `woah=no_page`, then Taylor
   (C. jejuni and C. coli in bold), so `taylor=yes`, zoonotic, in scope as a benchmark-only endemic disease. The
   alternative reading treats the page as a page that "makes no statement that humans are infected". That gives
   `woah=no`, not zoonotic by the primary rule, and `in_scope = no`, `not_zoonotic`.
2. **california_serogroup_virus_disease, `zoonotic_ref` (9.3; agent-level scope).** No WOAH page or chapter
   names the disease. Terrestrial Manual chapter 3.10.1, "Bunyaviral diseases of animals (excluding Rift Valley
   fever and Crimean-Congo haemorrhagic fever)", is a group chapter. Its title does not name the disease, and its
   text is not among my folders, so `woah=no_page`. Taylor 2001 records the species "California encephalitis
   virus" (bold, zoonotic), not a "California serogroup". The synonym table also has a separate id
   `california_encephalitis_virus_disease`. I coded `taylor=yes` from the California encephalitis virus entry.
   The exclusion reason is `benchmark_only_exotic`, because the disease is exotic. If the serogroup is judged
   absent from Taylor, the row becomes `taylor=no` and `not_zoonotic`. It stays out of scope either way.
3. **california_serogroup_virus_disease, `benchmark_flags` (9.1).** The CDC NNDSS list (`cdc_nndss_nnc_2026` p7)
   names the disease in footnote 3, which lists the conditions of the entry "Arboviral diseases" (p3). The
   footnote is a list of the conditions, not an example ("e.g.") wording, so I counted it as named:
   `us_nndss`.
4. **campylobacteriosis, `benchmark_flags`, eu_ah (9.1).** Reg. (EU) 2016/429 Annex II, "LIST OF DISEASES"
   (`eu_reg_2016_429` p174), names "Campylobacteriosis". Implementing Reg. (EU) 2018/1882 names only bovine
   genital campylobacteriosis, which is a separate id. The `eu_ah` flag rests on the Annex II entry.
5. **Endemicity thresholds, "reports ... in at least 3 different calendar years" (9.4).** I counted the
   publication years of the reports: camelpox 2017, 2021, 2023; campylobacteriosis, candida_auris and
   carbapenemase_producing_organisms in `universe_sources.csv`. Most abstracts do not give the year of the cases.
   For camelpox, one report gives 2022, and the earlier reports do not state the year of the cases.
6. **camelpox, endemicity, WAHIS "No information" (9.4).** India's WAHIS rows for camelpox read "No information"
   in every semester from 2015 to 2025. I took this as WAHIS giving no status, so peer-reviewed reports decide
   the animal leg. For caprine arthritis/encephalitis, WAHIS gives "Disease never reported" / Absent, which is a
   status, so WAHIS alone decides that leg (exotic).
7. **carbapenemase_producing_organisms (both ids), `zoonotic_ref` Taylor.** Taylor 2001 classifies pathogen
   species. "Carbapenemase-producing organisms" is not a species and has no entry, so I coded `taylor=no`
   (absent). Mapping the condition to particular species, some of which Taylor prints in bold (for example
   Klebsiella pneumoniae), would need knowledge from outside the documents.
8. **Taylor consulted where WOAH decided (camelpox, caprine arthritis/encephalitis).** I consulted Taylor and
   coded it (`taylor=no`, no entry) instead of `not_checked`. 9.3 reserves `not_checked` for a Taylor database
   that was not consulted.

## Batch b07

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

## Batch b08

# Notes: universe stage B, pass1, batch b08

## Disease names without a synonym row

- "COVID-19" as printed in idsp_tot_manual_2020 p039 and p041 ("Surveillance of COVID-19 is currently being conducted by IDSP as a part of special surveillance") and on the WOAH SARS-CoV-2 page has no synonym row of its own. The only covid_19 synonym is "SARS-CoV-2^" (usda_nlrad_2026). No row depends on the unmapped name: the ToT sentence is a note under the lists, not a list entry (manual 6.1), so on_idsp_p/on_idsp_l and 9.2 (ii) are unaffected.
- "Congenital rubella infection (CRI)" (eu_dec_2018_945 p037) is a case class inside the CRS case definition, not an entry of the Annex I list; no row written.

## Registered governing sources not available, and cells made unlocated

- none. Every list source needed for the universe cells was among the folders: tiwari_2025_priority_zoonoses (on_priority), idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (on_idsp_p, on_idsp_l), jan_vishwas_act_2026 pp. 140-144 (on_animal_schedule, schedule_group; Schedule substituted by serial 65(O)), idsp_tot_manual_2020 (9.2 (ii)), and all seven benchmark lists (woah_tahc_ch1_3, woah_aahc_ch1_3, who_ihr_2005_consolidated, eu_reg_2016_429, eu_reg_2018_1882, eu_dir_2003_99, eu_dec_2018_945, cdc_nndss_nnc_2026, usda_nlrad_2026). No section-38 notification is registered. ihip_casedef_manual has no folder but is resolved in the register as the 2024 P/L sets (R68).

## Sources whose absence made universe cells not_classified

- host_stratum, congenital_oropouche_virus_disease: no WOAH disease page or Terrestrial Manual chapter (woah_disease_pages__index, woah_terrestrial_manual__contents), and no peer-reviewed host review among the folders (the only PubMed record, PMID 42134715, models vector and virus niches and names no host). Manual 9.5.
- host_stratum, congenital_rubella_syndrome and congenital_syphilis: no WOAH page or chapter and no host review among the folders; in addition the 9.5 codes (domestic, both, wildlife_vector_only) do not describe an agent with no animal host at all, so 9.5 would not settle these even with a source. Manual 9.5.
- host_stratum, covid_19: see the next section (rule not settled with the available source).

## Cases where a manual rule did not settle a value

1. contagious_agalactia zoonotic_ref (manual 9.3: "woah=yes if a WOAH Terrestrial Manual chapter or WOAH disease page states that the disease or its agent is zoonotic or infects humans; woah=no if such a chapter or page exists and states that it is not zoonotic"). The WOAH page (p001) says "In 2015 the first human isolate of Mcc was reported from a man with septicaemia" (also chapter p002) and, in the next sentence, "There are no human health implications because the disease is not zoonotic." One reading gives yes (an agent isolated from a human), the other no. Coded woah=no, following WOAH's own explicit designation ("Primary: WOAH's own designation", 9.3). Under woah=no it is out of scope (not_zoonotic); under woah=yes it would be zoonotic and, being on the Schedule (c)2, in scope. Flag for adjudication.
2. taylor for woah=no diseases (manual 9.3: "not_checked if WOAH decided the case and Taylor was not consulted (consult it whenever S1 needs it)"). S1(b) needs Taylor whenever woah is not yes, so Taylor was consulted for contagious_agalactia, CBPP, CCPP and CEM (agents absent from the database = taylor=no) and left not_checked only for covid_19 (woah=yes).
3. contagious_caprine_pleuropneumonia endemicity (manual 9.4: "present ... in the latest six-monthly report available at the cut-off"). The WAHIS export has Jan-Jun-2026 and Jul-Dec-2026 rows for avian influenza only; the latest semester that gives a CCPP status is Jul-Dec-2025 (Present, limited to zones). Treated as the latest report available for this disease. If the 2026 semesters were taken as the latest reports, CCPP would have no status there and the class would fall to sporadic. Not in scope in either case (not zoonotic).
4. congenital_syphilis and congenital_toxoplasmosis endemicity (manual 9.4: only locally acquired cases "in India" count). PMID 38283002 (2024; one congenital syphilis case at a tertiary-care STI clinic) and PMID 33612756 (2020; a neonate anti-Toxoplasma IgM-positive at birth) are in the India-filtered record sets, but their abstracts name no country; not counted. Counting them would leave congenital_toxoplasmosis sporadic and make congenital_syphilis endemic (2022, 2024, 2026).
5. congenital_zika_virus_disease endemicity (manual 9.4 human leg). Zika outbreaks in India are reported in many years, but the disease_id is the congenital disease; only PMID 37362378 (2023; case report of first-trimester maternal infection with fetal sequelae, reported straight after the sentence on outbreaks "in various parts of India, the most recent occurring in Kanpur in November 2021"; unlike the two abstracts in item 4 it names India, but it does not state the patient's place outright) and PMID 38961858 (2024; a narrative review stating CZS cases in India) report congenital disease. Outbreak reports (PMIDs 33172818, 41476833, 40043420) found no congenital anomaly. Coded sporadic; if neither report is accepted the class is exotic and the disease leaves scope as benchmark_only_exotic. Flag for adjudication.
6. host_stratum "in India" for diseases WAHIS shows absent or never reported (contagious_agalactia, CBPP, CEM; manual 9.5: "in India, does a domestic animal species ... act as a maintenance or amplifying host"). No species maintains an exotic agent in India; the stratum was coded from the host statements of the WOAH chapters (domestic ruminants or equids), read as the host system of the agent.
7. host_stratum domestic versus both (manual 9.5: "both — yes, and a wildlife or vector cycle also maintains the agent"). contagious_agalactia (isolations from ibex and mountain goats) and contagious_caprine_pleuropneumonia (outbreaks in wild ruminants in a Qatar reserve, susceptibility of other wild ruminants) report infection of wildlife but no text says wildlife maintains the agent; coded domestic. congenital_toxoplasmosis: the Indian review (PMID 27722099) names "Cat family animals" as definitive hosts and "cat feces" as the source of human infection, without separating domestic and wild felids; coded domestic (cat as companion animal), but both is arguable.
8. host_stratum congenital_zika_virus_disease: coded wildlife_vector_only from the Indian review PMID 30258421 (Aedes mosquitoes pass the virus to humans; no animal host named). The text describes a human-mosquito cycle; no text addresses domestic animals, so the code rests on the absence of any named domestic host.
9. host_stratum covid_19 (manual 9.5): the WOAH page states that the source of SARS-CoV-2 is not identified, that a broad range of mammalian species became infected in natural settings in close contact with infected humans and animals, and that close contact with infected American minks can be a source of human infection; it says nothing about India, and no peer-reviewed host review is among the folders. Whether a domestic species is a maintenance or amplifying host in India is not settled; left not_classified.
10. covid_19 endemicity, animal leg: WAHIS gives no SARS-CoV-2 status for India, and the PubMed capture holds at most 100 records a year (701 of 9592), none an Indian animal case; the animal leg is therefore not established. The human leg alone gives endemic.
11. Endemicity was coded for the non-zoonotic diseases as well (every classification cell is coded or marked); it does not affect their in_scope = no (not_zoonotic).

## Batch b09

# Stage B universe, batch b09, pass1: notes

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

- `ihip_casedef_manual` (registered, no file and no text folder). The register records it as resolved: the 2024 P
  and L sets are the current IHIP lists (ruling R68), and both were available, so no `on_idsp_p` / `on_idsp_l` cell
  was left unlocated.
- No section-38 notification is registered; `on_animal_schedule` and `schedule_group` were read from the Schedule
  substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144, checked against
  `indiacode_pcicda_2009_as_on_2026_07_01` pp. 18-22).
- No other cell was unlocated for want of a governing source.

## Sources whose absence made universe cells not_classified

- `covid_19_paediatric_mortality`, `zoonotic_ref`: the WOAH animal-diseases index (`woah_disease_pages__index` p1)
  lists a WOAH page "SARS-CoV-2", a page on the agent, so 9.3 `woah=no_page` cannot be coded; that page's text is not
  among my folders (it is captured under the different id `covid_19`, which this row may not cite). Taylor 2001 has no
  SARS-CoV-2 entry, but the WOAH part decides first.
- `covid_19_paediatric_mortality`, `endemicity`: no PubMed record set or other human-leg reference for this id is
  among my folders, and WAHIS has no row for it; `host_stratum`: no WOAH or review text. `in_scope` and
  `exclusion_reason` are therefore `not_classified` (9.2 needs zoonotic status and, for a benchmark-only disease,
  endemicity). The disease is on no Indian list (P 2024, L 2024, ToT 2020 lists and zoonotic group, Schedule,
  priority list); its only benchmark is `us_nndss`.
- `host_stratum` for `crayfish_plague`, `creutzfeldt_jakob_disease`, `cronobacter_invasive_infection`,
  `cryptosporidiosis`, `cyclosporiasis`, `dactylogyrus_infestation`, `decapod_iridescent_virus_1_infection`: no WOAH
  Terrestrial Manual chapter, and the WOAH disease pages (where they exist) are empty stubs with no host text; no
  peer-reviewed review among my folders states the host role (9.5 source order). For cryptosporidiosis the captured
  reviews (PMIDs 28459011, 34195054, 37016532, 42046141) do not name a domestic species as host or source; the
  primary studies that do report Cryptosporidium in Indian cattle and buffaloes (PMIDs 28316401, 31014895) are not
  reviews. For cyclosporiasis the only animal record is a primary study (PMID 30538360, sheep and goats, Tamil Nadu).

## Cases where a manual rule did not settle a value (manual sections quoted)

1. `crimean_congo_haemorrhagic_fever`, `benchmark_flags` `us_nndss`. CDC lists "Viral hemorrhagic fevers" (p3) with
   footnote 2 (p7): "Viral hemorrhagic fever diseases: Chapare virus, Crimean-Congo, Ebola, ...". 9.1 says
   "the benchmarks that list the disease"; the own-entry test of 6.1 ("The disease must appear as its own entry (its
   own line or numbered item)") is written for the Indian lists of dimension 1. The footnote is an exhaustive
   definition of the notifiable group, not an "e.g." example, so I coded `us_nndss`. If the 6.1 own-entry test is
   applied to benchmarks, drop `us_nndss` for CCHF.
2. `crimean_congo_haemorrhagic_fever`, no `ihr` flag. IHR Annex 2 (`who_ihr_2005_consolidated` p47) is image-only;
   read from `p047.ocr.txt`: "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)". CCHF is not named. The author
   should confirm against the rendered page (register caution).
3. `creutzfeldt_jakob_disease`, no `eu_ah` flag. Reg. (EU) 2016/429 Annex II (p174) lists "Transmissible spongiform
   encephalopathies (TSE)", a group entry that does not name CJD (6.1: a group or syndrome entry "is not a listing of
   any specific disease it may include"). Reg. (EU) 2018/1882 names neither CJD nor any other disease of this batch.
4. `cysticercosis` vs `porcine_cysticercosis`. The Schedule entry (e) 4 "Porcine cysticercosis", WOAH Terrestrial
   Code "Infection with Taenia solium (Porcine cysticercosis)" and USDA NLRAD "Infection with Taenia solium (Porcine
   cysticercosis)" map to `porcine_cysticercosis` in `data/disease_synonyms.csv`, so `cysticercosis` was coded
   `on_animal_schedule=no` with no `woah` or `us_nlrad` flag, and the WAHIS "Taenia solium (Porcine cysticercosis)"
   rows were not used for its endemicity (8.1: map names with that table only).
5. `crayfish_plague` and `decapod_iridescent_virus_1_infection`, `woah=no_page`. 9.3 (DEV-11): "A WOAH disease page
   whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links
   to Code and Manual" with no chapter link) is not a page for this rule". Both pages give no description but do
   carry Aquatic Code and Aquatic Manual chapter links, so the parenthesis does not fit exactly. I coded
   `no_page`: the page states nothing about the disease, DEVIATIONS DEV-11 names both ids among the empty stubs, and
   Aquatic Manual chapters are excluded from 9.3 (P2-R47). Read literally as a non-stub, the code would be
   `woah=no` (still not zoonotic).
6. `cronobacter_invasive_infection`, `taylor=no`. Taylor 2001 has no Cronobacter entry; it lists "Enterobacter
   sakazakii" as zoonotic (`taylor_2001__pathogen_database_bold` p1; appendix p2). No text in my folders states that
   Cronobacter is the former Enterobacter sakazakii, and the prompt forbids outside knowledge, so I applied 9.3
   literally ("`taylor=no` if recorded as not zoonotic or absent") and coded `not_zoonotic`. If the author maps the
   name, the cell becomes `woah=no_page;taylor=yes` (zoonotic), and as a benchmark-only disease with no human or
   animal case report in the captured record set (endemicity `exotic`) it would be `benchmark_only_exotic`.
7. `crimean_congo_haemorrhagic_fever` `taylor=yes` and `cysticercosis` `taylor=not_checked`. 9.3: "`not_checked` if
   WOAH decided the case and Taylor was not consulted". For CCHF I did consult Taylor (CCHF virus, zoonotic yes), so I
   recorded it. For cysticercosis WOAH decided (`woah=yes`) and Taylor's entries are agent-level and split (Taenia
   solium no, Taenia saginata no, Taenia crassiceps yes; bold table p6), so no single Taylor value fits the disease;
   `not_checked` is recorded. S1 is unaffected because `woah=yes`.
8. `cysticercosis`, `host_stratum` `both`. 9.5 asks the question "in India". WOAH chapter 3.10.2 covers all Taenia
   cysticercoses: domestic pigs and cattle are intermediate hosts (T. solium "found principally in ... Asia, including
   India ... with free-ranging, scavenging pigs"), and wild canids, foxes and mustelids maintain other Taenia spp.,
   some of which (T. crassiceps, T. martis) infect humans. The chapter does not place these wildlife cycles in India.
   I coded `both` from the chapter's description of the disease as a whole; restricted to T. solium in India the code
   would be `domestic`.
9. Endemicity, "reports in at least 3 different calendar years of the window" (9.4). I counted the calendar years of
   publication of the reports in the PubMed record sets, which are organised by publication year. For CCHF the case
   years of the cited reports are 2015 (PMID 27809807), 2019 (PMIDs 32286662, 34460819) and 2023 (PMID
   37930137). Read as case years inside the window, CCHF has two years (2019, 2023), so the human leg would be
   sporadic and, with the animal leg also sporadic, the class would be `sporadic`. For the other endemic codes
   (cryptosporidiosis, cyclosporiasis, cysticercosis, CJD, dactylogyrus) the case years were not checked: most
   abstracts do not state them.
10. `creutzfeldt_jakob_disease`, endemicity. 9.4 counts "locally acquired" cases. Sporadic and familial CJD is not
    acquired; I read "locally acquired" as "not imported" and counted Indian patients reported in India (four
    calendar years). The row is out of scope (`not_zoonotic`) either way.
11. `dactylogyrus_infestation`, endemicity. WAHIS has no India row for Dactylogyrus, so peer-reviewed reports decide
    the animal leg (9.4). Several cited reports describe infestations of wild-caught fish found during
    parasitological surveys; I counted them as locally acquired animal cases. The row is out of scope
    (`not_zoonotic`) either way.
12. Exclusion reason for benchmark-only non-zoonoses (`crayfish_plague`, `creutzfeldt_jakob_disease`,
    `cronobacter_invasive_infection`, `decapod_iridescent_virus_1_infection`). 9.2 names `not_zoonotic` for
    non-zoonotic Schedule or IDSP diseases and `benchmark_only_exotic` for exotic benchmark-only zoonoses; it names no
    reason for a benchmark-only disease that is not zoonotic. Zoonotic status is tested first (9.2: "in scope if it
    is zoonotic (9.3) AND ..."), so I wrote `not_zoonotic` (crayfish plague and DIV1 are also `exotic`).

## Batch b10

# Notes: stage B universe, pass1, batch b10

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this left unlocated

none. This stage codes only the universe table. Every list source the universe columns need was among my folders:
the 2024 P and L sets, the substituted Schedule (jan_vishwas_act_2026 pp. 140-144), tiwari_2025_priority_zoonoses
and all seven benchmark lists. `ihip_casedef_manual` has no text folder, but the register records it as resolved:
there is no separate manual, and the 2024 P and L sets are the current lists. No section-38 notification is
registered.

## Sources whose absence made universe cells `not_classified`

- dog_bite, dysentery: `endemicity`. No `pubmed_india_2016_2026__<id>` capture exists for these ids, and no other
  reference source of 9.4 among my folders reports cases under these names. The IDSP outbreak archive capture is
  only a week index with no disease content.
- dengue, diphtheria, deformed_wing_virus_variant_c, dog_bite, dysentery: `host_stratum`. 9.5 asks for a WOAH
  Manual chapter or disease page first, then a peer-reviewed review. None of these ids has a WOAH page or chapter
  (index and contents captures). No captured PubMed record states the agent's host or maintenance cycle: I searched
  the dengue abstracts for reservoir, sylvatic, non-human primate and cycle wording and found nothing on dengue's
  own cycle. dog_bite and dysentery have no PubMed capture.
- duck_virus_hepatitis: `host_stratum`; see the next section.

## Cases where a manual rule did not settle a value (manual section quoted)

1. ebola_virus_disease, `benchmark_flags` `ihr` and `us_nndss`. Manual 6.1 says: "A name that appears only as an
   example of a slot ("e.g.", "for example", "such as", "like", in brackets after a slot) is NOT a listing", and "A
   syndrome entry ... is not a listing of any specific disease it may include." IHR Annex 2 (who_ihr_2005_consolidated
   p047, OCR) prints "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)". CDC (cdc_nndss_nnc_2026 p003) prints
   "Viral hemorrhagic fevers" with footnote 2 (p007): "Viral hemorrhagic fever diseases: ... Ebola, ...". In both,
   Ebola is named in a closed list of members, with no "e.g.". The parent entry is a disease-group id
   (`viral_haemorrhagic_fevers`), not one of the manual's slot entries. The manual does not say whether a member
   named this way is a listing. I credited both flags. The same reading gives eastern_equine_encephalomyelitis its
   `us_nndss` flag: it is named in footnote 3 (p007) of the CDC "Arboviral diseases" entry (p003). The CDC entry
   is the only basis for that flag. If the adjudicator reads these members as non-listings, remove `ihr` and
   `us_nndss` from ebola_virus_disease and `us_nndss` from eastern_equine_encephalomyelitis.
2. dengue, `benchmark_flags`: no `ihr`. IHR Annex 2 names dengue fever only as "Other diseases that are of special
   national or regional concern, e.g. dengue fever, Rift Valley fever, and meningococcal disease". That is an "e.g."
   example of a slot (`slot_national_or_regional_concern`), so it is not a listing (6.1, 8.2). The synonym row for
   "dengue fever" (who_ihr_2005_consolidated) was not used for membership (8.2).
3. dysentery and dog_bite, `zoonotic_ref`. Manual 9.3 says "`taylor=no` if recorded as not zoonotic or absent".
   Taylor 2001 classifies agents. "Dysentery" is a syndrome. Its causal agents, such as Shigella spp. (pathogen
   database p003) and Entamoeba histolytica (p007), are recorded separately in bold as zoonotic. "Dog bite" is an
   exposure event, not an agent. 9.3 does not say how to code an entry that is not an agent. I applied it literally,
   as absent: `woah=no_page;taylor=no`.
   - dysentery: exclusion is `syndrome_or_slot`. It is a syndrome entry under 6.1, and DEV-10 item (6) maps the P-form
     dysentery entry to "the `dysentery` syndrome (the P-form slot)". 9.2 makes syndromes out of scope whatever their
     zoonotic status, so the zoonotic_ref value does not change `in_scope`.
   - dog_bite: the exclusion `not_zoonotic` follows from the literal 9.3 code. Dog bite is an entry on the IDSP ToT
     2020 P-form tally sheet (idsp_tot_manual_2020 p229, "19. Dog bite") and in the post-disaster table (p219).
     It is on no current P or L list.
4. duck_virus_hepatitis, `endemicity` = `exotic`. Manual 9.4 says: "If WAHIS ... gives a status for India for the
   disease in the window, WAHIS alone decides this leg". WAHIS reports "Disease absent" in every six-monthly report
   from 2016 to 2025. PubMed nevertheless holds two Indian animal reports of DHAV-2 from Tamil Nadu (PMID 36595200,
   2023, "First report of Duck Hepatitis A virus genotype 2 in India"; PMID 39798824, 2025). Under the rule they do
   not count. The rule settles the value, but the conflict is recorded here.
5. duck_virus_hepatitis, `host_stratum` = `not_classified`. The 9.5 decision question asks whether a domestic species
   is a maintenance or amplifying host, or is named as a source of human infection, and whether a wildlife or vector
   cycle is needed. The WOAH page and chapter describe infection of ducklings ("mallard and Pekin ducklings", Manual
   p002). They do not say whether wild ducks maintain the agent. The agent is not zoonotic, so "source of human
   infection" does not apply. The texts do not settle domestic versus both.
6. ebola_virus_disease, `endemicity` = `exotic`. PMID 31671094 (2019) reports "Filovirus-reactive antibodies in
   humans and bats in Northeast India". It finds serological reactivity to unnamed filoviruses. It does not report a
   locally acquired Ebola virus disease case in an animal or a human. I did not count it under 9.4, which counts
   "reports of locally acquired animal cases" and "locally acquired human cases". This is a judgement on a
   borderline record.
7. eastern_equine_encephalomyelitis, `endemicity`. WAHIS shows "No information" in every six-monthly report. I
   treated that as WAHIS giving no status, so peer-reviewed reports decide the animal leg (manual 9.4), and there
   are none (PubMed count 0). Reading "No information" as a status would also give `exotic`.
8. deformed_wing_virus_variant_c, `zoonotic_ref` `woah=no_page`. The WOAH index (p001) lists a generic "Diseases of
   bees" page, whose text is not among my folders. It has no page for deformed wing virus, and the Manual has no
   chapter for it. I treated the generic page as not a disease page for DWV-C (9.3; ADD-6 index evidence).
9. echinococcosis, `host_stratum` = `both`. This comes from the WOAH disease page (domestic dog-sheep cycle plus
   wildlife cycles), which is first in the 9.5 source order. That page is global, not specific to India. No Indian
   review was needed to settle the code.
10. `taylor=not_checked` was written where `woah=yes`, because WOAH decided the case and S1 does not need Taylor
    (9.3). Where `woah=no` (dourine, duck_virus_hepatitis), Taylor was consulted because S1(b) needs it.

## Batch b11

# Notes: stage B universe, pass1, batch b11

## Disease names without a synonym row

- "Haemorrhagic disease of deer" (Regulation (EU) 2016/429, Annex II, eu_reg_2016_429 p174). It has no synonym row, so no row was written for it and it was not mapped to epizootic_haemorrhagic_disease. It does not change any cell: epizootic_haemorrhagic_disease gets eu_ah from "Infection with epizootic haemorrhagic disease virus" in Implementing Regulation (EU) 2018/1882 (eu_reg_2018_1882 p004).

## Registered governing sources not available, and the cells this left unlocated

- ihip_casedef_manual has no text folder. The register says it is resolved: the current IHIP lists are the 2024 P and L sets (ruling R68). on_idsp_p and on_idsp_l were read from idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (manual 9.1). No universe cell was left uncoded because of this.
- No section-38 notification is registered. on_animal_schedule was read from the Schedule substituted by Act 8 of 2026, serial 65(O) (jan_vishwas_act_2026 pp. 140-144).

## Sources whose absence made universe cells not_classified

All not_classified cells are in host_stratum (manual 9.5):
- epizootic_haematopoietic_necrosis, epizootic_ulcerative_syndrome, enteric_septicaemia_of_catfish, edwardsiella_tarda_infection (fish) and enterocytozoon_hepatopenaei_infection (shrimp). None of the registered and available WOAH sources that 9.5 names has a host or epidemiology section for these diseases: no Terrestrial Manual chapter, and the WOAH disease pages are empty or carry chapter links only. The WOAH Aquatic Manual is not registered. The available peer-reviewed records do not settle the question either. Manual 9.5 also does not say whether farmed fish or crustaceans count as a "domestic animal species (livestock, poultry, companion or working animal)", so the rule itself leaves the case open (manual section 1 preamble: "do not improvise").
- enteric_fever: none of the three 9.5 codes fits a human-restricted agent. "domestic" and "both" need a domestic animal host. "wildlife_vector_only" needs an agent "maintained only in wildlife and/or arthropod vectors". No available 9.5 source describes an animal host of S. Typhi or S. Paratyphi. The disease is out of scope (not_zoonotic) anyway.

## Cases where a manual rule did not settle a value (choice made, and why)

1. benchmark_flags, eu_ah for epizootic_ulcerative_syndrome. Manual 9.1 defines eu_ah as "Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882". The registered 2016/429 text is the original OJ L 84 of 31.3.2016, and its Annex II "LIST OF DISEASES" names "Epizootic ulcerative syndrome in fish (EUS)" (eu_reg_2016_429 p174). The 2018/1882 Annex does not list EUS. The manual does not say what to do when only one of the two texts lists a disease. eu_ah was coded because the registered Annex II text names EUS. If eu_ah should follow the 2018/1882 categorised list only, the value becomes woah;us_nlrad. epizootic_haematopoietic_necrosis is in both texts, so its eu_ah does not depend on this choice.
2. zoonotic_ref, WOAH pages that give no description but do carry chapter links (epizootic_haematopoietic_necrosis, epizootic_ulcerative_syndrome). The DEV-11 summary in the manual header says a page "that gives no description of the disease (an empty stub) counts as no WOAH page". Manual 9.3 describes the stub as "only the site's menus, the disease name and the heading 'Links to Code and Manual' with no chapter link". These two pages have Aquatic Code and Aquatic Manual chapter links, so the 9.3 wording was applied: they count as pages, and they make no statement that humans are infected, so woah=no. Under the header wording they would be woah=no_page. Taylor 2001 is "no" for both agents, so either reading gives not zoonotic and in_scope = no.
3. zoonotic_ref, enterocytozoon_hepatopenaei_infection. The WOAH page gives no description and has no "Links to Code and Manual" heading and no chapter link, only a "Technical Disease card" link. It was treated as an empty stub under DEV-11, so woah=no_page. Taylor 2001 does not list E. hepatopenaei, so taylor=no and the disease is not zoonotic either way.
4. zoonotic_ref, taylor for enzootic_abortion_of_ewes. WOAH decides the case (woah=yes). Taylor 2001 was consulted anyway, and Chlamydia/Chlamydophila abortus is not in it, so taylor=no rather than not_checked (manual 9.3: not_checked only "if ... Taylor was not consulted"). This changes the zoonotic status under neither the primary rule nor S1.
5. Agent scope for ehrlichiosis (zoonotic_ref, endemicity, host_stratum, in_scope). The disease_id has one name variant, "Ehrlichiosis" (cdc_nndss_nnc_2026, the human condition). Taylor 2001 marks E. chaffeensis, E. ewingii, E. equi, E. phagocytophila and E. sennetsu as zoonotic and has no E. canis entry. The Indian records in the PubMed capture report no human ehrlichiosis case. They do report canine monocytic ehrlichiosis (E. canis) in dogs in at least 6 calendar years. The manual does not say whether the disease_id is read at genus level, which counts E. canis disease in dogs as "ehrlichiosis", or at the level of the agents of the CDC condition. The genus-level reading was used, consistent with the capture's own query ("Ehrlichia"[mh] and [tiab]), which gives endemicity endemic (animal leg), host_stratum both (dogs plus the tick vector), and in_scope yes (benchmark-only zoonosis, endemic; 9.2). Under the agent-level reading the animal and human legs show no case, so endemicity would be exotic and the row would be in_scope no, benchmark_only_exotic, with host_stratum not classifiable from the available sources.
6. endemicity, edwardsiella_tarda_infection. Only PMID 32776225 (2020, E. tarda in infected farmed Nile tilapia, Kerala) clearly reports a locally acquired animal case. Two records were not counted. PMID 30851008 (2019) characterises isolates from fish in India, South Korea and Taiwan and assigns them to E. piscicida/E. anguillarum. PMID 34868012 (2021) uses a virulent strain "isolated in south India" without naming the host. Counting both gives 3 calendar years, which is endemic. The human case report PMID 37780878 (2023) does not say where the case occurred. sporadic was coded.
7. endemicity, enzootic_abortion_of_ewes. WAHIS has only "No information" rows for India, which were not read as a status, so the animal leg falls to peer-reviewed reports. The only one is PMID 42113068 (2026): Chlamydia abortus found by PCR in the brain tissue and pericardial fluid of two cows in an Indian dairy outbreak attributed to rabies. It was counted as one locally acquired animal infection of the disease_id (WOAH name "Infection with Chlamydia abortus"), giving sporadic. If PCR co-detection in cattle does not count, the class is exotic and in_scope is unaffected (in_scope comes from the Schedule entry and woah=yes).
8. endemicity, the "latest six-monthly report available at the cut-off" (manual 9.4). The WAHIS India export has 2026 rows (Jan-Jun-2026 and Jul-Dec-2026) only for high-pathogenicity avian influenza. Jul-Dec-2025 was taken as the latest six-monthly report for the other diseases. This affects epizootic_ulcerative_syndrome (Present in Jul-Dec-2025; endemic).
9. endemicity, enzootic_bovine_leucosis. WAHIS reports "Disease absent" for India in every semester, and under 9.4 WAHIS alone decides the animal leg, so the class is exotic. PMID 30044055 (2018) reports BLV genotype 6 in cattle in India. Under 9.4 it is not used, because WAHIS gives a status. It is recorded here because the two sources conflict.
10. endemicity, "No information" WAHIS rows (enzootic_abortion_of_ewes, epizootic_haemorrhagic_disease) were not read as a WAHIS status, so peer-reviewed reports decided the animal leg. "Disease never reported" (epizootic_haematopoietic_necrosis) and "Disease absent" (enzootic_bovine_leucosis) were read as statuses, so WAHIS decided the leg (exotic).

## Batch b12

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

## Batch b13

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

## Batch b14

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

## Batch b15

# Batch b15 notes (pass1, universe stage B)

## Disease names without a synonym row

- "Immunodeficiency virus infection" (WOAH animal-diseases index, woah_disease_pages index p001). No synonym row, so under manual 8.1 it is not mapped to hiv_infection or to any other id. No row was written for it. Its page text is not among the supplied folders.
- "Parvovirosis" (WOAH animal-diseases index, p001). No synonym row, so it is not mapped to hepatopancreatic_parvovirus_infection or to any other id. No row was written for it.

## Registered governing sources not available, and cells left unlocated

- None for this stage. Only universe cells were coded. Every list source these cells need was among the folders: the 2024 P and L sets, the Schedule substituted by Act 8 of 2026 serial 65(O) (jan_vishwas_act_2026 pp. 140-144), the priority paper, and all seven benchmark lists.
- ihip_casedef_manual is registered with no file. Its register note says it resolves to the 2024 P and L sets.

## Sources whose absence made universe cells not_classified

- ili endemicity: there is no PubMed capture for ili. The IDSP outbreak archive capture is an index page with no disease content. No human-leg or animal-leg source for ILI is among the folders.
- ili host_stratum: no WOAH page, no Terrestrial Manual chapter and no peer-reviewed capture for ILI. Also, ILI is a syndrome, not an agent.
- infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis and infectious_myonecrosis host_stratum: the WOAH disease pages give no host or epidemiology text, only links to Aquatic Code and Aquatic Manual chapters. The Aquatic Manual is not registered and its chapters are not among the folders. See also the 9.5 case below.
- hepatopancreatic_parvovirus_infection and ichthyophthirius_multifiliis_infection host_stratum: there is no WOAH page or chapter, and the PubMed captures hold no review that states the host cycle. See also the 9.5 case below.
- hiv_infection host_stratum: see the 9.5 case below.

## Cases where a manual rule did not settle a value

1. Manual 9.3 and 8.1, WOAH page identity (hiv_infection, hepatopancreatic_parvovirus_infection).
   - 9.3 says "woah=no_page if WOAH has neither" a Terrestrial Manual chapter nor a disease page. The index has the pages "Immunodeficiency virus infection" and "Parvovirosis", but neither title is a name variant of these ids in the synonym table.
   - I coded woah=no_page for both, by applying 8.1 ("Never invent an id or a mapping").
   - If the author decides either page is the WOAH page for the disease, its text must be captured and read. Neither page was among the folders. With taylor=no, the outcome is still not zoonotic unless that page states that humans are infected.
2. Manual 9.3 / DEV-11, pages with chapter links but no description (infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis, infectious_myonecrosis).
   - DEV-11 treats as no page "A WOAH disease page whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link)".
   - These pages give no description but do carry Aquatic Code and Aquatic Manual chapter links, so they do not match the parenthetical. I coded woah=no ("such a chapter or page exists and ... makes no statement that humans are infected").
   - The alternative, woah=no_page with taylor=no, gives the same not-zoonotic result.
3. Manual 9.2, precedence of exclusion reasons (ili).
   - ILI is its own entry on the 2024 P list (entry 1), so on_idsp_p=yes. It is not zoonotic by 9.3 (woah=no_page, and ILI is absent from Taylor).
   - 9.2 gives both "not zoonotic are out of scope (not_zoonotic)" and "syndromes and slots are syndrome_or_slot", with no order between them. I used syndrome_or_slot because 8.3 calls ILI a syndrome.
4. Manual 9.4, case date versus publication year (ichthyophthirius_multifiliis_infection).
   - 9.4 says "Window: 1 Jan 2016 to the cut-off ... reports ... in at least 3 different calendar years of the window". PMID 26802521 was published in 2016 but reports fish sampled Oct 2013 to Mar 2015, before the window. I did not count it.
   - The remaining reports are from 2022 and 2025, which gives sporadic. Counting by publication year would give 3 years and endemic.
   - The disease is out of scope (not_zoonotic) either way.
5. Manual 9.5, aquatic animals and the "domestic" classes (infectious_haematopoietic_necrosis, infectious_hypodermal_and_haematopoietic_necrosis, infectious_myonecrosis, hepatopancreatic_parvovirus_infection, ichthyophthirius_multifiliis_infection).
   - 9.5 defines domestic species as "livestock, poultry, companion or working animal". It does not say whether farmed fish or crustaceans, or aquarium fish, are domestic, so I coded host_stratum not_classified.
   - WAHIS uses a "Domestic" category for farmed aquatic animals, but WAHIS is not a source for 9.5.
6. Manual 9.5, no class fits (hiv_infection).
   - 9.5 offers domestic, both and wildlife_vector_only. None fits an agent that no source here describes as having any animal host, so I coded not_classified.
7. Manual 9.5, domestic versus both (infectious_bovine_rhinotracheitis).
   - The WOAH page says "is a disease of domestic and wild cattle" and does not say that wild cattle maintain the agent. I coded domestic.
   - "both" would require a wildlife cycle that "also maintains the agent", which no source read states.
8. Manual 9.4, latest six-monthly report.
   - The WAHIS export has 2026 rows only for avian influenza (3 rows per semester), so I took Jul-Dec 2025 as the latest six-monthly report available for these diseases.

## Batch b16

# Stage B universe notes: batch b16 (pass1)

## Disease names without a synonym row

- "Influenza A viruses of swine" (WOAH Terrestrial Manual ch. 3.9.3, captured as `woah_terrestrial_manual__influenza`) and "Influenza A virus of swine" / "Swine influenza" (WOAH disease-page index). None of these is an entry on any Indian list or benchmark list read for this batch. No rows were written under these names. The ch. 3.9.3 capture was used only as the WOAH reference that the capture table assigns to `influenza` (see the last section).

## Registered governing sources not available, and the cells left unlocated

none. Stage B codes only universe cells. Every list source those cells need was available: `tiwari_2025_priority_zoonoses` (OCR text), `idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`, `jan_vishwas_act_2026` (substituted Schedule, Gazette pp. 140-144), and all seven benchmark texts of manual 9.1. `ihip_casedef_manual` is registered but has no text. Manual 9.1 and 2.2 make it the current list only if it proves to be a later version of the P/L lists, so the 2024 P- and L-form sets were used.

## Sources whose absence made universe cells `not_classified`

- `host_stratum` is `not_classified` for infectious_pancreatic_necrosis, infectious_salmon_anaemia, infectious_spleen_and_kidney_necrosis, influenza_paediatric_mortality, invasive_haemophilus_influenzae_disease, invasive_pneumococcal_disease and jamestown_canyon_virus_disease. Manual 9.5 takes the stratum from a WOAH Terrestrial Manual chapter or WOAH disease page first, then a peer-reviewed host review. For these ids, no WOAH page or chapter with host or epidemiology text is among my folders: the infectious salmon anaemia page has no description, and the others have no page. No peer-reviewed host review is among my folders either. The PubMed captures are occurrence searches, not host reviews.
- `endemicity` is `not_classified` for influenza_paediatric_mortality. No PubMed capture exists for this id (`pubmed_india_2016_2026__influenza_paediatric_mortality` is not in my folders). The IDSP outbreak-archive capture is only an index of week links, with no disease content. WAHIS has no row for the condition. As a result, `in_scope` and `exclusion_reason` are also `not_classified` for this id (manual 9.2). The id is zoonotic under the primary rule but appears on no Indian list, so whether it is in scope depends on its endemicity.

## Cases where a manual rule did not settle a value (manual section quoted)

1. **kala_azar, `zoonotic_ref` (manual 9.3).** The rule reads: "`woah=yes` if a WOAH Terrestrial Manual chapter or WOAH disease page states that the disease or its agent is zoonotic or infects humans; `woah=no` if such a chapter or page exists and states that it is not zoonotic". The chapter captured for kala_azar (`woah_terrestrial_manual__kala_azar`, ch. 3.1.11 Leishmaniosis, p002) does both:
   - It names "visceral leishmaniosis (VL, kala azar)" as a human form and L. donovani as an agent of human visceral disease, so the agent infects humans.
   - It also says: "The diseases are mainly zoonoses with two exceptions, ... that of VL due to L. donovani in the Indian sub-continent".

   I coded `woah=yes` because the yes-clause is stated first and its "infects humans" limb is met. Taylor 2001 records L. donovani as zoonotic, so S1 (b) gives the same result. The author should decide whether the chapter's own exception should make this `woah=no`. If it does, the primary rule would make kala_azar not zoonotic and out of scope (`not_zoonotic`). Manual 8.3 keeps `kala_azar` apart from `leishmaniosis`, and this chapter is the Leishmaniosis chapter. It was used because the capture table assigns it to `kala_azar`.
2. **kala_azar, `host_stratum` (manual 9.5).** For the decision question ("does a domestic animal species act as a maintenance or amplifying host ... or is it named as a source of human infection?"), the chapter's answer for India is no: it describes the disease as anthroponotic, with humans the sole reservoir and sand flies the vector. I coded `wildlife_vector_only`, the only "no" code. However, its wording ("maintained only in wildlife and/or arthropod vectors") does not mention a human reservoir, so the manual does not fit this case exactly.
3. **influenza, `zoonotic_ref` and `host_stratum` (manual 9.3, 9.5).** The only WOAH text captured for `influenza` is ch. 3.9.3 "Influenza A viruses of swine". `influenza` is the human L-form entry. The manual does not say whether a chapter on one host-adapted lineage of the agent counts as "a WOAH Terrestrial Manual chapter ... for" the disease. I used it because the capture table assigns it to `influenza`. On that basis, `woah=yes` (p002: human infections with variant strains) and `host_stratum = domestic` (pigs maintain IAV-S at herd level; no wildlife or vector cycle stated). Taylor (Influenza A virus, zoonotic) gives the same zoonotic result either way.
4. **influenza_paediatric_mortality, `zoonotic_ref` (manual 9.3).** This is a condition (deaths), not a named agent. I read the agent from the name ("Influenza-associated"). Taylor records Influenza A, B and C viruses all as zoonotic, so `taylor=yes`. No WOAH page or chapter exists for the condition, so `woah=no_page`. If the agent should not be taken from the condition's name, this cell would be `not_classified`.
5. **infectious_spleen_and_kidney_necrosis.** The manual does not say whether a name given only inside the brackets of another entry counts as listing a benchmark disease or as a WOAH page or WAHIS status for it:
   - **`benchmark_flags` (manual 9.1: "the benchmarks that list the disease").** USDA NLRAD (p005) names ISKNV only inside the brackets of the entry "Infection with Megalocytivirus pagrus 1 (infectious spleen and kidney necrosis virus [ISKNV], turbot reddish body iridovirus [TRBIV]†, red sea bream iridovirus [RSIV]†)". The 6.1 rule that a bracketed example is not a listing is written for Indian lists, and this bracket lists the genotypes the entry covers rather than examples. I coded `us_nlrad`. WOAH Aquatic Code 1.3.1 lists only "Infection with Megalocytivirus pagrus 1" and does not name ISKNV, so `woah` was not flagged.
   - **`zoonotic_ref` and `endemicity`.** The WOAH index page "Megalocytivirus pagrus1" and the WAHIS rows "Megalocytivirus pagrus 1" and "Red sea bream iridovirus" carry names that the synonym table maps to `red_sea_bream_iridoviral_disease`. I therefore treated them as not belonging to this id: `woah=no_page`, and no WAHIS status, so the animal leg was decided by peer-reviewed reports (sporadic). If the Megalocytivirus pagrus 1 WAHIS rows were taken as this disease's status, the 2025 rows are "No information", and the WAHIS-alone rule would not settle the animal leg.
6. **Endemicity window (manual 9.4: "such reports in at least 3 different calendar years of the window").** The manual does not say whether the calendar year is the year of publication or the year the cases occurred. For influenza, invasive_pneumococcal_disease, japanese_encephalitis and kala_azar, the cited reports were published in 3 different years of the window and also describe cases from 2016 or later, so both readings give `endemic`. For invasive_haemophilus_influenzae_disease, the three reports were published in 2018, 2021 and 2025, but their case periods are 2012-2013, 2012-2016 and not stated. Under a case-year reading the class could fall to `sporadic`. This id is out of scope either way (`not_zoonotic`).
7. **invasive_pneumococcal_disease, `zoonotic_ref`.** The bold (zoonotic) status of Streptococcus pneumoniae is read from the derived capture `taylor_2001__pathogen_database_bold` (p003: zoonotic = yes). The plain-text appendix pages do not show bold type. With `woah=no_page` this makes the disease zoonotic and, being endemic, a benchmark-only in-scope disease (manual 9.2). The author may want to confirm the bold marking against the PDF.
8. **Unlisted or non-zoonotic aquatic and human-only diseases, `host_stratum`.** For non-zoonotic ids (fish diseases; H. influenzae), none of the 9.5 codes fits the decision question. These cells are `not_classified` (see above). The universe stage needs no stratum for out-of-scope diseases.

## Batch b17

# Notes: pass1, stage B universe, batch b17

## Disease names without a synonym row

- "Lassa fever" (tiwari_2025_priority_zoonoses p6 and p10, OCR text). The name is in the paper's long list of 40 candidate zoonoses, not in its top-10 priority list. The synonym table has "Lassa" (who_ihr_2005_consolidated) and "Lassa virus" (cdc_nndss_nnc_2026) for lassa_fever. No row was written from this name; on_priority for lassa_fever comes from the top-10 list (p1), which does not include it.
- "Leptospirosis (L. interrogans)" (woah_disease_pages__index p1, a second WOAH disease-page title). This was used only as an index entry. No row was written from it.

## Registered governing sources not available, and cells made unlocated

None affects a universe cell in this batch. `ihip_casedef_manual` has no text folder, but its register row says it is RESOLVED: the 2024 P and L sets are the current IHIP lists. `idsp_pform_casedef_2024_v20240627` is a superseded version-check copy and is not in the analysis set. on_idsp_p and on_idsp_l were read from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024` (manual 9.1). on_animal_schedule and schedule_group were read from the Schedule substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144; DEV-9). No section-38 notification is registered.

## Sources whose absence made universe cells not_classified

- lead_in_blood `endemicity`: there is no `pubmed_india_2016_2026__lead_in_blood` capture and no other Indian report source among the folders. (This is also not an infectious agent, so 9.4 hardly applies.)
- `host_stratum` for keystone_virus_disease, la_crosse_virus_disease, lassa_fever, lead_in_blood, legionellosis and leprosy: none has a WOAH disease page or Terrestrial Manual chapter (9.5 source 1). None of the captured PubMed records for these diseases says anything about animal hosts in India (9.5 source 2). Keystone and La Crosse have 0 records. Lassa's 3 records do not describe its reservoir. Legionellosis records describe environmental water sources only. Among the leprosy records, only PMID 30658215 mentions animals, and it refers to wild armadillos in North America. Coding one of the three strata would need outside knowledge, so these cells are not_classified. Leprosy is in scope (see below), so its stratum is needed for G2 and remains open for adjudication.
- koi_herpesvirus_disease `host_stratum`: the WOAH disease page has no host section. The WOAH Aquatic Manual chapter 2.3.6 that it links is not among the texts. Also, 9.5 does not say whether farmed or ornamental fish (koi carp) count as a "domestic animal species (livestock, poultry, companion or working animal)". The disease is not zoonotic, so the stratum has no use in the analysis.

## Cases where a manual rule did not settle a value

1. lassa_fever, `benchmark_flags` = `ihr` (manual 9.1, 6.1). IHR Annex 2 (who_ihr_2005_consolidated p47, OCR) prints "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)". Manual 6.1 (ruling R12) says that a name printed in brackets after a slot is not a listing. However, 6.1 is written for the Indian lists, and this entry is a disease group rather than one of the slot entries 6.1 defines. 9.1 asks only whether the benchmark "list[s] the disease". I coded `ihr` because Annex 2 names Lassa in a closed list, not an "e.g." list. The synonym table also maps the IHR name "Lassa" to lassa_fever. If adjudication applies R12 to benchmarks, the flags would be `us_nndss` only. A similar question arises for us_nndss: cdc_nndss_nnc_2026 p7 names "Keystone virus disease", "La Crosse virus disease" and "Lassa virus" in footnotes 2 and 3. Those footnotes enumerate the conditions under the table entries "Viral hemorrhagic fevers" and "Arboviral diseases". I treated them as list entries. None of these three flags changes in_scope.
2. eu_zoo (Directive 2003/99/EC Annex I B, eu_dir_2003_99 p8) lists "viruses transmitted by arthropods" as a class. This class does not name KFD, La Crosse or Keystone, so no `eu_zoo` flag was given (9.1: "the benchmarks that list the disease").
3. `zoonotic_ref` woah=no_page for la_crosse_virus_disease, keystone_virus_disease and kyasanur_forest_disease (manual 9.3). Neither the WOAH disease-page index nor the Terrestrial Manual contents has an entry named for these diseases. However, the contents list two group chapters whose texts are not among the folders: 3.10.1 "Bunyaviral diseases of animals (excluding Rift Valley fever and Crimean-Congo haemorrhagic fever)" and 3.10.5 "Zoonoses transmissible from non-human primates". 9.3 does not say whether a group chapter counts as "a WOAH Terrestrial Manual chapter" for a disease it may mention. I coded no_page. This does not change the primary zoonosis decision for KFD (taylor=yes). For Keystone and La Crosse, taylor=no (neither species appears in the Taylor table). Their exclusion as not_zoonotic would change only if such a chapter states that the agent infects humans. Both are exotic and benchmark-only, so they would be excluded anyway as benchmark_only_exotic.
4. koi_herpesvirus_disease, `zoonotic_ref` woah=no (9.3; DEV-11). The WOAH page gives no description of the disease. It does carry chapter links, so it is not the empty stub that DEV-11 defines, and it makes no statement that humans are infected. I consulted Taylor (absent, so taylor=no). koi_herpesvirus_disease `endemicity`: WAHIS reports India "Disease never reported / Absent" (latest Jul-Dec 2025), and under 9.4 WAHIS alone decides the animal leg. This holds even though PubMed PMID 35490338 (2022) is titled "First report on the occurrence of cyprinid herpesvirus 3 in koi carp ... in India". I recorded the conflict; the value is exotic.
5. leptospirosis, woah=yes. The WOAH disease page is an empty stub (DEV-11: no page), but Terrestrial Manual chapter 3.1.12 exists and decides. For leishmaniosis and leptospirosis I consulted Taylor even though WOAH decided the case, so I wrote taylor=yes rather than not_checked (9.3 allows not_checked only when Taylor was not consulted).
6. leishmaniosis `endemicity`. The human leg was not used because human visceral leishmaniasis is the separate id kala_azar, kept apart under 8.3. The animal leg alone gives endemic: WAHIS shows "No information" in every semester, which is no status, so peer-reviewed reports decide. Animal Leishmania infections were reported in 2017, 2024, 2025 and 2026. These are L. donovani in dogs, goats and cattle. Manual 9.4 does not say whether animal L. donovani infection counts as the WOAH disease "Infection with Leishmania spp."; I counted it. `host_stratum` = both, from the WOAH chapter (the dog is the source reservoir of L. infantum; transmission is by sand-fly vectors). 9.5 asks about India, but the WOAH chapter is not India-specific. Indian reports of dogs as reservoirs (PMID 28327413, 39592395) are consistent with it.
7. leptospirosis `host_stratum` = both. The WOAH chapter supports domestic maintenance (serovar Hardjo in cattle) but does not name wildlife. The wildlife part rests on PMID 42241184 (pathogenic Leptospira in synanthropic black rats and house shrews, Puducherry). 9.5 does not say whether commensal (synanthropic) rodents count as "wildlife".
8. kyasanur_forest_disease `host_stratum` = wildlife_vector_only. The Indian review PMID 33793560 says cattle are only "hypothesised to amplify tick populations". That is not a role as a host of the virus. It names monkeys and small mammals as possible amplifying hosts or reservoirs. PMID 33906997 (ICMR) mentions "domestic animal reservoirs" in a sentence covering both KFD and CCHF, without saying which disease each applies to; I did not count it.
9. leprosy, in_scope = yes. Under the primary rule of 9.3, WOAH has no page and Taylor 2001 prints Mycobacterium leprae in bold, so leprosy counts as zoonotic. It is listed only by us_nndss and is endemic in India, so 9.2 makes it a benchmark-only in-scope zoonosis. Under S1(a) (WOAH-only), it would be out of scope.
10. legionellosis and lead_in_blood are listed only by benchmarks and are not zoonotic under 9.3. I gave the exclusion_reason not_zoonotic: 9.2 names not_zoonotic for listed diseases that fail the zoonosis test, and requires zoonotic status before the benchmark-only endemicity test applies.

## Batch b18

# Stage B universe notes: batch b18 (pass1)

## Disease names without a synonym row

none. (All printed names met map through data/disease_synonyms.csv. "borreliosis and agents thereof", eu_dir_2003_99 p8, maps to the separate id `borreliosis`, so it is not a listing of `lyme_disease`. The WOAH index title "Listeriosis (L. monocytogenes) in wild animals" is a page title, not a list entry.)

## Registered governing sources not available, and cells made unlocated

none for this stage, because no facts or ratings are coded here. For the universe list columns: `ihip_casedef_manual` has no text folder, but its register note says the current IHIP lists are the 2024 P and L sets, which were read. No section-38 notification is registered. `on_animal_schedule` and `schedule_group` were read from the Schedule substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp140-144).

## Sources whose absence made universe cells not_classified

- listeriosis `zoonotic_ref`, which also makes `in_scope` and `exclusion_reason` not_classified. The captured WOAH page `woah_disease_pages__listeriosis` is an empty stub: menus, title and "Links to Code and Manual" with no chapter link, so DEV-11 makes it no page. The Terrestrial Manual contents (`woah_terrestrial_manual__contents`) list no Listeria chapter. But the WOAH animal-diseases index (`woah_disease_pages__index` p1, index page 8) also lists a second page, "Listeriosis (L. monocytogenes) in wild animals", which is not among my folders. So "WOAH has neither" (woah=no_page, 9.3) cannot be shown, and woah=yes or no cannot be read. Taylor 2001 records Listeria monocytogenes as zoonotic. The disease is on no Indian list and is endemic, so it is in scope if and only if WOAH counts it as zoonotic.
- `host_stratum` is not_classified for lernaea_infestation, listeriosis, loose_shell_syndrome, lujo_haemorrhagic_fever, lyme_disease, lymphogranuloma_venereum and malaria. None of my folders holds a WOAH Manual chapter or WOAH page with a host or epidemiology section for these diseases, or a peer-reviewed text that answers the 9.5 question (is a domestic species a maintenance or amplifying host, or named as a source of human infection, and is a wildlife or vector cycle involved?). Specific gaps:
  - Lyme: the WOAH Borreliasis page and the PubMed reviews name ticks (Ixodes) but say nothing about domestic or wildlife hosts.
  - Malaria: the WOAH page names only wildlife reporting.
  - LGV and Lujo: no text on animal hosts at all.
  - Lernaea and loose shell syndrome (fish and shrimp): no host text. 9.5 also does not say whether farmed fish or shrimp count as "domestic animal species (livestock, poultry, companion or working animal)".

## Cases where a manual rule did not settle a value

1. Listeriosis, `eu_ah`. Manual 9.1 defines `eu_ah` as "Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882". The registered text of Reg. 2016/429, Annex II "LIST OF DISEASES" (p174), names "Listeriosis". Reg. 2018/1882 does not name it. I coded `eu_ah` because the 2016/429 list names the disease. If the flag should follow only the 2018/1882 categorised list, listeriosis's `eu_ah` would be dropped. The same Annex II also names "Lumpy skin disease", which 2018/1882 lists too.
2. Lymphogranuloma venereum, `eu_hum`. Decision (EU) 2018/945, Annex I (p4) prints the entry "Chlamydial infection, including Chlamydial lymphogranuloma (venereum) (LGV)", and section 3.6 (p14-15) gives separate LGV clinical and laboratory criteria. Section 6.1's example rule covers "e.g., for example, such as, like", not "including", and 9.1 does not say whether a benchmark name must be its own line. I coded `eu_hum`.
3. Lujo haemorrhagic fever, `us_nndss`. The CDC list entry is "Viral hemorrhagic fevers" (p3). Footnote 2 (p7) lists the diseases it covers: "Viral hemorrhagic fever diseases: ... Lassa virus, Lujo virus, Machupo ...". The footnote is a complete list, not an "e.g." example, so I coded `us_nndss`. 9.1 does not say whether such a footnote counts as listing.
4. Malignant catarrhal fever, `woah` part of `zoonotic_ref`. The WOAH page gives no description of the disease, which DEV-11 counts as no page. But under "Links to Code and Manual" it shows link labels "Terrestrial Code" and "Terrestrial Manual", while the DEV-11 parenthetical describes a stub "with no chapter link". The Manual contents capture lists no MCF chapter. I coded woah=no_page. With taylor=no, MCF is not zoonotic under 9.3 whether woah is no_page or no.
5. Lyme disease, `woah=no`. The captured WOAH page is "Borreliasis" (Borrelia spp., infection with), a page for the genus that includes the Lyme agent. It describes borreliasis as a non-listed wildlife disease and makes no statement that humans are infected, so I coded woah=no (9.3). 9.3 does not say whether a page for the whole genus is "a page for" lyme_disease. Under the primary rule this makes Lyme disease not zoonotic, although Taylor 2001 records B. burgdorferi as zoonotic (S1 broad: zoonotic). Malaria is coded the same way from its WOAH page "Malaria" (Plasmodium spp.), which describes a non-listed wildlife disease and is silent on humans.
6. Malaria, `taylor`. Taylor 2001 records some Plasmodium species as zoonotic (P. knowlesi, P. malariae, P. simium) and others as not zoonotic (P. falciparum, P. ovale, P. vivax). 9.3 does not say how to code a disease_id whose agents are split. I coded taylor=yes because at least one agent of the disease is recorded as zoonotic. This affects only S1 broad, because woah=no already makes malaria not zoonotic under the primary rule.
7. Lymphogranuloma venereum, `taylor=yes`. This comes from the derived bold table `taylor_2001__pathogen_database_bold` p1 ("Chlamydia trachomatis yes"). Bold type cannot be seen in the raw PDF text, so the value depends on the derivation. With no WOAH page, the primary rule makes LGV zoonotic, and because it is a benchmark-only disease and sporadic in India, in scope. The author may wish to confirm the bold marking against the PDF image.
8. Lumpy skin disease, `host_stratum` both or domestic. Cattle and buffalo are the hosts. The WOAH Manual (p1) says transmission is "predominantly by arthropods, natural contact transmission in the absence of vectors being inefficient", but the vectors are mechanical, and 9.5 does not say whether mechanical arthropod transmission counts as "a vector cycle". I coded `both`, because the text says contact transmission without vectors is inefficient, which rules out "no ... vector cycle is needed".
9. Malignant catarrhal fever, `host_stratum` source. 9.5 says "then a peer-reviewed review, preferring Indian evidence". No review in my folders addresses hosts. The basis is an Indian original study (PMID 33604365) that names sheep and goats as "in-contact reservoir hosts", which I accepted as peer-reviewed Indian evidence.
10. WAHIS "latest six-monthly report available at the cut-off" (9.4). The WAHIS India export holds only 3 rows for each 2026 semester, all avian influenza. For lumpy skin disease and maedi-visna I took Jul-Dec-2025 as the latest six-monthly report with an India status for the disease.
11. Maedi-visna, endemicity. WAHIS gives India "Disease absent" in every semester of the window. 9.4 says WAHIS alone then decides the animal leg, which is exotic. Peer-reviewed reports of maedi-visna virus in Indian sheep and goats (PMID 29263606, 2017; 35257804, 2022; 39156799, 2024) were therefore not used. This is recorded because the two sources conflict; the rule itself settles the value.
12. Locally acquired cases (9.4). The PubMed abstracts used for the human legs (listeriosis, Lyme, LGV, malaria) report cases in India and do not say whether they were imported. I counted them as locally acquired because none is stated to be imported. The IDSP weekly outbreak reports are available only as the archive index (`idsp_outbreak_archive__weekly_outbreaks_index`), which holds no disease content. The human legs therefore rest on PubMed alone: the exotic legs (lernaea, loose shell syndrome, Lujo, maedi-visna) and LGV's sporadic class (2 report years: 2020, 2024) could change if official reports were read.

## Batch b19

# Stage B universe, batch b19 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available as text, and cells made unlocated

- `ihip_casedef_manual` has no text folder. The register marks it RESOLVED: the current IHIP lists are the 2024 P and L sets, which were available. No universe cell was left unclassified because of it.
- `idsp_outbreak_archive` (official Indian outbreak reports, manual 9.4 human leg): the only text supplied, `idsp_outbreak_archive__weekly_outbreaks_index`, is the site menu and holds no disease reports. So the official-report part of the human leg could not be read for any disease. No cell became `not_classified` because of this: each coded endemicity was settled from WAHIS and/or the PubMed captures.

## Sources whose absence made universe cells not_classified

- `meningitis` endemicity: no `pubmed_india_2016_2026__meningitis` capture is among my folders, and the IDSP outbreak text has no disease content (above). So neither leg of 9.4 could be read.
- host_stratum for mange, marburg_virus_disease, marteilia_refringens_infection, marteilioides_chungmuensis_infection, measles, melioidosis, meningitis and meningococcal_disease: manual 9.5 takes the stratum from a WOAH Terrestrial Manual chapter or WOAH disease page (host and epidemiology sections) first, then from a peer-reviewed review. For these diseases, either there is no captured WOAH chapter or page with host text (mange and marteilia have empty stub pages, DEV-11; measles, meningitis, meningococcal disease and marteilioides have none), or the WOAH text does not answer the 9.5 decision question (see the melioidosis and Marburg items below). The PubMed captures hold India case records, not host reviews. So the review source 9.5 names is not among my folders.

## Cases where a manual rule did not settle a value

- melioidosis host_stratum (manual 9.5). The WOAH chapter (`woah_terrestrial_manual__melioidosis` p002) describes B. pseudomallei as "an important soil bacterium" with "an extremely broad host range including wildlife, farm animals and humans", and says infection "is thought to occur by inoculation, ingestion or inhalation of environmental organisms". The agent is maintained in the environment, and none of the three codes fits that: `wildlife_vector_only` requires maintenance only in wildlife and/or vectors. The chapter also does not name a domestic animal as a source of human infection. I wrote `not_classified` rather than guess.
- marburg_virus_disease host_stratum (manual 9.5). The Filovirosis page calls it "a non WOAH-listed disease in wildlife reported by Members to the WOAH". It does not say whether a domestic species is ever a maintenance host or a source of human infection, so `wildlife_vector_only` would be an inference. I wrote `not_classified`.
- marburg_virus_disease zoonotic_ref (manual 9.3, applied literally). The Filovirosis page is not an empty stub, because it has a description (DEV-11 does not apply). It makes no statement that humans are infected; "possible threats to animal and public health" describes the purpose of the voluntary report. So the value is `woah=no`, and under the primary rule the disease is not zoonotic (`not_zoonotic`) even though `taylor=yes`. Under S1(b), the broad reading, it would be zoonotic and in scope (it is on the 2024 P and L lists). This is flagged for adjudication.
- measles zoonotic_ref (manual 9.3). There is no WOAH page or Terrestrial Manual chapter for measles, so `woah=no_page`. The Taylor bold table (`taylor_2001__pathogen_database_bold` p007) records Measles virus as zoonotic (`yes`). Under the primary rule measles is therefore zoonotic and in scope. The WOAH index also lists "Morbillivirosis in non-human primates" (`woah_disease_pages__index` p001). It is not captured for measles, and the manual does not say whether it would be a measles page. Flagged for adjudication.
- meningococcal_disease, benchmark flag `ihr` (manual 9.1 and 6.10). IHR Annex 2 (`who_ihr_2005_consolidated` p047, OCR) names "meningococcal disease" as an example: "Other diseases that are of special national or regional concern, e.g. dengue fever, Rift Valley fever, and meningococcal disease". The example rule (6.1, R12) is written for Indian lists, while 6.10 asks only whether the disease is "named in IHR (2005) Annex 2". I coded `ihr` because the disease is named. If examples were excluded for benchmarks as well, the flags would be `eu_hum;us_nndss`. The Annex 2 text is an embedded image, read here from the OCR, and should be checked against the rendered page.
- marburg_virus_disease, benchmark flags (manual 9.1). CDC names "Marburg virus" in the footnote that lists the viral haemorrhagic fever diseases (`cdc_nndss_nnc_2026` p007), so I coded `us_nndss`. IHR Annex 2 names it inside "Viral haemorrhagic fevers (Ebola, Lassa, Marburg)", so I coded `ihr`. EU Decision 2018/945 lists only "Viral haemorrhagic fevers (VHF)" and does not name Marburg (`eu_dec_2018_945` p005, p050), so I did not code `eu_hum`.
- meningitis exclusion_reason (manual 9.2). Meningitis is an all-cause syndrome (manual 8.3; ToT 2020 P list entry 18, `idsp_tot_manual_2020` p041), and its zoonotic_ref also reads not zoonotic. Both `syndrome_or_slot` and `not_zoonotic` would apply; I wrote the more specific `syndrome_or_slot`. The 2024 P and L entry "Meningitis (Meningococcal disease)" maps to `meningococcal_disease` in the synonym table, so `meningitis` is not on the current P or L list.
- mange endemicity (manual 9.4 animal leg). The only synonym row for `mange` is the NLRAD entry, which is limited to five mite agents. PubMed reports of animal mange in India include other mites (Knemidokoptes, Demodex). Read either broadly or only for the five agents, there are reports in at least 3 calendar years, so the value is `endemic` either way. The agents and years are listed in universe_sources.csv.
- melioidosis and mers taylor value. WOAH decides both (`woah=yes`), so 9.3 would allow `taylor=not_checked`. I did consult Taylor and recorded what it shows: B. pseudomallei `yes`; MERS-CoV absent, so `no`.
- endemicity years (manual 9.4). The rule counts reports "in at least 3 different calendar years of the window" without saying whether a year is the publication year or the case year. I counted publication years and, where I could, chose reports whose cases fall in the window. Measles, melioidosis, meningococcal disease and Marek's disease each have reports in 3 or more years on either reading, as far as the abstracts state.

## Batch b20

# Stage B notes: batch b20, pass1

## Disease names without a synonym row

none

## Registered governing sources not available as text, and the cells this made unlocated

none. This stage codes universe cells only. Every list source the universe columns need was among the folders:
`tiwari_2025_priority_zoonoses`, `idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`, `jan_vishwas_act_2026`
(Schedule substituted by serial 65(O), pp. 140-144) and `indiacode_pcicda_2009_as_on_2026_07_01`. No section-38
notification is registered.

## Sources whose absence made universe cells not_classified

- `nairobi_sheep_disease` `zoonotic_ref` (and so `in_scope` and `exclusion_reason`): the captured WOAH Terrestrial
  Manual chapter 3.8.6 (`woah_terrestrial_manual__nairobi_sheep_disease` p1) has no text of its own; it only says "See
  Chapter 3.10.1. Bunyaviral diseases of animals (excluding Rift Valley fever and Crimean–Congo haemorrhagic fever)".
  The WOAH disease page (`woah_disease_pages__nairobi_sheep_disease` p1) has no description, only a link to the Manual.
  Chapter 3.10.1 and the WOAH page "Bunyaviral diseases of animals ..." (both in the indexes,
  `woah_terrestrial_manual__contents` p1 and `woah_disease_pages__index` p1) are not among my folders. Read literally,
  9.3 would give `woah=no` (a chapter exists and makes no statement that humans are infected), but the chapter is only
  a cross-reference to a chapter I could not read, so I did not code it. Taylor is the fallback only for
  `woah=no_page`, so it could not be used.
- `nairobi_sheep_disease` `host_stratum`: same reason. 9.5 puts the WOAH chapter first, and that chapter (3.10.1) is
  not available. The PubMed records describe a tick-borne disease of small ruminants but I did not code the stratum
  from them while the WOAH source that comes first is missing.
- `host_stratum` of `mikrocytos_mackini_infection`, `milky_haemolymph_disease_of_spiny_lobster` and
  `necrotising_hepatopancreatitis`: there is no WOAH disease page with a description and no Terrestrial Manual
  chapter, and the PubMed captures hold 0 records. No source says anything about hosts.

## Cases where a manual rule did not settle a value

- `host_stratum` of aquatic diseases (`monodon_slow_growth_syndrome`, `myxobolus_infection`, and the three above):
  manual 9.5 defines a domestic animal species as "livestock, poultry, companion or working animal". It does not say
  whether farmed shrimp or cultured fish count. The records do describe infections in cultured carp and farmed
  shrimp. Coded `not_classified`.
- `mumps` `host_stratum`: manual 9.5 offers only `domestic`, `both` and `wildlife_vector_only`. None of them fits an
  agent that no registered source names in any animal host. Taylor 2001 records Mumps virus as not zoonotic, and WOAH
  has no page. Coded `not_classified`.
- `necrotising_hepatopancreatitis` `zoonotic_ref`: the WOAH page names the Aquatic Code and Aquatic Manual chapters as
  links but gives no description. The manual 9.3 sentence (DEV-11) is about pages "with no chapter link". DEV-11 in
  `docs/DEVIATIONS.md` lists this id among the stub-only aquatic ids and says Aquatic Manual chapters stay excluded.
  So I coded `woah=no_page` and let Taylor decide (Hepatobacter absent, so `taylor=no`). The `in_scope` result is the
  same under the literal reading (`woah=no`).
- `taylor=` when the agent is not named. Manual 9.3 counts an agent absent from Taylor's database as `taylor=no`. For
  `milky_haemolymph_disease_of_spiny_lobster` no registered text names the agent. The database has no entry for the
  disease, the host (Panulirus, lobster) or the words of the disease name, so I coded `taylor=no`. For
  `monodon_slow_growth_syndrome` the agent component named in PMID 28523918 (Laem-Singh virus) is absent.
- `taylor=` when WOAH decides. Manual 9.3 says `not_checked` if WOAH decided the case and Taylor was not consulted,
  and that Taylor is consulted when S1 needs it. For `woah=yes` (mpox, new_world_screwworm) S1 does not need Taylor,
  so I wrote `not_checked`. For `woah=no` (myxomatosis) S1(b) needs it, so I consulted it: myxoma virus is absent,
  `taylor=no`.
- `host_stratum` codes that rest on a reading of the WOAH text:
  - `myxomatosis` = `both`: Manual chapter p2 says wild rabbits are reservoirs, insects transmit the virus to domestic
    rabbits, and in farms the virus is also transmitted by direct contact. I read this as domestic rabbits
    amplifying, with a wildlife and vector cycle as well.
  - `new_world_screwworm` = `both`: livestock are hosts of the parasite (husbandry wounds, preventive treatment of
    livestock), and the Florida outbreak was found "predominantly in wildlife".
- Endemicity from review statements. Manual 9.4 counts "peer-reviewed reports" of locally acquired cases. It does not
  say whether a review stating that a disease occurs in India counts as a report.
  - `monodon_slow_growth_syndrome` = `sporadic`: animal leg, from the 2017 review PMID 28523918 ("A more recent disease
    of L. vannamei in India is monodon slow growth syndrome").
  - `nairobi_sheep_disease` = `sporadic`: human leg, from the 2021 review PMID 33797610 ("Ganjam virus (GANV) ...
    infections have also been reported in India", in a review of tick-borne diseases among humans).
  - If such review statements do not count, both diseases are `exotic`.
- `mpox` endemicity: only two report years (2023 and 2026) explicitly describe locally acquired human cases in India.
  The 2024 review PMID 38243966 says the disease "also affects normal straight men and women who have no history of
  travel", but does not place that statement in India, so I did not count it. Counting it would give 3 report years
  (2023, 2024, 2026) and so `endemic`. It is a borderline case for the author.
- `nairobi_sheep_disease` animal leg: WAHIS gives a status ("Disease never reported") in every semester, so under 9.4
  WAHIS alone decides that leg (exotic). PubMed records of NSDV genomes from Indian ticks (PMID 40620900, 2025) were
  therefore not used for the animal leg.

## Batch b21

# Notes: universe stage B, pass1, batch b21

## Disease names without a synonym row

- "Salmonellosis (zoonotic salmonella)" (eu_reg_2016_429, Annex II "List of diseases", pdf p174). No row in data/disease_synonyms.csv maps this printed name, so under manual 8.1 it was not counted as an eu_ah listing of non_typhoidal_salmonellosis. The eu_ah flag of non_typhoidal_salmonellosis rests on Implementing Reg. (EU) 2018/1882 only. That Regulation lists only "Infection with Salmonella Pullorum, S. Gallinarum, S. arizonae" (p6), which maps to pullorum_disease. If the controller maps the Annex II name to non_typhoidal_salmonellosis, that disease gains the flag eu_ah.

## Registered governing sources not available, and cells left unlocated

none. Every list source for the batch cells was among the folders: tiwari_2025_priority_zoonoses, idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 (Schedule substituted by serial 65(O), pdf pp140-144) and idsp_tot_manual_2020 (for manual 9.2 (ii)). All seven benchmark list texts were also available. No section-38 notification is registered.

## Sources whose absence made universe cells not_classified

- nosocomial_infections, endemicity: there is no PubMed capture folder for this id, no WAHIS entry and no other registered occurrence source among the folders. Both legs of manual 9.4 could not be read.
- host_stratum (manual 9.5) for nosocomial_infections, oropouche_virus_disease, ostreid_herpesvirus_infection and perinatal_hepatitis_b. None of these has a WOAH disease page or Terrestrial Manual chapter capture. Ostreid herpesvirus is an aquatic disease, and the WOAH Aquatic Manual is not registered. No registered peer-reviewed review among the folders states the host cycle. The two Oropouche PubMed records are 2026 reviews whose abstracts name the midge vector but no maintenance host. The perinatal hepatitis B records do not deal with animal hosts. Strictly, for oropouche_virus_disease the PubMed capture is available but does not settle the stratum: this is a "rule does not settle" case, and the cell was marked not_classified rather than guessed.

## Cases where a manual rule did not settle a value

1. nosocomial_infections, exclusion_reason (manual 9.2). This is a category of infections (EU Decision 2018/945 Annex I lists it under "2. SPECIAL HEALTH ISSUES", p5), not a single disease or agent. Coded not_zoonotic because the 9.3 test fails (woah=no_page, and Taylor 2001 has no entry). syndrome_or_slot could equally apply, but 9.2 defines it only for syndromes and slots on Indian lists. Taylor=no is coded as "absent" (9.3), although Taylor lists agents and nosocomial infections is not an agent.
2. paratuberculosis, zoonotic_ref taylor part (9.3; consulted because S1(b) needs it when woah=no). Taylor 2001 lists only the species "Mycobacterium avium" (bold, zoonotic yes; raw p2, bold table p2). It has no entry for M. avium subsp. paratuberculosis. Coded taylor=no ("absent", agent-level scope kept as the register note asks). If a species-level entry is taken to cover its subspecies, the value would be taylor=yes. The primary rule (woah=no gives not zoonotic) is not affected.
3. paratuberculosis, endemicity human leg (9.4). The WOAH page says paratuberculosis "has not been demonstrated as a zoonosis". Indian peer-reviewed reports describe human MAP infection: PMID 27833911 (2016), PMID 34383243 (2021) and PMID 41488976 (2026). I counted these as "locally acquired human cases", which gives endemic. If human MAP infection is not a human case of the disease, the class falls to the animal leg, sporadic (WAHIS present Jan-Jun-2017 to Jan-Jun-2018 only). 9.4 does not say whether infection with the agent in a disease that is not shown to be zoonotic counts.
4. ovine_epididymitis, endemicity human leg (9.4). PMID 38608221 (2024) reports Brucella ovis in 2.85% of Meghalayan human brucellosis cases. Read literally, this gives sporadic. It conflicts with the WOAH statement "To date, no human cases have been reported" (woah_disease_pages__ovine_epididymitis p1). The rule says nothing on such a conflict. The disease is out of scope (not_zoonotic) either way.
5. nipah_virus_disease, host_stratum (9.5). Pigs are named as the source of human infection in Malaysia and Singapore in 1998-1999. For India, the WOAH page says outbreaks "suggest transmission from bats without an intermediate host". Following the 9.5 decision question ("in India ..."), I coded wildlife_vector_only. If domestic animals named as a source anywhere count, the value would be both. G2 is not triggered because the animal Schedule lists Nipah ((a)15 and (e)3).
6. newcastle_disease, host_stratum (9.5). Coded both from the WOAH page: wild birds "carry the virus without becoming ill" and "have also been shown to have caused outbreaks in domestic poultry". The page does not say in so many words that wild birds maintain the agent. If that wording is not enough for a maintaining wildlife cycle, the value would be domestic.
7. WAHIS "latest six-monthly report available at the cut-off" (9.4). The export's Jan-Jun-2026 and Jul-Dec-2026 semesters hold only three HPAI rows each, with no row for any batch disease. Jul-Dec-2025 was therefore taken as the latest six-monthly report with a status for these diseases. WAHIS "No information" in every semester (Nipah, ovine epididymitis) was read as "no WAHIS status", so peer-reviewed reports decide that leg.
8. oropouche_virus_disease, woah=no_page (9.3). The Terrestrial Manual contents list chapter 3.10.1 "Bunyaviral diseases of animals (excluding Rift Valley fever and Crimean-Congo haemorrhagic fever)". It does not name Oropouche, and its text is not among the folders. With no page or chapter for Oropouche itself, I coded no_page. If that chapter covers Oropouche virus, the woah part would need re-reading.
9. perinatal_hepatitis_b, benchmark_flags and endemicity. "Hepatitis B" in EU Decision 2018/945 (p4) maps to hepatitis_b, not perinatal_hepatitis_b, so there is no eu_hum flag. Endemicity is sporadic on one report (PMID 34583333, 2021), found by screening the 55 captured records' titles and abstracts.

## Batch b22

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

## Batch b23

# Stage B notes, batch b23 (pass1)

## Disease names without a synonym row

None for a new disease. Names met only as evidence for ids of this batch (no row was written from them; each is a printed form of a batch disease, not a new disease):
- WAHIS India rows: "Coxiella burnetii (Inf. with) (Q fever)", "Pathogenic rabbit lagoviruses (Inf. with) (Rabbit haemorrhagic disease)", "Porcine reproductive and respiratory syndrome virus (Inf. with)", "Rabies virus (Inf. with)", "Ranavirus (Inf. with)(2009-)", "Red sea bream iridovirus (Inf. with) (-2024)", "Megalocytivirus pagrus 1 (Inf. with) (2025-)", "Rift Valley fever virus (Inf. with)", "Taenia solium (Inf. with) (Porcine cysticercosis)".
- WOAH disease page titles: "Ranavirosis", "Megalocytivirus pagrus1".
- woah_aahc_ch1_3 p004 "Infection with red sea bream iridovirus" (the chapter 1.3 entry used for the `woah` flag is p022 "Infection with Megalocytivirus pagrus 1", which has a synonym row).

## Registered governing sources not available

- `ihip_casedef_manual`: no text folder; the register records it as resolved (the 2024 P and L sets are the current IHIP lists), so `on_idsp_p` / `on_idsp_l` were read from `idsp_pform_casedef_2024` and `idsp_lform_casedef_2024`.
- Section-38 notifications: none registered, so `on_animal_schedule` rests on the Schedule substituted by Act 8 of 2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).
No universe cell became unlocated for these.

## Sources whose absence made universe cells not_classified

- `host_stratum` of `powassan_virus_disease`, `ranavirus_infection`, `red_sea_bream_iridoviral_disease`: manual 9.5 needs a WOAH Terrestrial Manual chapter or WOAH disease page (host and epidemiology sections), then a peer-reviewed review. Powassan has no WOAH page or chapter; the ranavirus and red sea bream iridovirus pages are empty stubs and have no Terrestrial Manual chapter (Aquatic Manual chapters are not a 9.5 source and not among my folders); the captured PubMed records for the three hold no review of host range or maintenance. For ranavirus and RSIV, whether farmed or ornamental fish and amphibians are "domestic animal species (livestock, poultry, companion or working animal)" is also not settled by 9.5.

## Cases where a manual rule did not settle a value

1. `rift_valley_fever` `benchmark_flags` `ihr`: IHR Annex 2 (who_ihr_2005_consolidated p047, OCR) names Rift Valley fever only as an example: "Other diseases that are of special national or regional concern, e.g. dengue fever, Rift Valley fever, and meningococcal disease." Manual 6.10 and section 3 (D10) say "named in IHR (2005) Annex 2", but 9.1 says "the benchmarks that list the disease" and 6.1 (R12) says a name given only as an example of a slot is not a listing (6.1 is written for the Indian dimension-1 lists). I coded `ihr` (named in Annex 2, as 6.10 words it); without it the flags would be woah;eu_ah;us_nndss;us_nlrad.
2. `ranavirus_infection` and `red_sea_bream_iridoviral_disease` `zoonotic_ref` `woah=no_page`: manual 9.3 (DEV-11) treats a page "whose text gives no description of the disease" as no page, but its parenthetical describes a stub "with no chapter link". These two captured pages give no description of the disease but do list Aquatic Code and Aquatic Manual chapter links. I applied the main clause (no description = no page; no Terrestrial Manual chapter exists), so Taylor decided (no entry: taylor=no). Read literally as pages, they would be woah=no; either way they are not zoonotic under the primary rule.
3. `pullorum_disease` `zoonotic_ref` `woah=no`: the WOAH page and Manual chapter (p002) say S. Gallinarum and S. Pullorum "are considered to pose a minimal zoonotic risk". 9.3 does not say whether "minimal zoonotic risk" is a statement that the agent is zoonotic or infects humans; I read it as neither (no statement that humans are infected), so woah=no.
4. `taylor=` for diseases WOAH decided (woah=yes or woah=no): 9.3 allows `not_checked` only when Taylor was not consulted. I consulted the derived Taylor table for every batch disease, so I recorded its value (porcine_cysticercosis: Taenia solium not bold, taylor=no; q_fever, rabies, rift_valley_fever: yes). These values do not change the primary rule or S1.
5. `porcine_cysticercosis` `endemicity`: 9.4's human leg counts "locally acquired human cases"; I counted human infection with the agent Taenia solium (taeniasis, neurocysticercosis) as human cases of this disease_id (WOAH name "Infection with Taenia solium (Porcine cysticercosis)"). The animal leg is exotic because WAHIS gives "Disease never reported" for the whole window, although peer-reviewed reports of infected pigs in India exist; WAHIS alone decides that leg. If human T. solium cases do not count, the class would be exotic.
6. `ranavirus_infection` `endemicity`: WAHIS gives "Disease never reported" for India from Jan-Jun-2016 to Jan-Jun-2018 and "No information" afterwards. I treated this as WAHIS giving a status in the window, so WAHIS alone decides the animal leg (exotic), and the peer-reviewed report of ranavirus in marine ornamental fish in India (PMID 29291228, 2017) was not used. 9.4 does not say whether a window that is mostly "No information" counts as "a status".
7. `red_sea_bream_iridoviral_disease` `endemicity`: WAHIS shows presence in 2018-2019 and 2024 under "Red sea bream iridovirus (Inf. with) (-2024)"; the latest six-monthly report (Jul-Dec-2025) under the renamed "Megalocytivirus pagrus 1 (Inf. with) (2025-)" says "No information". I read the latest report as not showing presence, so not endemic (sporadic).
8. `q_fever` `endemicity`: WAHIS gives Domestic "Disease absent" in every report of the window, so the animal leg is exotic although peer-reviewed reports of C. burnetii in Indian livestock exist (WAHIS first, 9.4); the class is endemic from the human leg.
9. `host_stratum` for diseases that are not zoonotic (PRRS, pullorum, RHD): 9.5's question ("or is it named as a source of human infection") is written for zoonoses; I applied its first limb (domestic maintenance host, plus any stated wildlife or vector cycle). For RHD I took the European rabbit (Oryctolagus cuniculus) as the domestic rabbit species; the chapter does not say "domestic".
10. `us_nlrad`: the USDA NLRAD text has notifiable and "Monitored Diseases" sections; I counted entries in either section as listed (Q fever, porcine cysticercosis and PRRS are under "Monitored Diseases: Terrestrial", p004; ranavirus under "Monitored Diseases: Aquatic", p006). Without the monitored sections those four ids would lose `us_nlrad`.

## Batch b24

# Notes: stage B batch b24 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available, and the cells this made unlocated

none. This stage codes universe cells only. Every list source the list columns need was among my folders: tiwari_2025_priority_zoonoses, idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 (Schedule substituted by serial 65(O), Gazette pp. 140-144) and all seven benchmark lists. No section-38 notification is registered.

## Sources whose absence made universe cells not_classified

- sari endemicity: there is no literature capture for sari (no pubmed_india_2016_2026__sari folder). WAHIS does not cover it, and the IDSP outbreak archive capture holds only the index page, with no disease content. So no human-leg or animal-leg source of manual 9.4 was available.
- host_stratum for sari, rubella, sars, salmonellosis_abortusovis, salmonid_alphavirus_infection and saprolegnia_parasitica_infection: no WOAH Terrestrial Manual chapter or WOAH disease page with host or epidemiology text, and no peer-reviewed review among my folders states the host cycle (manual 9.5).
  - salmonellosis_abortusovis: the disease page is an empty stub, the chapter 3.8.9 capture is only a cross-reference to Chapter 3.10.3 (not captured), and the literature capture has 0 records.
  - salmonid_alphavirus_infection: the disease page gives no description, and the literature capture has 0 records. Its Aquatic Code chapter 10.5 (in woah_aahc_ch1_3) is not a source that 9.5 names.
  - saprolegnia_parasitica_infection: no WOAH page or chapter. The only literature record (PMID 41028389) is a field study, not a review, and concerns S. aenigmatica.
  - sars: the literature capture has no review stating the host cycle. PMID 40965989 (a modelling study) names bats as SARS-CoV-1 hosts but says nothing about domestic animals.
  - rubella and sari: see the next section.

## Cases where a manual rule did not settle a value

- host_stratum for rubella and sari. Manual 9.5 asks whether "a domestic animal species (livestock, poultry, companion or working animal) act[s] as a maintenance or amplifying host of the agent". `wildlife_vector_only` requires that "the agent is maintained only in wildlife and/or arthropod vectors". No source among my folders names an animal or vector host for rubella virus. SARI is a syndrome with no single agent. None of the three codes is supported, so I wrote not_classified.
- salmonellosis_abortusovis zoonotic_ref. Manual 9.3 says "`woah=no` if such a chapter or page exists and states that it is not zoonotic or makes no statement that humans are infected". Applied literally, this gives woah=no: Terrestrial Manual chapter 3.8.9 exists, and its whole text is "See Chapter 3.10.3. Salmonellosis". That chapter (3.10.3, listed in woah_terrestrial_manual__contents p001) is not among my folders. The disease page is an empty stub with only a generic "Manual Chapter on Diseases" link (DEV-11). If the adjudicator reads chapter 3.8.9 as standing for chapter 3.10.3, woah may change, and with it in_scope (the disease is on the Schedule, group c).
- salmonid_alphavirus_infection zoonotic_ref. DEV-11 counts as no page a WOAH page "whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link)". This page gives no description but carries chapter links (Aquatic Code 10.5, Aquatic Manual 2.3.8). I counted it as a page that "makes no statement that humans are infected" (woah=no). Reading it as no page gives woah=no_page with taylor=no, so the classification (not zoonotic) is the same either way.
- sars zoonotic_ref and in_scope. The primary rule of 9.3 ("zoonotic if `woah=yes`, or `woah=no_page` and `taylor=yes`") makes sars not zoonotic. WOAH has no SARS page or chapter (its index has a SARS-CoV-2 page, which maps to a different disease_id), and Taylor 2001 has no SARS-associated coronavirus entry. Benchmark text outside 9.3 (eu_dec_2018_945 p039: "persons with exposure to wildlife or other animals considered a reservoir of SARS-CoV") was not used. The author may wish to check this result under S1 or by rule.
- sari zoonotic_ref: taylor=no is recorded because a syndrome has no agent entry in the database (9.3 "absent"). Exclusion is syndrome_or_slot (9.2), which does not depend on the zoonosis reference.
- Exclusion reason for benchmark-only non-zoonoses (salmonid_alphavirus_infection, schmallenberg_virus_infection). Manual 9.2 names `not_zoonotic` for non-zoonotic diseases "on the Schedule or the IDSP lists", and `benchmark_only_exotic` for exotic benchmark-only zoonoses. It names no reason for a benchmark-only non-zoonosis. I used `not_zoonotic`.
- benchmark_flags, schmallenberg_virus_infection: usda_nlrad_2026 p002 prints "Infection with orthobunyaviruses, Simbu serogroup† (Akabane virus, Schmallenberg virus)". Schmallenberg is named in brackets within a group entry. Manual 6.1 (examples in brackets are not entries) governs the Indian lists. Manual 9.1 asks only for "the benchmarks that list the disease" and does not say whether a name in brackets counts. I counted it as listed (us_nlrad).
- benchmark_flags, scrapie: eu_reg_2016_429 Annex II (p174) lists only the group "Transmissible spongiform encephalopathies (TSE)" and does not name scrapie. eu_reg_2018_1882 does not name it either. I did not flag eu_ah.
- benchmark_flags, salmonellosis_abortusovis: the generic salmonellosis entries in eu_dir_2003_99 ("salmonellosis and agents thereof") and cdc_nndss_nnc_2026 map to non_typhoidal_salmonellosis in the synonym table, which keeps it apart (manual 8.3). I did not flag them.
- endemicity, saprolegnia_parasitica_infection: the only literature record (PMID 41028389, 2025) reports a saprolegniasis outbreak in Eastern India whose agent was identified as Saprolegnia aenigmatica, not S. parasitica. I did not count it as a report of this disease, so the code is exotic.
- host_stratum, rinderpest: WOAH Chapter 3.1.21 calls rinderpest a disease of domestic cattle, yaks and buffaloes, and says wild ungulates "might also be affected". It states no wildlife cycle maintaining the agent, so I coded `domestic`.
- endemicity window: I counted human-leg reports by publication year within 2016-2026, and chose reports whose cases also fall in the window where the abstract dates them.

## Batch b25

# Notes: stage B, pass1, batch b25

## Disease names without a synonym row

none

## Registered governing sources not available, and the cells this made unlocated

none (stage B codes universe cells only; no facts or ratings were written)

## Sources whose absence made universe cells not_classified

- silicosis `endemicity`: no PubMed literature capture (`pubmed_india_2016_2026__silicosis`) is among the text folders, and WAHIS gives no status, so neither leg of manual 9.4 could be read.
- silicosis `host_stratum`: WOAH has no page or chapter (indexes checked) and no peer-reviewed host review is among the folders (manual 9.5).
- shigellosis `host_stratum`: WOAH has no page or chapter (indexes checked); the only peer-reviewed evidence among the folders is the 9.4 occurrence capture (`pubmed_india_2016_2026__shigellosis`), whose abstracts give no statement on animal maintenance or amplifying hosts or animal sources of human infection, so no review exists to read under manual 9.5.
- The five slots (`slot_any_other`, `slot_national_or_regional_concern`, `slot_other_zoonoses`, `slot_state_specific_disease`, `slot_unusual_syndromes`) `zoonotic_ref`, `endemicity`, `host_stratum`: see the next section.

## Cases where a manual rule did not settle a value

1. Slots and the reference columns. Manual 6.1: "Slot entries (`slot_state_specific_disease`, `slot_unusual_syndromes`, `slot_any_other`) are never diseases." Manual 9.3-9.5 classify "the disease or its agent". A slot has no agent, so no WOAH page, Taylor entry, WAHIS row or literature capture can be read for it. `zoonotic_ref`, `endemicity` and `host_stratum` are written `not_classified` for all five slots (9.1 has no other marker for a cell that cannot be classified). `in_scope` = `no` and `exclusion_reason` = `syndrome_or_slot` follow from 9.2 ("syndromes and slots are `syndrome_or_slot`"), which does not need those cells.
2. Slot `benchmark_flags`. Manual 9.1 gives the flags of "the benchmarks that list the disease". I gave a slot the flag of the benchmark list that prints it as its own entry: IHR Annex 2 "Other diseases that are of special national or regional concern" (`who_ihr_2005_consolidated` p47, OCR text) -> `ihr`; Directive 2003/99/EC Annex I B "4. Other zoonoses and zoonotic agents" (`eu_dir_2003_99` p8) -> `eu_zoo`. The three IDSP ToT slots are printed on no benchmark list -> `none`.
3. `eu_ah` for `shiga_toxin_producing_e_coli_infection`. Regulation (EU) 2016/429, Annex II "List of diseases" (`eu_reg_2016_429` p174), names "Verotoxigenic E. coli". Implementing Regulation (EU) 2018/1882 (`eu_reg_2018_1882` p1, recital 1) says "Annex II to Regulation (EU) 2016/429 was amended by Commission Delegated Regulation (EU) 2018/1629". The 2018/1629 text is not registered, and the 2018/1882 Annex table does not name VTEC. Manual 9.1 defines `eu_ah` as "Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882" and does not say which text decides when they differ. I coded `eu_ah` from the registered Annex II entry, read literally. If the amended Annex II governs instead, the flag would drop.
4. `on_priority` for STEC. "Shiga toxin-producing Escherichia coli" is one of the 40 diseases that `tiwari_2025_priority_zoonoses` considered (p6, p10 OCR), but it is not among the top 10 (p1 OCR). So `on_priority` = `no` (manual 9.1: "named in the list of 10").
5. WAHIS "latest six-monthly report available at the cut-off" (manual 9.4) for sheep pox and goat pox. The WAHIS India union export has Jan-Jun-2026 and Jul-Dec-2026 rows for avian influenza only. I took Jul-Dec-2025, the latest semester that gives this disease a status (Present), as the latest report.
6. Simbu serogroup endemicity: the window and the scope of the entry. Manual 9.4 counts "peer-reviewed reports ... in at least 3 different calendar years of the window" (ADD-3: distinct report years). The 2016 report (PMID 27374486) describes Oya virus isolates from 1986 and human samples of unstated date. The 2018 report (PMID 30149496) gives no isolation dates. I counted them by report year. If the infection itself had to fall in the window, no leg would show a dated in-window case, and the class could be `exotic`. Both reports name Oya, Cat Que and Balagodu viruses as Simbu serogroup orthobunyaviruses. I counted them under the printed entry "Infection with orthobunyaviruses, Simbu serogroup" (`usda_nlrad_2026`), whose bracket names Akabane and Schmallenberg viruses only as examples. I did not count Shamonda virus found in Aedes larvae (PMID 42034850, 2026) as an animal case, because the larvae are vectors. Counting it would give 3 animal-leg report years and the class `endemic`.
7. Simbu serogroup `host_stratum` = `both`. The WOAH chapter does not use the words "maintenance" or "amplifying host" for Akabane or Schmallenberg virus. It states that these viruses mainly affect cattle, sheep and goats, that ruminants are viraemic, and that transmission is by insect vectors. I read this as a domestic host plus a vector cycle.
8. `exclusion_reason` for benchmark-only diseases that are not zoonotic (silicosis: `us_nndss` only; Simbu serogroup: `us_nlrad` only). Manual 9.2 gives `not_zoonotic` for non-zoonotic diseases on the Indian lists, and `benchmark_only_exotic` only for zoonoses. It names no reason for a non-zoonotic benchmark-only disease. I used `not_zoonotic`, the only reason that fits.
9. Taylor 2001 when WOAH = no. Manual 9.3 says `not_checked` applies when "WOAH decided the case and Taylor was not consulted (consult it whenever S1 needs it)". For sheep pox and goat pox and for the Simbu serogroup (woah=no), S1 (b) needs Taylor, so I consulted it: the agents are absent, so `taylor=no`. For STEC (woah=yes), neither S1 variant needs Taylor: `taylor=not_checked`.

## Batch b26

# Stage B universe, batch b26 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this made unlocated

- `idsp_pform_casedef_2024_v20240627` (superseded version-check copy, not in the analysis set; register note) and
  `ihip_casedef_manual` (register: resolved, no separate manual; the 2024 P and L sets are the current lists) have no
  text folder. Neither is the current list (manual 9.1), so no `on_idsp_p` / `on_idsp_l` cell was affected.
- No section-38 notification is registered; `on_animal_schedule` is read from the Schedule substituted by Act 8 of
  2026, serial 65(O) (`jan_vishwas_act_2026` pp. 140-144).
- No universe cell was made unlocated by a missing list source.

## Sources whose absence made universe cells not_classified

- `snake_bite` `endemicity`: no PubMed India 2016-2026 capture (`pubmed_india_2016_2026__snake_bite`) is among my
  folders, and WAHIS has no row; no peer-reviewed or official Indian surveillance text was available for either leg
  (the `idsp_outbreak_archive__weekly_outbreaks_index` capture is only a list of weekly links, with no report text).
  Manual 9.4 is also written for infections ("locally acquired cases"), which snake bite is not.
- `host_stratum` (all 10 diseases): no WOAH Terrestrial Manual chapter or WOAH disease page with host or
  epidemiology text, and no peer-reviewed review addressing the 9.5 decision question, is among my folders for 9 of
  the 10 diseases. See also the next section.

## Cases where a manual rule did not settle a value

1. `host_stratum` (manual 9.5). For the bee, fish and crustacean diseases (`slow_bee_paralysis_virus`,
   `small_hive_beetle_infestation`, `spring_viraemia_of_carp`, `soft_shell_syndrome`, `spherical_baculovirosis`)
   the 9.5 list of domestic animals ("livestock, poultry, companion or working animal") does not say whether managed
   honey bees, farmed fish or farmed crustaceans count, and the decision question is asked "in India", where WAHIS
   and the PubMed captures show no occurrence of most of them. For `small_hive_beetle_infestation` the WOAH page
   (p001: "Honey bees were domesticated before recorded history") and Terrestrial Manual chapter 3.2.4 describe
   colonies of honey bees as the host, but 9.5 does not settle whether that makes the host "domestic". For
   `smallpox`, `snowshoe_hare_virus_disease`, `st_louis_encephalitis` and `snake_bite` no source text addresses
   hosts in India. For `spotted_fever_rickettsiosis` (in scope) the PubMed abstracts report spotted fever group
   rickettsiae in ticks and fleas collected from domestic animals (PMIDs 34994782, 43061635, 37512886) and in
   rodents (PMID 42573341), and dog ticks as the vector of Boutonneuse fever (PMID 32809749, an archived reference entry), but no text
   states that a domestic animal species is a maintenance or amplifying host or a named source of human infection,
   nor that domestic infection is incidental; `both` and `wildlife_vector_only` cannot be told apart without
   outside knowledge. All 10 cells are `not_classified`.
2. `zoonotic_ref` of `spring_viraemia_of_carp` (manual 9.3, DEV-11). The captured WOAH page has no description of
   the disease, but it is not the literal stub of 9.3: under "Links to Code and Manual" it links Aquatic Code
   chapter 10.9 and Aquatic Manual chapter 2.3.9, whereas 9.3 describes the stub as having "no chapter link".
   docs/DEVIATIONS.md DEV-11 lists `spring_viraemia_of_carp` among the 32 aquatic stub-only ids that are
   `woah=no_page`, and its rationale is the empty description; coded `woah=no_page` (then `taylor=no`, agent absent).
   Read literally the other way it would be `woah=no`; the result (not zoonotic) is the same.
3. `zoonotic_ref` of `slow_bee_paralysis_virus` (manual 9.3). WOAH has a general "Diseases of bees" page (captured
   as `woah_disease_pages__small_hive_beetle_infestation`) stating "None of the disease of bees is infectious to
   humans", but it names only the six WOAH-listed bee diseases, not slow bee paralysis virus, and the WOAH index has
   no page for that virus. Coded `woah=no_page;taylor=no`; read as a page for all bee diseases it would be
   `woah=no`. Either way not zoonotic.
4. `zoonotic_ref` of `spotted_fever_rickettsiosis` and `snowshoe_hare_virus_disease` (manual 9.3, agent matching in
   Taylor 2001). Spotted fever rickettsiosis is a group with several agents; every Rickettsia species in the Taylor
   appendix (12 species, including Rickettsia conorii and R. rickettsii, p003) is recorded zoonotic, so `taylor=yes`
   whichever species is taken; the captured abstracts link R. conorii to spotted fever in India (PMID 32134015). Snowshoe hare virus has no entry (only California encephalitis virus is listed), so
   absence gives `taylor=no` under 9.3.
5. `benchmark_flags` `us_nndss` for `snowshoe_hare_virus_disease` and `st_louis_encephalitis` (manual 9.1). The CDC
   list names them in footnote 3 to its "Arboviral diseases" entry (`cdc_nndss_nnc_2026` p007; entry p003), an
   enumeration of the arboviral conditions rather than an "e.g." example, so they were counted as named by the list.
   Manual 6.1's own-entry rule is written for the Indian lists; 9.1 does not say whether a benchmark footnote
   enumeration counts.
6. `endemicity` of `small_hive_beetle_infestation` (manual 9.4). WAHIS reports India as "No information" in every
   semester; 9.4 does not say whether "No information" is a WAHIS status. Both readings give `exotic` (no WAHIS
   presence; PubMed 2016-2026 capture has 0 records).
7. `endemicity` of `smallpox` (manual 9.4). PMID 34362412 (2021) describes osteomyelitis variolosa in Indian
   patients, a sequela of smallpox infection from before eradication; it is not a locally acquired case in the
   2016-2026 window, so the human leg is exotic.
8. `endemicity` window (manual 9.4) for `spotted_fever_rickettsiosis`: 9.4 counts reports "in at least 3 different
   calendar years of the window" without saying whether publication year or case year counts. The reports used
   (PMIDs 32134015, 36636298, 40693676, 43142109; 2020, 2022, 2025, 2026) are published in the window and,
   where dates are stated, describe cases in the window (43142109: Oct 2019 to Oct 2024), so either reading gives
   `endemic`. PMIDs 27514949 and 30139305 were not used because their cases date from 2010-2012 and 2006-2008.
9. `spherical_baculovirosis` endemicity is `sporadic` from one animal-leg report (PMID 34914968, 2022, wild mud crab
   in India). On the Schedule as "Monodon baculovirus." ((k)12), mapped by the synonym table.

## Batch b27

# Notes: universe stage B, batch b27 (pass1)

## Disease names without a synonym row

I did not write rows for these names. I matched each one to a disease in this batch only through an alternative name that does have a synonym row, as stated below.

- "Taura syndrome in crustaceans" (eu_reg_2016_429 p174, Annex II). It has no synonym row. The `eu_ah` flag for taura_syndrome rests on eu_reg_2018_1882 p8, "Infection with Taura syndrome virus", which does have a synonym row.
- "Trypanosoma evansi (Inf. with) (Surra)" (WAHIS India exports, used for the surra endemicity basis). It has no synonym row. It names the same agent as the Schedule entry "Surra (Trypanosoma evansi)".
- "Taura syndrome virus (Inf. with)" (WAHIS India exports, used for the taura_syndrome endemicity basis). It has no synonym row.

## Registered governing sources not available to me, and the cells this affected

- `ihip_casedef_manual` (human, rank 2) has no text folder. As manual 9.1 says, I read `on_idsp_p` and `on_idsp_l` from the 2024 P- and L-form sets. If the IHIP manual turns out to be a later version of these lists, these cells may change.
- `idsp_pform_casedef_2024_v20240627` is registered but has no text folder. I read `on_idsp_p` from `idsp_pform_casedef_2024`.
- No section-38 notification and no NADRS or Bharat Pashudhan list is registered. `on_animal_schedule` comes from the substituted Schedule only (`jan_vishwas_act_2026` pp. 140-144).
- No facts are coded at this stage, so no cell is unlocated.

## Sources whose absence made universe cells `not_classified`

- streptococcal_toxic_shock_syndrome, `zoonotic_ref`: there is no WOAH page or chapter, so manual 9.3 sends the case to the Taylor 2001 fallback. Taylor classifies agents. No text among my folders names the causative species of "Streptococcal toxic-shock syndrome": the CDC entry gives only the syndrome name. Taylor records Streptococcus species both ways (some zoonotic, some not), so I could not choose a Taylor entry without outside knowledge.
- streptococcal_toxic_shock_syndrome, `endemicity`: no PubMed capture (`pubmed_india_2016_2026__streptococcal_toxic_shock_syndrome`) is among my folders, and WAHIS gives no status. Neither leg can be assessed.
- streptococcal_toxic_shock_syndrome, `in_scope` and `exclusion_reason`: manual 9.2 needs zoonotic status and endemicity. Both are `not_classified`.
- `host_stratum` is `not_classified` for eight diseases: staphylococcus_aureus_infection, staphylococcus_aureus_visa, staphylococcus_aureus_vrsa, strangles, streptococcal_toxic_shock_syndrome, streptococcus_iniae_infection, syphilis and taura_syndrome.
  - None of them has a WOAH Terrestrial Manual chapter or a WOAH disease page with a description among my folders.
  - The only other material is the per-disease PubMed record sets made for 9.4. I found no peer-reviewed review in them that states the host role in India. Manual 9.5 names a review as the second source, so I did not code the stratum from primary reports.

## Cases where a manual rule did not settle a value

1. **surra `zoonotic_ref` (manual 9.3).**
   - The chapter text: woah_terrestrial_manual__surra p3 says "Surra is not known as a zoonotic disease, however, some rare human cases have been described, notably in India".
   - The conflict: under 9.3, "states that ... infects humans" gives `woah=yes`, but "states that it is not zoonotic" gives `woah=no`.
   - What I coded: `woah=yes`, because the chapter reports human infection and "not known as" is not a statement that it is not zoonotic.
   - Effect: under `woah=no`, surra would be out of scope (`not_zoonotic`), because Taylor has no T. evansi entry.
   - Adjudication is needed.
2. **taura_syndrome WOAH page (manual 9.3, DEV-11).**
   - What the page shows: woah_disease_pages__taura_syndrome p1 gives no description of the disease. Under the heading "Links to Code and Manual" it shows Aquatic Code and Aquatic Manual chapter links.
   - The ambiguity: the DEV-11 sentence describes an empty page as one "with no chapter link". However, the DEV-11 record in docs/DEVIATIONS.md lists taura_syndrome among the stub-only aquatic ids that are `woah=no_page`.
   - What I coded: `woah=no_page`, with Taylor deciding.
   - The surra and swine vesicular disease pages are also stubs. Their Terrestrial Manual chapters decide those cases.
3. **Taylor recorded although WOAH decided (manual 9.3).** I consulted Taylor for surra and swine vesicular disease and recorded the result (`taylor=no` and `taylor=yes`) rather than `not_checked`. 9.3 reserves `not_checked` for "Taylor was not consulted". The result does not change either decision.
4. **Taylor agent-level matches (manual 9.3).**
   - strangles was matched through the species "Streptococcus equi". Taylor gives no subspecies, while the disease agent is S. equi subsp. equi.
   - staphylococcus_aureus_visa and staphylococcus_aureus_vrsa were matched through "Staphylococcus aureus". Taylor does not record resistance phenotypes.
5. **swine_vesicular_disease `eu_ah` (manual 9.1).**
   - The conflict: eu_reg_2016_429 p174 (Annex II as published in OJ L 84) lists "Swine vesicular disease", but eu_reg_2018_1882 p1 says Annex II was amended by Delegated Regulation (EU) 2018/1629. That amending text is not registered or available to me. The 2018/1882 annex does not list swine vesicular disease.
   - What I coded: `eu_ah`, from the literal text of 2016/429 that I have.
   - Under a reading that uses only the amended list, the flag would be dropped, and only `us_nlrad` would remain.
6. **staphylococcus_aureus_infection `us_nndss` (manual 6.1, 9.1).**
   - What the list shows: cdc_nndss_nnc_2026 p6 prints "Staphylococcus aureus infection" on its own line as a condition heading. Below it come the notifiable sub-items "Vancomycin-intermediate (VISA)" and "Vancomycin-resistant (VRSA)".
   - What I coded: I counted the heading line as the entry for staphylococcus_aureus_infection, and each sub-item for its own id.
   - The other reading: if the heading is only a group heading, staphylococcus_aureus_infection is on no benchmark list. It would then not belong in the universe, and no exclusion reason fits that case.
7. **S. aureus in eu_dec_2018_945 (manual 6.1).**
   - Where it appears: S. aureus is named only in the case definition "Blood stream infection due to specific pathogens" (p71) and in the antimicrobial-resistance reporting text (p72). Both belong to the special health issues of Annex I, not to an Annex I disease entry.
   - What I coded: no `eu_hum` flag for the three S. aureus ids.
8. **Latest WAHIS six-monthly report (manual 9.4).**
   - What the export shows: the India exports contain rows for Jan-Jun 2026 and Jul-Dec 2026, but only for high-pathogenicity avian influenza.
   - What I coded: for surra and taura_syndrome I took Jul-Dec 2025 as the latest six-monthly report that gives these diseases a status.
9. **Calendar years of reports (manual 9.4).**
   - What I did: I counted each PubMed record once, by its `year` field.
   - Where this matters: for strangles, PMID 40655359 appears in both the 2024 and 2025 bins of the capture (year field 2025). Counted once, strangles has reports in 2 years (2025, 2026), which gives `sporadic`.
10. **What counts as a locally acquired case (manual 9.4).**
    - staphylococcus_aureus_vrsa animal leg: I counted reports of VRSA isolated from animals in India as animal cases, including:
      - the 2017 buffalo skin and nasal swabs (PMID 28717308)
      - the 2025 milk, nasal and wound swabs (PMID 40750650)
      - the 2026 raw bovine milk (PMID 42700875)
    - If only clinical cases count, the animal leg has fewer qualifying years. The human leg alone (2016, 2023) would then give `sporadic`.
    - streptococcus_iniae_infection: the human case report (PMID 39390880) describes "an elderly male from India" without stating where he acquired the infection. I counted it as locally acquired.
    - I did not count the 2022 fish gut-microbiome record (PMID 35859219) as a report of a case.
11. **Non-zoonotic diseases out of scope (manual 9.2).**
    - streptococcus_iniae_infection and taura_syndrome are on the Schedule but have `woah=no_page;taylor=no`. syphilis is benchmark-only with `woah=no_page;taylor=no`.
    - I coded all three `in_scope=no`, `exclusion_reason=not_zoonotic`. For syphilis, 9.2 does not name the reason for a non-zoonotic benchmark-only disease; `not_zoonotic` is the only reason that fits.

## Batch b28

# Stage B pass 1, batch b28: notes

## Disease names without a synonym row

none

## Registered governing sources not available to me, and the cells this left unlocated

none for the list columns. Every list source needed for `on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule` and `schedule_group` was available: tiwari_2025_priority_zoonoses (top 10 in the abstract, p001 OCR), idsp_pform_casedef_2024, idsp_lform_casedef_2024, jan_vishwas_act_2026 (Schedule substituted by serial 65(O), pp. 140-144) and indiacode_pcicda_2009_as_on_2026_07_01. No section-38 notification is registered. ihip_casedef_manual is registered with no file (resolved as the 2024 P/L sets, ruling R68), so it is not a missing list.

## Sources whose absence made universe cells not_classified

- toxic_shock_syndrome, `zoonotic_ref`: no WOAH disease page and no Terrestrial Manual chapter (woah_disease_pages__index p001, woah_terrestrial_manual__contents p001), so Taylor 2001 decides (9.3), but Taylor classifies agents and none of my texts names the agent of "Toxic-shock syndrome (non-Streptococcus)" (cdc_nndss_nnc_2026 p007 prints the name only). I did not supply the agent from outside knowledge. `in_scope` and `exclusion_reason` are therefore not_classified as well (9.2 needs the zoonosis status).
- toxic_shock_syndrome, `endemicity`: no PubMed India capture (pubmed_india_2016_2026__toxic_shock_syndrome is not among my folders), no WAHIS status, and nothing in the IDSP outbreak archive index; the human leg of 9.4 cannot be read.
- `host_stratum` not_classified for tetanus, tetrahedral_baculovirosis, tick_borne_encephalitis, tilapia_lake_virus_infection and toxic_shock_syndrome: no WOAH disease page or Terrestrial Manual chapter that describes hosts (the TBE and TiLV pages give no description; see below), and no peer-reviewed review among my PubMed captures answers the 9.5 question for these agents (tetrahedral baculovirosis: 0 records; tetanus: no record on animal hosts of Clostridium tetani; TBE: no Indian record on TBE virus hosts; TiLV: not consulted further because of the point below; TSS: no capture).
- tilapia_lake_virus_infection and tetrahedral_baculovirosis, `host_stratum`: the 9.5 decision question names "livestock, poultry, companion or working animal" and does not say whether farmed fish or shrimp count as a domestic animal species; manual 9.5 does not settle this, so I did not classify.

## Cases a manual rule did not settle (manual section quoted)

1. Empty or near-empty WOAH disease pages (9.3, deviation DEV-11: "A WOAH disease page whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link) is not a page for this rule").
   - toxoplasmosis: the page "Toxoplasmosis (T. gondii)" has only the name and "Links to Code and Manual" (link labels "Terrestrial code", "Terrestrial manual" printed in the text extract; I could not tell from the text whether they link to a chapter; the Terrestrial Manual contents has no toxoplasmosis chapter). Coded woah=no_page.
   - tilapia_lake_virus_infection: the page has "Listed Disease", the name and "Technical Disease Card", no description and no "Links to Code and Manual" heading. Coded woah=no_page (no description).
   - tick_borne_encephalitis: the page has two sentences on its reporting status ("a non WOAH-listed disease in wildlife reported by Members to the WOAH, through the voluntary annual report") and its technical name, but no description of the disease (agent biology, hosts or signs). It is not the exact stub DEV-11 describes. I read the rule's test ("gives no description of the disease") as met and coded woah=no_page (then taylor=yes, zoonotic, but exotic, so `benchmark_only_exotic`). If the page counts as a page, woah=no and the exclusion reason becomes `not_zoonotic`; in_scope is `no` either way.
2. eu_ah for trichinellosis (9.1 `benchmark_flags`: "`eu_ah` (Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882)"). The registered 2016/429 text prints Annex II "LIST OF DISEASES" with "Trichinellosis" (eu_reg_2016_429 p174), but recital (1) of 2018/1882 (eu_reg_2018_1882 p001) says Annex II "was amended by Commission Delegated Regulation (EU) 2018/1629", applying from 21 April 2021; 2018/1629 is not registered, and the 2018/1882 Annex table does not list trichinellosis. The manual does not say which version of Annex II the flag reads. I flagged eu_ah from the printed Annex II of the registered text (union of the two registered texts' lists); the trichomonosis eu_ah flag rests on the 2018/1882 Annex (p005) and is not affected.
3. "The latest six-monthly report available at the cut-off" (9.4 animal leg). The WAHIS India export has Jan-Jun-2026 and Jul-Dec-2026 rows only for avian influenza. I took the latest six-monthly report for each disease as Jul-Dec-2025, the latest semester with a row for it. For tilapia_lake_virus_infection that report says "No information" (Present in Jan-Jun-2025 and earlier semesters), so endemic is not met and the animal leg is sporadic. If "latest report" meant the latest report giving a status, TiLV would be endemic; it is out of scope (not zoonotic) either way.
4. Human leg "reports ... in at least 3 different calendar years of the window" (9.4). I counted publication years of peer-reviewed reports that describe human cases in India. For trichinellosis only PMID 33652039 (2021; 11 cases diagnosed 2008-2019 at a North India tertiary centre) is a report of cases; PMID 41528407 (2026) reports Trichinella spiralis seropositivity in immunosuppressed patients without clinical cases, and PMID 40303099 (2024, a pig study) mentions "recent trichinellosis outbreaks in humans" in north India without reporting them. I did not count the last two, so the human leg is sporadic, not endemic. The 2021 abstract does not say in words that the cases were locally acquired, but it reports Indian patients and no travel.
5. Trichinellosis animal leg: WAHIS gives "Disease never reported / Absent" for India in every semester 2016-2025, so under 9.4 WAHIS alone decides the animal leg (exotic), although peer-reviewed reports in the PubMed capture describe Trichinella in Indian pigs and wild carnivores (PMIDs 40303099, 38377066, 40854631).
6. Toxoplasmosis host stratum (9.5: "then a peer-reviewed review, preferring Indian evidence"). The review PMID 27722099 names cats as definitive hosts and cat faeces as the source of human infection. The statement that wild and domestic non-felids are intermediate hosts with rodents as reservoir hosts comes from a primary study (PMID 38114841), not a review. Coded `both`; on the review alone it would be `domestic`.
7. Taylor 2001 for diseases WOAH decided (9.3: "`not_checked` if WOAH decided the case and Taylor was not consulted"). I consulted Taylor for every disease and recorded its value rather than `not_checked`.
8. A narrative list in idsp_tot_manual_2020 p180 ("Major public health zoonotic disease in India are Rabies, Brucellosis, Toxoplasmosis, ...") is not the ToT zoonotic-disease group of p39 or the P/L lists of pp40-41. I did not count it for 9.2 (ii). Toxoplasmosis is in scope anyway, as an endemic benchmark-only zoonosis.

## Batch b29

# Notes: universe stage B, batch b29 (pass1)

## Disease names without a synonym row

none

## Registered governing sources not available, and cells left unlocated

none. The list sources for every list column were available: tiwari_2025_priority_zoonoses (on_priority, OCR text pp1 and 10),
idsp_pform_casedef_2024 and idsp_lform_casedef_2024 (on_idsp_p, on_idsp_l), jan_vishwas_act_2026 pp140-144 (on_animal_schedule,
schedule_group; no section-38 notification is registered), idsp_tot_manual_2020 pp39 and 41 (ToT lists and zoonotic-disease
group, for 9.2 (ii)). The texts of all seven benchmark lists of 9.1 were available.

## Sources whose absence made universe cells not_classified

- tuberculosis_other_than_m_bovis, zoonotic_ref and host_stratum: no WOAH capture (disease page or Manual chapter) exists for
  this disease_id among my folders. The Mammalian tuberculosis page and chapter (woah_disease_pages__tuberculosis,
  woah_terrestrial_manual__tuberculosis) were captured for `tuberculosis` (and `bovine_tuberculosis`), and the own-disease
  capture rule does not let me cite them for this id; whether "tuberculosis other than in point A" (eu_dir_2003_99 p8) is
  covered by that page is not stated in any text. Hence in_scope and exclusion_reason are not_classified (9.2 needs
  zoonotic_ref; the disease is benchmark-only, eu_zoo, and endemic).
- turbot_reddish_body_iridovirus_infection, zoonotic_ref and host_stratum: the WOAH index lists a "Megalocytivirus pagrus1"
  disease page (woah_disease_pages__index p001), and usda_nlrad_2026 p5 prints TRBIV inside the entry "Infection with
  Megalocytivirus pagrus 1"; that page's text (captured for red_sea_bream_iridoviral_disease) is not among my folders, so
  woah cannot be coded yes/no/no_page. Taylor has no iridovirus entry. Hence in_scope and exclusion_reason are
  not_classified, as the prompt requires; note that in_scope would be `no` under either outcome (benchmark-only, us_nlrad,
  and exotic: benchmark_only_exotic if zoonotic, not_zoonotic otherwise); only the exclusion reason is open.
- undiagnosed_haemorrhagic_fevers, endemicity: no PubMed capture exists for this id (no
  pubmed_india_2016_2026__undiagnosed_haemorrhagic_fevers folder); host_stratum: no WOAH page or chapter and no review.

## Cases where a manual rule did not settle a value

- host_stratum for non-zoonotic agents (tropilaelaps_infestation, varroosis, turkey_rhinotracheitis,
  trivittatus_virus_disease) and for turbot_reddish_body_iridovirus_infection: manual 9.5 asks whether "a domestic animal
  species (livestock, poultry, companion or working animal) act[s] as a maintenance or amplifying host of the agent, or is
  it named as a source of human infection". For honey bees (Tropilaelaps, Varroa) and farmed fish (TRBIV) the manual does
  not say whether they are a "domestic animal species" in its list; for aMPV (turkey rhinotracheitis), the Manual chapter
  names poultry hosts and other birds (pheasants, gulls, parakeets; p001) but does not state whether a wild-bird cycle
  maintains the agent (domestic vs both); for Trivittatus virus no WOAH text or review is available. Written
  not_classified (no guess). For all of these except TRBIV the disease is out of scope (not_zoonotic or no list), so the
  stratum is not used.
- WAHIS "No information" (manual 9.4, animal leg "WAHIS first"): for tularemia, tropilaelaps_infestation, varroosis,
  turkey_rhinotracheitis and Megalocytivirus pagrus 1 every India row 2015-2025 reads "No information / No information". I
  read this as WAHIS giving no status, so peer-reviewed reports decide the leg (none found: all exotic). 9.4 does not
  define whether "No information" is a status.
- tropilaelaps_infestation endemicity: the only PubMed record (PMID 42180038, 2026) reports Tropilaelaps mites on an Apis
  dorsata swarm intercepted on a ship bound for the USA whose bee lineage traced to southern India. It is not a report of a
  locally acquired case in India (9.4); counting it would be an inference, so the class is exotic.
- trypanosomosis endemicity: WAHIS changed the disease name in 2022 ("Trypanosomosis (tsetse-transmitted) (-2021)", Present
  2015-2021, to "Trypanosoma Brucei, T. Congolense, T. Simiae and T. Vivax (Inf. with) (2022-)", Absent 2023-2025). I read
  both as the same disease (both match the WOAH and USDA names mapped to trypanosomosis). The latest report (Jul-Dec-2025)
  is absent, so sporadic, not endemic.
- tuberculosis and tuberculosis_other_than_m_bovis, WAHIS: the Schedule entry and WAHIS rows "Mycobacterium tuberculosis
  complex" are mapped to bovine_tuberculosis by data/disease_synonyms.csv (8.3), so they were not used for these two ids
  (tuberculosis on_animal_schedule = no; endemicity from PubMed). The tuberculosis WOAH reference is the Mammalian
  tuberculosis page captured for `tuberculosis`. With these mappings `tuberculosis` is a benchmark-only (eu_hum;us_nndss)
  endemic zoonosis and therefore in scope (9.2); "Zoonotic tuberculosis" in tiwari_2025 is ranked 11th (p10), not in the
  top 10 (p1).
- trivittatus_virus_disease benchmark_flags: Trivittatus virus disease is printed only in footnote 3 of cdc_nndss_nnc_2026
  (p7), which lists the conditions of the "Arboviral diseases" entry; coded us_nndss (the footnote defines the entry, it is
  not an "e.g." example). turbot_reddish_body_iridovirus_infection: TRBIV is printed with its own emergency-incident mark
  inside the usda_nlrad_2026 entry "Infection with Megalocytivirus pagrus 1" (p5); coded us_nlrad. Manual 9.1 does not
  say whether the own-entry rule of 6.1 applies to benchmark lists.
- undiagnosed_haemorrhagic_fevers: printed only in brackets after the ToT slot "Unusual Syndromes NOT Captured Above"
  (idsp_tot_manual_2020 p41), not on the 2024 P/L lists or any benchmark list; it is a syndrome, so in_scope = no,
  exclusion_reason = syndrome_or_slot (9.2), although it is also not zoonotic under 9.3.
- trypanosomosis on the Schedule: entry (a)23 is printed "Trypnosomiasis" (jan_vishwas_act_2026 p141), mapped to
  trypanosomosis by the synonym table (DEV-9 note in 8.3). The ToT manual p180 sentence naming "Trypanosomiasis" among
  major zoonoses is narrative, not the ToT zoonotic-disease group (p39), and was not used.

## Batch b30

# notes.md — stage B universe, batch b30, pass1

## Disease names without a synonym row
none

## Registered governing sources not available, and the cells this made unlocated
none for this stage. Stage B writes universe cells only. All list sources it needs were among my folders: the 2024 P and L sets, the Jan Vishwas Act 2026 Schedule, the priority paper, and all seven benchmark texts. No section-38 notification is registered.

## Sources whose absence made universe cells not_classified
- endemicity of viral_haemorrhagic_fevers and waterborne_disease_outbreaks: neither has a pubmed_india_2016_2026 capture among my folders, so there is no human-leg evidence. WAHIS gives no status for either, and no peer-reviewed animal report is available. The IDSP outbreak archive folder (idsp_outbreak_archive__weekly_outbreaks_index) is a week index with no disease content. As a result, in_scope and exclusion_reason for viral_haemorrhagic_fevers are also not_classified: 9.2 needs the endemicity of a benchmark-only zoonosis.
- host_stratum of venezuelan_haemorrhagic_fever, vibrio_anguillarum_infection, vibriosis, viral_encephalopathy_and_retinopathy, viral_haemorrhagic_fevers, viral_haemorrhagic_septicaemia, waterborne_disease_outbreaks and welders_anthrax: none of my folders holds a WOAH chapter or page with host/epidemiology text for these, or a peer-reviewed review (9.5). The VHS WOAH page has no host text, and the Aquatic Manual chapter it links is not registered or available.

## Cases where a manual rule did not settle a value (manual sections quoted)
1. benchmark_flags, us_nndss, for venezuelan_haemorrhagic_fever and welders_anthrax. cdc_nndss_nnc_2026 p007 names "Guanarito" only in footnote 2 ("Viral hemorrhagic fever diseases: ... Guanarito ...") and "welder's anthrax" only in footnote 1 ("Anthrax subclassifications: ... welder's anthrax"). Manual 9.1 says only "the benchmarks that list the disease". The own-entry rule of 6.1 ("its own line or numbered item"; examples are not listings) is written for the Indian lists. I coded us_nndss because the footnotes enumerate in full the conditions that require notification; they are not "e.g." examples. Under the stricter 6.1 reading, both cells would have no us_nndss flag. venezuelan_haemorrhagic_fever would then be `none`, and welders_anthrax would be `none` and on no list at all, which 9.2 gives no exclusion reason for.
2. benchmark_flags, eu_ah, for vesicular_stomatitis. Reg. (EU) 2016/429 Annex II (eu_reg_2016_429 p174) lists "Vesicular stomatitis", but Implementing Reg. (EU) 2018/1882 does not name it. Manual 9.1 defines eu_ah as "Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882" and does not say how to combine them when they differ. I coded eu_ah because the text of 2016/429 names the disease.
3. zoonotic_ref, vibriosis (taylor=yes). Taylor 2001 classifies species, not the genus-level "vibriosis". 7 of its 9 Vibrio species are zoonotic. V. cholerae (no) belongs to the separate disease cholera; V. cincinnatiensis is no. 9.3 does not say how to read a disease that has several agents.
4. zoonotic_ref, viral_haemorrhagic_fevers (taylor=yes). This is a group entry. Every agent that the IHR Annex 2 entry names (Ebola, Lassa, Marburg) is zoonotic in Taylor, so I coded yes; 9.3 does not cover group entries. Manual 6.1 / 9.2 may treat the entry as a syndrome ("syndromes and slots are syndrome_or_slot"). I did not use that reason, because the prompt asks for 9.2 to be applied to the row's cells.
5. exclusion_reason, waterborne_disease_outbreaks. I coded syndrome_or_slot: the entry is an outbreak category, not a disease (9.2: "syndromes and slots are syndrome_or_slot"). Its zoonotic_ref (woah=no_page;taylor=no) would otherwise give not_zoonotic.
6. zoonotic_ref, viral_haemorrhagic_septicaemia (woah=no). The WOAH page gives no description of the disease but links Aquatic Code chapter 10.10 and Aquatic Manual chapter 2.3.10. DEV-11 counts a page as an empty stub only when it has "no chapter link", so this page counts as a page. It makes no statement that humans are infected. The pages for VEE and vesicular stomatitis have no chapter link, so they are empty stubs under DEV-11; their Terrestrial Manual chapters decide instead.
7. zoonotic_ref, welders_anthrax (taylor=yes). None of my texts names the agent. CDC classes welder's anthrax under anthrax. Taylor records both Bacillus anthracis and Bacillus cereus as zoonotic, so the value is the same whichever agent is meant. Endemicity is exotic: the one PubMed record (PMID 31211665) describes Bacillus cereus-group "anthrax-like" infection in newborns from healthcare kits. It does not report welder's anthrax, so I did not count it as a case.
8. endemicity, viral_encephalopathy_and_retinopathy (exotic). The one peer-reviewed record (PMID 28970971, 2017 review) says "Recent outbreaks have been reported in ... India" without a date. 9.4 needs locally acquired cases in the window (1 Jan 2016 to 2026-12-31), and this text does not show any.
9. host_stratum, vesicular_stomatitis (both). The WOAH chapter says that "The mechanism of transmission of the virus is unclear". It also records isolation from sandflies and mosquitoes, transmission from black flies to pigs and cattle, and historical endemicity in feral pigs. 9.5 does not say whether this counts as a wildlife or vector cycle that "also maintains the agent". I read it as yes (both); the alternative is domestic.
10. zoonotic_ref, where WOAH decided (VEE, vesicular stomatitis). I consulted Taylor and recorded taylor=yes rather than not_checked (9.3: not_checked "if WOAH decided the case and Taylor was not consulted").

## Batch b31

# notes.md - stage B universe, batch b31, pass1

## Disease names without a synonym row

- "Equine encephalomyelitis (Eastern and Western)" (eu_reg_2018_1882 p6, the EU listed-disease entry). Its only synonym row maps it to eastern_equine_encephalomyelitis. No row maps it to western_equine_encephalomyelitis, so eu_ah is NOT in the benchmark_flags of western_equine_encephalomyelitis (manual 8.1: "Never invent an id or a mapping"). If the controller adds a western_equine_encephalomyelitis row for this entry, WEE gains eu_ah.
- "White spot disease in crustaceans" and "Yellowhead disease in crustaceans" (eu_reg_2016_429 p175, Annex II) have no synonym row. No cell depends on them: eu_ah for white_spot_disease and yellowhead_disease comes from the mapped eu_reg_2018_1882 entries ("Infection with white spot syndrome virus", "Infection with yellow head virus").

## Registered governing sources not available to me, and cells made unlocated

- ihip_casedef_manual: registered, no file (register note: resolved; the 2024 P and L sets are the current IHIP lists, ruling R68). No cell affected.
- idsp_pform_casedef_2024_v20240627: superseded version-check copy, not a governing source; not in my folders. No cell affected.
- No section-38 notification is registered. on_animal_schedule is read from the Schedule substituted by Act 8 of 2026, serial 65(O) (jan_vishwas_act_2026 pp. 140-144; checked against indiacode_pcicda_2009_as_on_2026_07_01).
- Universe stage only: no facts or ratings, so no cell was unlocated.

## Sources whose absence made universe cells not_classified

- host_stratum, white_spot_disease, white_tail_disease, xenohaliotis_californiensis_infection, yellowhead_disease: the WOAH pages have no host or epidemiology text (DEV-11 stubs). No Terrestrial Manual chapter exists; Aquatic Manual chapters are excluded (P2-R47). The PubMed captures hold no review on the hosts. All four are out of scope (not_zoonotic) whatever the stratum.
- host_stratum, yellow_fever: the WOAH page (a non-listed wildlife disease page) says nothing about hosts. No Terrestrial Manual chapter. No PubMed record in the capture describes the host cycle. Out of scope (not_zoonotic).
- host_stratum, yersiniosis: same situation. The WOAH page (Yersiniosis enterocolitica) has no host text, and no record in the capture describes a maintenance host or a source of human infection. Out of scope (not_zoonotic).

## Cases where a manual rule did not settle a value

1. Aquatic WOAH pages and DEV-11 (manual 9.3: "A WOAH disease page whose text gives no description of the disease (only the site's menus, the disease name and the heading "Links to Code and Manual" with no chapter link) is not a page for this rule: it counts as no page"). The pages for white_spot_disease, white_tail_disease, xenohaliotis_californiensis_infection and yellowhead_disease give no description of the disease. But under "Links to Code and Manual" their text lists Aquatic Code and Aquatic Manual chapter titles, so the parenthetical "with no chapter link" is not literally met. I coded woah=no_page. The main clause (no description) is met, and DEVIATIONS.md DEV-11 names all four ids as empty stubs. Read literally the code would be woah=no. Either way they are not zoonotic (taylor=no; Taylor 2001 does not list the agents), and in_scope = no / not_zoonotic.
2. yellow_fever and yersiniosis: WOAH zoonotic designation (manual 9.3: woah=no "if such a chapter or page exists and states that it is not zoonotic or makes no statement that humans are infected"). Both pages are non-listed wildlife-disease pages with a short description. Their only human-related words are the boilerplate "possible threats to animal and public health", which I did not read as a statement that humans are infected. So woah=no, and under the primary rule both are not zoonotic (in_scope = no, not_zoonotic), even though yellow_fever is an entry on the 2024 P list (no. 32) and L list (no. 33). Taylor 2001 records both agents as zoonotic, so S1(b) (broad) would make both zoonotic. The yersiniosis page is the Y. enterocolitica page only. A separate WOAH "Yersiniosis pseudotuberculosis" page is on the WOAH index but was not captured for this id.
3. white_tail_disease endemicity (manual 9.4: endemic or sporadic need WAHIS showing the disease "present (any form of "present", including limited to zones)"; exotic is "WAHIS absent, never reported, or last occurrence before 2016"). WAHIS gives "Disease suspected and limited to one or more zones" (status Suspected, domestic) for most semesters from Jan-Jun-2018 to Jul-Dec-2023, and "Disease absent" in 2016-2017 and 2025. "Suspected" is neither "present" nor one of the listed exotic statuses. I coded exotic because WAHIS never shows the disease present in the window. Out of scope (not_zoonotic).
4. yersiniosis endemicity (manual 9.4: reports of "locally acquired" animal or human "cases"). The PubMed capture reports the agent in Indian beef and pork samples (PMID 28919685, 2017) and in oral swabs of wild snakes in Mizoram (PMID 40557088, 2025). It holds no report of a human case or of an animal case of disease. I did not count agent detection in food or carriage as a case, so I coded exotic. If detection counts, the animal leg would be sporadic.
5. Latest WAHIS six-monthly report (manual 9.4: "the latest six-monthly report available at the cut-off"). The WAHIS export has 2026 semester rows only for highly pathogenic avian influenza. For every other disease I took Jul-Dec-2025 as the latest six-monthly report. This gives white_spot_disease endemic: Present in Jul-Dec-2025 and in every semester since 2016.
6. Benchmark entries named in a footnote (manual 9.1: "the benchmarks that list the disease"). The CDC 2026 list names "Arboviral diseases" as a condition. Its footnote 3 enumerates the conditions, among them "West Nile virus disease, neuroinvasive and non-neuroinvasive" and "Western equine encephalitis virus disease, neuroinvasive and non-neuroinvasive". The list is exhaustive, not "e.g.", and both names have synonym rows from cdc_nndss_nnc_2026, so I counted us_nndss for west_nile_fever and western_equine_encephalomyelitis. IHR Annex 2 (p47, OCR text only) names "Yellow fever" and "West Nile fever" as their own entries in the algorithm's list. Dengue and Rift Valley fever appear there only as "e.g." examples.
7. zika_virus_disease host_stratum (manual 9.5; no WOAH page or Terrestrial Manual chapter). Coded wildlife_vector_only from the peer-reviewed review PMID 29386734 (2018, Med J Armed Forces India; pubmed_india_2016_2026__zika_virus_disease p1). It states that the virus is "transmitted by Aedes mosquitoes" and "exists in sylvatic form with spillovers to humans". No record names a domestic animal as host or source. The review is not Indian evidence on the hosts; the capture holds none.
