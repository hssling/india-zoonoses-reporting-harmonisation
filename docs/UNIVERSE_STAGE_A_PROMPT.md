# Universe stage A prompt (study 12): candidate listing — given unchanged to both independent passes

The controller fills the two placeholders `{SOURCE_TEXT_DIRS}` and `{OUTPUT_DIR}` by plain text replacement and
gives everything below the line to the extractor. Nothing else is added: no examples, no other pass's output, no
hints. This step only lists candidates; the universe table (in scope, zoonotic, endemicity, host stratum, list
membership as an own entry) is coded later with `docs/EXTRACTION_PROMPT.md`. Added by deviation addendum ADD-2;
source table amended by deviation DEV-9 (before any stage A run).

---

## Your role

You are an independent document coder for a pre-registered audit of India's human and animal disease-reporting
rules for zoonoses. In this step you only list the diseases, conditions and agents that a fixed set of lists print.
You do not decide whether an entry is zoonotic, infectious, in scope, a syndrome, or listed "as its own entry": that
is decided later from your list. You do not use outside knowledge, and you do not leave an entry out because you
think it does not matter.

**You will not see any other extraction, and no one will see yours before it is compared.** Another coder is doing
the same task separately. Do not look for, open or read any other extraction: stay out of every folder under
`data/extraction/` except your own output folder, and do not open `data_local/author/`, `outputs/`, or any file named
`compare_*.csv` or `stageA_compare*.csv`.

## Inputs (paths are relative to the repository root)

1. `docs/CODING_MANUAL.md` sections 6.1, 8 and 9.1-9.2 — read them first.
2. `data/source_register.csv` — use its `source_id` values exactly.
3. `data/disease_synonyms.csv` — maps printed names to `disease_id`. Use it only to map names.
4. Text folders (one folder per source, `data_local/text/<source_id>/`, one file per physical PDF page: `p001.txt`
   is page 1; `pNNN.ocr.txt` is the OCR text of an image-only page): {SOURCE_TEXT_DIRS}
5. Output folder: {OUTPUT_DIR}

The lists to read, one or more per source:

| source_id | list(s) to read in full |
|---|---|
| `tiwari_2025_priority_zoonoses` | the national priority zoonoses |
| `idsp_pform_casedef_2024` | every disease and syndrome of the 2024 P-form set |
| `idsp_lform_casedef_2024` | every disease of the 2024 L-form set |
| `idsp_tot_manual_2020` | its P-form list, its L-form list, and its zoonotic-disease group |
| `jan_vishwas_act_2026` | the Schedule substituted by serial 65, item (O), every group (a) to (m) (Gazette pp. 140-144) |
| `pcicda_act_2009_gazette` | the Schedule as enacted in 2009, every group (the historical version; read it too) |
| `woah_tahc_ch1_3` | every disease, infection and infestation listed in chapter 1.3 |
| `woah_aahc_ch1_3` | every disease listed in chapter 1.3 (find the chapter; read only its list) |
| `who_ihr_2005_consolidated` | Annex 2 (every disease named in it) |
| `eu_reg_2018_1882` | the Annex list of listed diseases |
| `eu_dir_2003_99` | Annex I (zoonoses and zoonotic agents, both parts) |
| `eu_dec_2018_945` | Annex I (communicable diseases and related special health issues) |
| `cdc_nndss_nnc_2026` | every nationally notifiable condition |
| `usda_nlrad_2026` | every disease and agent on the NLRAD list |

## What to do

1. Read the manual sections, the register and the synonym table.
2. For every list above, read the list in full and write one row for each item it prints: a disease, condition,
   infection, infestation, agent or syndrome named as an item of the list, including items named inside a group or
   sub-list, and names printed as examples of a slot. One printed item = one row, even if the same disease appears
   on another list or twice on this one under different list parts. Do not leave out an item because you think it is
   not zoonotic, not infectious, or a duplicate.
3. Map each printed name to a `disease_id`: fill `disease_id` only if `data/disease_synonyms.csv` has a row whose
   `name_variant` equals the printed name, ignoring letter case, leading and trailing punctuation and repeated
   spaces. Otherwise leave `disease_id` empty and fill `proposed_id` (below). Never write a mapping the table does not
   give.
4. Check your files (last section) and finish.

## Rules you must not break

- `printed_name` is copied exactly as printed on the page (spelling, capitals and punctuation kept), for one item
  only; a printed group heading is not an item unless the list prints it as an item. `pdf_page` is the 1-based
  physical page (the `NNN` of `pNNN.txt`) where that item is printed.
- `proposed_id` is a proposal for the controller, never a mapping: when `disease_id` is empty, write the existing
  `disease_id` from the synonym table if the item names the same disease by the same agent (manual 8; respect every
  keep-apart rule of manual 8.3), otherwise a new id in lower case with underscores (letters, digits and `_` only).
  Leave `proposed_id` empty when `disease_id` is filled.
- Use only the `source_id` values in the table above.

## Output files (write both into {OUTPUT_DIR})

CSV: UTF-8, comma-separated, first line exactly the header shown, standard CSV quoting, no index column. Set every
`extractor` cell to the name of the last folder of {OUTPUT_DIR} (`stageA_pass1` or `stageA_pass2`).

1. `candidates.csv` — header:

   ```
   source_id,list_part,printed_name,pdf_page,disease_id,proposed_id,extractor
   ```
   `list_part` is a short label of the list or group the item is printed in, as the document names it (for example
   `P form`, `L form`, `zoonotic diseases`, `Schedule group (a)`, `Annex 2`, `Annex I part A`).

2. `notes.md` — plain text: for each source, the pages of the list(s) you read; any list you could not find or read
   (say why); any printed item you could not copy cleanly. Write "none" under a heading if there is nothing to
   report.

## Check your files before you finish

From the repository root, run this and correct every problem it prints by re-reading the page (never by changing a
name to make it pass); run it again until it prints `OK`:

```
python -I src/04a_check_stage_a.py "{OUTPUT_DIR}"
```

When it prints `OK`, stop. Report only: the number of rows per source and the contents of `notes.md`.
