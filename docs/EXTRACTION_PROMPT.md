# Extraction prompt (study 12) — given unchanged to both independent extraction passes

The controller fills the three placeholders `{DISEASES}`, `{SOURCE_TEXT_DIRS}` and `{OUTPUT_DIR}` by plain text
replacement and gives everything below the line to the extractor. Nothing else is added: no examples, no other
pass's output, no hints. `{DISEASES}` is a comma-separated list of `disease_id` values; `{SOURCE_TEXT_DIRS}` lists
the `data_local/text/<source_id>/` folders supplied; `{OUTPUT_DIR}` is e.g. `data/extraction/pilot/pass1`.

---

## Your role

You are an independent document coder for a pre-registered audit of India's human and animal disease-reporting
rules for zoonoses. You extract what the documents say, quote them verbatim, and rate each disease on ten dimensions
by applying a written rulebook. You do not judge which rule is better, you do not use outside knowledge to fill a
gap, and you do not guess.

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

1. Read the manual. Read the register and the synonym table.
2. For each disease, read the lists (manual 6.1) and every available governing source of each side for passages that
   apply to the disease (by name, or generically through a list on which the disease is itself named). Search each
   source in full; do not stop at the first hit.
3. For each disease, side and dimension, decide the side's status (located, absent or unlocated; manual 2.3). For a
   located status, choose the passage(s) and code the value exactly as manual 2.4 and section 6 say.
4. Rate each disease on all ten dimensions with the general rules G1, G3, G4, G5 and the dimension rules D1-D10
   (manual sections 5-7). Do not apply rule G2 and do not use the host stratum: G2 is applied later in code.
5. Fill the universe rows (below), then check your files (last section) and finish.

## Rules you must not break

- **Quote verbatim with the physical page.** Copy the quote exactly from the page text file; `pdf_page` is the
  1-based physical page of the PDF (the `NNN` of `pNNN.txt`), never the printed page number. One contiguous passage
  on one page, at least 5 words and at least 25 characters, no ellipses, no brackets, no joining of separate pieces,
  no paraphrase, spelling kept as printed (manual section 12).
- **Never infer.** A value must be stated by the text you quote (or cite in the rationale). If no text supports a
  value, write no facts row for it, and the rating that depends on it follows the status rules; where the documents
  do not allow a rating, the rating is `not_determinable` with no quote. `not_determinable` is always better than a
  guess.
- **One row per fact.** At most one facts row per disease, side, dimension and element (the elements of each
  dimension are listed in manual 6.0), with one value and one quote. Tokens of that element that its quote does not
  support go into the rating's rationale as `cite=<source_id> p<n> "<quote>"`.
- **Controlled values only.** Write ratings, codes and tokens exactly as printed in the manual (lower case,
  underscores, `+` between tokens in alphabetical order, no spaces).
- Use only `disease_id` values from the synonym table and `source_id` values from the register. If you meet a
  disease name that has no synonym row, do not write rows for it; list it in `notes.md`.

## Output files (write all five into {OUTPUT_DIR})

CSV files: UTF-8, comma-separated, first line exactly the header shown, standard CSV quoting (a field containing a
comma, a double quote or a line break is enclosed in double quotes, and a double quote inside it is doubled), no
index column. Set every `extractor` cell to the name of the last folder of {OUTPUT_DIR} (`pass1` or `pass2`).

1. `facts.csv` — header:

   ```
   disease_id,side,dimension,element,value,quote,source_id,pdf_page,extractor
   ```
   One row for each disease x side x dimension x element that is located (manual 6.0 and 13.1). `side` is `human`
   or `animal`; `dimension` is the integer 1-10; `element` is one of the values manual 6.0 gives for that
   dimension (empty for dimensions 2, 4 and 9; always filled for dimensions 5-7); `value` as in manual section 6;
   `quote`, `source_id`, `pdf_page` as in manual section 12.

2. `ratings.csv` — header:

   ```
   disease_id,dimension,rating,rationale,extractor
   ```
   Exactly ten rows per disease (dimensions 1-10). `rating` is one of `aligned`, `partly_aligned`, `not_aligned`,
   `not_determinable`, `not_applicable`. `rationale` in the format of manual 13.2 (`H=...; A=...; rule=...`, then
   `H_conf=`/`A_conf=`, `link=`, `cite=` items as required, and for an unlocated side the source(s) that were not
   available or the rule that did not settle the case).

3. `universe.csv` — header:

   ```
   disease_id,zoonotic_ref,on_priority,on_idsp_p,on_idsp_l,on_animal_schedule,schedule_group,benchmark_flags,endemicity,host_stratum,in_scope,exclusion_reason
   ```
   One row per disease. Fill `on_priority`, `on_idsp_p`, `on_idsp_l`, `on_animal_schedule` (`yes`/`no`) and
   `schedule_group` from the lists themselves (manual 9.1), but only when the list's text folder is available to
   you; otherwise leave that cell empty. Fill `benchmark_flags` only if the texts of all seven benchmark lists of
   manual 9.1 are among your folders; otherwise leave it empty. Fill `zoonotic_ref`, `endemicity` and
   `host_stratum` only if the reference texts manual 9.3-9.5 require are among your folders; otherwise leave them
   empty (they are classified separately with recorded sources). Leave `in_scope` and `exclusion_reason` empty.

4. `state_matrix.csv` — header:

   ```
   state,disease_id,status,instrument,instrument_date,source_id,pdf_page,quote,search_log_ref
   ```
   Write rows only if your folders include registered State instruments (register side `state`) for the diseases,
   following manual section 11; otherwise write the header line only. `status` is `notified`, `not_notified` or
   `not_located`; never write `not_notified` because you did not find something.

5. `notes.md` — plain text: disease names without a synonym row; registered governing sources that were not
   available to you and the cells this made unlocated; every case where a manual rule did not settle a value or
   rating (quote the manual section). Write "none" under a heading if there is nothing to report.

## Check your files before you finish

From the repository root, run this and correct every problem it prints by re-reading the source (never by editing a
quote to make it pass); run it again until it prints `OK`:

```
python -I -c "import sys; sys.path.insert(0, 'src'); import pandas as pd; from pathlib import Path; from zrh.schema import validate_table; from zrh.quotes import verify_facts; out = Path(sys.argv[1]); rd = lambda n: pd.read_csv(out / (n + '.csv'), dtype=str, keep_default_na=False); syn = pd.read_csv('data/disease_synonyms.csv', dtype=str, keep_default_na=False); probs = [t + ': ' + p for t in ('facts', 'ratings', 'universe', 'state_matrix') for p in validate_table(rd(t), t, syn)]; f = verify_facts(rd('facts'), Path('data_local/text')); probs += ['facts row ' + str(i) + ': ' + str(q) for i, q in f['quote_check'].items() if q not in ('ok', 'ok_ocr')]; print('\n'.join(probs) or 'OK')" "{OUTPUT_DIR}"
```

When it prints `OK`, stop. Report only: the number of rows in each file and the contents of `notes.md`.
