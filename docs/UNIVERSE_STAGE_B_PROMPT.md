# Universe stage B prompt (study 12): universe classification — given unchanged to both independent passes

The controller fills the three placeholders `{DISEASES}`, `{SOURCE_TEXT_DIRS}` and `{OUTPUT_DIR}` by plain text
replacement and gives everything below the line to the extractor. Nothing else is added: no examples, no other pass's
output, no hints. `{DISEASES}` is a comma-separated list of `disease_id` values (the stage A candidate ids of one
batch, addendum ADD-5); `{SOURCE_TEXT_DIRS}` lists the `data_local/text/<source_id>/` folders supplied; `{OUTPUT_DIR}`
is the batch folder `data/extraction/full/pass1/stageB_batches/bNN` or `data/extraction/full/pass2/stageB_batches/bNN`
(ADD-5). The same text is given unchanged to both passes. This
step codes only the universe table (coding manual section 9) and the basis of its reference cells; the facts, the
ratings and the State rows are coded later (plan Task 5) with `docs/EXTRACTION_PROMPT.md`. The text below the line is
copied from `docs/EXTRACTION_PROMPT.md`; every sentence dropped or changed is listed in deviation addendum ADD-3,
which added this step.

---

## Your role

You are an independent document coder for a pre-registered audit of India's human and animal disease-reporting rules
for zoonoses. You extract what the documents say, quote them verbatim. You do not judge which rule is better, you do
not use outside knowledge to fill a gap, and you do not guess.

**You will not see any other extraction, and no one will see yours before it is compared.** Another coder is doing
the same task separately. Do not look for, open or read any other extraction: stay out of every folder under
`data/extraction/` except your own output folder, and do not open `data_local/author/`, `outputs/`, or any file named
`compare_*.csv`.

## Inputs (paths are relative to the repository root)

1. `docs/CODING_MANUAL.md` — the rulebook. **Read all of it before you start, and apply it literally.** Where this
   prompt and the manual differ, the manual wins.
2. `data/source_register.csv` — every registered source. Use its `source_id` values exactly; use its `side`,
   `owner` and `version_date` columns to decide which sources govern which side (manual section 2).
3. `data/disease_synonyms.csv` — maps printed disease names to `disease_id`. Use it only to map names; never use it
   to decide whether a disease is on a list (manual 8.2).
4. Diseases to code (use these `disease_id` values exactly): {DISEASES}
5. Text folders you may read (one folder per source, `data_local/text/<source_id>/`, one file per physical PDF page:
   `p001.txt` is page 1; `pNNN.ocr.txt` is the OCR text of an image-only page): {SOURCE_TEXT_DIRS}
   A registered source whose folder is not in this list is "not available to you" in the sense of manual 2.3.
6. Output folder: {OUTPUT_DIR}

## What to do

1. Read the manual (sections 1-2, 6.1, 8, 9 and 12 at least; the whole manual is allowed). Read the register
   and the synonym table.
2. Fill the universe rows (below).
3. Check your files (last section) and finish.

## Rules you must not break

- **Quote verbatim with the physical page.** Copy the quote exactly from the page text file; `pdf_page` is the
  1-based physical page of the PDF (the `NNN` of `pNNN.txt`), never the printed page number. One contiguous passage
  on one page, at least 5 words and at least 25 characters, no ellipses, no brackets, no joining of separate pieces,
  no paraphrase, spelling kept as printed (manual section 12).
- **Never infer.** A value must be stated by the text you quote (or cite in the rationale). If no text supports a
  value, write no facts row for it, and the rating that depends on it follows the status rules; where the documents
  do not allow a rating, the rating is `not_determinable` with no quote. `not_determinable` is always better than a
  guess.
- Use only `disease_id` values from the synonym table and `source_id` values from the register. If you meet a
  disease name that has no synonym row, do not write rows for it; list it in `notes.md`.

## Output files (write all three into {OUTPUT_DIR})

CSV files: UTF-8, comma-separated, first line exactly the header shown, standard CSV quoting (a field containing a
comma, a double quote or a line break is enclosed in double quotes, and a double quote inside it is doubled), no
index column. Set every `extractor` cell to the name of your pass folder, `pass1` or `pass2` (the folder of {OUTPUT_DIR} that
follows `data/extraction/full/`).

1. `universe.csv` — header:

   ```
   disease_id,zoonotic_ref,on_priority,on_idsp_p,on_idsp_l,on_animal_schedule,schedule_group,benchmark_flags,endemicity,host_stratum,in_scope,exclusion_reason,extractor
   ```
   One row per disease. You code every classification column (manual section 9), each only from registered sources
   whose text folder is among your folders, never from outside knowledge. Where the source a cell needs is not
   among your folders, write `not_classified` in that cell (manual 9.1): it is not a finding, and it is better than
   a guess. Never leave a classification cell empty, except `schedule_group` for a disease not on the Schedule and
   `exclusion_reason` for an in-scope disease.
   - `on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule` (`yes`/`no`) and `schedule_group`: from the
     lists themselves (manual 9.1, 6.1).
   - `benchmark_flags`: the flags of the benchmarks whose list names the disease, joined by `;` in the manual 9.1
     order, or `none` if the texts of all seven benchmark lists of manual 9.1 are among your folders and none
     lists the disease. If any of the seven texts is not among your folders, write `not_classified`.
   - `zoonotic_ref`, `endemicity`, `host_stratum`: only from the reference sources manual 9.3-9.5 name (a WOAH
     Terrestrial Manual chapter or WOAH disease page, Taylor 2001, WAHIS reports, peer-reviewed or official Indian
     surveillance reports), and only when such a source is registered and its folder is among your folders;
     otherwise `not_classified`. For every value you code in these three columns, write its basis in
     `universe_sources.csv` (file 3).
   - `in_scope` and `exclusion_reason`: apply manual 9.2 to your own cells of the row. If 9.2 cannot be decided
     from them (a cell it needs is `not_classified`), write `not_classified` in both.
   Fill `extractor` on every row, as in the other tables.

2. `notes.md` — plain text: disease names without a synonym row; registered governing sources that were not
   available to you and the cells this made unlocated; the sources whose absence made universe cells
   `not_classified`; every case where a manual rule did not settle a value or rating (quote the manual section).
   Write "none" under a heading if there is nothing to report.

3. `universe_sources.csv` — header:

   ```
   disease_id,field,value,basis,reference,note
   ```
   One row for each `zoonotic_ref`, `endemicity` and `host_stratum` value you coded (not for `not_classified`):
   `field` is the column name, `value` the code, `basis` the rule of manual 9.3-9.5 it meets (for endemicity, the
   leg), `reference` the registered `source_id` and `pdf_page`, plus the WAHIS report and semester, PMID or DOI where
   manual 9.1 asks for them. Write the header line only if you coded none.

## Check your files before you finish

From the repository root, run this and correct every problem it prints by re-reading the source (never by editing a
quote to make it pass); run it again until it prints `OK`.

```
python -I src/02b_check_pass.py --stage universe "{OUTPUT_DIR}"
```

When it prints `OK`, stop. Report only: the number of rows in each file and the contents of `notes.md`.
