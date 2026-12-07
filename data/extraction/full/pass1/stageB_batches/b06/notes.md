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
