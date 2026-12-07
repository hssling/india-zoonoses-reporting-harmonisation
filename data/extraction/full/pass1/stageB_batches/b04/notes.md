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
