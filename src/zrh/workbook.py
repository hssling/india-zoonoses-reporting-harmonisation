"""Pass comparison and the author's workbook (blind check sheet + disagreement adjudication sheet)."""
from __future__ import annotations

from pathlib import Path

import openpyxl
import pandas as pd

from zrh.quotes import normalise
from zrh.xlsafe import guard_author_file, safe_frame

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


def write_author_workbook(disagreements: pd.DataFrame, sample: pd.DataFrame, path: Path) -> None:
    path = Path(path)
    if path.exists():
        try:
            openpyxl.load_workbook(path).close()
        except Exception as e:  # an unreadable file may hold author work: never overwrite it
            raise SystemExit(f"{path.name} exists but cannot be opened ({e}); not overwriting. Move it first.")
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
