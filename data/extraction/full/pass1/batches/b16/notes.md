# Notes: pass1, batch b16

Diseases: swine_vesicular_disease, tetanus, toxoplasmosis, trichinellosis, trichomonosis.

## Disease names without a synonym row

none

## Registered governing sources not available to me, and cells made unlocated

none. Every governing source of both sides (manual 2.2) had a text folder among my folders. `ihip_casedef_manual` has no
folder, but its register note says it is resolved: there is no separate manual, and the 2024 P and L sets are the
current lists. So no cell is unlocated because of it.

## Sources whose absence made universe cells `not_classified`

- toxoplasmosis `zoonotic_ref`: the WOAH page "Toxoplasmosis (T. gondii)" is an empty stub, which counts as no page
  (DEV-11). The WOAH index (woah_disease_pages__index p1) also lists a second page, "Toxoplasmosis (in wild animals)".
  That page was not captured, and its folder is not among mine. The Terrestrial Manual contents list no
  toxoplasmosis chapter. Without that page, `woah` could be yes, no or no_page, so the cell is `not_classified`.
  Taylor 2001 records Toxoplasma gondii as zoonotic (taylor_2001__pathogen_database_bold p6). As a result,
  `in_scope` and `exclusion_reason` are `not_classified` (manual 9.2 needs the zoonosis decision of 9.3).
- toxoplasmosis `host_stratum`: manual 9.5 takes the WOAH page or chapter first. The only captured page is a stub, and
  the uncaptured wild-animal page could be the first-order source, so the cell is `not_classified`.
- tetanus `host_stratum`: WOAH has no page or chapter, and none of my reference folders has a peer-reviewed review on
  the host relationship of Clostridium tetani, so the cell is `not_classified`.

## Cases where a manual rule did not plainly settle a value or rating

1. Manual 2.3 M1 ("Being named on a later or different instrument's list does not carry an instrument's generic
   procedures over to the disease ... The side is then unlocated for that dimension, never absent") against manual
   10 ("an absent animal side is a gap (G4/G5)"). Swine vesicular disease, trichinellosis and trichomonosis are named
   only on the animal Schedule. No human governing source names them at all, whether as an entry, an example or in
   narrative. I read M1 as applying only where the instrument names the disease other than as an entry (the ToT
   example case). So I coded these human sides as **absent**, not unlocated, which gives G4 or G5. If M1 is meant to
   reach every disease that is not on a human instrument's list, then human dimensions 2-9 of these three diseases
   would be unlocated, and dimensions 2-8 would become not_determinable.
2. Toxoplasmosis human side. The disease is an own entry on the 12-disease list of
   `ncdc_sssz_operational_guidelines_2023` (p12), so that instrument's generic SSSZ provisions apply to it (rank 3).
   G1 makes dimensions 1-9 not_applicable whatever the facts are, but the facts were still coded:
   - dimension 4: "real time basis" (p29) was coded `immediate`, as wording meaning "at once" (6.4).
   - dimensions 5-6: no case definition of toxoplasmosis was found.
     - p26 says only that, for toxoplasmosis, "the IDSP case definition should be followed", and the 2024 P and L sets
       have none.
     - The generic SSSZ enrolment definition (p20, 3.6.1) is a patient-eligibility rule for "priority zoonotic
       diseases" as a group. Under the M2 wording on broader groups, it is not a tier label of the disease.
     - Both sides are therefore absent.
   - dimension 7: the ZDPHI chapter's "Laboratory Diagnosis" section (p227) was read as the laboratory criterion of
     the disease (manual 2.4 A: "case definition or laboratory criterion"). The SSSZ test tables (p22) add no other
     token.
   - dimension 9: the SSSZ p23 AIIMS role ("can play a key role ... joint outbreak investigations of zoonotic disease
     outbreaks with the State Health, Animal Husbandry ...") was coded `discretionary`.
   - Passages on the veterinary SSS (pp34-39) assign duties to animal-sector actors in a human-only instrument, so no
     facts were taken from them (2.1).
3. Animal dimension 3, practitioner. Section 4(3) of the Act, in its in-force India Code text (p7), carries the
   footnote marker of the Act 8 of 2026 substitution inside the sentence. To keep square brackets out of the quote,
   the quote stops before the marker, and the recipient words are given as a `cite=` in the dimension-3 rationale.
   For the same reason, the owner duty of section 4(1) is quoted from "which he or it has reason to believe", leaving
   out the bracketed substituted words "Every owner, any other person, non-governmental organisation or local
   authority".
4. Animal dimension 8, unit. Section 4(1) asks for a report on an individual animal and section 4(2) for "reporting
   any outbreak". I coded `individual_case+outbreak`. No platform is named ("in writing" is not a named paper form
   or register), so no platform row was written.
5. `benchmark_flags`, `eu_ah`. The flag was read from the in-force list: the Annex table of Implementing Regulation
   (EU) 2018/1882. That Regulation (recital 1) records that Annex II of 2016/429 was amended by Delegated Regulation
   (EU) 2018/1629. The registered 2016/429 text is the original 2016 Annex II, which still names swine vesicular
   disease and trichinellosis (p174). The 2018/1882 table does not. So `eu_ah` was set for trichomonosis only. If the
   original 2016 Annex II is meant, then swine vesicular disease and trichinellosis would also carry `eu_ah`.
6. Trichinellosis endemicity. The WAHIS status "Absent / Disease never reported" in every semester decides the animal
   leg (9.4, WAHIS first), even though peer-reviewed studies report Trichinella in Indian pigs. The human leg has one
   clear case report (PMID 33652039, 2021), so the class is `sporadic`. A 2024 animal study that mentions human
   outbreaks only as background, and a 2026 seroprevalence study, were not counted as reports of human cases.
7. Tetanus `zoonotic_ref` = woah=no_page;taylor=yes. Under the 9.3 primary rule this makes tetanus zoonotic. It is
   named by benchmarks only (`eu_hum`, `us_nndss`) and is endemic, so `in_scope` = yes (9.2, benchmark-only endemic).
