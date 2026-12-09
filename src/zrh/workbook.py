"""Pass comparison and the author's workbooks.

Pilot: one workbook per table (blind check sheet + disagreement adjudication sheet [+ ocr_confirm]).
Full run (Phase 2, plan section 6, R60): two workbooks per table, released in order: `<table>_blind.xlsx` (sheet
`blind_sample` only: key, pass 1's citation, author columns) and, only after it is returned,
`<table>_disagreements.xlsx` (sheets `disagreements` and, for facts, `ocr_confirm`). Each is written once.
"""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

from zrh.quotes import normalise
from zrh.reliability import blind_sample
from zrh.schema import (ELEMENT_NOT_SUPPORTED, FACT_ELEMENTS, NOT_CLASSIFIED, RATINGS, STATE_STATUS, check_fact_value,
                        check_universe_value)
from zrh.xlsafe import guard_author_file, safe_frame

# Comparison key and compared field per table. The universe table is compared in long format, one cell per
# disease_id x classification column (ruling R51).
TABLE_KEYS = {"facts": (["disease_id", "side", "dimension", "element"], "value"),
              "ratings": (["disease_id", "dimension"], "rating"),
              "state_matrix": (["state", "disease_id"], "status"),
              "universe": (["disease_id", "column"], "value")}
# Universe columns both passes code and the compare covers (R51).
UNIVERSE_COMPARED = ["on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "zoonotic_ref",
                     "benchmark_flags", "endemicity", "host_stratum", "in_scope"]

# Dimensions whose element is part of the answer (list, reporter, data link, obligation): the author's blind unit is
# the whole (disease_id, side, dimension) set, not one element row (controller ruling R27).
SET_UNIT_DIMENSIONS = (1, 3, 8, 10)
SET_SEP = " | "

BLIND_AUTHOR_COLS = ["author_value", "author_note", "decision_entry"]
DISAGREE_AUTHOR_COLS = ["author_decision", "author_note", "decision_entry"]
# OCR-only quotes (`ok_ocr`) are accepted provisionally; the author confirms each against the page image (manual
# 12.6, R11; final review I5). author_confirmed: yes | no.
OCR_COLS = ["source_id", "pdf_page", "quote", "disease_id", "side", "dimension", "element"]
OCR_AUTHOR_COLS = ["author_confirmed", "author_note", "decision_entry"]
OCR_SHEET = "ocr_confirm"
# Author re-check of adjudicated ratings (ruling R67 (e); author's decision of 6 Dec 2026): one row per rating, with
# the adjudicated rating, its rationale, both passes' rationales, the adjudicated facts of each side and the reason
# for the re-check. A NEW workbook, written once; the three author check workbooks are never touched.
RECHECK_SHEET = "recheck"
RECHECK_COLS = ["disease_id", "dimension", "adjudicated_rating", "adjudication", "adjudicated_rationale",
                "rationale_pass1", "rationale_pass2", "human_facts", "animal_facts", "recheck_reason"]
RECHECK_AUTHOR_COLS = ["author_value", "author_note", "decision_entry"]
NO_FACTS = "no adjudicated facts row"
# Full run (ruling P2-R6): flagged facts rows (I3 governing source, I5 OCR-only quote) go to a second sheet of the
# re-check workbook. author_value: `keep` (the row stands; for an OCR-only quote: confirmed against the page image)
# or `element_not_supported` (the row is withdrawn, manual 13.4).
RECHECK_FACTS_SHEET = "recheck_facts"
FACT_KEY = ["disease_id", "side", "dimension", "element"]
RECHECK_FACTS_COLS = FACT_KEY + ["value", "source_id", "pdf_page", "quote", "flags"]
FACT_RECHECK_VALUES = ("keep", ELEMENT_NOT_SUPPORTED)
# The only columns the blind sheet takes from the caller's sample, whatever else it holds (R16: key + citation only;
# a whitelist, so no pass value, quote, rationale or second pass's citation can reach the sheet).
BLIND_SHOWN = list(dict.fromkeys([c for key, _ in TABLE_KEYS.values() for c in key] + ["cited"]))
BLIND_SHEET = "blind_sample"
DISAGREE_SHEET = "disagreements"
# Blind-sample strata (R15; universe by column, R51) and the pass detail shown beside each disagreement.
STRATA = {"facts": ["dimension", "side"], "ratings": ["dimension"], "state_matrix": ["disease_id"],
          "universe": ["column"]}
DETAIL = {"facts": ["quote", "source_id", "pdf_page"], "ratings": ["rationale"],
          "state_matrix": ["instrument", "instrument_date", "quote", "source_id", "pdf_page"],
          "universe": []}


def norm_value(v) -> str:
    """Form used for the agree decision: NFKC, ASCII quotes/dashes, collapsed whitespace, lowercase, no trailing .;,:"""
    return normalise(v).rstrip(".;,: ").strip()


def long_universe(df: pd.DataFrame) -> pd.DataFrame:
    """One row per disease_id x compared classification column (R51). The marker `not_classified` is read as blank
    (not yet classified), so it is compared, counted and adjudicated as a blank cell (R58; final review I1, I2)."""
    out = df.melt(id_vars=["disease_id"], value_vars=UNIVERSE_COMPARED, var_name="column", value_name="value")
    out["value"] = out["value"].where(out["value"].astype(str).str.strip() != NOT_CLASSIFIED, "")
    return out.sort_values(["disease_id", "column"], kind="stable").reset_index(drop=True)


def compare(pass1: pd.DataFrame, pass2: pd.DataFrame, key: list[str], field: str) -> pd.DataFrame:
    """Outer-join two passes on `key`; a key in one pass only is a disagreement (other value blank)."""
    for name, df in (("pass1", pass1), ("pass2", pass2)):
        dup = df[df.duplicated(key, keep=False)]
        if len(dup):
            ex = dup[key].drop_duplicates().head(5).to_dict("records")
            raise ValueError(f"duplicate keys in {name} on {key}: {len(dup)} rows, e.g. {ex}")
    a = pass1[key + [field]].rename(columns={field: "pass1"})
    b = pass2[key + [field]].rename(columns={field: "pass2"})
    out = a.merge(b, on=key, how="outer", indicator=True).sort_values(key, kind="stable").reset_index(drop=True)
    for c in ("pass1", "pass2"):
        out[c] = out[c].fillna("").astype(str).str.strip()
    out["agree"] = (out["_merge"] == "both") & (out["pass1"].map(norm_value) == out["pass2"].map(norm_value))
    return out[key + ["pass1", "pass2", "agree"]]


def blank_universe_cells(cmp_: pd.DataFrame, p1: pd.DataFrame, p2: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
    """The universe cells that are not compared (R58), as two masks over the rows of `cmp_` (a long-format compare):
    (blank in both passes, for a disease both passes have -> n_both_blank;
     blank in the one pass that has the disease -> n_missing_key, freeze bundle item 8).
    The one place this rule lives: 02_compare_passes leaves these cells out, adjudicate treats them as agreed
    (final review I2). A cell filled in one pass only is a disagreement, whichever pass lacks the disease.
    """
    blank = (cmp_["pass1"].map(norm_value) == "") & (cmp_["pass2"].map(norm_value) == "")
    in_both = cmp_["disease_id"].isin(set(p1["disease_id"]) & set(p2["disease_id"]))
    return blank & in_both, blank & ~in_both


def ocr_rows(facts: pd.DataFrame, quote_check: pd.Series) -> pd.DataFrame:
    """Facts rows whose quote was matched only in the OCR text (`ok_ocr`), one per source, page and quote."""
    rows = facts.loc[quote_check.reindex(facts.index).eq("ok_ocr"), OCR_COLS].astype(str)
    rows = rows.assign(_q=rows["quote"].map(normalise))
    return rows.drop_duplicates(["source_id", "pdf_page", "_q"]).drop(columns="_q").reset_index(drop=True)


def compare_passes(p1: pd.DataFrame, p2: pd.DataFrame, table: str, strict: bool):
    """The cell-level compare of two checked passes: (cmp_, p1, p2 in the compared layout, n_both_blank,
    n_missing_key). Universe: long format (R51); cells blank in both passes, or in the one pass that has the
    disease, are left out and counted (R58; blank_universe_cells); a strict run needs both passes to cover the same
    diseases. The counts are None for the other tables."""
    key, field = TABLE_KEYS[table]
    if table == "universe":
        only = sorted(set(p1["disease_id"]) ^ set(p2["disease_id"]))
        if only and strict:
            raise SystemExit(f"universe: disease(s) in one pass only: {only}; return the universe table to the pass "
                             "that omitted them")
        p1, p2 = long_universe(p1), long_universe(p2)
    cmp_ = compare(p1, p2, key, field)
    n_both_blank = n_missing_key = None
    if table == "universe":  # R58: both blank = nothing to compare; one blank = disagreement (kept)
        both, missing_key = blank_universe_cells(cmp_, p1, p2)
        n_both_blank, n_missing_key = int(both.sum()), int(missing_key.sum())
        missing = sorted(set(cmp_["disease_id"]) - (set(p1["disease_id"]) & set(p2["disease_id"])))
        if missing:
            print(f"universe: disease(s) in one pass only: {missing}")
        cmp_ = cmp_[~(both | missing_key)].reset_index(drop=True)
    return cmp_, p1, p2, n_both_blank, n_missing_key


def release_frames(cmp_: pd.DataFrame, p1: pd.DataFrame, p2: pd.DataFrame, table: str,
                   qc1: pd.Series | None = None, qc2: pd.Series | None = None):
    """What the author is given for one table: (disagreements with both passes' detail, the blind sample drawn from
    the agreed units, the OCR-only quotes to confirm or None). p1/p2 in the compared layout (compare_passes)."""
    key = TABLE_KEYS[table][0]
    detail = DETAIL[table]
    d1 = p1[key + detail].rename(columns={c: f"{c}_pass1" for c in detail})
    d2 = p2[key + detail].rename(columns={c: f"{c}_pass2" for c in detail})
    full = cmp_.merge(d1, on=key, how="left").merge(d2, on=key, how="left").fillna("")
    dis = full[~full["agree"]].drop(columns="agree").reset_index(drop=True)
    agreed = full[full["agree"]].reset_index(drop=True)
    if table == "facts":
        cells = blind_units(full)  # R27: set units for dims 1, 3, 8, 10; cited = pass1 only (R18)
    elif "source_id_pass1" in agreed.columns:
        agreed["cited"] = agreed["source_id_pass1"] + " p" + agreed["pdf_page_pass1"]
        cells = agreed[key + ["cited"]]
    else:
        agreed["cited"] = ""
        cells = agreed[key + ["cited"]]
    sample = blind_sample(cells, STRATA[table]) if len(cells) else cells
    ocr = None
    if table == "facts":  # I5: every OCR-only quote of either pass goes to the author for confirmation
        ocr = pd.concat([ocr_rows(p1, qc1), ocr_rows(p2, qc2)], ignore_index=True)
        ocr = ocr.drop_duplicates(["source_id", "pdf_page", "quote"]).reset_index(drop=True)
    return dis, sample, ocr


def read_ocr_confirmations(path: Path) -> pd.DataFrame:
    """The author's `ocr_confirm` sheet (read only); empty when the file or the sheet does not exist.

    Fails closed (ValueError) on an `author_confirmed` other than yes, no or blank (blank = not yet confirmed).
    """
    cols = OCR_COLS + OCR_AUTHOR_COLS
    path = Path(path)
    if not path.exists():
        return pd.DataFrame(columns=cols)
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        if OCR_SHEET not in wb.sheetnames:
            return pd.DataFrame(columns=cols)
    finally:
        wb.close()
    df = pd.read_excel(path, sheet_name=OCR_SHEET, dtype=str, keep_default_na=False)
    missing = [c for c in cols if c not in df.columns]
    if missing:
        raise ValueError(f"{path.name}: sheet '{OCR_SHEET}' lacks column(s) {missing}")
    df = df[cols].apply(lambda s: s.str.strip())
    df["author_confirmed"] = df["author_confirmed"].str.lower()
    bad = [f"{OCR_SHEET} row {i + 2}: author_confirmed {v!r} (yes, no or blank)"
           for i, v in df["author_confirmed"].items() if v not in ("yes", "no", "")]
    if bad:
        raise ValueError(f"{path.name}: invalid author entries:\n" + "\n".join(bad))
    return df


def set_unit_value(pairs) -> str:
    """Canonical set value of a collapsed unit: sorted "element=value" pairs joined by " | "."""
    return SET_SEP.join(sorted(f"{e}={v}" for e, v in pairs))


def norm_set_value(v) -> str:
    """Normalised form for set-equality agreement of collapsed units (order and spacing ignored)."""
    parts = {norm_value(x) for x in str(v).split("|")}
    return SET_SEP.join(sorted(x for x in parts if x))


def blind_units(full: pd.DataFrame) -> pd.DataFrame:
    """Blind-check units from the facts comparison frame (needs key, pass1, agree, source_id_pass1, pdf_page_pass1).

    Row units (dimensions 2, 4-7, 9): each agreed row, keyed by disease_id, side, dimension, element.
    Set units (SET_UNIT_DIMENSIONS): one unit per (disease_id, side, dimension) whose rows ALL agreed; its element
    is blank so the key does not reveal the answer; `cited` lists pass 1's citations; `value` (never shown on the
    blind sheet) is the canonical set value.
    """
    cols = ["disease_id", "side", "dimension", "element", "cited", "value"]
    dim = pd.to_numeric(full["dimension"], errors="coerce")
    is_set = dim.isin(SET_UNIT_DIMENSIONS)
    rows = full[~is_set & full["agree"].astype(bool)].copy()
    rows["cited"] = rows["source_id_pass1"].astype(str) + " p" + rows["pdf_page_pass1"].astype(str)
    rows["value"] = rows["pass1"]
    units = []
    for (d, side, dm), g in full[is_set].groupby(["disease_id", "side", "dimension"], sort=True):
        if not g["agree"].astype(bool).all():
            continue
        cited = sorted({f"{s} p{pg}" for s, pg in zip(g["source_id_pass1"], g["pdf_page_pass1"]) if str(s)})
        units.append({"disease_id": d, "side": side, "dimension": dm, "element": "",
                      "cited": "; ".join(cited), "value": set_unit_value(zip(g["element"], g["pass1"]))})
    out = pd.concat([rows[cols], pd.DataFrame(units, columns=cols)], ignore_index=True)
    return out.sort_values(["disease_id", "side", "dimension", "element"], kind="stable").reset_index(drop=True)


def validate_author_value(dimension: int, element: str, value: str) -> list[str]:
    """Check one author entry: element_not_supported (R25), a set value for a collapsed unit, or a closed-list value."""
    dimension, v = int(dimension), str(value).strip()
    if v == ELEMENT_NOT_SUPPORTED:
        return []
    if dimension in SET_UNIT_DIMENSIONS and element == "" and "" not in FACT_ELEMENTS[dimension]:
        problems = []
        for part in (x.strip() for x in v.split("|")):
            if "=" not in part:
                problems.append(f"set entry {part!r} is not element=value")
                continue
            e, val = (x.strip() for x in part.split("=", 1))
            problems.extend(check_fact_value(dimension, e, val))
        return problems
    return check_fact_value(dimension, element, v)


def _layout_problems(path: Path, expected: dict[str, list[str]]) -> list[str]:
    """Every expected sheet that is missing and every expected column a present sheet lacks (header row)."""
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        problems = []
        for sheet, cols in expected.items():
            if sheet not in wb.sheetnames:
                problems.append(f"has no '{sheet}' sheet (found {wb.sheetnames})")
                continue
            head = next(wb[sheet].iter_rows(min_row=1, max_row=1, values_only=True), ())
            missing = [c for c in cols if c not in head]
            if missing:
                problems.append(f"sheet '{sheet}' lacks column(s) {missing}")
        return problems
    finally:
        wb.close()


def _sheetnames(path: Path) -> list[str]:
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        return list(wb.sheetnames)
    finally:
        wb.close()


def _require_expected_layout(path: Path, with_ocr: bool = False) -> None:
    """R59: refuse to overwrite an existing workbook that lacks an expected sheet or author column. The
    `ocr_confirm` sheet is expected when the new workbook has one or the existing file does (final review I5)."""
    expected = {BLIND_SHEET: BLIND_AUTHOR_COLS, DISAGREE_SHEET: DISAGREE_AUTHOR_COLS}
    if with_ocr or OCR_SHEET in _sheetnames(path):
        expected[OCR_SHEET] = OCR_AUTHOR_COLS
    problems = _layout_problems(path, expected)
    if problems:
        raise SystemExit(f"{path.name} exists but {'; '.join(problems)}; "
                         "not overwriting, it may hold author work. Move it first.")


def _author_value_problems(table: str, row: pd.Series, value: str) -> list[str]:
    """Closed-list check of one author entry for `table` (facts: validate_author_value; R25 applies to facts only)."""
    if table == "facts":
        return validate_author_value(row["dimension"], row["element"], value)
    if value == ELEMENT_NOT_SUPPORTED:
        return [f"{ELEMENT_NOT_SUPPORTED} is an entry for facts elements only (R25)"]
    if table == "ratings":
        return [] if value in RATINGS else [f"bad rating {value!r} (one of: {', '.join(RATINGS)})"]
    if table == "state_matrix":  # Phase 3 (ADD-10): manual 11.1 statuses
        return [] if value in STATE_STATUS else [f"bad status {value!r} (one of: {', '.join(STATE_STATUS)})"]
    return check_universe_value(row["column"], value)


def read_author_workbook(path: Path, table: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read a filled author workbook (never writes to it): (blind_sample, disagreements) as string frames.

    Fails closed (ValueError) when the file, a sheet or a needed column is missing, when any author cell is blank,
    or when any author value is invalid; every offending row is listed (Excel row numbers, header = row 1).
    `author_value` / `author_decision` are returned normalised with norm_set_value (set units: sorted pairs).
    """
    blind, dis = _read_author_sheets(path, table, (BLIND_SHEET, DISAGREE_SHEET))
    return blind, dis


def read_blind_workbook(path: Path, table: str) -> pd.DataFrame:
    """A returned full-run blind workbook (sheet `blind_sample`), under the checks of read_author_workbook."""
    return _read_author_sheets(path, table, (BLIND_SHEET,))[0]


def read_disagreement_workbook(path: Path, table: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """A returned full-run disagreement workbook: (disagreements, ocr_confirm), under the checks of
    read_author_workbook and read_ocr_confirmations."""
    return _read_author_sheets(path, table, (DISAGREE_SHEET,))[0], read_ocr_confirmations(path)


def _read_author_sheets(path: Path, table: str, sheets: tuple[str, ...]) -> list[pd.DataFrame]:
    path = Path(path)
    if table not in ("facts", "ratings", "universe", "state_matrix"):
        raise ValueError(f"no author workbook for table {table!r}")
    if not path.exists():
        raise ValueError(f"author workbook not found: {path}")
    key = TABLE_KEYS[table][0]
    author = {BLIND_SHEET: BLIND_AUTHOR_COLS, DISAGREE_SHEET: DISAGREE_AUTHOR_COLS}
    expected = {s: c for s, c in {BLIND_SHEET: key + BLIND_AUTHOR_COLS,
                                  DISAGREE_SHEET: key + ["pass1", "pass2"] + DISAGREE_AUTHOR_COLS}.items()
                if s in sheets}
    problems = _layout_problems(path, expected)
    if problems:
        raise ValueError(f"{path.name} " + "; ".join(problems))
    frames, problems = [], []
    for sheet in expected:
        df = pd.read_excel(path, sheet_name=sheet, dtype=str, keep_default_na=False)
        df = df.apply(lambda s: s.str.strip())
        value_col = author[sheet][0]  # author_value or author_decision
        for i, r in df.iterrows():
            tag = f"{sheet} row {i + 2}"
            blank = [c for c in author[sheet] if r[c] == ""]
            if blank:
                problems.append(f"{tag}: blank author cell(s) {blank}")
                continue
            value = norm_set_value(r[value_col])
            problems.extend(f"{tag}: {m}" for m in _author_value_problems(table, r, value))
            df.loc[i, value_col] = value
        frames.append(df)
    if problems:
        raise ValueError(f"{path.name}: invalid author entries:\n" + "\n".join(problems))
    return frames


def write_author_workbook(disagreements: pd.DataFrame, sample: pd.DataFrame, path: Path,
                          ocr: pd.DataFrame | None = None) -> None:
    """Write the author workbook: blind_sample and disagreements sheets, plus `ocr_confirm` (facts: the OCR-only
    quotes to confirm against the page image, I5) when `ocr` is given. Never overwrites author work."""
    path = Path(path)
    if path.exists():
        try:
            openpyxl.load_workbook(path).close()
        except Exception as e:  # an unreadable file may hold author work: never overwrite it
            raise SystemExit(f"{path.name} exists but cannot be opened ({e}); not overwriting. Move it first.")
    # author entries first, so a filled workbook is refused for that reason; then R59: a renamed sheet or a deleted
    # author column hides author work from these guards
    guard_author_file(path, BLIND_SHEET, BLIND_AUTHOR_COLS)
    guard_author_file(path, DISAGREE_SHEET, DISAGREE_AUTHOR_COLS)
    guard_author_file(path, OCR_SHEET, OCR_AUTHOR_COLS)
    if path.exists():
        _require_expected_layout(path, with_ocr=ocr is not None)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _blind_sheet(sample).to_excel(xw, sheet_name=BLIND_SHEET, index=False)
        _with_author_cols(disagreements, DISAGREE_AUTHOR_COLS).to_excel(xw, sheet_name=DISAGREE_SHEET, index=False)
        if ocr is not None:
            _with_author_cols(ocr[OCR_COLS], OCR_AUTHOR_COLS).to_excel(xw, sheet_name=OCR_SHEET, index=False)


def _with_author_cols(df: pd.DataFrame, author_cols: list[str]) -> pd.DataFrame:
    out = df.copy()
    for c in author_cols:
        out[c] = ""
    return safe_frame(out)


def _blind_sheet(sample: pd.DataFrame) -> pd.DataFrame:
    """The blind sheet: the sample's key and `cited` columns only (BLIND_SHOWN), then blank author columns."""
    return _with_author_cols(sample[[c for c in sample.columns if c in BLIND_SHOWN]], BLIND_AUTHOR_COLS)


def _refuse_existing(path: Path, layout: dict[str, list[str]], author: dict[str, list[str]], what: str) -> None:
    """A workbook that is written once: refuse any existing file, naming the reason (R17 unreadable, R59 re-laid,
    author entries, or simply already written)."""
    path = Path(path)
    if not path.exists():
        return
    try:
        openpyxl.load_workbook(path).close()
    except Exception as e:  # R17: an unreadable file may hold author work
        raise SystemExit(f"{path.name} exists but cannot be opened ({e}); not overwriting. Move it first.")
    problems = _layout_problems(path, layout)  # R59
    if problems:
        raise SystemExit(f"{path.name} exists but {'; '.join(problems)}; not overwriting, it may hold author "
                         "work. Move it first.")
    for sheet, cols in author.items():
        guard_author_file(path, sheet, cols)
    raise SystemExit(f"{path.name} exists; the {what} is written once, not overwriting. Move it first if a "
                     "rebuild is really intended.")


def write_blind_workbook(sample: pd.DataFrame, path: Path) -> None:
    """Full run: the blind workbook, sheet `blind_sample` only (key, pass 1's citation, blank author columns). No
    pass value, quote, rationale, disagreement or OCR quote is in it. Written once; never overwritten."""
    _refuse_existing(path, {BLIND_SHEET: BLIND_AUTHOR_COLS}, {BLIND_SHEET: BLIND_AUTHOR_COLS}, "blind workbook")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _blind_sheet(sample).to_excel(xw, sheet_name=BLIND_SHEET, index=False)


def write_disagreement_workbook(disagreements: pd.DataFrame, path: Path, ocr: pd.DataFrame | None = None) -> None:
    """Full run, after the blind workbook is returned: sheets `disagreements` (both passes' values and detail) and,
    for facts, `ocr_confirm`. Written once; never overwritten."""
    layout = {DISAGREE_SHEET: DISAGREE_AUTHOR_COLS}
    if ocr is not None:
        layout[OCR_SHEET] = OCR_AUTHOR_COLS
    _refuse_existing(path, layout, layout, "disagreement workbook")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _with_author_cols(disagreements, DISAGREE_AUTHOR_COLS).to_excel(xw, sheet_name=DISAGREE_SHEET, index=False)
        if ocr is not None:
            _with_author_cols(ocr[OCR_COLS], OCR_AUTHOR_COLS).to_excel(xw, sheet_name=OCR_SHEET, index=False)


def _blind_cells(path: Path) -> pd.DataFrame | None:
    """The blind sheet as strings (author cells stripped), or None if the file, the sheet or a column is missing."""
    path = Path(path)
    if not path.exists() or _layout_problems(path, {BLIND_SHEET: BLIND_AUTHOR_COLS}):
        return None
    df = pd.read_excel(path, sheet_name=BLIND_SHEET, dtype=str, keep_default_na=False)
    return df.apply(lambda s: s.str.strip())


def blind_blank_cells(path: Path) -> list[str] | None:
    """Every blank author cell of the blind workbook as `csv_line N: column, ...` (the sheet's line, header = line
    1); None when the file, the sheet or an author column is missing."""
    df = _blind_cells(path)
    if df is None:
        return None
    return [f"csv_line {i + 2}: " + ", ".join(c for c in BLIND_AUTHOR_COLS if r[c] == "")
            for i, r in df.iterrows() if (r[BLIND_AUTHOR_COLS] == "").any()]


def blind_complete(path: Path) -> bool:
    """True when the blind workbook exists and every unit has its author cells filled (value, note, entry)."""
    return blind_blank_cells(path) == []


def read_blind_entries(path: Path) -> list[str]:
    """The `decision_entry` of every blind unit ([] when the file or sheet is missing)."""
    df = _blind_cells(path)
    return [] if df is None else list(df["decision_entry"])


def _side_facts(facts: pd.DataFrame, disease_id: str, side: str, dimension: str) -> str:
    """The adjudicated facts of one side and dimension as `element=value (source_id p<page>)` (just `value (...)` for
    a dimension without elements), sorted and ` | `-joined."""
    g = facts[(facts["disease_id"] == disease_id) & (facts["side"] == side) & (facts["dimension"] == dimension)]
    items = sorted(f"{r['element'] + '=' if r['element'] else ''}{r['value']} ({r['source_id']} p{r['pdf_page']})"
                   for _, r in g.iterrows())
    return SET_SEP.join(items) if items else NO_FACTS


def recheck_rows(ratings: pd.DataFrame, facts: pd.DataFrame, pass1: pd.DataFrame, pass2: pd.DataFrame,
                 items) -> pd.DataFrame:
    """One re-check row per (disease_id, dimension, reason) in `items`, from the ADJUDICATED ratings and facts
    (with their `adjudication` column) and the two ratings passes. ValueError if a rating is not in the tables."""
    ratings, facts = ratings.astype(str), facts.astype(str)
    p1, p2 = (p.astype(str).set_index(["disease_id", "dimension"])["rationale"] for p in (pass1, pass2))
    adj = ratings.set_index(["disease_id", "dimension"])
    rows = []
    for disease_id, dimension, reason in items:
        key = (str(disease_id), str(dimension))
        if key not in adj.index:
            raise ValueError(f"no adjudicated rating for {key}")
        r = adj.loc[key]
        rows.append({"disease_id": key[0], "dimension": key[1], "adjudicated_rating": r["rating"],
                     "adjudication": r.get("adjudication", ""), "adjudicated_rationale": r["rationale"],
                     "rationale_pass1": p1.get(key, ""), "rationale_pass2": p2.get(key, ""),
                     "human_facts": _side_facts(facts, key[0], "human", key[1]),
                     "animal_facts": _side_facts(facts, key[0], "animal", key[1]),
                     "recheck_reason": str(reason)})
    return pd.DataFrame(rows, columns=RECHECK_COLS)


def write_recheck_workbook(rows: pd.DataFrame, path: Path, facts_rows: pd.DataFrame | None = None) -> None:
    """Write the re-check workbook (sheet `recheck`, author cells blank; plus `recheck_facts` when `facts_rows` is
    given, full run, P2-R6). It is written ONCE: an existing file is never overwritten, filled or not. The R17 / R59
    / filled-cell checks run first so the refusal names the reason (an unreadable file, a re-laid sheet, or author
    entries)."""
    layout = {RECHECK_SHEET: RECHECK_COLS + RECHECK_AUTHOR_COLS}
    author = {RECHECK_SHEET: RECHECK_AUTHOR_COLS}
    if facts_rows is not None:
        layout[RECHECK_FACTS_SHEET] = RECHECK_FACTS_COLS + RECHECK_AUTHOR_COLS
        author[RECHECK_FACTS_SHEET] = RECHECK_AUTHOR_COLS
    _refuse_existing(path, layout, author, "re-check workbook")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _with_author_cols(rows[RECHECK_COLS], RECHECK_AUTHOR_COLS).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
        if facts_rows is not None:
            _with_author_cols(facts_rows[RECHECK_FACTS_COLS], RECHECK_AUTHOR_COLS).to_excel(
                xw, sheet_name=RECHECK_FACTS_SHEET, index=False)


def recheck_fact_rows(facts: pd.DataFrame, flagged: dict) -> pd.DataFrame:
    """One `recheck_facts` row per flagged facts row: `flagged` maps (disease_id, side, dimension, element) to its
    flag texts; the row's value and citation come from the (pending) adjudicated facts. ValueError if a flagged key
    is not in the facts."""
    facts = facts.astype(str)
    idx = {tuple(r[c] for c in FACT_KEY): r for _, r in facts.iterrows()}
    rows = []
    for k in sorted(flagged):
        if k not in idx:
            raise ValueError(f"flagged fact {k} is not in the adjudicated facts")
        r = idx[k]
        rows.append({**{c: r[c] for c in FACT_KEY}, "value": r["value"], "source_id": r["source_id"],
                     "pdf_page": r["pdf_page"], "quote": r["quote"], "flags": "; ".join(flagged[k])})
    return pd.DataFrame(rows, columns=RECHECK_FACTS_COLS)


def read_recheck_facts(path: Path, required: bool = False) -> pd.DataFrame:
    """The filled `recheck_facts` sheet (read only; empty frame when the workbook has no such sheet, unless
    `required`: a full-run workbook always has it, so its absence fails closed, ruling P2-R10). Fails closed
    (ValueError) on a blank author cell, an `author_value` other than keep or element_not_supported, or a repeated
    key; every offending row is listed (csv_line, header = line 1)."""
    path = Path(path)
    cols = RECHECK_FACTS_COLS + RECHECK_AUTHOR_COLS
    if not path.exists():
        raise ValueError(f"re-check workbook not found: {path}")
    if RECHECK_FACTS_SHEET not in _sheetnames(path):
        if required:
            raise ValueError(f"{path.name} has no '{RECHECK_FACTS_SHEET}' sheet; a full-run re-check workbook always "
                             "has one, so it may have been re-laid. Not applied")
        return pd.DataFrame(columns=cols)
    problems = _layout_problems(path, {RECHECK_FACTS_SHEET: cols})
    if problems:
        raise ValueError(f"{path.name} " + "; ".join(problems))
    df = pd.read_excel(path, sheet_name=RECHECK_FACTS_SHEET, dtype=str, keep_default_na=False)
    df = df[cols].apply(lambda s: s.str.strip())
    problems = []
    for i, r in df.iterrows():
        tag = f"{RECHECK_FACTS_SHEET} csv_line {i + 2}"
        blank = [c for c in RECHECK_AUTHOR_COLS if r[c] == ""]
        if blank:
            problems.append(f"{tag}: blank author cell(s) {blank}")
        elif r["author_value"] not in FACT_RECHECK_VALUES:
            problems.append(f"{tag}: author_value {r['author_value']!r} (one of: {', '.join(FACT_RECHECK_VALUES)})")
    dup = df[df.duplicated(FACT_KEY, keep=False)]
    problems.extend(f"{RECHECK_FACTS_SHEET} csv_line {i + 2}: repeated fact" for i in dup.index)
    if problems:
        raise ValueError(f"{path.name}: invalid re-check entries:\n" + "\n".join(problems))
    return df.reset_index(drop=True)


def read_recheck_workbook(path: Path, require_complete: bool = True) -> pd.DataFrame:
    """Read the filled re-check workbook (never writes to it) as a string frame, author cells stripped.

    Fails closed (ValueError) when the file, the sheet or a column is missing, when a key is duplicated or its
    dimension is not 1-10, when `author_value` is not a rating (manual 4), and, with `require_complete`, when any
    author cell is blank. Every offending row is listed (Excel row numbers, header = row 1).
    """
    path = Path(path)
    if not path.exists():
        raise ValueError(f"re-check workbook not found: {path}")
    problems = _layout_problems(path, {RECHECK_SHEET: RECHECK_COLS + RECHECK_AUTHOR_COLS})
    if problems:
        raise ValueError(f"{path.name} " + "; ".join(problems))
    df = pd.read_excel(path, sheet_name=RECHECK_SHEET, dtype=str, keep_default_na=False)
    df = df[RECHECK_COLS + RECHECK_AUTHOR_COLS].apply(lambda s: s.str.strip())
    problems = []
    for i, r in df.iterrows():
        tag = f"{RECHECK_SHEET} row {i + 2}"
        if r["dimension"] not in {str(d) for d in range(1, 11)}:
            problems.append(f"{tag}: dimension {r['dimension']!r} is not an integer 1-10")
        blank = [c for c in RECHECK_AUTHOR_COLS if r[c] == ""]
        if blank and require_complete:
            problems.append(f"{tag}: blank author cell(s) {blank}")
        if r["author_value"] and r["author_value"] not in RATINGS:
            problems.append(f"{tag}: bad rating {r['author_value']!r} (one of: {', '.join(RATINGS)})")
    dup = df[df.duplicated(["disease_id", "dimension"], keep=False)]
    problems.extend(f"{RECHECK_SHEET} row {i + 2}: duplicate key {r['disease_id']} {r['dimension']}"
                    for i, r in dup.iterrows())
    if problems:
        raise ValueError(f"{path.name}: invalid re-check entries:\n" + "\n".join(problems))
    return df.reset_index(drop=True)


# ---------------------------------------------------------------- universe re-check (Hold C2, ruling P2-R80)

UNIVERSE_RECHECK_SHEET = "recheck_universe"
UNIVERSE_RECHECK_COLS = ["disease_id", "column", "flag", "rule", "evidence", "adjudicated_value"]
UNIVERSE_FLAG_COLS = ["disease_id", "column", "flag", "rule", "evidence"]
# The cells a Hold C ruling can touch: the compared columns and the `exclusion_reason` written beside `in_scope`.
UNIVERSE_RECHECK_COLUMNS = tuple(UNIVERSE_COMPARED) + ("exclusion_reason",)
# An author entry for `exclusion_reason` that means "no reason" (an in-scope disease): stored as a blank cell.
NO_EXCLUSION_REASON = "none"


def universe_flag_problems(flags: pd.DataFrame, universe: pd.DataFrame) -> list[str]:
    """Why a universe re-check flag table cannot be written: a missing column, a disease_id not in the adjudicated
    universe, a column that is not a re-checkable universe column, or a repeated (disease_id, column)."""
    missing = [c for c in UNIVERSE_FLAG_COLS if c not in flags.columns]
    if missing:
        return [f"flags table lacks column(s) {missing}"]
    flags = flags.astype(str)
    ids = set(universe["disease_id"].astype(str))
    out = []
    for i, r in flags.iterrows():
        tag = f"flags csv_line {i + 2} ({r['disease_id']}, {r['column']})"
        if r["disease_id"] not in ids:
            out.append(f"{tag}: disease_id not in the adjudicated universe")
        if r["column"] not in UNIVERSE_RECHECK_COLUMNS:
            out.append(f"{tag}: column is not a universe re-check column (one of: "
                       f"{', '.join(UNIVERSE_RECHECK_COLUMNS)})")
    dup = flags[flags.duplicated(["disease_id", "column"], keep=False)]
    out.extend(f"flags csv_line {i + 2} ({r['disease_id']}, {r['column']}): duplicate (disease_id, column)"
               for i, r in dup.iterrows())
    return out


def universe_recheck_rows(flags: pd.DataFrame, universe: pd.DataFrame) -> pd.DataFrame:
    """One re-check row per flag, with the cell's current adjudicated value. ValueError on any
    universe_flag_problems item."""
    problems = universe_flag_problems(flags, universe)
    if problems:
        raise ValueError("; ".join(problems))
    cur = universe.astype(str).set_index("disease_id")
    rows = flags.astype(str).copy()
    rows["adjudicated_value"] = [cur.loc[r.disease_id, r.column] for r in rows.itertuples()]
    return rows[UNIVERSE_RECHECK_COLS].reset_index(drop=True)


def write_universe_recheck_workbook(rows: pd.DataFrame, path: Path) -> None:
    """Write the universe re-check workbook (sheet `recheck_universe`, author cells blank), once: an existing file
    is never overwritten (same guards as write_recheck_workbook)."""
    layout = {UNIVERSE_RECHECK_SHEET: UNIVERSE_RECHECK_COLS + RECHECK_AUTHOR_COLS}
    _refuse_existing(path, layout, {UNIVERSE_RECHECK_SHEET: RECHECK_AUTHOR_COLS}, "universe re-check workbook")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        _with_author_cols(rows[UNIVERSE_RECHECK_COLS], RECHECK_AUTHOR_COLS).to_excel(
            xw, sheet_name=UNIVERSE_RECHECK_SHEET, index=False)


def universe_author_value_problems(column: str, value: str) -> list[str]:
    """Closed-list check of one universe re-check entry (zrh.schema.check_universe_value; `none` is also accepted
    for `exclusion_reason`)."""
    if column == "exclusion_reason" and value == NO_EXCLUSION_REASON:
        return []
    if column not in UNIVERSE_RECHECK_COLUMNS:
        return [f"unknown universe re-check column {column!r}"]
    return check_universe_value(column, value)


def read_universe_recheck_workbook(path: Path) -> pd.DataFrame:
    """The filled universe re-check workbook (read only), author cells stripped. Fails closed (ValueError, every
    offending row listed, csv_line = row number, header = line 1) on a missing file, sheet or column, a blank author
    cell, an `author_value` that is not valid for its column, a column that is not re-checkable, or a repeated
    (disease_id, column)."""
    path = Path(path)
    if not path.exists():
        raise ValueError(f"universe re-check workbook not found: {path}")
    cols = UNIVERSE_RECHECK_COLS + RECHECK_AUTHOR_COLS
    problems = _layout_problems(path, {UNIVERSE_RECHECK_SHEET: cols})
    if problems:
        raise ValueError(f"{path.name} " + "; ".join(problems))
    df = pd.read_excel(path, sheet_name=UNIVERSE_RECHECK_SHEET, dtype=str, keep_default_na=False)
    df = df[cols].apply(lambda s: s.str.strip())
    problems = []
    for i, r in df.iterrows():
        tag = f"{UNIVERSE_RECHECK_SHEET} csv_line {i + 2} ({r['disease_id']}, {r['column']})"
        blank = [c for c in RECHECK_AUTHOR_COLS if r[c] == ""]
        if blank:
            problems.append(f"{tag}: blank author cell(s) {blank}")
        else:
            problems.extend(f"{tag}: {p}" for p in universe_author_value_problems(r["column"], r["author_value"]))
    dup = df[df.duplicated(["disease_id", "column"], keep=False)]
    problems.extend(f"{UNIVERSE_RECHECK_SHEET} csv_line {i + 2}: duplicate (disease_id, column)" for i in dup.index)
    if problems:
        raise ValueError(f"{path.name}: invalid universe re-check entries:\n" + "\n".join(problems))
    return df.reset_index(drop=True)
