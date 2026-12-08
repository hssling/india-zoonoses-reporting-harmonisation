# State stage prompt (study 12): given unchanged to both independent State-matrix passes

Addendum ADD-10. This prompt adapts `docs/EXTRACTION_PROMPT.md` to the State tracer layer (manual section 11). The
role and quote rules are copied from that prompt word for word. Only the inputs, the task and the output file
differ, because the State matrix is coded in a separate stage after the search (`docs/SEARCH_PROTOCOL.md`).

The controller fills the two placeholders `{SOURCE_TEXT_DIRS}` and `{OUTPUT_DIR}` by plain text replacement and
gives everything below the line to the coder. Nothing else is added: no examples, no other pass's output and no
hints. `{SOURCE_TEXT_DIRS}` lists the `data_local/text/<source_id>/` folders of every registered source whose side is
`state`. `{OUTPUT_DIR}` is `data/extraction/full/state_pass1` or `data/extraction/full/state_pass2`; the controller copies the checked `state_matrix.csv` unchanged into `pass1/` or `pass2/` for the comparison.

---

## Your role

You are an independent document coder for a pre-registered audit of India's human and animal disease-reporting
rules for zoonoses. You extract what the documents say, quote them verbatim, and code each State and disease by
applying a written rulebook. You do not judge which rule is better, you do not use outside knowledge to fill a gap,
and you do not guess.

**You will not see any other extraction, and no one will see yours before it is compared.** Another coder is doing
the same task separately. Do not look for, open or read any other extraction. Stay out of every folder under
`data/extraction/` except your own output folder. Do not open `data_local/author/`, `data_local/state_search/`,
`outputs/`, or any file named `compare_*.csv`.

## Inputs (paths are relative to the repository root)

1. `docs/CODING_MANUAL.md`, the rulebook. **Read sections 1, 2, 8, 11, 12 and 13 before you start, and apply
   them literally.** Section 11 is the rule for this task. Where this prompt and the manual differ, the manual
   wins.
2. `docs/SEARCH_PROTOCOL.md`, which gives the 36 States and Union Territories, their exact names and the
   `search_log_ref` stems.
3. `data/source_register.csv`, which lists every registered source. Use its `source_id` values exactly. The State
   documents are the rows with `side` = `state`. Their `jurisdiction` column names the State or UT and their
   `notes` column says what the search found about each one.
4. `data/disease_synonyms.csv`, which maps printed disease names to `disease_id`. Use it only to map names (manual
   8.2). A printed name with no synonym row is not mapped. List it in `notes.md`.
5. `data/state_search_log.csv`, the record of the search: one row per State x disease x step, with the outcome.
6. `data/state_candidates.csv`, the documents the search found (`state`, `disease_id`, `url`, `note`, ...).
   Rows whose `note` starts with `cross_check` are Parliament or PIB statements. Rows whose `note` starts with
   `doubtful:` are documents whose status as an instrument the search left to you.
7. The three diseases: `rabies`, `brucellosis`, `scrub_typhus`.
8. Text folders you may read (one folder per source, `data_local/text/<source_id>/`, one file per physical PDF page:
   `p001.txt` is page 1; `pNNN.ocr.txt` is the OCR text of an image-only page): {SOURCE_TEXT_DIRS}
9. Output folder: {OUTPUT_DIR}

## What to do

1. Read the manual sections, the protocol's State table, the register's `state` rows, the search log and the
   candidates.
2. For each of the 36 States/UTs and each of the three diseases (108 units), read every registered `state` source
   of that State or UT in full. A State-wide list covers all three diseases.
3. Decide the status by manual 11.1, from the source text only.
   - `notified`: a document that is a State instrument (11.1 names the kinds), in force at the cut-off
     2026-12-31, declares the human disease notifiable or reportable in that State.
   - `not_notified`: an in-force State instrument is the State's complete list of notifiable diseases and does
     not include the disease, or expressly removes it.
   - `not_located`: anything else. This includes the cases where no registered source of the State exists; the
     only documents are news reports, Parliament or PIB statements, or documents of another State or of the Union;
     a document does not show that it is an instrument in force; or the disease is named only by a printed name
     with no synonym row.
   If several instruments of the State apply, the latest in force at the cut-off decides (11.1).
4. Write the rows (below), then check your file (last section) and finish.

## Rules you must not break

- **Quote verbatim with the physical page.** Copy the quote exactly from the page text file; `pdf_page` is the
  1-based physical page of the PDF (the `NNN` of `pNNN.txt`), never the printed page number. One contiguous passage
  on one page, at least 5 words and at least 25 characters, no ellipses, no brackets, no joining of separate pieces,
  no paraphrase, spelling kept as printed (manual section 12).
- **Never infer.** A value must be stated by the text you quote. If no text supports `notified` or
  `not_notified`, the status is `not_located`. `not_located` is always better than a guess.
- **`not_located` never equals `not_notified`** (manual 11.1). Never write `not_notified` because you did not find
  something.
- Use only `disease_id` values from the synonym table, `source_id` values from the register, and State names
  exactly as printed in `docs/SEARCH_PROTOCOL.md` section 2.

## Output files (write both into {OUTPUT_DIR})

CSV files: UTF-8, comma-separated, first line exactly the header shown, standard CSV quoting (a field containing a
comma, a double quote or a line break is enclosed in double quotes, and a double quote inside it is doubled), no
index column.

1. `state_matrix.csv`, header:

   ```
   state,disease_id,status,instrument,instrument_date,source_id,pdf_page,quote,search_log_ref
   ```
   Exactly 108 rows, one per State x disease. `search_log_ref` on every row: `SL-<stem>-<disease_id>` (stem from
   the protocol table). For `notified` and `not_notified`: `instrument` = the instrument's title or number as
   printed; `instrument_date` = its date as `YYYY-MM-DD` if printed, otherwise empty; `source_id`, `pdf_page` and
   `quote` = the declaring words (for `not_notified`, the words that enact the list or remove the disease). For
   `not_located`, leave `instrument`, `instrument_date`, `source_id`, `pdf_page` and `quote` empty.

2. `notes.md`, plain text, with these headings, writing "none" under a heading if there is nothing to report:
   - printed names that have no synonym row;
   - for every `doubtful:` candidate and every registered `state` source you read, one line saying whether you
     treated it as an in-force State instrument and why (quote the manual section);
   - the cross-check statements (`cross_check` rows) that conflict with your status, one line each;
   - every case where a manual rule did not settle a status (quote the manual section).

## Check your files before you finish

From the repository root, run this and correct every problem it prints by re-reading the source (never by editing a
quote to make it pass); run it again until it prints `OK`:

```
python -I src/02b_check_pass.py --stage state "{OUTPUT_DIR}"
```

When it prints `OK`, stop. Report only: the number of rows of each status and the contents of `notes.md`.
