"""Pass comparison and the author's workbook (blind check sheet + disagreement adjudication sheet)."""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

from zrh.quotes import normalise
from zrh.schema import ELEMENT_NOT_SUPPORTED, FACT_ELEMENTS, check_fact_value
from zrh.xlsafe import guard_author_file, safe_frame

# Dimensions whose element is part of the answer (list, reporter, data link, obligation): the author's blind unit is
# the whole (disease_id, side, dimension) set, not one element row (controller ruling R27).
SET_UNIT_DIMENSIONS = (1, 3, 8, 10)
SET_SEP = " | "

BLIND_AUTHOR_COLS = ["author_value", "author_note", "decision_entry"]
DISAGREE_AUTHOR_COLS = ["author_decision", "author_note", "decision_entry"]
# Never shown on the blind sheet, whatever the caller passes in (R16: key + citation only).
_BLIND_FORBIDDEN = {"pass1", "pass2", "agree", "value", "rating", "status", "quote", "rationale",
                    "quote_check", "instrument", "instrument_date", "extractor"}


def norm_value(v) -> str:
    """Form used for the agree decision: NFKC, ASCII quotes/dashes, collapsed whitespace, lowercase, no trailing .;,:"""
    return normalise(v).rstrip(".;,: ").strip()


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


def _require_expected_layout(path: Path) -> None:
    """R59: refuse to overwrite an existing workbook that lacks an expected sheet or author column."""
    expected = {"blind_sample": BLIND_AUTHOR_COLS, "disagreements": DISAGREE_AUTHOR_COLS}
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        for sheet, cols in expected.items():
            if sheet not in wb.sheetnames:
                raise SystemExit(f"{path.name} exists but has no '{sheet}' sheet (found {wb.sheetnames}); "
                                 "not overwriting, it may hold author work. Move it first.")
            head = next(wb[sheet].iter_rows(min_row=1, max_row=1, values_only=True), ())
            missing = [c for c in cols if c not in head]
            if missing:
                raise SystemExit(f"{path.name} exists but sheet '{sheet}' lacks author column(s) {missing}; "
                                 "not overwriting, it may hold author work. Move it first.")
    finally:
        wb.close()


def write_author_workbook(disagreements: pd.DataFrame, sample: pd.DataFrame, path: Path) -> None:
    path = Path(path)
    if path.exists():
        try:
            openpyxl.load_workbook(path).close()
        except Exception as e:  # an unreadable file may hold author work: never overwrite it
            raise SystemExit(f"{path.name} exists but cannot be opened ({e}); not overwriting. Move it first.")
        _require_expected_layout(path)  # R59: a renamed sheet or deleted author column hides author work from the guard
    guard_author_file(path, "blind_sample", BLIND_AUTHOR_COLS)
    guard_author_file(path, "disagreements", DISAGREE_AUTHOR_COLS)
    blind = sample.drop(columns=[c for c in sample.columns if c in _BLIND_FORBIDDEN]).copy()
    dis = disagreements.copy()
    for c in BLIND_AUTHOR_COLS:
        blind[c] = ""
    for c in DISAGREE_AUTHOR_COLS:
        dis[c] = ""
    path.parent.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        safe_frame(blind).to_excel(xw, sheet_name="blind_sample", index=False)
        safe_frame(dis).to_excel(xw, sheet_name="disagreements", index=False)
