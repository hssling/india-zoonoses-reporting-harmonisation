# Pilot report: coding manual v0 on three tracer diseases (study 12)

Date: 6 December 2026. Author: Siddalingaiah H S (single author). This report is required by the analysis plan and
by manual section 15. It records what the pilot showed about the instrument (the coding manual, the extraction
prompt and the checks) and every change made to the manual as a result, giving manual v1 (pilot-revised,
2026-12-06). The pilot tests the instrument only. Its codes are not study results: the full extraction is rerun
from manual v1 after the outstanding source downloads arrive. Corrections and disclosures added at the freeze
(6 December 2026, before the analysis plan was frozen) are marked "(freeze note)"; no pilot figure changed.
Corrections made after the final review of Phase 1 (6 December 2026, after the v0.1.0 release, before any Phase 2
cell was coded) are marked "(correction note, v0.1.1)": one pilot figure changed (the facts nominal alpha, section
2), and the new checks flag pilot rows for author re-adjudication (section 4); no pilot row was changed.
The author's rulings of 6 December 2026, received after that correction, are marked "(close-out note)": jointly
issued instruments govern both sides at their rank (DEV-8), so the six animal-side rabies facts citing `napre_2021`
are no longer flagged; the D8 clarification DEV-5 is confirmed; and six adjudicated ratings are out for author
re-check (pending; section 4). No pilot row, rating or figure changed.
(re-check note, 6 Dec 2026) The author's re-check came back the same day: all six ratings kept, rationales restated
by the author, entered directly by the author and applied with `adjudication` = `author_recheck`; the I7 check flagged two of them
for form, which were then restated (format-only edits, R71) and cleared; and the IHIP source is resolved (section 4, item 5). No agreement statistic changed.

## 1. Scope

- **Diseases:** rabies, brucellosis, scrub typhus (the State tracer diseases; manual section 11).
- **Instrument:** coding manual v0 (commit cfbecbf) and `docs/EXTRACTION_PROMPT.md`.
- **Extraction:** two AI passes, run separately from the same manual and prompt, blind to each other: pass 1
  `claude-opus-5-5`, pass 2 `claude-sonnet-5-5`. Each pass wrote facts, ratings, universe and State-matrix tables
  (`data/extraction/pilot/pass1/`, `pass2/`, with each pass's `notes.md`).
- **Sources:** the 14 registered sources available as page text at the time; registered sources awaiting download
  count as "not available" (manual 2.3; section 7 below).
- **Rows:** facts 56 (pass 1) and 59 (pass 2); ratings 30 per pass (3 diseases x 10 dimensions); universe 3 rows
  per pass; State matrix header only in both passes (no State instruments are registered yet, so it was not
  compared).
- **Author steps:** check of the seeded 20% "blind sample" of agreed units (blinding not verifiable, section 3) and
  adjudication of every disagreement, in the author workbooks (not committed: `data_local/` is git-ignored), read by
  `src/03_author_agreement.py`.

## 2. Pass 1 versus pass 2 (before adjudication)

From `outputs/reliability_{facts,ratings,universe}.json` (`src/02_compare_passes.py --pilot`). Facts and ratings are
compared row by row; universe in long format, one cell per disease x classification column [R51]. Universe cells
blank in both passes are left out and counted as `n_both_blank` [R58].

| Table | Cells | Agreed | Percent agreement | Alpha, nominal | Alpha, ordinal [R52] | Blank in both passes |
|---|---|---|---|---|---|---|
| facts | 61 | 47 | 0.770 | **0.761** (v0.1.0 reported 0.865; see the correction note) | timeframe (dimension 4): 1.000 on 4 cells | n/a |
| ratings | 30 | 26 | 0.867 | 0.817 | 0.977 on 22 cells (aligned / partly / not aligned) | n/a |
| universe | 9 | 9 | 1.000 | 1.000 | endemicity: not computable (0 cells coded) | 18 |

(correction note, v0.1.1, 6 December 2026) **The facts nominal alpha was overstated in v0.1.0.** Seven of the 14
facts disagreements are cells coded in one pass only (a key the other pass lacks). Plan section 6 and R58 count such
a cell as a disagreement, and percent agreement did, but the v0.1.0 code passed the blank side to Krippendorff's
alpha as a missing value, so alpha dropped those seven units and was computed on 54 pairable units, not the 61 cells
shown beside it (which is why it exceeded the percent agreement). With the blank side coded as an explicit category
(`<absent>`, off every ordinal scale), alpha is 0.761 on all 61 cells. `outputs/reliability_*.json` now also report
`n_pairable` and `n_one_side_absent`:

| Table | Alpha, nominal: v0.1.0 | Alpha, nominal: v0.1.1 | n_pairable | n_one_side_absent | Other figures |
|---|---|---|---|---|---|
| facts | 0.865 (54 units) | 0.761 (61 cells) | 54 | 7 | unchanged |
| ratings | 0.817 | 0.817 | 30 | 0 | unchanged |
| universe | 1.000 | 1.000 | 9 | 0 | unchanged |

The ordinal alphas are unchanged (they use cells with both values on the scale, as before). The author-versus-AI
figures of section 3 are unchanged (no blind unit is blank on either side; each summary now reports `n_pairable` =
`n_cells` and `n_one_side_absent` = 0). The fix is a code correction against the frozen plan, not a plan change; it
is logged as `docs/DEVIATIONS.md` DEV-1 (ruling R64). The v0.1.0 release copy of this report is not edited.

All 14 facts disagreements are on the human side; the 18 animal-side facts rows agreed. By disease: facts 5
disagreements for brucellosis, 5 for rabies, 4 for scrub typhus; ratings 3 for brucellosis, 1 for rabies, 0 for
scrub typhus. The universe agreement covers only the three list-membership columns that could be coded from the
available sources (section 7); it says nothing about the 18 uncoded cells.

`outputs/reliability_facts.json` was regenerated for this report with the current `02_compare_passes.py` (run on a
copy of the inputs; `compare_facts.csv` came out byte-identical): the earlier file predated the ordinal
timeframe alpha added under R52 and lacked those two fields. The other two files were unchanged on regeneration.

(freeze note) The universe schema gained an `extractor` column at the freeze (manual 9.1), so the three pilot
universe files were given it: `pass1` and `pass2` in the pass files, and `pass1` in the adjudicated file (every
universe cell agreed). No coded value changed. `outputs/reliability_universe.json` was regenerated with the current
`02_compare_passes.py` and differs only by the new field `n_missing_key` = 0 (cells of a disease that only one pass
has, left blank by that pass; they are now counted there and no longer as `n_both_blank`); `compare_universe.csv`,
the adjudicated universe values and `outputs/author_agreement_universe.json` came out unchanged.

## 3. Author versus AI on the blind sample

**Disclosure of how the author entries were made [R60].** The author states that the 48 workbook entries (31 facts,
14 ratings, 3 universe) are the author's own judgements and decisions, entered with tool assistance; every entry is recorded
as `decision_entry = tool_entered`. The entry session had access to the AI pass values, so blinding of the 20%
blind sample to the AI values cannot be documented. The author-vs-AI agreement below is therefore reported as
author-attested, blinding not verifiable; it is not presented as independent blinded validation of the AI passes.
The workbook entry record (`data_local/author/REVIEW_RECORD.md`) states the same caveat and is kept unchanged.

From `outputs/author_agreement_{facts,ratings,universe}.json` (`src/03_author_agreement.py --pilot`). Same statistics
and level rules as the pass compare [R52]; facts dimensions 1, 3, 8 and 10 are set units compared by set equality
[R27]; `element_not_supported` counts as a disagreement with both passes [R25] in percent agreement and nominal alpha
(freeze note: it is not a value on an ordinal scale, so a dimension-4 timeframe unit with that entry is left out of
the ordinal alpha, as in the pass compare; no blind entry was `element_not_supported`, so no figure here is
affected). Blind units are agreed cells, so the pass 1 and pass 2 values (after normalisation) are identical on every
unit and both comparisons give the same figures; they equal author-versus-final agreement for these units.

| Table | Blind units | Author vs pass 1: percent agreement, alpha nominal | Author vs pass 2 | Ordinal alpha [R52] | `element_not_supported` |
|---|---|---|---|---|---|
| facts | 17 | 1.000, 1.000 | 1.000, 1.000 | timeframe: 1.000 on 2 units | 0 |
| ratings | 10 | 1.000, 1.000 | 1.000, 1.000 | 1.000 on 8 units | 0 |
| universe | 3 | 1.000, 1.000 | 1.000, 1.000 | endemicity: no units | 0 |

The author's blind entries agreed with the AI value on every one of the 30 blind units. Given the disclosure above,
this figure is weak evidence about extraction validity and is not used as such.

## 4. Adjudication of the disagreements

Every disagreement went to the author (`data/extraction/pilot/adjudicated/{facts,ratings,universe}.csv`; column
`adjudication` = `agreed` | `author`; manual 13.4, pilot change M9).

| Table | Disagreements | Author chose pass 1 | Author chose pass 2 | `element_not_supported` | Other value |
|---|---|---|---|---|---|
| facts | 14 | 6 | 3 | 5 | 0 |
| ratings | 4 | 3 | 1 | 0 | 0 |
| universe | 0 | 0 | 0 | 0 | 0 |

The five `element_not_supported` decisions are the brucellosis human-side facts of theme T1. In the adjudicated
facts table each keeps the value `element_not_supported`, extractor `author`, and the citation of the pass 2 value
it replaced (`idsp_tot_manual_2020` pp38, 53, 82), so the withheld text stays traceable; such a row is not a fact
and analyses treat the element as having no row (manual 13.4). The adjudicated tables pass schema validation, and
all 61 adjudicated facts quotes pass the quote check. Adjudicated ratings: 10 not aligned, 8 not determinable,
8 partly aligned, 4 aligned.

(freeze note) Agreed ratings keep pass 1's row, rationale included; their rationales were not re-derived from the
adjudicated facts. Two agreed rows therefore carry a pass 1 rationale that the adjudicated facts contradict:
scrub typhus dimension 6 lists the human clinical codes `respiratory` and `visceral`, which the author rejected (T6;
the adjudicated fact has `other_sign` instead), and rabies dimension 8 gives the human unit as `individual_case`
only, while the adjudicated fact is `aggregate_count+individual_case+outbreak` (T5). Neither rating depends on the
difference (scrub typhus D6 is `not_determinable` because the human epi_link is unlocated; rabies D8 still shares
the unit `individual_case`), and neither rating was changed.

(correction note, v0.1.1) **Rows flagged for author re-adjudication.** Checks added after the final review of
Phase 1 were run on the adjudicated pilot tables by `src/03_author_agreement.py --pilot` (listed under `flags` in
`outputs/author_agreement_{facts,ratings}.json`). A full run stops on any of them; on the pilot they are only
reported, because some of these rows are author adjudications and no author decision is made for the author
(ruling R65). No pilot row was changed. Row numbers are lines of the adjudicated CSV (header = line 1).

1. *Fact from a source that does not govern the row's side (DEV-6; final review I3):* six agreed animal-side rabies
   facts cite `napre_2021`, which manual 2.2 lists only as a human-side rank-3 source (register side `human`). Both
   passes used it for the animal side under the manual 2.1 joint-instrument exception (pass 2 notes), but manual 2.2
   gives no animal-side rank for it, so rule 2.4 A cannot be applied and the case is unsettled until the author rules
   whether, and at what rank, jointly issued programme documents govern the other side.

   | Line | Dimension, element | Value | Source |
   |---|---|---|---|
   | 27 | 5 tier | `confirmed+probable+suspected` | `napre_2021` p91 |
   | 28 | 6 clinical | `constitutional+neurological+other_sign` | `napre_2021` p91 |
   | 29 | 6 epi_link | `infected_animal_or_herd` | `napre_2021` p91 |
   | 30 | 7 specimen | `tissue` | `napre_2021` p85 |
   | 31 | 7 test | `antigen_detection` | `napre_2021` p85 |
   | 33 | 9 | `mandatory` | `napre_2021` p87 |

   The adjudicated rabies ratings that rest on these facts are D5 `aligned` (author decision, line 17), D6
   `partly_aligned` (line 18), D7 `partly_aligned` (line 19) and D9 `aligned` (line 21): if the author rules that
   NAPRE does not govern the animal side, or governs it at a rank below another animal source, the animal side of
   these dimensions must be re-derived and the ratings may change.

   (close-out note) **Ruled by the author on 6 Dec 2026:** a jointly issued instrument (manual 2.1) governs BOTH
   sides at its rank, so `napre_2021` (NCDC with DAHD) is a rank-3 governing source of the animal side as well
   (DEVIATIONS DEV-8; manual 2.1, 2.2 and `zrh.governing` updated). The six rows above are no longer flagged: on the
   rerun, `governing_source` in `outputs/author_agreement_facts.json` is empty and the pass self-checks no longer
   report them. Their values are unchanged. Because NAPRE now sits at a known rank, the four dependent ratings (D5,
   D6, D7, D9) go to the author for a re-check at that rank (rule 2.4 A: is there a provision at a stronger
   animal-side rank, such as the rank-1 Act?); see item 4.
2. *Rating whose rationale does not state the adjudicated facts (DEV-7 (b); final review I7):* the two rows the freeze
   note above discloses, now caught by code (`outputs/author_agreement_ratings.json`, three items):
   scrub typhus D6 (ratings line 28): the rationale gives the human clinical codes `respiratory` and `visceral`,
   which are not adjudicated facts, and omits the adjudicated `other_sign`; rabies D8 (ratings line 20): the
   rationale omits the adjudicated human units `aggregate_count` and `outbreak`. (close-out note) The author decided
   on 6 Dec 2026 to re-adjudicate both ratings; they are in the re-check of item 4. (re-check note) Outcome in item 5: both flags were for the form of the note and are cleared.
3. *OCR-only quotes awaiting confirmation (DEV-7 (a); final review I5):* none. All 61 adjudicated facts quotes, and
   every quote of both passes, matched the native text layer (`ok`); no `ok_ocr` quote exists, so none is marked
   confirmed and none is pending.
4. (close-out note) *Ratings out for author re-check (returned 6 Dec 2026; item 5).* By the author's decision of 6 Dec 2026,
   six adjudicated ratings were written to a NEW workbook, `data_local/author/recheck_author_check.xlsx` (sheet
   `recheck`, 6 rows; `src/03b_recheck_workbook.py`; the three author check workbooks were not opened or changed).
   Each row gives the adjudicated rating and rationale, both passes' rationales, each side's adjudicated facts with
   source and page, the reason for the re-check, and blank `author_value`, `author_note` and `decision_entry`.

   | Rating | Adjudicated | Reason |
   |---|---|---|
   | scrub typhus D6 | `not_determinable` | rationale does not state the adjudicated facts (item 2) |
   | rabies D8 | `partly_aligned` | rationale does not state the adjudicated facts (item 2) |
   | rabies D5 | `aligned` (author) | rests on animal-side `napre_2021` facts, now rank 3 (item 1) |
   | rabies D6 | `partly_aligned` | as D5 |
   | rabies D7 | `partly_aligned` | as D5 |
   | rabies D9 | `aligned` | as D5 |

   The author's entries are read back with `zrh.workbook.read_recheck_workbook` (fails closed on a value that is not
   a rating); any rating that changes would be recorded, with its reason, before the Phase 2 extraction is run.
   None changed (item 5).
5. (re-check note, 6 Dec 2026) *Re-check returned and applied; IHIP source resolved.*
   - **Ratings.** The author returned `recheck_author_check.xlsx` on 6 Dec 2026. All six ratings are kept
     (scrub typhus D6 `not_determinable`; rabies D8 `partly_aligned`, D5 `aligned`, D6 `partly_aligned`, D7
     `partly_aligned`, D9 `aligned`); the author's value equals the adjudicated rating in every row. Each rationale
     is replaced by the author's `author_note`, which restates the adjudicated facts (with the page citations), and
     `adjudication` is `author_recheck`. The workbook's `decision_entry` cells are blank: the author states that
     they entered the values themselves, so the entry provenance is `author_direct`, supplied by
     `src/03_author_agreement.py --pilot --recheck` (constants `RECHECK_PROVENANCE`, `RECHECK_ENTERED` =
     2026-12-06), recorded under `recheck` in `outputs/author_agreement_ratings.json`, and never written to the
     author's file. This differs from the other tables' `tool_entered` provenance (R60) in that no tool session
     was involved in the entry. Run the ratings step with `--recheck`, or the re-check is not applied.
   - **I7 outcome.** The check was re-run on the adjudicated ratings with the author's rationales. Two flags
     remained, for the form of the note, not its facts: scrub typhus D6 (`rationale_not_parseable`: the note's second
     item was `epi_link=unlocated`, not `A=...`) and rabies D8 (`rationale_code_not_in_facts`: the human item carried
     `data_link:planned_link`, where manual 6.8/13.2 puts the link in a `link=` item). Both were then restated, rating
     and `adjudication` (`author_recheck`) unchanged, by edits kept in `data/extraction/pilot/recheck_format_edits.csv`
     and applied by `03_author_agreement.py --pilot --recheck` (listed under `recheck.format_edits` in the JSON):
     - rabies D8: format-only edit, approved by the author on 6 Dec 2026 (R71): `data_link:planned_link` moved out of
       the H item into `link=planned_link` (the checker's and manual's form); the rest of the author's note unchanged.
     - scrub typhus D6 (R71): restated by the controller under the author's instruction "make changes as appropriate"
       (6 Dec 2026), rating `not_determinable` unchanged (the animal side is still unlocated, G3): H = the adjudicated
       clinical codes with `epi_link:unlocated` (the manual's token, 2.4 A (i)), `A=unlocated; rule=G3`, the
       `idsp_pform_casedef_2024` p8 cite kept; the "IHIP set not available" reason is dropped because the 2024 P form
       is the IHIP set (R68). The `A_unlocated=` reason for the animal side is kept (manual 13.2).
     Result of the rerun: `flags.rationale_vs_facts` is empty; both flags cleared. No rating or fact changed.
   - **Agreement statistics.** Unchanged: the facts, ratings and universe agreement JSON differ only by the
     `recheck` block, the two restated rationales and the ratings flags (author vs pass 1 and pass 2 percent agreement 1.0 on all three tables;
     the re-checked ratings are not blind units).
   - **IHIP (ruling R68).** `ihip_casedef_manual` is resolved: the current IHIP case definitions are the registered
     2024 P and L form sets (`idsp_pform_casedef_2024`, `idsp_lform_casedef_2024`; coded copy dated 2024-07-24,
     R61). The author confirmed on 2026-12-06 that the 2024 version is the latest and final. Desk check of 6 Dec
     2026: no 2025/2026 revision found; the IDSP manuals page lists "P/L Form Case Definition May 2024"; the NCDC
     Nipah CD-alert of January 2026 cites "IDSP 2024". The register row keeps `fetch_method` `author` with no file
     and a note starting `RESOLVED:`, which the register runner now leaves out of the awaiting-download list. The
     dependent `stronger_rank_unavailable=ihip_casedef_manual` markers in the coded rationales and the section 7
     entry below are as coded at the pilot and are not rewritten. If NCDC issues a later set before the 2026-12-31
     cut-off, a DEVIATIONS addendum is needed.

The universe adjudication JSON gains the count `not_classified` (0: there was no universe disagreement).

## 5. Disagreement themes

All themes are human-side. Counts are disagreement rows (facts / ratings).

| Theme | Rows | What differed | Author decision | Manual change |
|---|---|---|---|---|
| T1 Generic IDSP procedures applied to brucellosis, which is only in a State-specific slot | 5 / 3 | Pass 2 applied the generic reporters, weekly cycle, units and platforms of `idsp_tot_manual_2020` (pp38, 51-53, 82) to brucellosis; pass 1 coded the side unlocated because the ToT lists name brucellosis only as an example of the State-specific slot (p41), while the 2024 P and L sets name it. Facts: brucellosis human D3 laboratory, D3 practitioner, D4, D8 platform, D8 unit. Ratings: brucellosis D3, D4, D8. | Facts `element_not_supported` (5); ratings `not_determinable` (3). The author's note: unresolved applicability, not a finding of no duty; manual 2.3 did not settle transfer of the older procedure to the newer list. | M1 |
| T2 "Suspected" tier with no definition in the source | 1 / 1 | Rabies human tier: pass 1 `confirmed+probable` (no suspected definition at rank 2); pass 2 added `suspected` from "A suspect case ..." (P form p6). Rating rabies D5: partly aligned versus aligned. | `confirmed+probable+suspected`; rating `aligned`. | M2 |
| T3 Overlapping epidemiological-link tokens | 1 / 0 | Rabies human epi_link: pass 1 `animal_contact+infected_animal_or_herd`, pass 2 `infected_animal_or_herd` (P form p6). | Pass 1: the fallback clause (exposure to a rabies-susceptible animal when the signs cannot be elicited) is a separate criterion. | M4 |
| T4 Laboratory-animal isolation coded as `animal_inoculation` | 1 / 0 | Rabies human test: pass 2 added `animal_inoculation` for "isolation ... in cell culture or laboratory animal" (L form p10). | Pass 1: one isolation criterion, first fitting class `culture`; not coded twice. | M5 |
| T5 Unit taken from named forms and generic streams | 2 / 0 | Rabies human unit: pass 1 `individual_case` (NAPRE p87), pass 2 added `aggregate_count` and `outbreak` from the reporting formats on p86. Scrub typhus human unit: pass 1 added `outbreak` from the ToT generic "Weekly reporting of outbreaks" (p38). | Union in both: `aggregate_count+individual_case+outbreak` (rabies from pass 2, scrub typhus from pass 1). | M6 |
| T6 Sign-class mapping | 1 / 0 | Scrub typhus human clinical: pass 1 mapped "multi-organ involvement like liver, lung or kidney" to `respiratory` and `visceral`; pass 2 to `other_sign` (P form p8). | Pass 2: unspecified organ involvement is `other_sign`; no sign is inferred. | M7 |
| T7 Dimension-10 human route for diseases not in IHR Annex 2 | 2 / 0 | Rabies and scrub typhus human route: pass 1 `national_route` (ToT p33), pass 2 no row because the human side is skipped for the obligation. | Pass 1: route facts are recorded even where the side is skipped. | M3 |
| T8 "IDSP portal" coded as `other_named_system` | 1 / 0 | Scrub typhus human platform: pass 1 `ihip+other_named_system+paper_or_email` (ToT p51 "IDSP portal"), pass 2 dropped the IDSP portal because IHIP replaces it. | Pass 1: both named systems occur at the same rank; none is deleted. | M8 |

Totals: facts 5 + 1 + 1 + 1 + 2 + 1 + 2 + 1 = 14; ratings 3 + 1 = 4. The rabies D8 unit row overlaps T1 in kind
(units read from forms) but involves a disease-specific source and is counted under T5 only.

(freeze note) The adjudicated rabies human D6 epi_link row (T3) keeps pass 1's quote, the footnote that defines
"exposure" as a bite or scratch. Under M4 that footnote adds no token, and `animal_contact` comes from the fallback
clause ("Whenever the history of these signs cannot be elicited ...", P form p6), which neither that row nor the
agreed D6 rating cites. The pilot tables are left as adjudicated; the full extraction is rerun from manual v1.

## 6. Quote-check failures

- Final passes, `src/02b_check_pass.py`: pass 1 OK, pass 2 OK (no validation or quote problem in any table).
  (correction note, v0.1.1) Under the checks added after the final review, the self-check now reports, for each
  pass, the six animal-side rabies facts citing `napre_2021` (section 4, item 1) and the three universe rows whose
  `on_priority`, `zoonotic_ref`, `benchmark_flags`, `endemicity`, `host_stratum` and `in_scope` cells are blank
  (the v1.0 prompt told the passes to leave cells empty when a source was unavailable; the v0.1.1 prompt asks for
  the marker `not_classified`, DEV-3). Validation and quote checks still pass; the pass files are kept as released.
  (close-out note) After the author's ruling DEV-8 the six `napre_2021` rows are no longer reported; only the three
  universe rows are.
- Facts quotes (`zrh.quotes.verify_facts`): pass 1 56/56 `ok`, pass 2 59/59 `ok`, adjudicated 61/61 `ok`; no quote
  needed the OCR text layer (`ok_ocr`: 0), so none awaits confirmation against a page image.
- Rationale `cite=` quotes (tokens a row's quote does not cover; manual 2.4 D), machine-checked for this report with
  `verify_quote`: pass 1 7/7 `ok`, pass 2 6/6 `ok`.
- **Quote-check failures: none** in the final pass files. Self-check iterations inside the extraction sessions,
  before the passes were handed back, were not logged, so any failures fixed there by the extracting pass are not
  counted here.
- **Quote length.** Quote columns hold single verbatim passages from national government instruments. Facts quote
  length: median 153 characters (pass 1) and 114 (pass 2); maximum 614 characters / 92 words (pass 1) and 750
  characters / 119 words (pass 2, scrub typhus dimension 7 test, the full laboratory-criteria list of the 2024 L-form
  entry); 11 pass-1 and 9 pass-2 rows exceed 300 characters (section 10, limitation 6). Rationale `cite=` quotes: maximum
  161 characters.

## 7. Source availability

Several cells are blank or `not_determinable` because registered sources were not yet available as text, not
because the instruments are silent. These are document-availability limitations, not negative findings.

- `epidemic_diseases_act_1897` (human, rank 1) unavailable: every human cell coded at a weaker rank carries
  `stronger_rank_unavailable=epidemic_diseases_act_1897`.
- `ihip_casedef_manual` (human, rank 2) unavailable: scrub typhus human epi_link unlocated (no epidemiological
  criterion in the 2024 P and L definitions), so scrub typhus D6 is `not_determinable`; it also keeps brucellosis
  human D3, D4 and D8 unlocated under M1. (re-check note, 6 Dec 2026) Resolved by ruling R68: the registered 2024
  P and L sets are the current IHIP case definitions (section 4, item 5); the cells above are as coded.
- WOAH Terrestrial and Aquatic Code chapter 1.3 lists unavailable: animal-side obligation applicability undetermined,
  so dimension 10 is `not_determinable` for all three diseases (the human side is skipped: none of the three is named
  in IHR Annex 2, `who_ihr_2005_consolidated` p47).
- `tiwari_2025_priority_zoonoses`, the EU benchmark texts, the WOAH lists and the reference texts of manual 9.3-9.5
  unavailable: universe `on_priority`, `zoonotic_ref`, `benchmark_flags`, `endemicity`, `host_stratum` and
  `in_scope` are blank in both passes for all three diseases (the 18 `n_both_blank` cells), so no endemicity ordinal
  alpha could be computed. (correction note, v0.1.1) The reference sources manual 9.3-9.5 need (WOAH Terrestrial
  Manual chapters or disease pages, Taylor 2001, WAHIS six-monthly reports for India, peer-reviewed or official
  surveillance reports) are still not registered; they are listed in `docs/AUTHOR_DOWNLOADS.md` under "Still
  needed". Until they are registered, the passes write `not_classified` in `zoonotic_ref`, `endemicity`,
  `host_stratum` and therefore `in_scope` (DEV-3).
- `pcicda_act_2009_gazette` unavailable: treated as the same Act as `pcicda_act_2009` (manual 2.2, R8); no animal
  cell was made unlocated by it.
- No State instruments registered: the State matrix is header-only and was not compared.

(freeze note) The author's notes describe the 1897 Act in two ways: the rabies dimension-2 note on the ratings blind
sheet refers to "The supplied consolidated Epidemic Diseases Act, 1897" (enabling powers in ss2 and 2A; rabies not
named), while the rabies dimension-2 note on the facts blind sheet says "Consolidated 1897 Act unavailable in this
archive". At pilot time it was not among the text folders. The author downloaded it after the pilot (6 Dec 2026),
with 11 other registered sources (among them the WOAH chapter 1.3 lists, `tiwari_2025_priority_zoonoses` and the EU
benchmark texts); only `ihip_casedef_manual` is still missing. The pilot coding stands as entered. The dimension-2
note reads the Act the way R24 (i) does, which the author has since confirmed (section 9).

## 8. Coding-manual changes (v0 to v1)

Each change is consistent with the author's adjudications and notes and is marked "(pilot change Mn)" in the
manual. No vocabulary changed: `src/zrh/schema.py` vocabularies are unchanged (only the helper
`check_universe_value` was added), and the manual-schema sync tests stay green (freeze note: corrected; this
sentence first said schema.py was unchanged). The extraction prompt (step 2 of "What to do") was reworded to match
M1. (freeze note) At the freeze the universe table gained an `extractor` column (manual 9.1, 13.3; section 2), and
manual 9.1 states how IHIP list membership is recorded; no coding rule changed.

| Change | Manual section | Change | Reason | Pilot rows |
|---|---|---|---|---|
| M1 | 2.3 (new paragraph), 6.4, 13.2 | A generic provision applies to a disease only through its own instrument's list(s), on which the disease must be an entry; being named on a later or different list does not carry the generic procedure over. The side is then unlocated (never absent), the rating `not_determinable` (G3), rationale item `not_transferred=<source_id> p<n>`. | Manual 2.3 did not settle whether an older instrument's generic procedures transfer to a disease named only on a newer list; the author withheld the pass 2 facts (`element_not_supported`) and rated the dimensions `not_determinable`, noting that this is not evidence of absence. The rule settles the case in the direction of the author's decision. | T1: brucellosis human D3 laboratory, D3 practitioner, D4, D8 platform, D8 unit; ratings brucellosis D3, D4, D8 |
| M2 | 6.5 | A tier label counts when the text uses it to name a class of case of this disease even without a separate definition ("A suspect case ..."); wording that tells the reader to suspect a broader group, or "a case compatible with the clinical description", adds no label. | v0 said "code the tier labels the text uses" but not whether a label without its own definition counts. The author coded rabies `confirmed+probable+suspected` and kept scrub typhus and brucellosis at `confirmed+probable` (blind facts and ratings notes). | T2: rabies human D5 tier; rating rabies D5 |
| M3 | 6.10 | `route` rows are written for every side with a located route provision, whether or not the obligation applies; for a skipped side the row is recorded for the results and ignored by D10. | v0 did not say whether a skipped side gets route rows; the author kept `national_route` for rabies and scrub typhus (ToT p33). | T7: rabies human D10 route; scrub typhus human D10 route |
| M4 | 7.1 | One criterion = one named sign, exposure, specimen or test, or one alternative; explanations of a coded criterion add nothing; a separate alternative criterion adds its own token; one test named with alternative systems is mapped once; separately named specimens or tests are each mapped. | The one-class rule did not say what one criterion is. The author coded the rabies fallback exposure as a separate `animal_contact` token, and mapped each listed specimen once (blind rabies human specimen). | T3: rabies human D6 epi_link; blind unit rabies human D7 specimen |
| M5 | 7.5 | `culture` covers isolation in any system including a laboratory animal; `animal_inoculation` only when inoculation or a bioassay is named as the test. | v0's class descriptions overlapped for "isolation ... in laboratory animal"; the author applied the first-fitting class (`culture`) and refused double coding. | T4: rabies human D7 test |
| M6 | 6.8 | Unit = union over every kept passage, including named reporting forms and formats (case form or line list = individual case; periodic summary = aggregate count; outbreak form or stream = outbreak); a generic stream applies to entries of its own instrument's list. | v0 did not say whether a named reporting format states a unit. The author took the union for rabies (NAPRE pp86-87) and scrub typhus (ToT pp38, 53). | T5: rabies human D8 unit; scrub typhus human D8 unit |
| M7 | 7.2 | Map signs as printed: an organ named without a sign is `other_sign`, never an inferred sign; a heading followed by signs is coded through the signs; "encephalopathy" and "meningitis" added to the `neurological` description. | Passes differed on "multi-organ involvement like liver, lung or kidney". The author coded `other_sign` and mapped encephalopathy (scrub typhus) and meningitis (brucellosis, blind unit) to `neurological`. | T6: scrub typhus human D6 clinical; blind unit brucellosis human D6 clinical |
| M8 | 6.8 | Every reporting system a kept passage names counts, including an older system named alongside a newer one at the same rank; "IDSP portal" = `other_named_system`. | v0 did not say whether a newer system displaces an older one in the same source. The author kept both (ToT p51 and pp81-82). | T8: scrub typhus human D8 platform |
| M9 | 13.4 | Documents the adjudicated tables (agreed rows from pass 1; author decisions with the chosen pass's citation; `adjudication` column), how `element_not_supported` rows are kept and read, that it is an entry for facts only, the reader's checks, and `decision_entry`. | v0 did not define the adjudicated output or how a withheld fact is carried; the author used `element_not_supported` for five facts. | the five T1 facts rows; all 18 disagreements |
| (header, 15) | header, 15 | Version `v1 (pilot-revised, 2026-12-06)`; change control updated. | Manual section 15. | n/a |

Not changed in substance: manual 6.2 on enabling-only Acts (R24 i), the endemicity thresholds of 9.4 (R24 ii), and
the keep-apart and S6 wording of 8.3 and 14; the author confirmed them (section 9), and the manual now records
the confirmation.

## 9. Author confirmations (plan item O6)

Pending when this report was first written; confirmed by the author on 6 Dec 2026 (freeze note), each without
change to its substance:

1. R24 (i): an enabling-only Act (the Epidemic Diseases Act, 1897) is not a national legal basis for a disease
   until a national regulation or notification under it names the disease (manual 6.2).
2. R24 (ii): the endemicity thresholds and two-leg rule (manual 9.4): endemic = locally acquired cases in at least
   3 calendar years of the window 2016-2026; sporadic = cases in 1-2 years; exotic = none; for the animal leg,
   WAHIS presence in the latest six-monthly report plus one other report within the preceding 5 years.
3. R41: the dimension order behind the A4 rank-order-centroid weights (plan section 5), kept as drafted.
4. S6: the keep-apart pairs merged in sensitivity S6 (manual 8.3 and 14; R22, R29): leishmaniosis + kala-azar, and
   bovine tuberculosis + a human tuberculosis listing.
5. M1 (manual 2.3): a generic provision applies to a disease only through its own instrument's list; otherwise the
   side is unlocated, not absent.

No confirmation changed a rule. The manual commit that records them is the one the frozen plan cites (manual 15).

(close-out note) After the freeze, on 6 Dec 2026, the author also confirmed DEV-5 without change: in the D8
same-platform test (manual 6.8), two systems coded `other_named_system` do not count as a shared platform, like
`paper_or_email`. No pilot D8 rating had that token on both sides, so no pilot rating is affected. The author's
ruling on jointly issued instruments (DEV-8) is in section 4, item 1.

## 10. Limitations

1. **Author entries are author-attested, blinding not verifiable [R60].** The 48 entries were entered with tool
   assistance in a session that had access to the AI pass values; author-vs-AI agreement (100% on 30 blind units)
   is not presented as independent blinded validation and is weak evidence about extraction validity.
2. **Small pilot.** Three diseases, 61 facts cells, 30 ratings, 9 coded universe cells and 30 blind units: alpha on
   so few units is unstable, and several ordinal alphas rest on 2-8 units.
3. **Sources not yet downloaded** (section 7) left 18 universe cells blank, dimension 10 `not_determinable` for all
   three diseases, and several human cells coded below a stronger unavailable rank. The disagreements seen may not
   cover the cases those sources will raise.
4. **All disagreements were human-side.** The animal side had a single governing statute for most cells, so the
   pilot tested the animal-side rules less.
5. **Manual changes were made after seeing the pilot codes.** They are confined to the eight disagreement themes
   and the adjudication output, follow the author's decisions, and are listed here; the full extraction is rerun
   from v1.
6. **Quote length.** No fair-dealing length limit is fixed in the protocol; the longest quotes are complete
   laboratory-criteria lists of up to 119 words from national case-definition sets. Each is one passage of a much
   longer government document, needed to verify the coded value.

## 11. Reproduction

```
python -I src/02b_check_pass.py data/extraction/pilot/pass1
python -I src/02b_check_pass.py data/extraction/pilot/pass2
python -I src/02_compare_passes.py --table facts --pilot      # also ratings, universe
python -I src/03_author_agreement.py --pilot                  # needs data_local/author/*_author_check.xlsx
python -I src/03b_recheck_workbook.py                         # writes the re-check workbook once (section 4, item 4)
python -I src/03_author_agreement.py --pilot --recheck        # applies the returned re-check (section 4, item 5)
```

`02_compare_passes.py` refuses to overwrite a filled author workbook, so after adjudication it stops at the workbook
step (its compare CSV and reliability JSON are written before that step).

(correction note, v0.1.1) Recomputed on 6 December 2026 with these four commands after the fixes of the final
review: the compare CSVs, the adjudicated tables and the author workbooks came out unchanged (the workbooks are
never written once filled); `outputs/reliability_{facts,ratings,universe}.json` changed as section 2 states, and
`outputs/author_agreement_{facts,ratings,universe}.json` gained `n_pairable` / `n_one_side_absent`, the `flags` of
section 4 and, for the universe, the `not_classified` count. On the released pilot passes the new extraction-rule
checks print `FLAGGED` lines and do not stop the run; a full run stops on them.

(close-out note) Rerun on 6 December 2026 after DEV-8 with the same commands: only
`outputs/author_agreement_facts.json` changed (its `governing_source` flag list is now empty); the compare CSVs,
the adjudicated tables, the reliability JSONs and the three author workbooks are unchanged.

(Phase 2 note, 6 December 2026) The runners now take `--run pilot|full` (`--pilot` = `--run pilot`). Two cosmetic
output rules changed: flag lists name a facts row by `csv_line` (its 1-based line in the CSV file, header = line 1)
instead of a 0-based `row`, and an adjudicated universe `schedule_group` or `exclusion_reason` holding
`not_classified` is written empty (manual 9.1). Rerun with the commands above (`--run pilot`, `--recheck` for
`03_author_agreement.py`): every pilot output came out byte-identical, because the pilot flag lists are empty and no
pilot universe cell holds `not_classified`; the author workbooks were not written (sha256 unchanged).

## 12. Animal-side text superseded (DEV-9)

(addendum, 6 December 2026) The pilot's animal-side facts for rabies and brucellosis that cite the 2009 Act (12
adjudicated rows, 6 per disease: dimension 1 `schedule`, dimension 2, dimension 3 `owner_or_public` and
`practitioner`, dimension 4 and dimension 8 `unit`, from `pcicda_act_2009` / `pcicda_act_2009_gazette`) were coded
from the 2009 Act as enacted. That text was superseded on 1 July 2026 by the Jan Vishwas (Amendment of Provisions)
Act, 2026 (8 of 2026), Schedule serial 65, which substituted the Schedule and amended the reporting sections
(S.O. 2531(E); `docs/DEVIATIONS.md` DEV-9). The pilot stands as the released test of the coding manual and its
figures are not changed; no pilot data or output is edited. Rabies and brucellosis are in scope, so the full run
recodes both from the amended Act.
