# Analysis plan: same pathogen, different rulebooks

A harmonisation audit of India's human and animal zoonosis reporting rules against international benchmarks (study 12).

**Version 1.0 (frozen, 2026-12-06).** Frozen at the freeze commit, made after the coding-manual pilot (rabies,
brucellosis, scrub typhus) and the author's confirmations of the pilot-hold items (section 12). Every later change
goes to `docs/DEVIATIONS.md`. The frozen plan and `docs/SEARCH_PROTOCOL.md` are deposited on Zenodo before any
dimension rating of the full universe and before any State search (spec section 7).

Author: Siddalingaiah H S (Shridevi Institute of Medical Sciences and Research Hospital, Tumkur, Karnataka, India),
single author.

**Binding design ("the spec"):** "Design: harmonisation audit of India's human and animal zoonosis reporting rules
(study 12)", dated 6 December 2026 (umbrella repository file
`nexus_studies/docs/superpowers/specs/2026-12-06-zoonoses-reporting-harmonisation-design.md`), sections 4 to 6b and 7.
Decisions taken after the design are controller rulings, cited in square brackets as [Rnn] and resolved in the
Rulings appendix at the end of this plan. (R1-R4 without brackets are the harmonised-list rules of section 7.)

**Coding manual.** `docs/CODING_MANUAL.md` **v1 (pilot-revised, 2026-12-06), commit 9881406** — *the manual as
revised after the pilot (`docs/PILOT_REPORT.md`, commit 2ecda65), with the freeze edits of commit 9881406: the
author's confirmations of section 12 recorded, the universe `extractor` column and the IHIP-membership note added;
no coding rule changed.* The manual is the rulebook for every fact, rating and State status; this plan does not
restate its codes and refers to its sections as "manual x.y".

**What had been done when the plan was frozen.** A source register with archived files, SHA-256 hashes and page
text extracts; the coding manual v0 and extraction prompt; code for schema validation, quote verification, pass
comparison, reliability and the author workbook; the harmonised-list rule (section 7). A pilot extraction (two
independent AI passes on rabies, brucellosis and scrub typhus) was run on the 14 sources available as text, with the
13 sources awaiting author download counted as "not available" [R33]; it was adjudicated by the author and reported
in `docs/PILOT_REPORT.md`, and the manual was revised to v1. The pilot tests the instrument only: its codes are used
to revise the manual, and the full extraction is rerun after the downloads arrive. After the pilot
the author downloaded 12 of those 13 sources (6 Dec 2026); `ihip_casedef_manual` is still missing (section 3). No
dimension rating of the full universe, no State search and no analysis in section 5 had been run.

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

**List membership** comes only from reading the lists (manual 6.1, 8.2) [R12]: a name printed only as an example of a
slot (for example IDSP "State-specific disease") is not a listing in the primary analysis (S2 counts it). Merge and
keep-apart decisions are fixed in `data/disease_synonyms.csv` and manual 8.3 [R13].

### 2.1 Universe table
Columns and formats as manual 9.1 (`zoonotic_ref`, `on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule`,
`schedule_group`, `benchmark_flags`, `endemicity`, `host_stratum`, `in_scope`, `exclusion_reason`, and `extractor`,
the pass1/pass2 provenance column that the facts and ratings tables also carry), with the basis of every
`zoonotic_ref`, `endemicity` and `host_stratum` value recorded in `universe_sources.csv`. The universe classification
is extracted by both AI passes and checked like every other table (section 6) [R51].

**IHIP list membership** has no column of its own. The current P and L lists are the IDSP-IHIP lists (manual 6.1),
so `on_idsp_p` and `on_idsp_l` record it; they are read from the 2024 P- and L-form case-definition sets
(`idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`), which the IHIP portal index lists as its P-form and L-form
publications. If `ihip_casedef_manual` is obtained and proves to be a later version of the same lists, it becomes the
current list (manual 2.2) and is read into the same two columns.

### 2.2 Endemicity (manual 9.4; used by A5 and the harmonised-list rule)
Window 1 January 2016 to the cut-off 2026-12-31; only locally acquired cases count. Two legs:
- **Animal leg — WAHIS first.** If WAHIS gives a status for India for the disease in the window, WAHIS alone decides
  this leg; only if it gives none do peer-reviewed reports of animal cases in India decide it.
- **Human leg.** Peer-reviewed or official Indian government surveillance reports of locally acquired human cases.

Each leg is endemic, sporadic or shows no case by the thresholds of manual 9.4. The disease's class is the **higher of
the two legs** (endemic > sporadic > exotic). A WAHIS "absent" status never overrides reports of locally acquired human
cases. (The thresholds were confirmed by the author on 6 Dec 2026 [R24]; section 12.)

### 2.3 Host-relevance stratum (manual 9.5)
`domestic`, `wildlife_vector_only` or `both`, decided from the WOAH Manual chapter or disease page first, then a
peer-reviewed review (Indian evidence preferred). Used only in code (rule G2), in A5 and in the harmonised-list rule;
extractors never use it.

---

## 3. Instruments and the source register (spec 4.2, 4.4; manual 2)

**Human, national:** Epidemic Diseases Act 1897 as amended 2020; IDSP ToT manual 2020; IHIP case-definition manual
(author download); IDSP P-form and L-form case definitions (current and superseded versions); NCDC Manual of Zoonotic
Diseases of Public Health Importance 2025; disease programme guidelines (for example NAPRE 2021).
**Animal, national:** the 2009 Act and Schedule (Gazette copy cited where available, controller ruling R8);
section-38 notifications; DAHD draft amendment bill of 15 December 2025 (author download; non-governing unless in force
by the cut-off); NADRS / Bharat Pashudhan lists and manuals when registered; DAHD disease action plans (for example
glanders 2025).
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
element, each with a verbatim quote and the physical PDF page, machine-checked) [R19]; the pair is then rated by the
dimension's pre-written compatibility rule.

**Reference point.** The primary rating compares the HUMAN rule with the ANIMAL rule for the same disease.
Dimensions 9 and 10 first judge each side against an external obligation (SIS-OT activity I-7; WOAH listing for the
animal side and IHR Annex 2 for the human side) and combine the two judgements by a fixed rule. Benchmark conformity
(Indian rule vs benchmark rule) is kept out of the primary ratings; its list-level form is part of A1, and its
dimension-level form is registered separately [R48] (section 5, A1).

**Ten dimensions** (manual 3, 6): 1 listed; 2 legal basis; 3 who reports; 4 timeframe; 5 case-definition tiers;
6 clinical criteria; 7 laboratory confirmation; 8 reporting unit and platform; 9 cross-sector alert; 10 international
reporting obligation.

**Ratings:** `aligned`, `partly_aligned`, `not_aligned`, `not_determinable`, `not_applicable` (manual 4), applied by
the general rules G1-G5 before the dimension rules D1-D10 (manual 5):
- G1: listed on neither side -> dimensions 1-9 `not_applicable`. **Dimension 10 is exempt from G1 [R30]:** a
  benchmark-listed disease absent from every Indian list is still rated on dimension 10, so a side to which the
  obligation applies but which has no domestic provision is `does_not` and the rating is `not_aligned`.
- G2 (in code only): a `wildlife_vector_only` disease that the animal side does not list has dimensions 1-8 set to
  `not_applicable` in the primary analysis and dimensions 9-10 recomputed from the human side alone; reported as the
  finding "no sector owns the reservoir". S5 uses the extractors' own ratings instead.
- G3 unlocated side -> `not_determinable`; G4 one side absent -> `not_aligned`; G5 both absent -> `not_aligned`.

**"Not located" is never "absent".** A side is `absent` only when every governing source that could contain the
provision was read as text; otherwise it is `unlocated` and the rating is `not_determinable`, kept separate in every
table (manual 2.3).

**Rank fixed per dimension [R28, R32].** For each disease, side and dimension, every element is read from the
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
members, listed by neither side); the same for the 10 priority zoonoses. The priority list is not a reporting list and
is used here only [R48].

**P3. Dimension ratings across diseases** (heat-map table, diseases x dimensions), with `not_determinable` kept
separate (and `not_applicable` shown as such).

**P4. State-layer matrix** (3 tracers x 36 States/UTs) and map on official boundaries, reusing the boundary file and
crosswalk method of study 01 and hatching disputed areas as in study 01. `not_located` is its own column and map
class (section 8).

### Advanced (pre-specified, labelled as such in every output)

**A1. Benchmark concordance.** Jaccard and Sorensen overlap of India's human and animal lists with each other and
with each benchmark list; the same human-animal overlap computed for the EU and US systems, so India's alignment is
read against two comparators rather than against an ideal.
- [R45] The EU and US human-animal overlaps are computed over the same in-scope universe as India's (section 2; EU and
  US entries mapped to disease ids through `data/disease_synonyms.csv`), so all three systems share one denominator.
- [R48] Every overlap restricts each list to the in-scope universe. The lists are:

  | System | Human list | Animal list |
  |---|---|---|
  | India | IDSP P list ∪ IDSP L list, current version (IHIP membership is read into the same columns; section 2.1) | 2009 Act Schedule (∪ section-38 notifications if registered) |
  | WOAH | — | Terrestrial Code ch. 1.3 ∪ Aquatic Code ch. 1.3 |
  | WHO IHR (2005) | the diseases named in Annex 2 | — |
  | EU | Decision (EU) 2018/945 | Reg. (EU) 2018/1882 categories A-E (union) |
  | US | CDC NNDSS | USDA NLRAD |

  Directive 2003/99/EC Annex I is reported as its own comparator. The priority list is not a reporting list and is
  used in P2 only.
- [R48] **List-level benchmark conformity** is pre-specified here: for each disease, each Indian side and each
  benchmark list, the disease is classed as listed by both, India-only or benchmark-only. **Dimension-level benchmark
  conformity** (the secondary rating of manual 1) is registered as a dated ADDENDUM in `docs/DEVIATIONS.md` before any
  benchmark fact is coded.
- **Timing of the benchmark addendum.** The benchmark texts were downloaded on 6 December 2026, before the cut-off
  2026-12-31 and before the addendum is written, so they may have been read when it is written; no benchmark fact
  has been coded. They are re-fetched and re-hashed at the cut-off (section 9) [R7]; any change is logged in the
  addenda of `docs/DEVIATIONS.md`.

**A2. Structural silo analysis.** For India, the EU and the US, a disease x instrument network; modularity Q by
sector (human vs animal) with a permutation null. [R43] Method of study 04 D3: function `silo` in
`code/india-amr-surveillance-harmonisation/src/10_network_analyses.py` at commit 4019250 [R54].
- Per system, the network is projected onto instrument nodes. India: the current IDSP P and L lists [R54], the 2009
  Act Schedule, plus the NADRS list if obtained. EU: Decision (EU) 2018/945 human list, Directive 2003/99/EC Annex I,
  Reg. (EU) 2018/1882 animal categories. US: NNDSS, NLRAD.
- Sectors (India): the IDSP P and L lists are human; the 2009 Act Schedule and the NADRS list (if obtained) are
  animal. IHIP is not a node: the IHIP P and L lists are the IDSP P and L lists (section 2.1), so an IHIP node would
  repeat the P and L nodes (Jaccard 1 with them) and add a duplicate human node.
- Edge weight between two instruments = Jaccard index of their in-scope disease sets (section 2) [R45].
- Q = weighted modularity of the sector partition (human vs animal instruments). [R47] Directive 2003/99/EC Annex I is
  assigned to the animal/food-chain sector, because it obliges monitoring of zoonotic agents in animals, food and feed,
  while EU human notification is Decision (EU) 2018/945.
- Null [R49]: an exact enumeration of all distinct label vectors obtained by permuting the observed sector labels over
  the system's nodes, each counted once, the observed one included. Share = k/n, where n is the number of distinct
  labellings and k the number with Q >= Q_obs (the observed labelling counts). The full list of null values is
  reported instead of a percentile range. Only a system with 1,000 or more distinct labellings uses 10,000 random
  permutations instead (seed 20261206, `numpy.random.default_rng(20261206)` as in study 04), reporting the null mean,
  the 2.5-97.5% range and the share (k+1)/(n+1) [R42].
- Reported for India and the EU: Q, the null values, and the share, labelled "structural permutation share, not a
  sampling inference" [R42]: Q is a structural property of the rule set, so the result is a statement about structure,
  not about sampling. With 3-4 nodes (at most 6 distinct labellings) the India result is near-uninformative, and the
  text says so [R49]; the same holds for the EU network, with 3 nodes (3 distinct labellings) [R56].
- [R49] The US (two nodes, NNDSS and NLRAD) reports the NNDSS-NLRAD Jaccard index, not Q: with two nodes in two
  sectors, Q is the constant -0.5. This replaces the earlier "Q only" wording of R47.

The full EU and US lists are coded only at the level "listed or not, by which instrument" (spec 4.1); only their
in-scope disease sets enter the edge weights.

**A3. Case-definition element coding for the priority zoonoses.** Each definition decomposed into the coded elements
of manual 7 (tier; clinical; epidemiological link; specimen; test); element-level agreement between human and animal
definitions (scores of manual 7.1). Secondary and exploratory: TF-IDF cosine similarity of the definition texts as a
reproducible measure. This feeds the case-definition crosswalk for the 10 priority zoonoses (aim 6).
- [R53, R57] Comparison unit: for each disease and side, the document is the full text of the pages quoted by that
  side's dimension 5, 6 and 7 facts, each page coming from its own dimension's governing rank [R28]. Pages are
  deduplicated by (source_id, pdf_page) and concatenated in dimension order, then page order [R57]. The cosine is
  human vs animal per disease.
- If a side's document for a disease is empty (no dimension 5, 6 or 7 fact on that side; a fact adjudicated
  `element_not_supported` counts as no fact, manual 13.4), the similarity for that pair is "not computable" and is
  reported as such, never as 0; an empty document is not part of the corpus.
- [R44, R53] TF-IDF settings: a numpy implementation equal to scikit-learn's `TfidfVectorizer` defaults except the
  token pattern and the pre-normalisation (scikit-learn is not in the project's Python 3.14 environment):
  text = `zrh.quotes.normalise`, then lowercase; tokens matching `[a-z0-9]{2,}`; unigrams; no stop-word removal; no
  stemming; tf = raw count; idf = ln((1+n)/(1+df)) + 1 (n = number of documents, df = number of documents containing
  the token); l2 normalisation; cosine similarity. Corpus (for idf) = all case-definition documents of the priority
  zoonoses on both sides.
- The TF-IDF measure is exploratory and secondary, as the design says.

**A4. Harmonisation index per disease** = mean of its dimension scores (0 / 0.5 / 1). In the primary analysis
`not_determinable` cells are excluded (S4 scores them 0) and `not_applicable` cells carry no score; with unequal
weights the index is the weighted mean over the disease's scored dimensions.
- [R46] A4 ranks only diseases listed on at least one Indian side. A disease with no scored dimension is excluded
  from the ranking and listed [R54].
- [R46, R54] Diseases that score only on D10 (listed nowhere in India) are reported separately, in two lists:
  WOAH-obligation diseases (animal side; candidates for section-38 Schedule additions) and IHR-obligation diseases
  (human-side notification candidates).
- Weight schemes:
  - (a) equal weights;
  - (b) priority-rank weights [R41]: rank-order-centroid dimension weights, w_k = (1/10) * sum_{j=k..10} 1/j, over the
    order D1 listed > D9 cross_sector_alert > D4 timeframe > D7 lab_confirmation > D6 clinical_criteria >
    D5 definition_tiers > D3 who_reports > D8 unit_and_platform > D2 legal_basis > D10 international_obligation.
    Rationale: the order follows the surveillance cascade — the disease is listed, the other sector is alerted, it is
    reported fast, then confirmation, definition, then machinery. The order was confirmed by the author on
    6 Dec 2026 (section 12);
  - (c) 10,000 random Dirichlet(1,...,1) weight draws over the ten dimensions, random generator
    `numpy.random.default_rng(20261206)` [R54].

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
- Reported: the index under (a) and (b), and rank stability = the share of the 10,000 draws in which a disease stays
  in the bottom quintile. [R46, R54] The bottom quintile is determined per draw, over all ranked diseases: index at or
  below the 20th percentile of that draw's indices (numpy linear interpolation), inclusive, so all ties at the
  boundary count.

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
`ovine_epididymitis` -> `brucellosis`), against the primary in which they are kept apart. S3 applies the
operationalisation fixed by controller ruling R13 (manual 8.3) of the spec's "including vs excluding" wording.

**S4. `not_determinable` scored as `not_aligned`** (0) instead of excluded.

**S5. Wildlife/vector-only zoonoses scored `not_aligned`** instead of `not_applicable` (the extractors' own ratings,
without G2).

**S6. Keep-apart pairs merged** (manual 8.3): `leishmaniosis` + `kala_azar`; `bovine_tuberculosis` + a human
tuberculosis listing, if a national human tuberculosis notification instrument is in the register at the cut-off.
*Proposed by the builder in manual v0; accepted into the analysis plan by controller ruling R22; confirmed by the
author on 6 Dec 2026* [R29].

**Which outputs each sensitivity analysis repeats [R50].** Each is reported as the difference from the primary result.

| Sensitivity | Repeated outputs |
|---|---|
| S1 | P2, A1, A4, A5, Table 1 |
| S2 | P2, A1, A4, Table 1 |
| S3 | P2, A1, A4, Table 1 |
| S4 | P3, A4 |
| S5 | P3, A4, Table 1 |
| S6 | P2, A1, A4, Table 1 |

---

## 6. Reliability of the extraction (spec 6, reliability; manual 13.4)

- **Two independent AI extraction passes** of every crosswalk cell, fact, rating, State status and universe
  classification [R51], run blind to each other from the same frozen coding manual, in separate sessions, with two
  different models: pass 1 `claude-opus-5-5`, pass 2 `claude-sonnet-5-5`, the same as in the pilot [R54].
- **Pass-vs-pass agreement is row-level** for every table and dimension: percent agreement and Krippendorff's alpha,
  computed before adjudication on normalised values (`src/02_compare_passes.py`).
- **Alpha level [R52].** Nominal for every code, plus ordinal where an order is fixed: the ratings
  (`not_aligned` < `partly_aligned` < `aligned`, on cells where both passes gave one of those three); dimension-4
  timeframe facts (`immediate` < `24h` < `weekly` < `longer_than_weekly` < `none`, as in R4); and universe endemicity
  (`exotic` < `sporadic` < `endemic`) [R51].
- **Universe classification [R51].** Both passes code the universe columns `on_priority`, `on_idsp_p`, `on_idsp_l`,
  `on_animal_schedule`, `zoonotic_ref`, `benchmark_flags`, `endemicity`, `host_stratum` and `in_scope`; the compare
  (`--table universe`) is in long format, one cell per disease_id x column, with percent agreement, nominal alpha and
  the ordinal alpha for endemicity; the author's blind sample is stratified by column, and the author workbook is
  `data_local/author/universe_author_check.xlsx`, never overwritten once filled. A cell blank in both passes (not yet
  classified) is left out of the cell count, agreement, alpha and blind sample and reported as `n_both_blank`; a cell
  blank in one pass only is a disagreement [R58]. A cell of a disease that only one pass has, left blank by that
  pass, is left out the same way and reported separately as `n_missing_key`.
- **Universe columns that are not double-compared.** `schedule_group`, `exclusion_reason` and `extractor` are
  outside the compared columns: no pass-vs-pass agreement is computed for them, and they are not part of the P1
  agreement counts. The adjudicated universe takes them from pass 1 (pass 2 for a disease only pass 2 has;
  `extractor` is `author` on a row with an author-decided cell). `in_scope`, which is compared, decides whether a
  disease is excluded; `exclusion_reason` only names its flow-diagram box.
- **Author blind check** [R15, R16, R27]. A seeded random 20% of agreed units, seed 20261206, stratified by
  dimension x side (facts; by dimension for ratings, by disease for the State matrix and by column for the universe,
  whose tables lack a side), at least one unit per stratum, plus every disagreement. By design the author codes the
  blind units from the cited pages before seeing either AI answer (the blind sheet shows only the key and pass 1's
  citation). For dimensions 1, 3, 8 and 10 the blind unit is the set of `element=value` pairs per (disease_id, side,
  dimension), compared by set equality; for the other dimensions it is the facts row.
- **What happened in the pilot [R60].** The 48 pilot author entries are the author's own judgements, entered with
  tool assistance (`decision_entry = tool_entered`). The entry session had access to the AI pass values, so blinding
  of the 20% sample cannot be independently documented. The pilot author-vs-AI agreement is therefore reported as
  author-attested, blinding not verifiable, and not as independent blinded validation (`docs/PILOT_REPORT.md`
  section 3 and limitation 1). In the full extraction the entry method is recorded in the same way, and author-vs-AI
  agreement is reported as blinded only if the blinding is documented.
- **`element_not_supported`** entered by the author counts as a disagreement with both passes [R25].
- **Reported:** pass-vs-pass percent agreement and alpha before adjudication; author-vs-final agreement and alpha on
  the blind sample (percent agreement; Krippendorff's alpha at the levels above); the number of cells changed by the
  author; the published adjudication log. If the author's decisions are entered by a tool, that is recorded.

---

## 7. Harmonised-list rule (spec 6a; [R21, R34, R35, R36, R37, R38])

Frozen here before any full rating; applied by code to the final adjudicated universe and crosswalk. Implementation:
`src/zrh/rule.py`, **committed-blob SHA-256
`af6e9b7e727a22b64f2a707fbc8f0a0d6e6fc63f9d25f9eabd10405bfdc2b1e0`**. This is the hash of the committed blob
(`git show HEAD:src/zrh/rule.py | sha256sum`), not of the working file, because `core.autocrlf` can change the
working-copy bytes. `tests/test_plan_complete.py` recomputes it the same way (outside a git checkout, from the working
file with CRLF normalised to LF, which gives the same bytes) [R54] and binds this value. The rule reads the universe
booleans as `yes`/`no` (as manual 9.1 writes them) or `true`/`false`/`1`/`0`, case-insensitive; any other value stops
the run [R55].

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
search log and the 36 official names are fixed in `docs/SEARCH_PROTOCOL.md` [R40].

**`not_located` never means `not_notified`.** It is reported in its own column and map class, with the search
record, and is never counted as a legal absence. Parliament answers and PIB releases are cross-checks, never the sole
basis of a status; where they conflict with a located State instrument, the instrument decides and the conflict is
logged.

---

## 9. Cut-off, re-check and no inferential statistics on lists

**Cut-off 2026-12-31.** The audit describes national instruments in force on that date [R7]. Extraction starts
before it; at the cut-off every source is re-fetched and re-hashed, and any change is logged and re-extracted.
Changes after the cut-off are noted only in the discussion.

**No inferential statistics on lists.** The lists are a census of rules, not a sample. [R42] The no-p-values rule
covers list overlap and coverage (P2, A1, A5): no p-values or confidence intervals are computed on them. Uncertainty is
reported only as extraction reliability (section 6). The A2 share is a "structural permutation share, not a sampling
inference", and the A4 weight draws describe sensitivity to weights, not sampling error.

---

## 10. Methods frame, display items and data release (spec 7)

**Methods frame [R54].** Document analysis follows the READ approach (Dalglish SL, Khalid H, McMahon SA. Document
analysis in health policy research: the READ approach. Health Policy Plan 2021;35(10):1424-1431;
doi:10.1093/heapol/czaa064; PMID 33175972; year as PubMed dates the issue, 16 Feb 2021, checked 6 Dec 2026; first
published online in November 2020). The grey-literature search is reported in the style of Godin et al.
(Godin K, Stapleton J, Kirkpatrick SI, Hanning RM, Leatherdale ST. Applying systematic review search methods to the
grey literature: a case study examining guidelines for school-based breakfast programs in Canada. Syst Rev
2015;4:138; doi:10.1186/s13643-015-0125-0; PMID 26494010), with a source flow diagram.

**Display items.**
- Fig 1: source and disease flow (P1).
- Fig 2: crosswalk heat map, diseases x dimensions, both sides (P3).
- Fig 3: benchmark overlap and silo comparison India / EU / US (A1, A2).
- Fig 4: State tracer map (P4).
- Table 1: the proposed harmonised list (section 7), with overrides labelled.
- Supplement: full crosswalk, case-definition element table (A3), State matrix, sensitivity results (S1-S6),
  reliability.

**Data release.** Released at submission: crosswalk, facts and ratings with quotes and page numbers, universe table,
State matrix and search log, adjudication log, source register with hashes (no copyrighted full texts). Every number
in the manuscript is produced by script from these outputs.

---

## 11. Deviations policy

After the freeze, every change to this plan, the coding manual, the search protocol or `src/zrh/rule.py` is entered in
`docs/DEVIATIONS.md` before the analysis it affects is reported, with its date, what changed, whether any results had
been seen, and why. Re-codes of `stronger_rank_unavailable` cells that change a rating (section 4), changes found at
the cut-off re-check (section 9) and the dimension-level benchmark-conformity addendum (A1) are also entered there. A
change to `src/zrh/rule.py` changes its hash, and `tests/test_plan_complete.py` then fails until the plan carries the
new hash; the matching deviation entry is required by this policy but is not checked by that test [R54].

---

## 12. Pilot-hold items (all settled)

Items O1-O5 of the draft were settled by controller rulings R41-R46 (sections 5 and 9).

- **O6. Pilot-hold confirmations: confirmed.** Manual v1 is commit 9881406. Confirmed by the author on 6 Dec 2026,
  each without change to its substance:
  - R24(i): an enabling-only Act (Epidemic Diseases Act 1897) is NOT a national legal basis (manual 6.2).
  - R24(ii): the endemicity two-leg rule and thresholds of manual 9.4 (section 2.2), kept as drafted. Animal leg:
    if WAHIS gives a status for India in the window, WAHIS alone decides (endemic = present in the latest six-monthly
    report and in at least one other six-monthly report in the preceding 5 years; sporadic = any other WAHIS
    presence or immediate notification in the window); otherwise peer-reviewed reports of locally acquired animal
    cases decide. Human leg: peer-reviewed or official reports of locally acquired human cases. On the report-based
    paths, endemic = reports in at least 3 calendar years of the window 2016-2026 and sporadic = 1-2 years. Exotic =
    no locally acquired case in the window; the disease takes the higher leg.
  - R41: A4 rank-order-centroid dimension order kept as drafted (section 5, A4).
  - S6 kept (leishmaniosis + kala-azar; bovine TB + human TB merge sensitivity) [R29].
  - Manual v1 rule M1 (generic provisions apply only through their own instrument's list; side unlocated, not
    absent) confirmed (manual 2.3).
  - R60: the pilot author entries are author-attested, tool-entered, blinding not verifiable (section 6).

---

## Rulings appendix

Every controller ruling this plan cites, with its decision in one line. Rulings are recorded in the study's build log
(umbrella repository, `.superpowers/sdd/2026-12-06-study12-phase1-sources-to-registration/progress.md`).

| Ruling | Decision |
|---|---|
| R7 | Benchmarks are the texts in force at the cut-off 2026-12-31 (IHR consolidated with amendments; WOAH online edition re-checked at the cut-off). |
| R8 | The 2009 Act is cited from the Gazette copy where both copies have text. |
| R12 | List membership is never taken from the synonym table; a name given only as an example of a slot is not a listing. |
| R13 | Merge and keep-apart decisions are fixed in the manual (8.3) with a sensitivity note; S3 and S6 apply them. |
| R15 | Blind-sample strata: (dimension, side) for facts; dimension for ratings; disease for the State matrix. |
| R16 | The blind sheet shows the key and citation only, never a value, quote or rationale. |
| R19 | Facts carry an `element` column: one row and one quote per disease x side x dimension x element. |
| R21 | Timeframe order immediate < 24h < weekly < longer_than_weekly < none. |
| R22 | S6 (merge of keep-apart pairs) is accepted into the analysis plan. |
| R24 | (i) An enabling-only Act (Epidemic Diseases Act 1897) is not a national legal basis; (ii) the endemicity two-leg rule and thresholds of manual 9.4, kept as drafted (WAHIS alone decides the animal leg when it gives a status: endemic = present in the latest six-monthly report and one other in the preceding 5 years; on the report-based paths endemic = reports in >=3 calendar years of 2016-2026, sporadic = 1-2 years; exotic = none; section 12). Both confirmed by the author on 6 Dec 2026. |
| R25 | The author may enter `element_not_supported`; it counts as disagreement with both passes. |
| R27 | For dimensions 1, 3, 8 and 10 the author's blind unit is the set of element=value pairs per disease x side x dimension (set equality); pass-vs-pass stays row-level. |
| R28 | Rank is fixed per dimension: every element is read from the strongest rank holding a provision for that dimension. |
| R29 | S6 is labelled as proposed by the builder and accepted by R22; confirmed by the author on 6 Dec 2026. |
| R30 | Dimension 10 is exempt from G1. |
| R32 | Cells coded from a weaker rank because the stronger source is not yet available carry `stronger_rank_unavailable` and are re-coded when it arrives. |
| R33 | The pilot runs on the sources available as text; the rest count as not available; the full extraction reruns after the downloads. |
| R34 | Harmonised-list rule details: R3 needs exotic plus WOAH; benchmark human lists = IHR, EU 2018/945, US NNDSS; R4 timeframe only for R1 rows; precedence R3 > R2 > R1 > no_change. |
| R35 | An in-scope disease with no listing row counts as none on both sides; the listing table is built from the universe on_* columns. |
| R36 | Unknown endemicity or host-stratum values stop the rule (fail loud). |
| R37 | Pre-freeze hardening of rule.py (strict tokens, duplicate ids, missing booleans). |
| R38 | Listing rows are validated only where read (R1 rows). |
| R40 | The State layer uses the 36 current official State/UT names as a fixed list in SEARCH_PROTOCOL.md. |
| R41 | A4 priority-rank weights = rank-order-centroid over D1 > D9 > D4 > D7 > D6 > D5 > D3 > D8 > D2 > D10; order confirmed by the author on 6 Dec 2026. |
| R42 | The A2 share is labelled "structural permutation share, not a sampling inference"; the no-p-values rule covers P2, A1 and A5. |
| R43 | A2 follows study 04's silo method: instrument nodes, Jaccard edge weights, weighted Q of the sector partition. |
| R44 | A3 TF-IDF: numpy implementation of TfidfVectorizer defaults with the stated tokenisation and idf. |
| R45 | EU and US overlaps are computed over the same in-scope universe as India's. |
| R46 | A4 ranks only diseases listed on at least one Indian side; D10-only diseases are reported separately; the bottom quintile is inclusive at the 20th percentile. |
| R47 | Directive 2003/99/EC Annex I belongs to the animal/food-chain sector in A2 (its US clause is replaced by R49). |
| R48 | A1 list definitions and unions; in-scope restriction; list-level conformity in A1; dimension-level conformity by a dated addendum. |
| R49 | A2 null by exact enumeration with share k/n and the full null list; random permutations only for 1,000 or more labellings; the US reports the Jaccard index. |
| R50 | Fixed table of the outputs each sensitivity analysis repeats. |
| R51 | Both passes code the universe columns; compared in long format with a blind sample and an author workbook. |
| R52 | Ordinal alpha for ratings, D4 timeframe and endemicity; every other code nominal. |
| R53 | A3: tf = raw count; cosine human vs animal per disease; TfidfVectorizer defaults except the token pattern and the pre-normalisation (document unit as amended by R57). |
| R54 | Pre-freeze minors: hashing outside git and the manual-commit check in the test; methods frame; models named; A4 per-draw quintile and RNG; study 04 commit pinned; this appendix. |
| R55 | rule.py accepts yes/no (case-insensitive) alongside true/false/1/0 for the universe booleans; anything else stops the run; the plan carries the new committed-blob hash. |
| R56 | The EU A2 network (3 nodes) is stated as near-uninformative, as for India. |
| R57 | A3 document = the full text of the pages quoted by the side's dimension 5-7 facts, each from its own dimension's governing rank, deduplicated by (source_id, pdf_page), concatenated in dimension then page order. |
| R58 | Universe cells blank in both passes are excluded from the compare statistics and blind sample and counted as n_both_blank; blank in one pass is a disagreement (cells of a disease that only one pass has, left blank by that pass, are excluded likewise and counted as n_missing_key). |
| R60 | The 48 pilot author entries are the author's own judgements, entered with tool assistance (`decision_entry = tool_entered`); the entry session had access to the AI pass values, so blinding of the 20% sample cannot be independently documented; reported as author-attested, not as independent blinded validation. Confirmed by the author on 6 Dec 2026. |
