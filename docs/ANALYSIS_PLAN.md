# Analysis plan: same pathogen, different rulebooks

A harmonisation audit of India's human and animal zoonosis reporting rules against international benchmarks (study 12).

**Version 1.0-rc (draft, 6 December 2026). Not yet frozen.** The plan is frozen as v1.0 at the freeze commit, which is
made after the coding-manual pilot (rabies, brucellosis, scrub typhus). Until then this file may change; after the
freeze every change goes to `docs/DEVIATIONS.md`. The frozen plan and `docs/SEARCH_PROTOCOL.md` are deposited on
Zenodo before any dimension rating of the full universe and before any State search (spec section 7).

Author: Siddalingaiah H S (Shridevi Institute of Medical Sciences and Research Hospital, Tumkur, Karnataka, India),
single author. Binding design: `nexus_studies/docs/superpowers/specs/2026-12-06-zoonoses-reporting-harmonisation-design.md`
(sections 4 to 6b and 7). Decisions taken after the design are cited below by their controller ruling number (R..)
as recorded in the build log.

**Coding manual.** `docs/CODING_MANUAL.md` **v0, commit cfbecbf** — *to be replaced by the manual v1 commit
(pilot-revised) at the freeze commit.* The manual is the rulebook for every fact, rating and State status; this plan
does not restate its codes and refers to its sections as "manual x.y".

**What had been done when this draft was written.** A source register with archived files, SHA-256 hashes and page
text extracts; the coding manual v0 and extraction prompt; code for schema validation, quote verification, pass
comparison, reliability and the author workbook; the harmonised-list rule (section 7). A pilot extraction (two
independent AI passes on rabies, brucellosis and scrub typhus) was started on the 14 sources available as text; the
13 sources awaiting author download count as "not available" in it (R33). The pilot tests the instrument only: its
codes are used to revise the manual, and the full extraction is rerun after the downloads arrive. No dimension rating
of the full universe, no State search and no analysis in section 5 had been run.

---

## 1. Question and aims

India's human and animal health systems each decide which zoonoses must be reported, how a case is defined and who
must report it. Where the two sides disagree, a disease that triggers action on one side is invisible on the other,
and joint outbreak response has nothing common to act on.

Question: for each zoonosis in scope, do India's human-side rules (IDSP/IHIP and related national instruments) and
animal-side rules (the Prevention and Control of Infectious and Contagious Diseases in Animals Act, 2009, its Schedule
and related national instruments) agree, and how does India's alignment compare with international benchmarks?

Aims (spec section 2, goals G1-G6):
1. A disease-by-instrument crosswalk: for every zoonosis in scope, what each Indian instrument requires.
2. A national audit on ten dimensions with an explicit rating for each disease.
3. A State layer for three tracer zoonoses showing where the human legal duty to notify sits.
4. Benchmarking against WOAH, WHO IHR (2005), the European Union and the United States.
5. Advanced analyses that turn the crosswalk into structural findings.
6. Adoptable outputs: a draft harmonised list of notifiable zoonoses (section 7); a case-definition crosswalk for the
   10 national priority zoonoses; specific Schedule changes the Centre can make by notification under section 38 of
   the 2009 Act; document-level corrections; each mapped to a named lever.

Not measured: disease burden or reporting performance. Not covered: a State-by-State survey of every zoonosis;
interviews or expert panels; wildlife (MoEFCC) and food-borne (FSSAI) reporting rules beyond the discussion.

---

## 2. Disease universe (spec 4.1; manual 9)

**Entry rule.** A disease is in scope if it is zoonotic AND named as its own entry in at least one of:
(i) the 10 national priority zoonoses (Tiwari, Roy, Daptardar, Singh et al., JMIR Public Health Surveill 2025;
PMID 41429420; doi 10.2196/77850; list extracted verbatim from the paper);
(ii) the IDSP/IHIP presumptive (P) or laboratory (L) lists, or the IDSP zoonotic-disease group (IDSP ToT manual
for surveillance officers, revised 2020);
(iii) the Schedule of the 2009 Act, plus any later section-38 notification.

**Benchmark-only zoonoses.** A zoonosis listed by a benchmark (WOAH, IHR Annex 2, EU 2018/1882 or 2003/99/EC Annex I,
EU 2018/945, US NNDSS, US NLRAD) but by no Indian instrument enters the universe if it is endemic or sporadic in India
(section 2.2 below); exotic benchmark-only zoonoses are counted in the flow diagram (exclusion reason
`benchmark_only_exotic`) and not audited.

**Zoonotic** is decided by a published reference, not by the author: primary = WOAH's own designation (Terrestrial
Manual chapter or WOAH disease page); fallback = Taylor, Latham & Woolhouse 2001 pathogen database (manual 9.3).
Non-zoonotic diseases on the Indian lists (`not_zoonotic`) and syndromes or slots (`syndrome_or_slot`) are out of scope
and counted in the flow diagram.

**List membership** comes only from reading the lists (manual 6.1, 8.2): a name printed only as an example of a slot
(for example IDSP "State-specific disease") is not a listing in the primary analysis (S2 counts it). Merge and
keep-apart decisions are fixed in `data/disease_synonyms.csv` and manual 8.3.

### 2.1 Universe table
Columns and formats as manual 9.1 (`on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule`, `schedule_group`,
`benchmark_flags`, `endemicity`, `host_stratum`, `in_scope`, `exclusion_reason`), with the basis of every
`zoonotic_ref`, `endemicity` and `host_stratum` value recorded in `universe_sources.csv`.

### 2.2 Endemicity (manual 9.4; used by A5 and the harmonised-list rule)
Window 1 January 2016 to the cut-off 2026-12-31; only locally acquired cases count. Two legs:
- **Animal leg — WAHIS first.** If WAHIS gives a status for India for the disease in the window, WAHIS alone decides
  this leg; only if it gives none do peer-reviewed reports of animal cases in India decide it.
- **Human leg.** Peer-reviewed or official Indian government surveillance reports of locally acquired human cases.

Each leg is endemic, sporadic or shows no case by the thresholds of manual 9.4. The disease's class is the **higher of
the two legs** (endemic > sporadic > exotic). A WAHIS "absent" status never overrides reports of locally acquired human
cases. (The thresholds are among the items the author confirms at the pilot hold, R24.)

### 2.3 Host-relevance stratum (manual 9.5)
`domestic`, `wildlife_vector_only` or `both`, decided from the WOAH Manual chapter or disease page first, then a
peer-reviewed review (Indian evidence preferred). Used only in code (rule G2), in A5 and in the harmonised-list rule;
extractors never use it.

---

## 3. Instruments and the source register (spec 4.2, 4.4; manual 2)

**Human, national:** Epidemic Diseases Act 1897 as amended 2020; IDSP ToT manual 2020; IHIP case-definition manual
(author download); IDSP P-form and L-form case definitions (current and superseded versions); NCDC Manual of Zoonotic
Diseases of Public Health Importance 2025; disease programme guidelines (for example NAPRE 2021).
**Animal, national:** the 2009 Act and Schedule (Gazette copy cited where available, R8); section-38 notifications;
DAHD draft amendment bill of 15 December 2025 (author download; non-governing unless in force by the cut-off);
NADRS / Bharat Pashudhan lists and manuals when registered; DAHD disease action plans (for example glanders 2025).
**Priority list:** Tiwari 2025. **State layer:** section 8 and `docs/SEARCH_PROTOCOL.md`.
**Benchmarks:** WOAH Terrestrial and Aquatic Code chapter 1.3 (current edition at the cut-off); WHO IHR (2005)
Annex 2; Reg. (EU) 2016/429 with Implementing Reg. (EU) 2018/1882; Decision (EU) 2018/945; Directive 2003/99/EC
Annex I; CDC NNDSS nationally notifiable conditions; USDA NLRAD; the Tripartite Surveillance and Information Sharing
Operational Tool (SIS-OT).

Every source is in `data/source_register.csv` with URL, access date, Wayback snapshot, SHA-256 of the saved file,
owner, version date and an AACODS appraisal (Tyndall 2010). An instrument not in the register is not part of the
audit until it is registered and archived; adding one triggers re-extraction of the affected cells (manual 1).
Governing sources and their rank (1 = statute, Schedule or statutory rule; 2 = national case-definition or
reporting-list set; 3 = national manual, programme guideline or action plan; 4 = national training manual) are as
manual 2.2; superseded versions and drafts feed only the version timeline (A6).

If the IHIP case-definition manual cannot be obtained at all, human case definitions come from the IDSP P-form and
L-form case definitions and the NCDC Manual 2025, and this is stated as a limitation (spec 3).

---

## 4. Coding: facts, dimensions and ratings (spec 5; manual 1-8, 12-13)

**Unit.** One zoonosis x one dimension. Single-side facts are extracted first (one row per disease x side x dimension x
element, each with a verbatim quote and the physical PDF page, machine-checked); the pair is then rated by the
dimension's pre-written compatibility rule.

**Reference point.** The primary rating compares the HUMAN rule with the ANIMAL rule for the same disease.
Dimensions 9 and 10 first judge each side against an external obligation (SIS-OT activity I-7; WOAH listing for the
animal side and IHR Annex 2 for the human side) and combine the two judgements by a fixed rule. Benchmark conformity
(Indian rule vs benchmark rule) is a separate, secondary rating feeding A1, never mixed into the primary ratings.

**Ten dimensions** (manual 3, 6): 1 listed; 2 legal basis; 3 who reports; 4 timeframe; 5 case-definition tiers;
6 clinical criteria; 7 laboratory confirmation; 8 reporting unit and platform; 9 cross-sector alert; 10 international
reporting obligation.

**Ratings:** `aligned`, `partly_aligned`, `not_aligned`, `not_determinable`, `not_applicable` (manual 4), applied by
the general rules G1-G5 before the dimension rules D1-D10 (manual 5):
- G1: listed on neither side -> dimensions 1-9 `not_applicable`. **Dimension 10 is exempt from G1 (R30):** a
  benchmark-listed disease absent from every Indian list is still rated on dimension 10, so a side to which the
  obligation applies but which has no domestic provision is `does_not` and the rating is `not_aligned`.
- G2 (in code only): a `wildlife_vector_only` disease that the animal side does not list has dimensions 1-8 set to
  `not_applicable` in the primary analysis and dimensions 9-10 recomputed from the human side alone; reported as the
  finding "no sector owns the reservoir". S5 uses the extractors' own ratings instead.
- G3 unlocated side -> `not_determinable`; G4 one side absent -> `not_aligned`; G5 both absent -> `not_aligned`.

**"Not located" is never "absent".** A side is `absent` only when every governing source that could contain the
provision was read as text; otherwise it is `unlocated` and the rating is `not_determinable`, kept separate in every
table (manual 2.3).

**Rank fixed per dimension (R28, R32).** For each disease, side and dimension, every element is read from the
strongest rank at which any governing source has a provision for that dimension. A cell coded from a weaker rank
because the stronger-rank source was registered but not yet available carries the flag `stronger_rank_unavailable`
in its rationale. Flagged cells are re-coded when that source arrives, and any rating that changes is recorded in
`docs/DEVIATIONS.md`.

---

## 5. Analyses

No analysis below has been run. Scores for every index: `aligned` = 1, `partly_aligned` = 0.5, `not_aligned` = 0
(manual 7.1). The primary analysis uses the adjudicated (final) crosswalk and ratings, with G2 applied.

### Primary (descriptive, pre-specified)

**P1. Crosswalk and flow diagram of the disease universe.** Every candidate disease from each source list to the
in-scope universe, with counts excluded as `not_zoonotic`, `syndrome_or_slot` and `benchmark_only_exotic`; and the
full disease x instrument crosswalk.

**P2. Coverage.** Share of in-scope zoonoses listed on both sides, human-only and animal-only (and, for benchmark-only
members, listed by neither side); the same for the 10 priority zoonoses.

**P3. Dimension ratings across diseases** (heat-map table, diseases x dimensions), with `not_determinable` kept
separate (and `not_applicable` shown as such).

**P4. State-layer matrix** (3 tracers x 36 States/UTs) and map on official boundaries, reusing the boundary file and
crosswalk method of study 01 and hatching disputed areas as in study 01. `not_located` is its own column and map
class (section 8).

### Advanced (pre-specified, labelled as such in every output)

**A1. Benchmark concordance.** Jaccard and Sorensen overlap of India's human and animal lists with each other and
with each benchmark list; the same human-animal overlap computed for the EU and US systems, so India's alignment is
read against two comparators rather than against an ideal. [R45] The EU and US human-animal overlaps are computed
over the same in-scope universe as India's (section 2; EU and US entries mapped to disease ids through
`data/disease_synonyms.csv`), so all three systems share one denominator.

**A2. Structural silo analysis.** For India, the EU and the US, a disease x instrument network; modularity Q by
sector (human vs animal) with a permutation null. [R43] Method of study 04 D3
(`code/india-amr-surveillance-harmonisation/src/10_network_analyses.py`, function `silo`):
- Per system, the network is projected onto instrument nodes. India: IDSP P-form list, IDSP L-form list, 2009 Act
  Schedule, plus the NADRS list if obtained. EU: Decision (EU) 2018/945 human list, Directive 2003/99/EC Annex I,
  Reg. (EU) 2018/1882 animal categories. US: NNDSS, NLRAD.
- Edge weight between two instruments = Jaccard index of their in-scope disease sets (section 2; R45).
- Q = weighted modularity of the sector partition (human vs animal instruments). [R47] Directive 2003/99/EC Annex I is
  assigned to the animal/food-chain sector, because it obliges monitoring of zoonotic agents in animals, food and feed,
  while EU human notification is Decision (EU) 2018/945.
- Null: 10,000 random permutations of the sector labels, seed 20261206. When there are fewer than 1,000 distinct
  labellings, the null is enumerated in full instead, and the text states that small node counts limit A2.
- Reported: Q, the null mean, the null 2.5-97.5% range, and [R42] the share (k+1)/(n+1), where n is the number of null
  labellings and k the number with Q at or above the observed Q. It is labelled "structural permutation share, not a
  sampling inference": Q is a structural property of the rule set, so the result is a statement about structure, not
  about sampling.
- [R47] A system with fewer than 3 instrument nodes (the US: NNDSS, NLRAD) reports Q only, with no permutation share
  or null range, because a 2-node null is degenerate.

The full EU and US lists are coded only at the level "listed or not, by which instrument" (spec 4.1); only their
in-scope disease sets enter the edge weights.

**A3. Case-definition element coding for the priority zoonoses.** Each definition decomposed into the coded elements
of manual 7 (tier; clinical; epidemiological link; specimen; test); element-level agreement between human and animal
definitions (scores of manual 7.1). Secondary and exploratory: TF-IDF cosine similarity of the definition texts as a
reproducible measure. This feeds the case-definition crosswalk for the 10 priority zoonoses (aim 6).
[R44] TF-IDF settings: a numpy implementation equal to scikit-learn's `TfidfVectorizer` defaults (scikit-learn is not
in the project's Python 3.14 environment):
- text = `zrh.quotes.normalise`, then lowercase;
- tokens matching `[a-z0-9]{2,}`, unigrams, no stop-word removal, no stemming;
- idf = ln((1+n)/(1+df)) + 1 (n = number of texts, df = number of texts containing the token), l2 normalisation,
  cosine similarity;
- corpus = all case-definition texts of the priority zoonoses on both sides.
The measure is exploratory and secondary, as the design says.

**A4. Harmonisation index per disease** = mean of its dimension scores (0 / 0.5 / 1). In the primary analysis
`not_determinable` cells are excluded (S4 scores them 0) and `not_applicable` cells carry no score; with unequal
weights the index is the weighted mean over the disease's scored dimensions.

[R46] A4 ranks only diseases listed on at least one Indian side. Diseases that score only on D10 (listed nowhere in
India) are reported separately as the candidate list for section-38 Schedule additions.

Weight robustness:
- (a) equal weights;
- (b) priority-rank weights [R41]: rank-order-centroid dimension weights, w_k = (1/10) * sum_{j=k..10} 1/j, over the
  order D1 listed > D9 cross_sector_alert > D4 timeframe > D7 lab_confirmation > D6 clinical_criteria >
  D5 definition_tiers > D3 who_reports > D8 unit_and_platform > D2 legal_basis > D10 international_obligation.
  Rationale: the order follows the surveillance cascade — the disease is listed, the other sector is alerted, it is
  reported fast, then confirmation, definition, then machinery. The author confirms the order at the pilot hold
  (section 12);
- (c) 10,000 random Dirichlet(1,...,1) weight draws over the ten dimensions, seed 20261206.

| k | Dimension | w_k |
|---|---|---|
| 1 | D1 listed | 0.2929 |
| 2 | D9 cross_sector_alert | 0.1929 |
| 3 | D4 timeframe | 0.1429 |
| 4 | D7 lab_confirmation | 0.1096 |
| 5 | D6 clinical_criteria | 0.0846 |
| 6 | D5 definition_tiers | 0.0646 |
| 7 | D3 who_reports | 0.0479 |
| 8 | D8 unit_and_platform | 0.0336 |
| 9 | D2 legal_basis | 0.0211 |
| 10 | D10 international_obligation | 0.0100 |

The exact weights sum to 1 (checked); the four-decimal values printed here sum to 1.0001 by rounding, and the code
uses the exact values.

Reported: the index under (a) and (b), and rank stability = the share of the 10,000 draws in which a disease stays in
the bottom quintile. [R46] Bottom quintile = index at or below the 20th percentile of the ranked diseases' indices
(numpy linear interpolation), inclusive, so all ties at the boundary count.

**A5. Endemicity stratification.** Each in-scope disease classified endemic, sporadic or exotic in India by the
two-leg rule of section 2.2; P2 and A1 repeated within endemic diseases only, so that by-design mismatch (exotic
border-protection listings on the animal Schedule) is separated from mismatch that matters.

**A6. Version timeline.** Instrument versions on a time axis (2006 IDSP forms, 2009 Act, 2020 ToT manual, 2021 NAPRE,
2025 NCDC manual, December 2025 draft bill, current IHIP), recording which gaps each version opened or closed; if the
draft bill text is obtained, a "before/after the bill" coverage comparison.

### Robustness and sensitivity (pre-specified; manual 14)

**S1. Alternative zoonosis reference:** (a) WOAH-only; (b) broad, WOAH or Taylor 2001 (manual 9.3).

**S2. IDSP "State-specific" examples** (brucellosis, Chandipura) counted as listed instead of not listed.

**S3. Species- or agent-restricted animal entries** counted as animal listings of the broader disease
(`avian_influenza` and `equine_influenza` -> `influenza`; `salmonellosis_abortusovis` -> `non_typhoidal_salmonellosis`;
`ovine_epididymitis` -> `brucellosis`), against the primary in which they are kept apart.

**S4. `not_determinable` scored as `not_aligned`** (0) instead of excluded.

**S5. Wildlife/vector-only zoonoses scored `not_aligned`** instead of `not_applicable` (the extractors' own ratings,
without G2).

**S6. Keep-apart pairs merged** (manual 8.3): `leishmaniosis` + `kala_azar`; `bovine_tuberculosis` + a human
tuberculosis listing, if a national human tuberculosis notification instrument is in the register at the cut-off.
*Proposed by the builder in manual v0; accepted into the analysis plan by controller ruling R22; author to confirm at
the pilot hold.*

Each sensitivity analysis repeats the primary analyses it can change and reports the differences from the primary
results.

---

## 6. Reliability of the extraction (spec 6, reliability; manual 13.4; R15, R16, R25, R27)

- **Two independent AI extraction passes** of every crosswalk cell, fact, rating and State status, run blind to each
  other from the same frozen coding manual, in separate sessions, preferably with two different models. The models
  are disclosed (the pilot used Claude Opus for pass 1 and Claude Sonnet for pass 2).
- **Pass-vs-pass agreement is row-level** for every table and dimension: percent agreement and Krippendorff's alpha
  (nominal), computed before adjudication on normalised values (`src/02_compare_passes.py`). Ordinal alpha is added
  where the manual orders the values: the ratings, ordered `not_aligned` < `partly_aligned` < `aligned`, on the cells
  where both passes gave one of those three.
- **Author blind check.** A seeded random 20% of agreed units, seed 20261206, stratified by dimension x side (facts;
  by dimension for ratings and by disease for the State matrix, whose tables lack a side), at least one unit per
  stratum, plus every disagreement. The author codes the blind units from the cited pages before seeing either AI
  answer (the blind sheet shows only the key and pass 1's citation). For dimensions 1, 3, 8 and 10 the blind unit is
  the set of `element=value` pairs per (disease_id, side, dimension), compared by set equality; for the other
  dimensions it is the facts row.
- **`element_not_supported`** entered by the author counts as a disagreement with both passes.
- **Reported:** pass-vs-pass percent agreement and alpha before adjudication; author-vs-final agreement and alpha on
  the blind sample (percent agreement; Krippendorff's alpha, nominal, and ordinal where the manual orders the
  values); the number of cells changed by the author; the published adjudication log. If the author's decisions are
  entered by a tool, that is recorded.

---

## 7. Harmonised-list rule (spec 6a; R21, R34-R38)

Frozen here before any full rating; applied by code to the final adjudicated universe and crosswalk. Implementation:
`src/zrh/rule.py`, **committed-blob SHA-256
`512829ec08a032d3f05366b4b5e37e5c286655e733b9f9b6cf09fefc7d31f5bd`**. This is the hash of the committed blob
(`git show HEAD:src/zrh/rule.py | sha256sum`), not of the working file, because `core.autocrlf` can change the
working-copy bytes. `tests/test_plan_complete.py` recomputes it the same way.

Precedence: **R3 > R2 > R1 > no_change**. The recommendation depends only on the universe row (what should be, not
what is); current listing is used solely for the R4 timeframe.

- **R1.** A zoonosis in the universe is recommended NOTIFIABLE ON BOTH SIDES if it (i) occurs in India (endemic or
  sporadic, section 2.2) AND (ii) has a livestock/domestic-animal host (host stratum `domestic` or `both`) AND
  (iii) is a national priority zoonosis OR is listed by at least one international benchmark (any of `woah`, `ihr`,
  `eu_ah`, `eu_zoo`, `eu_hum`, `us_nndss`, `us_nlrad`).
- **R2.** Wildlife/vector-only zoonoses (stratum `wildlife_vector_only`) meeting (i) and (iii): recommended
  notifiable on the human side; animal side flagged "needs a wildlife/vector surveillance instrument" (not a 2009 Act
  Schedule change).
- **R3.** Exotic zoonoses on the WOAH list (`endemicity` = `exotic` AND `woah` in `benchmark_flags`): keep on the
  animal Schedule (border protection); recommended human-side immediate notification only if a benchmark human list
  names them, the benchmark human lists being IHR Annex 2, the EU 2018/945 human list or US NNDSS (`ihr`, `eu_hum`,
  `us_nndss`). An exotic zoonosis not on the WOAH list gets `no_change`.
- **R4.** For each R1 disease the recommended timeframe is the stricter of the two sides, in the order
  immediate < 24h < weekly < longer_than_weekly < none; a side that is not listed (or has no timeframe) counts as
  none. The listing table is built from the universe `on_*` columns, so every in-scope disease has a row
  (human listed = `on_idsp_p` or `on_idsp_l`; animal listed = `on_animal_schedule`), with each listed side's
  timeframe taken from the adjudicated dimension-4 fact. The case-definition recommendation comes from the crosswalk
  for the 10 priority zoonoses (A3).
- **Overrides.** The author may add or remove a disease after seeing the rule's output, each with a written
  rationale; overrides are labelled in Table 1 and counted in the text.

Out-of-scope rows are dropped; an in-scope row with a blank or unknown endemicity or host stratum stops the run.

---

## 8. State tracer layer (spec 4.3; manual 11; `docs/SEARCH_PROTOCOL.md`)

Tracers: **rabies** (legal duty on both sides), **brucellosis** (animal legal duty, human optional) and **scrub
typhus** (human-only reporting; no animal counterpart). For each of the 36 States/UTs: human notification status
(`notified`, `not_notified`, `not_located`), the instrument, its date and the source. The search sequence, stop rule,
search log and the 36 official names are fixed in `docs/SEARCH_PROTOCOL.md`.

**`not_located` never means `not_notified`.** It is reported in its own column and map class, with the search
record, and is never counted as a legal absence. Parliament answers and PIB releases are cross-checks, never the sole
basis of a status; where they conflict with a located State instrument, the instrument decides and the conflict is
logged.

---

## 9. Cut-off, re-check and no inferential statistics on lists

**Cut-off 2026-12-31.** The audit describes national instruments in force on that date. Extraction starts before it;
at the cut-off every source is re-fetched and re-hashed, and any change is logged and re-extracted. Changes after the
cut-off are noted only in the discussion.

**No inferential statistics on lists.** The lists are a census of rules, not a sample. [R42] The no-p-values rule
covers list overlap and coverage (P2, A1, A5): no p-values or confidence intervals are computed on them. Uncertainty is
reported only as extraction reliability (section 6). The A2 share is a "structural permutation share, not a sampling
inference", and the A4 weight draws describe sensitivity to weights, not sampling error.

---

## 10. Display items and data release (spec 7)

- Fig 1: source and disease flow (P1).
- Fig 2: crosswalk heat map, diseases x dimensions, both sides (P3).
- Fig 3: benchmark overlap and silo comparison India / EU / US (A1, A2).
- Fig 4: State tracer map (P4).
- Table 1: the proposed harmonised list (section 7), with overrides labelled.
- Supplement: full crosswalk, case-definition element table (A3), State matrix, sensitivity results (S1-S6),
  reliability.

Released at submission: crosswalk, facts and ratings with quotes and page numbers, State matrix and search log,
adjudication log, source register with hashes (no copyrighted full texts). Every number in the manuscript is produced
by script from these outputs.

---

## 11. Deviations policy

After the freeze, every change to this plan, the coding manual, the search protocol or `src/zrh/rule.py` is entered in
`docs/DEVIATIONS.md` before the analysis it affects is reported, with its date, what changed, whether any results had
been seen, and why. Re-codes of `stronger_rank_unavailable` cells that change a rating (section 4) and changes found at
the cut-off re-check (section 9) are also entered there. A change to `src/zrh/rule.py` changes its hash and fails
`tests/test_plan_complete.py` until the plan and the deviation log are updated.

---

## 12. Open items for the pilot hold

Items O1-O5 of the draft were settled by controller rulings R41-R46 (sections 5 and 9).

- **O6. Pilot-hold confirmations.** Manual v1 commit replacing cfbecbf; author confirmation of S6 (R29), of the R24
  items (an enabling-only Act is not a national legal basis; endemicity thresholds) and of the R41 dimension order
  for the A4 priority-rank weights.
