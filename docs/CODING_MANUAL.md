# Coding manual — study 12 (zoonosis reporting rules, India)

Version: **v1 (pilot-revised, 2026-12-06)**. Revised after the pilot (rabies, brucellosis, scrub typhus) to match
the author's adjudications; changes M1-M9 are marked "(pilot change Mn)" where they occur, and each is listed with
its reason and the pilot rows that prompted it in `docs/PILOT_REPORT.md`. Earlier: v0 (6 Dec 2026, pre-pilot; facts
`element` column added by controller ruling R19; review fix round 1: rulings R25, R27-R31). Binding authority: the
design spec `nexus_studies/docs/superpowers/specs/2026-12-06-zoonoses-reporting-harmonisation-design.md` (sections
4-6b). v1 is frozen with the analysis plan, by commit hash; every later change is logged in `docs/DEVIATIONS.md`
with its date and whether results had been seen. Freeze edits (6 Dec 2026, before the freeze; no coding rule
changed): the author's confirmations of plan item O6 recorded (2.3 M1, 6.2, 8.3, 9.4, 14; section 15), the universe
`extractor` column and the note on IHIP list membership added (9.1, 13.3, 13.4). Post-freeze deviations (logged in
`docs/DEVIATIONS.md`, marked "deviation DEV-n" where they occur; section 15): DEV-2 to DEV-5, DEV-7, DEV-8,
DEV-9 and DEV-11.

Amended by DEV-9, 2026-12-06: the animal side is governed by Act 27 of 2009 as amended by the Jan Vishwas
(Amendment of Provisions) Act, 2026 (8 of 2026), Schedule serial 65, in force from 1 July 2026 (author decision
of 6 Dec 2026); sections 2.2, 3, 6.1, 8.3, 9.1, 9.2 and 15.

Amended by DEV-11, 2026-12-06: a WOAH disease page that gives no description of the disease (an empty stub)
counts as no WOAH page for the zoonosis reference (author decision of 6 Dec 2026); sections 9.3 and 15.

This manual is the rulebook for the two independent AI extraction passes and for the author. Apply it literally.
Where a rule below does not settle a case, do not improvise: record the value as not determinable (section 5,
rule G3) and say in the rationale which rule failed to settle it. Such cases are collected after the pilot and
the manual is amended; they are never settled silently.

Controlled vocabularies come from `src/zrh/schema.py` and must be written exactly as printed here (lower case,
underscores).

---

## 1. What is coded, and the reference point

**Unit of analysis.** One zoonosis (`disease_id`) x one dimension (1-10, section 3). For each pair the coder writes
(a) single-side **facts** (what the human rule says; what the animal rule says), one row per element of the
dimension (section 6.0), each with its own verbatim quote, and then (b) one **rating** of the pair.

**Reference point for the primary rating.** The primary rating compares the **HUMAN rule with the ANIMAL rule for the
same disease**. That is the study's question. Facts are extracted per side first; the pair is then rated only by the
pre-written compatibility rule for that dimension (sections 5-6). The coder never rates "how good" a rule is.

**Dimensions 9 and 10** are different: each side is first judged against an external obligation (dimension 9:
the Tripartite Surveillance and Information Sharing Operational Tool, SIS-OT, source `tripartite_sisot_2022`;
dimension 10: WOAH listing obligations for the animal side and WHO IHR (2005) Annex 2 for the human side), and the
two per-side judgements are then combined into the one pair rating by the fixed rule in sections 6.9-6.10.

**Benchmark conformity is a separate, secondary rating.** Whether an Indian rule matches a WOAH, IHR, EU or US rule
(feeding analysis A1) is never mixed into the primary rating and is never written in the primary `ratings.csv`. In
the primary extraction, benchmark texts are used only for (i) the universe columns `benchmark_flags` and
`zoonotic_ref` (section 9) and (ii) the applicability test of dimension 10. The secondary rating applies the
compatibility rules of section 6 with the benchmark rule in place of the other Indian side; it is coded in a later
phase into its own table, defined in that phase's plan.

**Scope of "the rules".** National instruments in force on the audit cut-off date **2026-12-31**, as registered in
`data/source_register.csv`. State instruments belong only to the State tracer layer (section 11). An instrument that
is not in the register is not part of the audit until it is registered and archived; adding one triggers
re-extraction of the affected cells.

---

## 2. Sources: sides, governing sources, and which passage supplies a fact

### 2.1 The side of a source
A source supplies facts only for the side in its register `side` column (`human` or `animal`). Exception: a source
whose register `owner` names both the human-health and the animal-health ministry or department (a jointly issued
national instrument) also supplies facts for the other side, but only from passages that assign a duty or procedure
to that other sector's actors; such an instrument governs both sides at the rank of its "Kind" and is listed on
both sides in 2.2 (deviation DEV-8, author ruling of 6 Dec 2026). Sources with side `priority`, `benchmark`,
`state` or `context` never supply human-side or animal-side facts, with one exception: the dimension-10 element
`obligation` is quoted from the benchmark text that creates the obligation (WOAH list for the animal side, IHR
Annex 2 for the human side; 6.10).

### 2.2 Governing and non-governing sources (as registered on 6 Dec 2026, with the step-6 instruments added by DEV-14, 8 Dec 2026)

A **governing source** is a national instrument of a side that is in force at the cut-off and not superseded.
Rank 1 is the strongest.

| Rank | Kind | Human side | Animal side |
|---|---|---|---|
| 1 | Statute, its Schedule, or a statutory rule/notification under it | `epidemic_diseases_act_1897`, `epidemic_diseases_amendment_act_2020` (read together) | `jan_vishwas_act_2026` (Act 8 of 2026, serial 65: the provisions and the Schedule it substitutes, inserts or amends; DEV-9); `pcicda_act_2009` and `pcicda_act_2009_gazette` (same Act; one source for every rule here; provisions serial 65 does not touch); `indiacode_pcicda_2009_as_on_2026_07_01` (citation copy of the Act as amended, for the provisions serial 65 amends; DEV-9); section-38 notifications when registered |
| 2 | National case-definition or reporting-list set | `idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`, `ihip_casedef_manual`; `ncdc_nipah_case_definitions` (DEV-14) | NADRS / Bharat Pashudhan disease list or manual, when registered |
| 3 | National disease manual, programme guideline or action plan | `ncdc_zdphi_manual_2025`, `napre_2021`; `ncdc_leptospirosis_national_guidelines_2015`, `ncvbdc_nppcja_operational_guidelines_2014`, `ncvbdc_aes_surveillance_guidelines_2006`, `ncdc_national_guidelines_rabies_prophylaxis`, `ncdc_rabies_general_aspects_lab_diagnosis_2022`, `ncvbdc_malaria_nsp_2023_27`, `ncvbdc_malaria_framework_2016_2030`, `ncvbdc_malaria_operational_manual_2016`, `ncvbdc_dengue_clinical_guidelines_2023`, `ncvbdc_chikungunya_clinical_guidelines_2023`, `ncvbdc_dengue_chik_containment_guidelines`, `ncvbdc_kalaazar_operational_guidelines_2015`, `ncvbdc_kalaazar_operational_definitions_2021`, `ntep_revised_technical_operational_guidelines`, `nlep_nsp_roadmap_2023_27`, `nlep_pep_guidelines`, `nvhcp_operational_guidelines_2018`, `nvhcp_national_action_plan_2019`, `mohfw_mpox_management_guidelines_2022`, `idsp_zika_guidelines_2016`, `mohfw_influenza_categorisation_guidelines_2019`, `ncdc_sssz_operational_guidelines_2023`, `ncdc_nohp_pcz_operational_guidelines`, `ncdc_technical_guidance_zoonotic_disease`, `ncdc_cd_alert_nipah`, `ncdc_cd_alert_cchf_2025_10`, `ncdc_cd_alert_avian_influenza_h5n1`, `ncdc_cd_alert_scrub_typhus`, `ncdc_cd_alert_kfd`, `ncdc_cd_alert_mpox_2024`, `ncdc_cd_alert_ebola_2022`, `ncdc_cd_alert_marburg_2023`, `ncdc_cd_alert_zika_2016`, `ncdc_leptospirosis_advisory_do_2026_06` (DEV-14) | `dahd_glanders_action_plan_2025`, `napre_2021` (jointly issued, 2.1); `dahd_avian_influenza_action_plan_2021`, `dahd_lhdcp_operational_guidelines_2025`, `dahd_brucellosis_vaccination_sop_2026` (DEV-14) |
| 4 | National training manual | `idsp_tot_manual_2020`; `ncdc_frontline_workers_zoonoses_guideline` (DEV-14) | none registered |

**Non-governing sources** (never used for primary facts): superseded versions (`idsp_pform_casedef_legacy`,
`idsp_pform_casedef_2017`, and the 2024 P/L sets if `ihip_casedef_manual` proves to be a later version of the same
lists), which feed only the version timeline (A6); drafts not in force (`dahd_draft_amendment_bill_2025`, unless
enacted and in force by the cut-off); the priority paper `tiwari_2025_priority_zoonoses` (universe column
`on_priority` only); State-layer sources such as `rs_uq3470_2025_rabies` (section 11 only); benchmarks (sections 1
and 9 only); context sources such as `us_ohzdp_2019`. Four step-6 instruments are non-governing (DEV-14): `idsp_lform_casedef_2017` (superseded by `idsp_lform_casedef_2024`; version timeline A6 only), and `ncvbdc_dengue_chik_midterm_plan_2011_13`, `ntep_nsp_tb_2017_25` and `ncvbdc_kalaazar_accelerated_plan_2017` (plan period ended before the cut-off; a time-bound plan is not in force after its period ends).

Citation copy rule (controller ruling R8): when both `pcicda_act_2009_gazette` and `pcicda_act_2009` have text
extracts, cite the Gazette copy; otherwise cite the copy whose text you have. OCR text is not a text extract under
this rule (ruling P2-R30): while `pcicda_act_2009_gazette` has OCR text only, a provision serial 65 does not touch is
quoted from `pcicda_act_2009`. The Gazette OCR is used for the stage A historical Schedule and, as a diagnostic
only, in the check of the India Code text below, whose comparison base is the PRS copy (ruling P2-R32).

When a new source is registered, its rank follows the "Kind" column; a later version of an instrument makes the
earlier version non-governing (except as the DEV-9 paragraph below provides for amended Acts).

**Jointly issued instruments (deviation DEV-8; author ruling of 6 Dec 2026).** A jointly issued national instrument
(2.1: its register `owner` names both the human-health and the animal-health ministry or department) governs BOTH
sides at the rank of its "Kind", and is listed in both columns of the table above (`napre_2021`, issued by NCDC with
DAHD: rank 3 on each side). On the side other than its register side it still supplies facts only from passages that
assign a duty or procedure to that side's actors (2.1), and rule 2.4 A treats it as any other source of that rank.

**The animal-side statute as amended (deviation DEV-9; author decision of 6 Dec 2026).** The animal-side legal text
is Act 27 of 2009 as amended by the Jan Vishwas (Amendment of Provisions) Act, 2026 (8 of 2026), Schedule serial 65,
in force from 1 July 2026 (`so_2531e_2026`, S.O. 2531(E)). The amending Act governs the animal side at rank 1, the
rank the 2009 Act holds, and is listed in the animal column of the table above. For a provision that serial 65
substitutes, inserts or amends, quote the in-force wording from `indiacode_pcicda_2009_as_on_2026_07_01` (the India
Code text of the Act as on 1 July 2026). That text is a citation copy, as ruling R8 makes the PRS copy one: it
governs only as the text of the amended Act, and its authority comes from the 2009 Gazette
(`pcicda_act_2009_gazette`) and the Act 8 of 2026 Gazette (`jan_vishwas_act_2026`); it is listed at the Act's rank
for that reason only. `src/04c_verify_consolidation.py` (`outputs/full/consolidation_check.csv`) checks each
provision serial 65 amends in that text, word for word, against the 2009 text with the Act 8 of 2026 amending words
(read from the Act 8 of 2026 Gazette) applied. The 2009 text used is the PRS copy (`pcicda_act_2009`, native text),
which stands in for the 2009 Gazette because the Gazette copy has no native text (P2-R30); the Gazette OCR is
reported beside it as a diagnostic (P2-R32). A provision that serial 65 does not touch is quoted as before
(`pcicda_act_2009_gazette`, then `pcicda_act_2009`, as the citation copy rule says). Between the copies of Act 27 of
2009, this paragraph, not the most-recent-source rule of 2.4 C and D, chooses the copy: a provision serial 65 does
not touch is never quoted from the India Code text, although its `version_date` is the most recent. The
Schedule that decides `on_animal_schedule` (9.1) and the dimension-1 animal listing (6.1) is the Schedule substituted
by serial 65, item (O); quote its entries from `jan_vishwas_act_2026` (Gazette pp. 140-144) or from
`indiacode_pcicda_2009_as_on_2026_07_01`. The Schedule and the sections of the 2009 Act as enacted, where serial 65
replaced them, are the superseded version: they feed only the version timeline (A6). The pass check stops an animal
fact that quotes, from a 2009 copy, 2009 wording serial 65 replaced or omitted (the words items (B) to (M) substitute,
the words item (G) omits, and the units and sections items (A), (C) and (L) substitute whole), and an animal `schedule` row that cites neither source of
the substituted Schedule nor a registered section-38 notification (`zrh.amended_act`; a full run fails closed, the
pilot is flagged only). `so_2531e_2026` (commencement) and `so_995e_2014` (a section-2 notification of 2014, history
only) are registered but govern nothing.

### 2.3 Status of a side for a dimension

For each disease, side and dimension, the side has exactly one status:

- **located** — at least one governing source of that side contains a provision on this dimension that applies to
  this disease. A provision "applies" if it names the disease, or if it is generic text that applies to every
  disease on a list on which this disease is itself named (for example a reporting duty for "scheduled diseases").
  A located status produces one `facts.csv` row per element of the dimension that the provision contains
  (section 6.0, 13.1).
- **absent** — no governing source of that side contains such a provision, and every governing source of that side
  that could contain one was available to you as text (see next item). No facts row is written.
- **unlocated** — no provision was found, but at least one governing source of that side that could contain one was
  NOT available to you as text (its folder was not among the text folders supplied). A generic national instrument
  (an Act, a national case-definition set or manual, a training manual) could always contain one; a
  disease-specific instrument could contain one only for its own disease. Also **unlocated**: a provision exists but
  its wording fits no code of the dimension, or fits two codes equally after applying every tie-break rule. No facts
  row is written.

"Absent" is a statement about the registered national instruments only. It is never a statement that no rule
exists anywhere, and it is never used for the State layer (section 11 has its own vocabulary).

**Generic provisions and list versions (pilot change M1; confirmed by the author on 6 Dec 2026).** A generic
provision applies to a disease only through the list or lists of the provision's OWN instrument: the disease must be
named as its own entry (6.1) there. Being named on a later or different instrument's list does not carry an
instrument's generic procedures over to the disease. Example: `idsp_tot_manual_2020` names brucellosis only as an
example of its State-specific slot (p41; an example is not an entry, 6.1), while the 2024 P and L sets name it; the
ToT manual's generic reporters, weekly cycle, reporting units and platforms (pp38, 51-53, 82) therefore do not apply
to brucellosis. No facts row is written from such a provision. The side is then **unlocated** for that dimension,
never absent (this rule cannot show that no procedure applies), so the rating is `not_determinable` (G3), and the
rationale names the instrument that was not carried over as `not_transferred=<source_id> p<n>` (the page that shows
the disease is not an entry). A disease that IS an entry on the instrument's own list (for example rabies and scrub
typhus on the ToT list, p41) takes its generic provisions as before.

### 2.4 Which passage supplies a located fact

Apply in order:

- **A. Rank, fixed per dimension (controller ruling R28).** Find the strongest rank (1 best) at which any governing
  source of the side has any provision on this dimension for this disease. Read EVERY element of the dimension from
  that rank only. An element that no source at that rank supplies has no row (where section 7.1 scores elements it
  counts as `none`); content at weaker ranks is never coded and may only be mentioned in the rationale as
  `lower_rank=<source_id> p<n>`. (Dimension 1 is read from the lists of section 6.1.) A passage counts as a
  provision only if it supplies a code or token of the dimension other than `none`: for dimension 2 it must meet
  one of the codes in 6.2; for dimension 4 it must state a time limit or a reporting cycle (the code `none` is used
  only when no governing source at any rank states one, 6.4); for dimensions 5-7 it must be part of a case
  definition or laboratory criterion for the disease. Each dimension finds its own rank; dimensions 6 and 7 do not
  borrow the rank of dimension 5. Two consequences: (i) if an element is missing at the chosen rank and a governing
  source OF THAT RANK was not available to you and could contain it, that element is unlocated and the dimension's
  rating is `not_determinable` (G3); (ii) if a governing source of a STRONGER rank was not available to you and could
  contain a provision, still code from the rank found and add `stronger_rank_unavailable=<source_id>` to the
  rationale.
- **B. Specific over generic.** Within that rank, for each element, use the passages that name this disease, if there
  are any; otherwise the generic passages that apply to it.
- **C. Combine.** Where an element's value is a set of tokens (section 6.0, closed value lists of kind "set"), the
  value is the union of tokens over all passages kept for that element. Where it is a single code, if the kept
  passages give different codes, use the most recent source (register `version_date`); if still tied, use the code
  listed first in that dimension's code list (code lists are printed strongest first).
- **D. Quote per element.** Each facts row quotes one passage kept for its element: from the most recent source,
  and within it the lowest `pdf_page`, choosing a passage that supports as many of the element's tokens as one
  contiguous quote can. A token of that element that the row's quote does not support is cited in the rating's
  rationale as `cite=<source_id> p<pdf_page> "<verbatim quote>"` (same quote rules as section 12; checked by the
  author at adjudication). Prefer quotes that make such citations unnecessary.

---

## 3. Dimension table

Rule identifiers (D1 ... D10) refer to section 6. The general rules G1-G5 of section 5 are applied before any
dimension rule.

| n | key | definition | compatibility rule |
|---|---|---|---|
| 1 | listed | Whether the side names the disease as its own entry on its national list(s): human = current IDSP-IHIP P and L lists; animal = Schedule of the 2009 Act in force (substituted by Act 8 of 2026, serial 65(O); DEV-9) and any section-38 notification. Value = the lists naming it. | D1: aligned if both sides list it and neither side is restricted (6.1); partly_aligned if both list it and one or both sides are restricted; not_aligned if only one side lists it. |
| 2 | legal_basis | The strongest legal footing of the side's reporting duty for the disease: statute naming it, statute covering it by its own words, or executive instrument only. | D2: aligned if both sides have the same code; partly_aligned if both are located with different codes; G4/G5 otherwise. |
| 3 | who_reports | Who must originate a report of a case or outbreak (owner or public, practitioner, laboratory, institution) and the first recipient. | D3: compare reporter token sets; aligned if identical; partly_aligned if they share at least one token; not_aligned if they share none. Recipients are recorded, not rated. |
| 4 | timeframe | Time limit for the first report of a single case (or of the side's reporting unit): immediate, 24h, weekly, longer_than_weekly, none. | D4: aligned if both sides fall in the same epidemiological week class (both immediate or 24h, or both weekly, or both longer_than_weekly); partly_aligned if one is immediate or 24h and the other weekly; not_aligned if either side has no timeframe (none) or one is longer_than_weekly and the other shorter. |
| 5 | definition_tiers | Case-definition tiers the side uses for the disease: suspected, probable, confirmed (IDSP S, P, L), or a single untiered definition. | D5: element-level score of the tier element (section 7): score 1 aligned; 0.5 partly_aligned; 0 not_aligned. |
| 6 | clinical_criteria | Clinical criteria (coded sign classes) and epidemiological-link criteria in the side's case definition. | D6: mean element-level score of the clinical and epi_link elements (section 7): 1 aligned; between 0 and 1 partly_aligned; 0 not_aligned. |
| 7 | lab_confirmation | Specimens and tests the side accepts to confirm a case, and whether the same test is accepted on both sides. | D7: mean element-level score of the specimen and test elements (section 7): 1 aligned; between 0 and 1 partly_aligned; 0 not_aligned. |
| 8 | unit_and_platform | Reporting unit (individual case, aggregate count, outbreak or epidemiological unit) and the reporting platform (IHIP, NADRS, other). | D8: aligned if the units share a token AND a documented existing data link between the platforms exists (or both name the same platform); partly_aligned if exactly one of those holds; not_aligned if neither. A planned link is not a documented link. |
| 9 | cross_sector_alert | Whether the side's rule requires or provides that a report of the disease be passed to the other sector's authority. | D9: each side judged against SIS-OT activity I-7 (mandatory = conforms, discretionary = partly, absent = does not); aligned if both conform; not_aligned if neither has any provision; partly_aligned otherwise. |
| 10 | international_obligation | Whether the disease carries an international reporting obligation for the side (WOAH-listed for animal; named in IHR Annex 2 for human) and whether the national rule routes reports to it. | D10: per side, conforms if the obligation applies and the rule names the international route; partly if it routes reports only to a national authority; does not if absent; sides without an obligation are skipped; aligned if all applicable sides conform, not_aligned if none does, partly_aligned otherwise, not_applicable if no side has an obligation. |

---

## 4. Rating vocabulary (exact values)

- `aligned` — the human and animal rules satisfy the dimension's compatibility rule completely (for dimensions 9-10:
  every applicable side conforms to its benchmark obligation).
- `partly_aligned` — both sides have a located rule and the compatibility rule is met only in part, as defined for
  that dimension.
- `not_aligned` — the compatibility rule is not met: the located rules conflict, or one side has a located rule and
  the other side's status is absent, or neither side has one (rules G4, G5).
- `not_determinable` — the rating cannot be made from the documents: at least one side needed for the rule is
  unlocated (section 2.3), or a rule in this manual does not settle the case. Never a guess. Kept separate in every
  table (P3) and excluded from the harmonisation index in the primary analysis (sensitivity S4 scores it as
  not_aligned).
- `not_applicable` — the comparison has no object: the disease is listed on neither side (G1, dimensions 1-9), or no
  side carries an international obligation (dimension 10), or (applied in code, never by the extractors) the
  host-stratum rule G2.

---

## 5. Rating procedure: general rules, applied in this order

Determine the status of each side (section 2.3) and, where located, its fact value. Then for each dimension take the
first rule that applies:

- **G1 — listed on neither side.** If neither side lists the disease (dimension 1 status absent on both sides),
  dimensions 1-9 are `not_applicable`. These are benchmark-only universe members (section 9.2); they are reported in
  coverage (P2) as "listed by neither side". **Dimension 10 is exempt from G1 (controller ruling R30)** and is rated
  with D10 as for any disease: a side to which a benchmark obligation applies but which has no domestic provision is
  `does_not`, so the rating is `not_aligned` (6.10). Reason: a benchmark-listed disease that India lists nowhere is
  exactly the policy case for a section-38 addition to the Schedule (animal side) or a human-side notification, and
  G1 would otherwise hide it.
- **G2 — host stratum (applied in code, not by the extractors).** If the universe table classifies the disease
  `wildlife_vector_only` and the animal side does not list it, dimensions 1-8 are set to `not_applicable` in the
  primary analysis ("no domestic-animal host in an in-scope instrument"; reported as the finding "no sector owns the
  reservoir"), and dimensions 9-10 are recomputed from the human side alone with rules D9/D10. The extractors'
  own ratings, made without G2, are kept unchanged and are exactly the values used by sensitivity S5 (where these
  cells count as not_aligned through G4/G5). Extractors therefore never use the host stratum.
- **G3 — unlocated.** Dimensions 1-8 (including an unlocated element, 2.4 A): if either side is unlocated, the rating is `not_determinable`. Dimensions
  9-10: see D9/D10 (an unlocated side makes that side undetermined).
- **G4 — one side absent (dimensions 1-8).** If one side is located and the other absent, the rating is
  `not_aligned`.
- **G5 — both absent (dimensions 2-8).** If both sides are absent the rating is `not_aligned`: no common rule exists
  for that dimension. (Dimension 1 with both absent is G1.)
- Otherwise both sides are located: apply the dimension rule D1-D10.

The rationale of every rating follows section 13.2.

---

## 6. Dimension rules: fact codes and compatibility rules

### 6.0 Elements and value format (controller ruling R19)

Each facts row is one `disease_id` x `side` x `dimension` x `element`, with one value and one quote. The `element`
values are fixed per dimension (they are `FACT_ELEMENTS` in `src/zrh/schema.py`; validation rejects any other):

| Dimension | `element` values | `value` of that row |
|---|---|---|
| 1 listed | `idsp_p`, `idsp_l` (human); `schedule`, `s38_notification` (animal) | list listing |
| 2 legal_basis | empty (one row per side) | list legal_basis |
| 3 who_reports | `owner_or_public`, `practitioner`, `laboratory`, `institution` (the reporter) | list recipient |
| 4 timeframe | empty (one row per side) | list timeframe |
| 5 definition_tiers | `tier` | list tier |
| 6 clinical_criteria | `clinical`, `epi_link` | lists clinical; epi_link |
| 7 lab_confirmation | `specimen`, `test` | lists specimen; test |
| 8 unit_and_platform | `unit`, `platform`, `data_link` | lists unit; platform; data_link |
| 9 cross_sector_alert | empty (one row per side) | list alert |
| 10 international_obligation | `route`, `obligation` | lists route; obligation |

The case-definition elements of dimensions 5-7 (`tier`, `clinical`, `epi_link`, `specimen`, `test`) are
`CASE_DEF_ELEMENTS` in the schema and are required on every dimension 5-7 row.

#### Closed value lists

Every `value` must come from the list named for its dimension and element (`VALUE_LISTS` in `src/zrh/schema.py`;
validation rejects anything else). "One code" lists take exactly one token. "Set" lists take one or more tokens
joined by `+` with no spaces, each token once, in sorted order (character order, as Python's `sorted()` gives,
which for these tokens is alphabetical order); the validator prints the canonical form when the order is wrong. A
token marked "(alone)" cannot be combined with any other token.

| List | Used by | Kind | Tokens |
|---|---|---|---|
| `listing` | 1, every element | one code | `listed`, `listed_restricted` |
| `legal_basis` | 2 | one code | `statute_names_disease`, `statute_covers_disease`, `executive_instrument` |
| `recipient` | 3, every element | set | `local_body`, `own_sector_authority`, `other_sector_authority`, `not_stated` (alone) |
| `timeframe` | 4 | one code | `immediate`, `24h`, `weekly`, `longer_than_weekly`, `none` |
| `tier` | 5, tier | set | `confirmed`, `probable`, `suspected`, `single_untiered` (alone) |
| `clinical` | 6, clinical | set | section 7.2 |
| `epi_link` | 6, epi_link | set | section 7.3 |
| `specimen` | 7, specimen | set | section 7.4 |
| `test` | 7, test | set | section 7.5 |
| `unit` | 8, unit | set | `individual_case`, `aggregate_count`, `outbreak` |
| `platform` | 8, platform | set | `ihip`, `nadrs`, `bharat_pashudhan`, `other_named_system`, `paper_or_email` |
| `data_link` | 8, data_link | one code | `documented_link`, `planned_link` |
| `alert` | 9 | one code | `mandatory`, `discretionary` |
| `route` | 10, route | one code | `international_route`, `national_route` |
| `obligation` | 10, obligation | one code | `applies` |

An element that a located provision does not contain has no row; for scoring it counts as `none` (section 7.1).
Key columns (`disease_id`, `side`, `dimension`, `element`, and `state` in the State matrix) must not carry leading or
trailing spaces: validation reports them instead of trimming them.

### 6.1 Dimension 1 — `listed`
- **Lists.** Human: the current IDSP-IHIP P list and L list (the national P- and L-form case-definition sets with the
  most recent `version_date` among governing sources). Animal: the Schedule in force, i.e. the Schedule of the 2009
  Act as substituted by Act 8 of 2026, serial 65, item (O) (`jan_vishwas_act_2026`, or its citation copy
  `indiacode_pcicda_2009_as_on_2026_07_01` (2.2); groups (a) to (m); deviation DEV-9), plus section-38 notifications
  in force when registered. The Schedule as enacted in 2009 is not a list for
  dimension 1 (2.2).
- **Listing.** The disease must appear as its own entry (its own line or numbered item). A name that appears only as
  an example of a slot ("e.g.", "for example", "such as", "like", in brackets after a slot) is NOT a listing
  (controller ruling R12; sensitivity S2 counts such examples as listed). A syndrome entry (for example an
  encephalitis, fever, respiratory, diarrhoeal or hepatitis syndrome) is not a listing of any specific disease it may
  include. Slot entries (`slot_state_specific_disease`, `slot_unusual_syndromes`, `slot_any_other`) are never
  diseases.
- **Never** take list membership from `data/disease_synonyms.csv`: a synonym row only says how a name maps to an id;
  it is not evidence that the name is an entry on a list (R12). Read the list itself.
- **Rows.** One row per list naming the disease: `element` = `idsp_p` or `idsp_l` (human), `schedule` or
  `s38_notification` (animal). `value` = `listed_restricted` or `listed`, decided from that entry alone (below). The
  quote is the entry on that list and must contain the disease name as printed.
- **`listed_restricted` (a single-side, absolute property).** The entry's printed name, or a qualifier printed with
  it on the list, limits it to particular animal host species, or to a particular subtype, serotype, serovar or
  strain of the agent, AND at least one name variant of the same `disease_id` in `data/disease_synonyms.csv` carries
  no such limit (so the entry is narrower than the disease_id's scope). Otherwise `listed`. Not limits: the word
  "human" or "humans" in a human-side entry; a host word that every name variant of the disease_id carries; the
  host-group heading under which a Schedule entry is printed. The other side's entry is never looked at.
- If a registered list source of the side is not available to you as text, a disease not found on the available
  lists of that side is unlocated, not absent (2.3).
- **D1.** A side is restricted if every one of its dimension-1 rows is `listed_restricted`. Both located: neither
  side restricted = `aligned`; exactly one side restricted = `partly_aligned`; both sides restricted =
  `partly_aligned` (the codes cannot show that the two restrictions cover the same subset; the rationale quotes both
  entries). One side located, other absent: `not_aligned` (G4).

### 6.2 Dimension 2 — `legal_basis`
- **Row:** `element` empty; one row per side.
- **Codes (strongest first).**
  - `statute_names_disease` — an Act, its Schedule, or a statutory rule or notification made under an Act, names the
    disease (directly or by a list the Act makes binding) and imposes a duty to report it. Anchor quote: the
    provision imposing the duty (the listing is already quoted in dimension 1).
  - `statute_covers_disease` — a national Act's own text imposes a reporting duty on a class of diseases that includes
    this disease by the Act's own words, with no further declaration, notification or regulation needed.
  - `executive_instrument` — the reporting duty or listing rests only on a national guideline, manual,
    case-definition set, programme document, action plan or administrative order with no statutory source stated.
- An Act that only empowers a government to make regulations or take measures (for example once it is satisfied
  that an outbreak threatens) is not a legal basis for a disease at national level until a national regulation or
  notification under it names the disease (controller ruling R24 (i): the Epidemic Diseases Act, 1897 is such an
  enabling-only Act; confirmed by the author on 6 Dec 2026). State regulations under such an Act belong to the State
  layer only.
- **D2.** Same code on both sides: `aligned`. Different codes: `partly_aligned`.

### 6.3 Dimension 3 — `who_reports`
- **Reporters** = everyone on whom the rule places a duty to originate a report of a case or outbreak they suspect
  or detect (including on their own observation). People or bodies whose duty is only to forward a report they
  received are not reporters.
  - `owner_or_public` — owner, keeper or person in charge of an animal; any person; household; village panchayat,
    community body, non-governmental organisation.
  - `practitioner` — an individual health or animal-health worker who sees or examines the case: medical officer,
    clinician, private practitioner, veterinarian, paraveterinarian, nurse, frontline health worker.
  - `laboratory` — a laboratory (public or private, human or veterinary) that tests specimens.
  - `institution` — a hospital, health facility, veterinary hospital or dispensary, or other institution reporting as
    an institution rather than through a named individual.
- **First recipients** (list `recipient`): `local_body` (village officer, panchayat, local authority),
  `own_sector_authority` (the side's own health-surveillance or veterinary authority, unit or portal),
  `other_sector_authority`; `not_stated` (alone) when the duty passage names no recipient.
- **Rows:** one row per reporter: `element` = the reporter token; `value` = that reporter's first-recipient tokens
  joined by `+`. The quote is the passage placing the duty on that reporter. The side's reporter set is the set of
  its dimension-3 `element` values.
- **D3.** Compare reporter sets only: identical = `aligned`; at least one shared token = `partly_aligned`; no shared
  token = `not_aligned`. (A recipient `other_sector_authority` is also evidence for dimension 9 and must be coded
  there from its own quote.)

### 6.4 Dimension 4 — `timeframe`
- **Which duty.** The time limit for the FIRST report of a single case of this disease (or, if the side reports only
  outbreaks or epidemiological units, of the first such unit). If different reporters have different limits, take
  the shortest limit that applies to a reporter (6.3). A generic reporting cycle (for example the weekly cycle of a
  surveillance form) applies to every disease that is an entry on that form's own list (2.3, pilot change M1). An outbreak or cluster rule applies to a single case only
  if the text says that a single case of this disease (or of every disease in a named group on which it is itself
  listed) triggers it.
- **Row:** `element` empty; one row per side.
- **Codes (strongest first).**
  - `immediate` — immediately, forthwith, at once, without delay, as soon as possible, or a stated limit shorter than
    24 hours.
  - `24h` — within 24 hours or within one day.
  - `weekly` — a stated limit longer than 24 hours and up to 7 days, or a weekly reporting cycle.
  - `longer_than_weekly` — fortnightly, monthly, or a limit longer than 7 days.
  - `none` — a reporting duty is located (dimension 3) but no governing source of the side, at any rank, states a
    time limit or cycle for it. Quote the strongest-rank duty provision.
- **D4** (intent: both sides' first reports fall in the same epidemiological week and the same urgency class):
  both in {`immediate`, `24h`}, or both `weekly`, or both `longer_than_weekly` = `aligned`; one in {`immediate`,
  `24h`} and the other `weekly` = `partly_aligned`; either side `none` (including both), or one side
  `longer_than_weekly` and the other shorter = `not_aligned`.

### 6.5 Dimension 5 — `definition_tiers`
- **Tokens:** `confirmed`, `probable`, `suspected`, `single_untiered`.
- Code the tier labels the text uses, not your reading of the criteria. Synonyms: suspect, suspected, syndromic, S
  form = `suspected`; probable, presumptive, P form = `probable`; confirmed, laboratory-confirmed, definitive, L form
  = `confirmed`. A definition printed in a P-form set without its own label counts as `probable`; one printed in an
  L-form set without its own label counts as `confirmed`. A side with exactly one definition that carries no tier
  label and belongs to no S/P/L set = `single_untiered`.
- **A label used without its own definition counts (pilot change M2).** A tier label counts when the side's text
  for this disease uses it to name a class of case of THIS disease, even where no separate definition of that tier
  is printed: the 2024 P-form rabies definition "A suspect case dying within 10 days of first clinical
  signs/symptoms" supplies `suspected` (and, by its P-form placement, `probable`). Wording that tells the reader to
  suspect a broader group ("should be suspected as a case of Rickettsial infection" in the scrub-typhus entry) is
  not a tier label of the disease, and a definition that refers to "a case compatible with the clinical
  description" adds no label.
- **Row:** `element` = `tier`; `value` = the tokens of all tier definitions the side has for the disease (union over
  the kept passages, 2.4 C).
- **Dimensions 6 and 7 find their own rank** (2.4 A, ruling R28); they do not take the rank or the status of
  dimension 5. Within a dimension's rank, an element with no passage has no row and counts as `none` (7.1), unless
  2.4 A (i) makes it unlocated.
- **D5:** element-level score of the `tier` element (section 7).

### 6.6 Dimension 6 — `clinical_criteria`
- **Rows:** `element` = `clinical` (value = sign-class tokens, section 7.2) and `element` = `epi_link` (value =
  link-class tokens, section 7.3), coded from the clinical description and the epidemiological criteria of the
  side's case definitions for the disease (all tiers).
- **D6:** mean of the element-level scores of `clinical` and `epi_link` (section 7).

### 6.7 Dimension 7 — `lab_confirmation`
- **Rows:** `element` = `specimen` (value = specimen-class tokens, section 7.4) and `element` = `test` (value =
  test-class tokens, section 7.5), coded from the laboratory criteria the side accepts for confirming (or, if the
  side has no confirmed tier, for classifying) a case.
- **D7:** mean of the element-level scores of `specimen` and `test` (section 7). A shared `test` token is the
  operational meaning of "the same test is accepted on both sides".

### 6.8 Dimension 8 — `unit_and_platform`
- **Rows:** `element` = `unit` and `element` = `platform` (values = tokens below), plus `element` = `data_link` when
  a passage about a link between the two sides' platforms is found (below).
  - unit: `individual_case` (each case reported individually), `aggregate_count` (numbers of cases per period or
    place), `outbreak` (an outbreak, event, or epidemiological unit such as a herd, flock, village or premises).
  - platform: `ihip`, `nadrs`, `bharat_pashudhan`, `other_named_system` (a named electronic system other than these),
    `paper_or_email` (only when the text names paper forms, registers or email as the means of reporting). If the
    text names no system and no paper or email means, there is no `platform` row; likewise no `unit` row when no
    unit is stated. In D8 a side without a `unit` row shares no unit token, and a side without a `platform` row
    names no platform.
  - **Units from named formats and reporting streams (pilot change M6).** The `unit` value is the union (2.4 C)
    over every kept passage that states how the disease is reported, including passages that name a reporting
    form or format: a case report form, case register or line list of cases = `individual_case`; a periodic
    (weekly, monthly) summary or count format = `aggregate_count`; an outbreak report, outbreak investigation form
    or outbreak reporting stream = `outbreak`. A generic stream (for example "Weekly reporting of outbreaks") applies
    to every disease that is an entry on its instrument's own list (2.3, M1). Example: `napre_2021` p86 (monthly
    facility reporting format; Outbreak Investigation Form) and p87 (every rabies case recorded and reported) give
    human rabies `aggregate_count+individual_case+outbreak`.
  - **Every named system counts (pilot change M8).** Code every reporting system that a kept passage names for
    reporting the disease, including an older system named alongside a newer one at the same rank: a passage that
    describes a newer system does not remove an older one that a kept passage still names (union, 2.4 C). "IDSP
    portal" is `other_named_system`; "IHIP" and "IDSP module of IHIP" are `ihip`. Example: `idsp_tot_manual_2020`
    p51 (hard-copy forms entered "in the IDSP portal") and p81-82 (IHIP) give scrub typhus
    `ihip+other_named_system+paper_or_email`.
- **Documented data link** (a pair-level fact): a passage in any governing source of either side, or in a jointly
  issued national instrument, stating that the two sides' platforms currently exchange, share or integrate disease
  report data (an existing arrangement). A plan, proposal, recommendation or future-tense commitment ("will be
  linked", "should be integrated", "is proposed") is NOT a documented link. Record it as ONE facts row per disease
  (validation rejects a second): `element` = `data_link`; `value` = `documented_link` if any passage describes an
  existing arrangement (it takes precedence), otherwise `planned_link` (a plan or commitment; recorded for the
  results, ignored by D8); the quote comes from the passages of that value by rule 2.4 D (most recent source, then
  lowest page); `side` = the register side of that quoted source. The rationale states `link=documented_link`,
  `link=planned_link` or `link=none_located`.
- **D8:** let U = the two unit sets share at least one token; L = a documented data link exists, or both sides name
  the same platform token other than `paper_or_email` and `other_named_system` (deviation DEV-5: two systems coded
  `other_named_system` need not be the same system, so that shared token is not a shared platform). U and L =
  `aligned`; exactly one of U, L = `partly_aligned`; neither = `not_aligned`.

### 6.9 Dimension 9 — `cross_sector_alert`
- **Provision:** text in a governing source of the side providing that a report or alert of this disease (or of
  zoonoses, or of a named group of diseases that includes it) is passed to the OTHER sector's authority (human health
  to animal health or the reverse), or that the other sector is called into joint investigation or response on such
  a report.
- **Row:** `element` empty; one row per side.
- **Codes (strongest first):** `mandatory` — worded as a duty: shall, must, is required to, is to be, or "will" with
  a named actor assigned to inform or involve the other sector; `discretionary` — should, may, as needed, where
  possible, is encouraged, is recommended. Future mechanisms ("will be developed", "to be established", "is
  proposed") are plans, not provisions: they count as absent.
- **Per-side judgement against SIS-OT activity I-7 (surveillance data sharing):** `mandatory` = conforms;
  `discretionary` = partly; absent = does not; unlocated = undetermined. Write the per-side judgements in the
  rationale as `H_conf=` and `A_conf=` with the values conforms, partly, does_not or undetermined.
- **D9:** any side undetermined = `not_determinable`; both conform = `aligned`; both does_not = `not_aligned`; every
  other combination = `partly_aligned`. G1 still applies first; G2 (code) recomputes from the human side alone:
  conforms = `aligned`, partly = `partly_aligned`, does_not = `not_aligned`.

### 6.10 Dimension 10 — `international_obligation`
- **Obligation applicability (from benchmark texts):** animal side — the disease is on the WOAH list (Terrestrial or
  Aquatic Code chapter 1.3; universe flag `woah`); human side — the disease is named in IHR (2005) Annex 2 (universe
  flag `ihr`). If the benchmark text needed for a side is not available to you, that side's applicability is
  undetermined.
- **Rows:** `element` = `obligation`, `value` = `applies`, quoted from the benchmark text that creates the obligation
  (section 2.1 exception), written for each side to which the obligation applies; and `element` = `route` with the
  codes below, quoted from the side's governing source.
- **Route rows do not depend on the obligation (pilot change M3).** A `route` row is written for every side with
  a located route provision, whether or not the obligation applies to that side (2.3 and M1 decide whether a
  generic route provision applies to the disease). For a skipped side the row is recorded for the results and is
  ignored by D10. Example: rabies and scrub typhus are not named in IHR Annex 2 (human side skipped), but
  `idsp_tot_manual_2020` p33 (district data transmitted "to the State/Central surveillance unit"), which applies
  to both through the ToT list p41, gives each a human `national_route` row.
- **`route` codes (strongest first):** `international_route` — the side's governing source links the reporting
  of this disease (or of the list it is on) to notification to WOAH, WHO or the National IHR Focal Point; a general
  statement that an instrument serves international obligations, without reference to reporting or notification,
  is not enough. `national_route` — reports of the disease reach a named national authority (central ministry,
  department or national unit) but no international notification is stated. Absent = neither located.
- **Per-side judgement:** obligation does not apply = side skipped; applies and `international_route` = conforms;
  applies and `national_route` = partly; applies and absent = does_not; applicability undetermined or side
  unlocated = undetermined. Record `H_conf=` and `A_conf=` (adding the value `skipped`) in the rationale. No
  `obligation` row for a side whose benchmark text was available means the obligation does not apply to that side.
- **D10:** both sides skipped = `not_applicable`; any non-skipped side undetermined = `not_determinable`; all
  non-skipped sides conform = `aligned`; all non-skipped sides does_not = `not_aligned`; otherwise `partly_aligned`.
- **Diseases listed on neither side (R30).** D10 is not switched off by G1. For such a disease no national route
  provision applies (a generic route applies only to diseases on the list it serves, 2.3), so every side to which
  the obligation applies is `does_not` and the rating is `not_aligned`; if the obligation applies to no side, the
  rating is `not_applicable`.

---

## 7. Case-definition elements and element-level scoring (dimensions 5-7; analysis A3)

### 7.1 Elements and the score
Five elements are coded per side: `tier` (dimension 5), `clinical` and `epi_link` (dimension 6), `specimen` and
`test` (dimension 7); each is its own facts row (6.0). An element with no row on a side whose status for that
dimension is located counts as `none` (2.4 A, 6.5). For each element compare the human token set H with the animal token set A:

| Situation | Element score |
|---|---|
| H and A both `none` (element absent on both sides) | excluded from the mean |
| exactly one of H, A is `none` | 0 |
| H and A identical | 1 |
| H and A share at least one token but are not identical | 0.5 |
| H and A share no token | 0 |

Dimension rating from the mean m of the dimension's included element scores: m = 1 `aligned`; 0 < m < 1
`partly_aligned`; m = 0 `not_aligned`; no included element (every element `none` on both sides) `not_aligned`
(no common criteria exist). The same 0 / 0.5 / 1 scale feeds the harmonisation index (A4).

Each sign, link, specimen or test named in the text is mapped to exactly ONE class: the first class in the table
order whose description fits. Terms that fit no class go to the `other_*` class of that table.

**What counts as one criterion (pilot change M4).** A criterion is one named sign, exposure, specimen or test, or
one alternative of a criterion. Text that only explains a criterion already coded adds no token (for example a
footnote defining "exposure" as a bite or scratch of the animal named in the criterion). An alternative criterion
that names a different exposure is a separate criterion and adds its own token: the 2024 P-form rabies definition
accepts exposure to a suspected, probable or confirmed rabid animal (`infected_animal_or_herd`) and, "whenever the
history of these signs cannot be elicited", exposure to a rabies-susceptible animal whose health status is not
stated (`animal_contact`), giving `animal_contact+infected_animal_or_herd`. Conversely, one test named together with
the alternative systems it may be done in (isolation "in cell culture or laboratory animal") is one test and is
mapped once, to the first class that fits (7.5, pilot change M5); separately named specimens or tests, even in one
sentence (serum, CSF, saliva, skin biopsy, urine), are each mapped.

### 7.2 `clinical` sign classes
| Order | Token | Covers |
|---|---|---|
| 1 | `fever` | fever, pyrexia, raised temperature, febrile illness |
| 2 | `haemorrhagic` | bleeding, haemorrhage, petechiae, purpura, haematemesis, melaena, epistaxis |
| 3 | `neurological` | encephalitis, encephalopathy, meningitis, altered sensorium, convulsions, paralysis, behaviour change, aggression, hydrophobia, aerophobia, neck stiffness, incoordination |
| 4 | `respiratory` | cough, breathlessness, pneumonia, nasal discharge, respiratory distress |
| 5 | `gastrointestinal` | diarrhoea, vomiting, abdominal pain, dysentery |
| 6 | `skin_or_mucosa` | rash, eschar, ulcer, papule, vesicle, nodule, skin or oral lesion |
| 7 | `lymph_node` | lymphadenopathy, lymphadenitis, bubo |
| 8 | `reproductive` | abortion, stillbirth, orchitis, epididymitis, infertility, retained placenta |
| 9 | `musculoskeletal` | myalgia, arthralgia, arthritis, back pain, lameness, hygroma |
| 10 | `visceral` | jaundice, hepatomegaly, splenomegaly, oliguria, renal failure |
| 11 | `ocular` | conjunctival suffusion, conjunctivitis |
| 12 | `constitutional` | headache, malaise, weakness, chills, sweats, weight loss, anorexia, lethargy |
| 13 | `sudden_death` | sudden or unexplained death, found dead |
| 14 | `production_loss` | fall in milk yield, egg production or growth |
| 15 | `other_sign` | any other sign or symptom |

**Map the sign as printed (pilot change M7).** An organ named without a sign ("multi-organ involvement like liver,
lung or kidney") fits none of classes 1-14 and goes to `other_sign`; never infer a specific sign (pneumonia,
jaundice, renal failure) from an organ name. A heading followed by specific signs ("focal organ involvement
(endocarditis, orchitis/ epididymitis, hepatomegaly, splenomegaly)") is coded through those signs only.
Encephalopathy and meningitis are `neurological` (added to the class description in v1).

### 7.3 `epi_link` classes
The tokens are side-neutral: the same exposure gets the same token whether the case is a person or an animal.
| Order | Token | Covers |
|---|---|---|
| 1 | `human_case` | link to a human case or a human cluster or outbreak (contact with, or exposure shared with, a human case) |
| 2 | `infected_animal_or_herd` | link to or contact with an animal, herd, flock or premises stated to be infected, suspected, sick or dead (including the bite of a suspected or confirmed infected animal, and an outbreak in animals) |
| 3 | `wildlife_source` | exposure to wild animals, wild birds or bats, their carcasses, or their habitat as the source (health status not stated) |
| 4 | `animal_contact` | contact with domestic animals whose health status is not stated: handling, bites, scratches, licks, assisting births, slaughter, occupation with animals |
| 5 | `animal_product` | consumption or handling of milk, meat, tissues, hides or other animal products |
| 6 | `vector` | bite of, or exposure to, ticks, mites, mosquitoes, fleas, sandflies or other vectors |
| 7 | `environment` | exposure to water, soil, floods, vegetation, forest or fields |
| 8 | `area_or_travel` | residence in or travel to an endemic or affected area, or the transmission season |
| 9 | `other_link` | any other epidemiological criterion |

### 7.4 `specimen` classes
| Order | Token | Covers |
|---|---|---|
| 1 | `blood` | blood, serum, plasma |
| 2 | `csf` | cerebrospinal fluid |
| 3 | `tissue` | biopsy, necropsy or post-mortem tissue, brain, skin biopsy, organ, lymph node or aspirate |
| 4 | `milk` | milk |
| 5 | `aborted_material` | aborted foetus, placenta, foetal membranes, uterine or vaginal discharge after abortion |
| 6 | `urine` | urine |
| 7 | `faeces` | faeces, stool, rectal swab |
| 8 | `secretion_or_swab` | saliva, nasal, throat or lesion swab, vesicular fluid, pus, other discharge or secretion |
| 9 | `other_specimen` | any other specimen |

### 7.5 `test` classes
| Order | Token | Covers |
|---|---|---|
| 1 | `antibody_paired` | seroconversion, or a fourfold (or stated) rise in antibody titre between paired samples |
| 2 | `nucleic_acid` | PCR, RT-PCR, real-time PCR, LAMP, sequencing, other nucleic-acid detection |
| 3 | `antigen_detection` | antigen ELISA, fluorescent antibody test on tissue, immunohistochemistry, NS1 or other antigen test, rapid antigen test |
| 4 | `culture` | isolation or culture of the agent in any system (cell culture, embryonated eggs, or a laboratory animal) |
| 5 | `animal_inoculation` | a test named as animal inoculation or bioassay (for example the mouse inoculation test) |
| 6 | `antibody_single` | antibody detection in a single sample: IgM or IgG ELISA, agglutination tests (e.g. RBPT, SAT, MAT), complement fixation, indirect immunofluorescence, rapid antibody test |
| 7 | `microscopy` | microscopy of a smear or specimen, staining, dark-field examination |
| 8 | `histopathology` | histopathological lesions |
| 9 | `other_test` | any other test |

**Isolation is `culture` (pilot change M5).** "Isolation of rabies virus ... in cell culture or laboratory animal"
(2024 L-form) is one isolation criterion and maps to `culture` only (7.1, M4); `animal_inoculation` is coded only
when the text names inoculation or a bioassay as the test.

---

## 8. Disease identity: synonyms, merges and keep-apart rules

### 8.1 Disease ids
Every `disease_id` written in any table must already exist in `data/disease_synonyms.csv`; map printed names with
that table. Never invent an id or a mapping. A printed name that has no synonym row is reported (prompt: `notes.md`)
and no row is written for it until the synonym table is updated with its source.

### 8.2 List membership is never taken from the synonym table (controller ruling R12)
The synonym table records how names map to ids, including names that appear only as examples (for instance the IDSP
ToT manual names two diseases only as examples of its "State-specific diseases" slot). An example is not a listing.
Membership comes only from reading the lists themselves into the universe table and dimension 1 (section 6.1).
Sensitivity S2 counts examples of the State-specific slot as listed.

### 8.3 Merge and keep-apart decisions that change counts (controller ruling R13)
These decisions are fixed in `data/disease_synonyms.csv`. Coders must not merge or split differently.

| Pair | Rule | Reason | Pre-specified sensitivity |
|---|---|---|---|
| `leishmaniosis` (animal Schedule) vs `kala_azar` (human visceral leishmaniasis) | Kept apart | The Schedule entry is the WOAH animal disease (dog-reservoir leishmaniosis); the human entry is visceral leishmaniasis, which in India is maintained human-to-sandfly-to-human. Merging would create a both-sides listing that does not describe one transmission system. | Yes: S6 merges them into one disease. Deviation DEV-9: the substituted Schedule has both a multiple-species "Leishmaniasis" entry ((a)11) and an "Other diseases" "Leishmaniosis" entry ((m)2); the mapping of "Leishmaniasis" is made in the controller's synonym step, with its own DEVIATIONS entry if it changes counts. |
| `trypanosomosis` (cattle group) vs `surra` (Trypanosoma evansi, equine group) | Kept apart | The Schedule lists them as two entries in different host groups with different agents. | No: both are animal-side entries, so a merge cannot create or remove a human-animal match; it changes the animal-only count by at most one, which is stated in the text. Deviation DEV-9: the substituted Schedule (serial 65(O)) has no cattle-group "Trypanosomosis" entry; its multiple-species "Trypnosomiasis" entry (as printed) is mapped in the controller's synonym step, with its own DEVIATIONS entry if it changes counts. |
| `meningitis` (ToT 2020 syndrome) vs `meningococcal_disease` (2024 P/L entry) | Kept apart | One is an all-cause syndrome, the other a named bacterial disease; a syndrome is not a disease listing (6.1). | No: neither is counted as a listing of any zoonosis. |
| `ari_ili` (ToT 2020) vs `ili` (2024 P form) | Kept apart | Different syndrome definitions on different list versions; both are syndromes. | No: syndromes are never listings of influenza or any other zoonosis. |
| ToT "Acute Hepatitis" -> `acute_viral_hepatitis` | Merged | The same P-form syndrome slot, renamed between list versions. | No: a syndrome, not a listing of hepatitis E or any other zoonosis. |
| `avian_influenza` (Schedule: HPAI and LPAI in poultry) vs `influenza` (human L entry) vs `equine_influenza` (Schedule) | Kept apart | Host- and subtype-restricted animal entries are not the human influenza entry. A human-side listing of `avian_influenza` requires a human instrument that names avian, zoonotic or novel influenza A in humans. | Yes: S3 counts `avian_influenza` and `equine_influenza` as animal listings of `influenza`. |
| `salmonellosis_abortusovis` (Schedule, sheep and goat group) vs `non_typhoidal_salmonellosis` (human L entry) | Kept apart | The Schedule entry is restricted to one host-adapted serovar of sheep; the human entry is non-typhoidal salmonellosis in general. | Yes: S3 counts the restricted animal entry as an animal listing of `non_typhoidal_salmonellosis`. |
| `ovine_epididymitis` (Brucella ovis) vs `brucellosis` | Kept apart | Different agent and a separate Schedule entry; brucellosis has its own Schedule entry. | Yes: S3 counts it as an animal listing of `brucellosis` (this cannot change brucellosis's own animal-side status, which comes from its own entry). |
| `bovine_tuberculosis` | Own id | The Schedule entry is bovine tuberculosis (Mycobacterium bovis); a human tuberculosis listing is a listing of bovine or zoonotic tuberculosis only if it names Mycobacterium bovis or zoonotic tuberculosis. | Yes, conditional: S6 merges it with a human tuberculosis listing if a national human tuberculosis notification instrument is in the register at the cut-off. Deviation DEV-9: the substituted Schedule has no "bovine tuberculosis" entry; its multiple-species "Mycobacterium tuberculosis complex" entry is mapped in the controller's synonym step, with its own DEVIATIONS entry if it changes counts. |
| Same-pathogen names across documents (`rabies`, `nipah_virus_disease`, `japanese_encephalitis`, `west_nile_fever`, `crimean_congo_haemorrhagic_fever`, `anthrax`, `leptospirosis`) | Merged | The same agent under different printed names (e.g. "Human Rabies", "Nipah virus encephalitis", "West Nile Virus"). | No. |

S3 and S6 are pre-specified sensitivity analyses (section 14; S6 was proposed by the builder in manual v0, accepted
into the analysis plan by controller ruling R22, and confirmed by the author on 6 Dec 2026). The primary analysis
always uses the rule column.

---

## 9. Universe classification (the `universe` table)

### 9.1 Columns and value formats
- `disease_id` — from the synonym table.
- `zoonotic_ref` — `woah=<yes|no|no_page>;taylor=<yes|no|not_checked>` (9.3).
- `on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule` — `yes` or `no`. `on_priority`: named in the list of 10
  national priority zoonoses extracted verbatim from `tiwari_2025_priority_zoonoses`. `on_idsp_p` / `on_idsp_l`:
  own entry on the current P / L list (6.1). `on_animal_schedule`: own entry on the Schedule in force (the Schedule
  substituted by Act 8 of 2026, serial 65(O); 6.1; deviation DEV-9) or a section-38 notification in force. IHIP
  list membership has no column of its own: the current P and L lists are the IDSP-IHIP lists (6.1), so
  `on_idsp_p` / `on_idsp_l` record it. They are read from the 2024 P- and L-form sets (`idsp_pform_casedef_2024`,
  `idsp_lform_casedef_2024`), which the IHIP portal index lists as its P-form and L-form
  publications; if `ihip_casedef_manual` is obtained and proves to be a later version of the same lists, it becomes
  the current list (2.2).
- `schedule_group` — the Schedule group letter(s) as printed in the Schedule in force (serial 65(O); deviation
  DEV-9), `a` to `m`, joined by `+`; empty if not scheduled.
- `benchmark_flags` — `;`-separated, in this order, the benchmarks that list the disease: `woah` (WOAH Terrestrial or
  Aquatic Code ch. 1.3), `ihr` (IHR Annex 2), `eu_ah` (Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882),
  `eu_zoo` (Directive 2003/99/EC Annex I), `eu_hum` (Decision (EU) 2018/945), `us_nndss` (CDC nationally notifiable
  conditions), `us_nlrad` (USDA NLRAD). No spaces; each flag once. If the texts of all seven benchmark lists were
  read and none lists the disease, write `none` and no flag. Only from the benchmark texts themselves.
  (Deviation DEV-2: v1 said "Empty if none", so an empty cell meant both "listed by no benchmark" and "not yet
  classified"; an empty cell now means only "not yet classified", and the rule is applied only after every in-scope
  row is classified.)
- `endemicity` — one of: `endemic`, `sporadic`, `exotic` (9.4); empty until classified.
- `host_stratum` — one of: `domestic`, `wildlife_vector_only`, `both` (9.5); empty until classified.
- `in_scope` — `yes` or `no`; `exclusion_reason` — empty when in scope, otherwise one of `not_zoonotic`,
  `syndrome_or_slot`, `benchmark_only_exotic`.
- `extractor` — `pass1`, `pass2`, `author` or `adjudicated`, as in the facts and ratings tables (13.1); never empty.
- `not_classified` — the marker an extraction pass writes in a classification cell (any column except `disease_id`
  and `extractor`) that it cannot classify because a source the cell needs is not among its text folders (for
  example the reference texts of 9.3-9.5 before they are registered). It is never a guess and never a finding; it is
  compared, counted and adjudicated exactly like an empty cell (not yet classified; analysis plan section 6, R58),
  and the adjudicated universe holds it as an empty cell. `schedule_group` is empty for a disease not on the
  Schedule and `exclusion_reason` empty for an in-scope disease; every other classification cell of a pass is
  either coded or `not_classified` (deviation DEV-3).
- The basis of every `zoonotic_ref`, `endemicity` and `host_stratum` value (WOAH page or Manual chapter, WAHIS
  report and semester, PMID or DOI, Taylor 2001 entry) is recorded in `universe_sources.csv` with columns
  `disease_id, field, value, basis, reference, note` (the universe table has no column for it).

### 9.2 Who enters the universe (spec 4.1)
A disease is in scope if it is zoonotic (9.3) AND named as its own entry in at least one of: (i) the 10 national
priority zoonoses; (ii) the IDSP/IHIP P or L lists (current version, or the 2020 ToT manual lists) or the IDSP
ToT manual's zoonotic-disease group; (iii) the Schedule of the 2009 Act in force (as substituted by Act 8 of 2026,
serial 65(O); deviation DEV-9) or a section-38 notification.
**Benchmark-only zoonoses** (listed by a benchmark but by no Indian instrument) enter the universe if they are
`endemic` or `sporadic` in India (9.4); `exotic` benchmark-only zoonoses are counted in the flow diagram with
`exclusion_reason = benchmark_only_exotic` and are not audited. For A2 the full EU and US lists are coded only as
listed or not, by which instrument.
Diseases on the Schedule or the IDSP lists that are not zoonotic are out of scope (`not_zoonotic`) but counted in
the flow diagram; syndromes and slots are `syndrome_or_slot`.

### 9.3 Zoonosis reference (spec 4.1; sensitivity S1)
- **Primary:** WOAH's own designation. `woah=yes` if a WOAH Terrestrial Manual chapter or WOAH disease page states
  that the disease or its agent is zoonotic or infects humans; `woah=no` if such a chapter or page exists and states
  that it is not zoonotic or makes no statement that humans are infected; `woah=no_page` if WOAH has neither.
  A WOAH disease page whose text gives no description of the disease (only the site's menus, the disease name and
  the heading "Links to Code and Manual" with no chapter link) is not a page for this rule: it counts as no page
  (deviation DEV-11).
- **Fallback:** Taylor LH, Latham SM, Woolhouse MEJ. Risk factors for human disease emergence. Philos Trans R Soc
  Lond B Biol Sci 2001;356(1411):983-989. doi:10.1098/rstb.2001.0888 (PMID 11516376; verified on PubMed 6 Dec 2026).
  `taylor=yes` if the agent is recorded as zoonotic in its pathogen database; `taylor=no` if recorded as not
  zoonotic or absent; `not_checked` if WOAH decided the case and Taylor was not consulted (consult it whenever S1
  needs it).
- **Primary rule:** zoonotic if `woah=yes`, or `woah=no_page` and `taylor=yes`.
- **S1:** (a) WOAH-only: zoonotic only if `woah=yes`; (b) broad: zoonotic if `woah=yes` or `taylor=yes`.

### 9.4 Endemicity (analysis A5)
Window: 1 Jan 2016 to the cut-off 2026-12-31. Only locally acquired cases count; imported cases do not. Occurrence
in India has two legs, and the disease's class is the higher of the two (endemic > sporadic > exotic):
- **Animal leg — WAHIS first.** If WAHIS (WOAH World Animal Health Information System) gives a status for India for
  the disease in the window, WAHIS alone decides this leg; only if it gives none, peer-reviewed reports of animal
  cases in India decide it. Endemic: WAHIS shows the disease present in India (any form of "present", including
  limited to zones) in the latest six-monthly report available at the cut-off and in at least one other six-monthly
  report in the preceding 5 years; or, without a WAHIS status, peer-reviewed reports of locally acquired animal
  cases in at least 3 different calendar years of the window. Sporadic: any WAHIS presence or immediate
  notification in the window (or, without a WAHIS status, at least one such report) without meeting endemic.
- **Human leg.** Peer-reviewed reports, or official Indian government surveillance reports (for example national
  outbreak reports), of locally acquired human cases in India. Endemic: such reports in at least 3 different
  calendar years of the window. Sporadic: at least one such report, without meeting endemic.
- `endemic` — either leg is endemic.
- `sporadic` — neither leg is endemic and at least one leg is sporadic.
- `exotic` — neither leg shows any locally acquired case in the window (for the animal leg: WAHIS absent, never
  reported, or last occurrence before 2016, or without WAHIS no report; for the human leg: no report).
Record the basis of each leg in `universe_sources.csv`. A WAHIS "absent" status never overrides reports of locally
acquired human cases. These thresholds and the two-leg rule are controller ruling R24 (ii), confirmed by the author
on 6 Dec 2026.

### 9.5 Host-relevance stratum (rule G2; sensitivity S5)
Decision question: in India, does a domestic animal species (livestock, poultry, companion or working animal) act as
a maintenance or amplifying host of the agent, or is it named as a source of human infection?
- `domestic` — yes, and no wildlife or vector cycle is needed to maintain the agent.
- `both` — yes, and a wildlife or vector cycle also maintains the agent or infects humans.
- `wildlife_vector_only` — no: the agent is maintained only in wildlife and/or arthropod vectors; any infection of
  domestic animals is incidental (dead-end) and not named as a source of human infection.
Source order: the WOAH Terrestrial Manual chapter or WOAH disease page (host and epidemiology sections) first; then a
peer-reviewed review, preferring Indian evidence. Record the basis. The stratum is used only in code (G2), in A5 and
in the harmonised-list rule; extractors never use it when rating.

---

## 10. One-sided diseases and the host stratum (spec section 5)

- A disease classified `wildlife_vector_only` whose animal side has no rule in an in-scope instrument is NOT scored
  as a human-animal gap in the primary analysis: dimensions 1-8 are `not_applicable` ("no domestic-animal host in an
  in-scope instrument"), applied in code by rule G2, because wildlife (MoEFCC) rules are out of scope. These diseases
  are reported as a distinct finding, "no sector owns the reservoir", and in the harmonised-list rule they fall
  under R2 (human-side notification plus a flag for a wildlife or vector surveillance instrument).
- Sensitivity S5 scores the same cells `not_aligned` (the extractors' own ratings, section 5 G2).
- A `wildlife_vector_only` disease that the animal side DOES list is rated normally on all dimensions.
- `domestic` and `both` diseases are always rated normally: an absent animal side is a gap (G4/G5).
- The State tracer layer (section 11) is about where the HUMAN legal duty sits, so a tracer with no animal
  counterpart stays a tracer; the host stratum does not affect section 11.

---

## 11. State tracer layer (rabies, brucellosis, scrub typhus x 36 States/UTs)

### 11.1 Status vocabulary (`state_matrix.status`)
- `notified` — a located State instrument in force at the cut-off (a regulation under the Epidemic Diseases Act, a
  notification under a State public health Act, a State Act itself, or an executive order, G.O. or circular) declares
  the human disease notifiable or reportable in that State. Quote the declaring words.
- `not_notified` — a located State instrument in force at the cut-off is the State's complete list of notifiable
  diseases and does not include the disease, or expressly removes it. Quote the words that enact the list (or remove
  the disease).
- `not_located` — the search sequence (11.2) ended without locating an in-force State instrument either way.
  `instrument` is empty, `search_log_ref` is required.

**`not_located` never equals `not_notified`.** It is reported in its own column and map class, with the search record,
and is never counted as a legal absence.

Parliament answers and PIB releases are cross-checks, never the sole basis of a status: if only such a statement is
found, the status is `not_located` and the statement is logged as a cross-check finding (reported separately). Where
a statement conflicts with a located State instrument, the instrument decides and the conflict is logged. If several
State instruments exist, the latest in force at the cut-off decides.

### 11.2 Search sequence and stop rule (per State x disease)
| Step | Where | How |
|---|---|---|
| 1 | State e-gazette (for UTs, the UT or national e-gazette) | site search for the disease name and for "notifiable"; if the site has no search, record `no_search_function` |
| 2 | State health department website | notifications, orders and circulars pages, then site search for the disease name |
| 3 | National Health Mission State website | as step 2 |
| 4 | PIB and Parliament (Lok Sabha and Rajya Sabha questions) | search for the disease name with "notifiable" and the State name |
| 5 | Fixed web search | Google Web Search, exact string `"<State>" notifiable disease <disease> notification` (State name as in SEARCH_PROTOCOL.md; disease name in English as printed on the IDSP list), no date filter, first 20 results examined |

Stop rule: run the steps in order and stop after the first step that locates an in-force State instrument (the
status is then `notified` or `not_notified` from that instrument). Step 4 results can lead to an instrument (for
example by citing its number and date), but the instrument must itself be located. If steps 1-5 locate none, the
status is `not_located`. A located instrument must be archived and registered in `data/source_register.csv` (side
`state`) before a `state_matrix` row cites it, so that its quote can be verified.

Every step is logged in `data/state_search_log.csv` with columns `search_log_ref, state, disease_id, step, date,
where, results_examined, outcome` (`outcome` in `instrument_located`, `nothing_relevant`, `cross_check_only`,
`site_unavailable`, `no_search_function`). `search_log_ref` = `SL-<state>-<disease_id>` with the State name in lower
case and spaces as underscores.

---

## 12. Quote rules (every quote in every table and every `cite=` / `link=` in a rationale)

1. **Verbatim.** Copy the words exactly as they appear in the text extract of the cited page
   (`data_local/text/<source_id>/pNNN.txt`, or `pNNN.ocr.txt` for image-only pages). Keep the source's spelling
   errors. Do not paraphrase, summarise, translate, correct, or add words. Line breaks, runs of spaces, curly versus
   straight quotation marks and dash types do not matter (they are normalised when checked).
2. **Physical page.** `pdf_page` is the 1-based index of the page in the PDF file (`p001.txt` is page 1), NOT the
   page number printed on the page.
3. **One page, one passage.** The quote must lie wholly on the cited page and be one contiguous passage. No ellipses
   ("..." or "…"), no brackets, no joining of non-adjacent text. If a passage runs across a page break, quote only
   the part on one page. Avoid quoting across a word hyphenated at a line break.
4. **Minimum length.** At least 5 words AND at least 25 characters; shorter quotes fail the check.
5. **Decisive words.** The quote must contain the words that decide the value (the disease name for a listing; the
   time words for a timeframe; the duty words for a legal basis; and so on). Generic provisions may lack the disease
   name (section 2.3).
6. **OCR pages.** A quote matched only in `pNNN.ocr.txt` is accepted provisionally (`ok_ocr`); the author confirms it
   against the page image.
7. **One fact per row.** Each facts row (one disease, side, dimension and element) carries one value and one
   quote. Never put two quotes in one cell.
8. **No supporting text, no row.** If no text supports a value, write no facts row and rate the dimension by the
   status rules (absent or unlocated; section 2.3 and rules G3-G5). A value with no text behind it is
   `not_determinable`, never a guess and never a quote from memory.

Quotes are machine-checked (`zrh.quotes.verify_quote`): a quote that is not found on the cited page, is found on a
different page, or is too short fails, and the row is returned to the pass that wrote it. Failed rows are never fixed
by hand.

---

## 13. Output rows

### 13.1 `facts` (`disease_id, side, dimension, element, value, quote, source_id, pdf_page, extractor`)
- At most one row per `disease_id` x `side` x `dimension` x `element` (controller ruling R19); rows only when the
  side's status is located, and only for elements the located provision contains.
- `side` is `human` or `animal`; `dimension` is the integer 1-10; `element` is one of the values in section 6.0 for
  that dimension (empty for dimensions 2, 4 and 9; required for dimensions 5-7); `value` follows section 6;
  `source_id` from the register; `pdf_page` per section 12; `extractor` is `pass1`, `pass2`, `author` or
  `adjudicated` as instructed.

### 13.2 `ratings` (`disease_id, dimension, rating, rationale, extractor`)
- Exactly one row per `disease_id` x `dimension` (10 per disease), whatever the statuses.
- `rating` is one of `aligned`, `partly_aligned`, `not_aligned`, `not_determinable`, `not_applicable`.
- `rationale` format: `H=<human facts, or absent, or unlocated>; A=<animal facts, or absent, or unlocated>;
  rule=<G1|G3|G4|G5|D1..D10>`, where a side's facts are written `element:value` joined by `,` (just the value when
  the element is empty), followed where needed by `H_conf=`/`A_conf=` (dimensions 9-10), `link=` (dimension 8),
  `cite=<source_id> p<n> "<quote>"` items (tokens not supported by their row's quote),
  and for every unlocated side the governing source(s) that were unavailable or the rule that failed to settle it
  (`not_transferred=<source_id> p<n>` when 2.3 M1 makes the side unlocated).
  Rationale items are separated by a semicolon followed by a space (`; `).

### 13.3 `universe` and `state_matrix`
Column formats are in sections 9.1 and 11; `universe.extractor` is filled as in 13.1. `state_matrix.pdf_page` and
`quote` follow section 12; for `not_located` rows `instrument`, `instrument_date`, `source_id`, `pdf_page` and
`quote` are empty and `search_log_ref` is filled. `instrument_date` is an ISO date (YYYY-MM-DD, or YYYY-MM or YYYY
when only that is printed).

### 13.4 Author check: blind sample and adjudication (controller rulings R16, R25, R27)
- **Blind units.** Dimensions 2, 4, 5, 6, 7 and 9: one unit per facts row (disease, side, dimension, element); their
  elements are fixed slots and reveal nothing. Dimensions 1, 3, 8 and 10: the element is itself part of the answer
  (which list, which reporter, whether a data link exists, whether an obligation applies), so the unit is the whole
  (disease, side, dimension). Its value is the set of the side's rows written as `element=value` pairs, sorted and
  joined by ` | ` (for example the format `element_a=value_a | element_b=value_b`). The blind sheet shows only
  disease_id, side and dimension (element left blank) and pass 1's citation(s) (source_id and page) for the unit.
  The author reads the cited pages and codes the full set; agreement on such a unit is set equality (order and
  spacing ignored; nominal). Pass-1-versus-pass-2 comparison stays row-level for all dimensions.
- **Sampling.** A seeded (20261206) random 20% of agreed units, stratified by (dimension, side), at least one per
  stratum; a set unit is "agreed" only if every one of its rows agreed. Every disagreement also goes to the author.
- **`element_not_supported`.** The author may enter this value (on the blind sheet or as an adjudication) when the
  cited text does not support the element at all; mainly for dimensions 5-7, and on a set unit when no pair is
  supported. It counts as a disagreement with both passes. In a facts table it is valid only with extractor
  `author`. It is an entry for facts elements only; ratings and universe cells take their own vocabularies.
- **`not_classified` (universe; deviation DEV-4).** Where the correct answer for a disputed universe cell is "not
  yet classified" (for example its source is not available), the author enters `not_classified`; the adjudicated
  cell is then empty (9.1). It needs no citation and is counted separately.
- **OCR quotes (deviation DEV-7).** The facts workbook has a third sheet, `ocr_confirm`, listing every quote that
  matched only in OCR text (`ok_ocr`, section 12 rule 6), with `author_confirmed` = `yes` or `no` after checking the
  page image. The adjudication does not complete while an adjudicated facts row rests on an unconfirmed or rejected
  OCR quote.
- Author entries are checked with the same closed value lists (`zrh.workbook.validate_author_value` for facts;
  the rating and universe vocabularies otherwise) when `zrh.workbook.read_author_workbook` reads the workbook; a
  blank author cell or an invalid entry stops the run. `decision_entry` records how each entry was made (for
  example `tool_entered`) and is reported with the agreement statistics.
- **Adjudicated tables (pilot change M9).** `src/03_author_agreement.py` writes the adjudicated table of each
  extraction table: where the passes agree, pass 1's row unchanged (extractor `pass1`); where they disagree, the
  author's decision (extractor `author`) with the quote and citation, or the rationale, of the pass whose value the
  author chose (a rating decision that matches neither pass takes the author's note as rationale; a facts decision
  that matches neither pass has no verified quote and is returned to the author). Column `adjudication` = `agreed`
  or `author`. The adjudicated universe is rebuilt per disease from its adjudicated cells; a disease row with any
  author-decided cell has extractor `author`. A facts row adjudicated `element_not_supported` keeps that value,
  extractor `author`, and the citation of the pass value it replaced, so the withheld text stays traceable; it is not
  a fact: analyses treat the element as having no row, and the side's status follows 2.3 (for the M1 case, unlocated,
  so the rating is `not_determinable`). Author blind entries are compared with the passes (agreement statistics) but
  do not change agreed rows.

---

## 14. Pre-specified sensitivity analyses that use this manual's codes

- **S1** zoonosis reference: WOAH-only vs broad Taylor 2001 (9.3).
- **S2** IDSP "State-specific" slot examples counted as listed (8.2).
- **S3** species- or agent-restricted animal entries counted as animal listings of the broader disease (8.3:
  `avian_influenza` and `equine_influenza` -> `influenza`; `salmonellosis_abortusovis` ->
  `non_typhoidal_salmonellosis`; `ovine_epididymitis` -> `brucellosis`).
- **S4** `not_determinable` scored as `not_aligned` (0) instead of excluded.
- **S5** `wildlife_vector_only` diseases rated without G2, i.e. with the extractors' own ratings (absent animal side
  counts as not_aligned).
- **S6** keep-apart pairs merged (8.3: `leishmaniosis` + `kala_azar`; `bovine_tuberculosis` + a human tuberculosis
  listing if registered). Proposed by the builder in manual v0; accepted into the analysis plan by controller ruling
  R22; confirmed by the author on 6 Dec 2026.

---

## 15. Change control
v0 was applied in the pilot. The changes made after the pilot (M1-M9) are listed with their reasons in
`docs/PILOT_REPORT.md`; this is v1 (pilot-revised, 2026-12-06), cited by commit hash in `docs/ANALYSIS_PLAN.md` and
frozen with the plan. The author confirmed the items of plan O6 on 6 Dec 2026 without change: R24 (i) (6.2),
R24 (ii) (9.4), the R41 dimension order of the plan's A4 weights, S6 (8.3, 14) and M1 (2.3). The freeze edits listed
in the header changed no coding rule. After the freeze, changes go to `docs/DEVIATIONS.md`, each with its date,
whether results had been seen and the commit that made it (ruling R63). Post-freeze changes made before any Phase 2
cell was coded (6 Dec 2026; results seen: pilot only): DEV-2 (9.1 `benchmark_flags` = `none`), DEV-3 (9.1 marker
`not_classified`), DEV-4 (13.4 author `not_classified`), DEV-5 (6.8 D8 same-platform test), DEV-7 (13.4 OCR
confirmation sheet), DEV-8 (2.1, 2.2 jointly issued instruments govern both sides at their rank; author ruling),
DEV-9 (2.2, 3, 6.1, 8.3, 9.1, 9.2: the animal side is governed by Act 27 of 2009 as amended by Act 8 of 2026,
serial 65, in force from 1 July 2026; author decision), DEV-11 (9.3: an empty WOAH disease page counts as no
page; author decision).
