"""Derived reference tables for stage B (Task 4f; deviation addendum ADD-4; ruling P2-R61).

Two captured author files do not carry, in their plain text, what manual 9.3 and 9.4 need; each gets a derived table
that is itself a capture (`src/04e_derive_references.py` writes it, its text pages and its row of
data/reference_captures.csv; the input hashes are pinned in data/derived_references.csv). Pure functions; no network.

- Taylor et al. 2001, Appendix A ("Zoonotic species are shown in bold"): one row per species with its group and its
  bold flag (`zoonotic` yes/no; manual 9.3 `taylor=yes` = printed in bold). Lines are read with their fonts
  (PyMuPDF); a line is bold when every span carrying text has a font name containing "Bold". The parser stops on a
  missing or repeated group header, a line mixing bold and non-bold spans, or totals other than the published 1415
  species / 868 zoonotic. Underlining (emerging species) is not read.
- WAHIS six-monthly animal-health status for India: the de-duplicated union of the India rows of the India export
  and of a world export (the export silently drops rows); a key (Semester, Disease, Animal category) with two
  different rows stops the build.
"""
from __future__ import annotations

import io
import re
from pathlib import Path

import pandas as pd

from zrh import capture as C

TAYLOR_GROUPS = {"Bacteria (and Rickettsia)": "bacteria", "Fungi": "fungi", "Helminths": "helminths",
                 "Protozoa": "protozoa", "Viruses (and prions)": "viruses"}
TAYLOR_COLUMNS = ["group", "species", "zoonotic", "appendix_page"]
TAYLOR_TOTAL, TAYLOR_ZOONOTIC = 1415, 868  # Taylor et al. 2001, Appendix A and the paper's totals
_RUNNING_DATE = "July 29 2001"

WAHIS_COLUMNS = ["Year", "Semester", "Region", "Country", "Disease", "Animal category", "Occurence code",
                 "Disease status"]
WAHIS_KEY = ["Semester", "Disease", "Animal category"]
WAHIS_COUNTRY = "India"
_HALF = {"Jul-Dec": 0, "Jan-Jun": 1}  # within a year, Jul-Dec sorts first (the year is sorted descending)

MANIFEST_CSV = Path("data") / "derived_references.csv"
MANIFEST_COLUMNS = ["derived_capture_id", "input", "input_sha256", "rule"]


class DerivedError(ValueError):
    """A derived table that cannot be built as pre-specified (the build stops)."""


# ---------------------------------------------------------------- Taylor 2001

def taylor_pdf_lines(pdf_path) -> list[tuple[int, list[tuple[str, str]]]]:
    """(page number, [(font name, text), ...]) for every text line of the PDF, in reading order (PyMuPDF dict)."""
    import fitz
    out = []
    with fitz.open(Path(pdf_path)) as doc:
        for pno, page in enumerate(doc, start=1):
            for block in page.get_text("dict")["blocks"]:
                for line in block.get("lines", []):
                    out.append((pno, [(s["font"], s["text"]) for s in line["spans"]]))
    return out


def _running_header(text: str) -> bool:
    return text.startswith("Appendix to") or text == _RUNNING_DATE or text.isdigit()


def parse_taylor_lines(lines, total: int | None = TAYLOR_TOTAL,
                       zoonotic: int | None = TAYLOR_ZOONOTIC) -> pd.DataFrame:
    """The species table of Appendix A from (page, [(font, text)]) lines (taylor_pdf_lines). Running headers and
    the preamble before the first group header are skipped; every other non-empty line is one species. `total` and
    `zoonotic` pin the counts (None skips that pin, for tests)."""
    rows, seen, group = [], set(), None
    for page, spans in lines:
        text = re.sub(r"\s+", " ", "".join(t for _, t in spans)).strip()
        if not text or _running_header(text):
            continue
        if text in TAYLOR_GROUPS:
            if text in seen:
                raise DerivedError(f"Taylor appendix: group header {text!r} appears more than once (page {page})")
            seen.add(text)
            group = TAYLOR_GROUPS[text]
            continue
        if group is None:
            continue  # page-1 preamble
        bold = {"Bold" in font for font, t in spans if t.strip()}
        if len(bold) != 1:
            raise DerivedError(f"Taylor appendix page {page}: line {text!r} mixes bold and non-bold spans")
        rows.append([group, text, "yes" if bold.pop() else "no", str(page)])
    missing = [h for h in TAYLOR_GROUPS if h not in seen]
    if missing:
        raise DerivedError(f"Taylor appendix: group header(s) missing: {missing}")
    df = pd.DataFrame(rows, columns=TAYLOR_COLUMNS)
    n, yes = len(df), int((df["zoonotic"] == "yes").sum())
    if total is not None and n != total:
        raise DerivedError(f"Taylor appendix: {n} species read, the appendix lists {total}")
    if zoonotic is not None and yes != zoonotic:
        raise DerivedError(f"Taylor appendix: {yes} bold (zoonotic) species read, the appendix has {zoonotic}")
    return df


def taylor_species(pdf_path, total: int | None = TAYLOR_TOTAL,
                   zoonotic: int | None = TAYLOR_ZOONOTIC) -> pd.DataFrame:
    """Columns group, species, zoonotic (yes = printed in bold), appendix_page; fails closed (DerivedError)."""
    return parse_taylor_lines(taylor_pdf_lines(pdf_path), total=total, zoonotic=zoonotic)


# ---------------------------------------------------------------- WAHIS

def read_wahis_india(path, min_year: int | None = None, chunksize: int = 200_000) -> pd.DataFrame:
    """The India rows of a WAHIS six-monthly export (UTF-8, BOM allowed), values as printed, read in chunks; with
    `min_year`, only rows with Year >= min_year. DerivedError on another header or a non-integer India Year."""
    parts = []
    with pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig", chunksize=chunksize) as reader:
        for chunk in reader:
            if list(chunk.columns) != WAHIS_COLUMNS:
                raise DerivedError(f"{Path(path).name}: header must be {','.join(WAHIS_COLUMNS)}, "
                                   f"not {','.join(chunk.columns)}")
            chunk = chunk[chunk["Country"] == WAHIS_COUNTRY]
            if min_year is not None and len(chunk):
                bad = chunk.loc[~chunk["Year"].str.fullmatch(r"\d{4}"), "Year"]
                if len(bad):
                    raise DerivedError(f"{Path(path).name}: India row with Year {bad.iloc[0]!r}")
                chunk = chunk[chunk["Year"].astype(int) >= min_year]
            parts.append(chunk)
    if not parts:
        raise DerivedError(f"{Path(path).name}: header must be {','.join(WAHIS_COLUMNS)} (the file is empty)")
    return pd.concat(parts, ignore_index=True)


def _half(semester: str) -> int:
    for prefix, rank in _HALF.items():
        if semester.startswith(prefix):
            return rank
    raise DerivedError(f"WAHIS: unknown semester {semester!r} (expected Jan-Jun-YYYY or Jul-Dec-YYYY)")


def union_wahis(frames) -> pd.DataFrame:
    """Union of WAHIS frames, de-duplicated on all 8 columns; DerivedError when a key (Semester, Disease, Animal
    category) has more than one distinct row. Sorted Year descending, Jul-Dec before Jan-Jun, Disease, Animal
    category."""
    df = pd.concat([f[WAHIS_COLUMNS] for f in frames], ignore_index=True).drop_duplicates(ignore_index=True)
    dup = df[df.duplicated(WAHIS_KEY, keep=False)]
    if len(dup):
        keys = sorted({tuple(k) for k in dup[WAHIS_KEY].values.tolist()})
        raise DerivedError(f"WAHIS: {len(keys)} key(s) with different values in the two exports, e.g. "
                           f"{' / '.join(keys[0])}: stop (ruling P2-R61)")
    order = pd.DataFrame({"y": -df["Year"].astype(int), "h": df["Semester"].map(_half),
                          "d": df["Disease"], "a": df["Animal category"]})
    idx = order.sort_values(["y", "h", "d", "a"], kind="mergesort").index
    return df.loc[idx].reset_index(drop=True)


def one_sided_keys(a: pd.DataFrame, b: pd.DataFrame) -> tuple[list[tuple], list[tuple]]:
    """The keys (Semester, Disease, Animal category) only `a` has and only `b` has, each sorted."""
    ka, kb = set(map(tuple, a[WAHIS_KEY].values.tolist())), set(map(tuple, b[WAHIS_KEY].values.tolist()))
    return sorted(ka - kb), sorted(kb - ka)


def wahis_union(india_csv, world_csv, chunksize: int = 200_000) -> pd.DataFrame:
    """India rows of both exports with Year >= the India export's first Year, de-duplicated (union_wahis)."""
    india = read_wahis_india(india_csv, chunksize=chunksize)
    if india.empty:
        raise DerivedError(f"{Path(india_csv).name}: no India rows")
    first = int(india["Year"].astype(int).min())
    india = india[india["Year"].astype(int) >= first]
    world = read_wahis_india(world_csv, min_year=first, chunksize=chunksize)
    return union_wahis([india, world])


# ---------------------------------------------------------------- output

def derived_csv_bytes(df: pd.DataFrame) -> bytes:
    """The derived csv: UTF-8 without BOM, LF line ends, values as given."""
    buf = io.StringIO()
    df.to_csv(buf, index=False, lineterminator="\n")
    return buf.getvalue().encode("utf-8")


def text_pages(df: pd.DataFrame, rows_per_page: int = C.ROWS_PER_PAGE):
    """Text pages of a derived table with the capture sheet writer (zrh.capture.sheet_pages; sheet name `csv`)."""
    return C.sheet_pages([("csv", [list(df.columns)] + df.values.tolist())], rows_per_page=rows_per_page)


def pages_note(spans) -> str:
    return ", ".join(f"{n} p{a:03d}" + (f"-p{b:03d}" if b != a else "") for n, a, b in spans)


def read_manifest(root) -> pd.DataFrame:
    path = Path(root) / MANIFEST_CSV
    if not path.exists():
        raise DerivedError(f"{MANIFEST_CSV.as_posix()} not found")
    man = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(man.columns) != MANIFEST_COLUMNS:
        raise DerivedError(f"{MANIFEST_CSV.as_posix()}: header must be {','.join(MANIFEST_COLUMNS)}")
    return man
