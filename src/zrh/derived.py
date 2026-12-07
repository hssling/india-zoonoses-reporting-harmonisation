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
- WOAH indexes (Task 4h; ADD-6), the evidence for manual 9.3 `woah=no_page`: the animal-diseases index (14 captured
  pages) as one row per distinct disease-page URL with its link text and index page (first occurrence kept; the build
  stops unless all 14 pages are inputs or on a page with no disease link), and the Terrestrial Manual contents page
  as one row per `Chapter x.y.z.` (title, a trailing "(version adopted in ...)" kept verbatim in `adopted`, the
  chapter link; the build stops on no chapter row or a repeated chapter number). A row count pinned in the manifest
  (`rows`) is checked by src/04e_derive_references.py.
"""
from __future__ import annotations

import io
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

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

WOAH_INDEX_PAGES = 14  # the animal-diseases index, ?_paged=1..14 (page 15 lists none; controller check 7 Dec 2026)
WOAH_INDEX_COLUMNS = ["title", "url", "index_page"]
WOAH_MANUAL_COLUMNS = ["chapter", "title", "adopted", "url"]
WOAH_MANUAL_CONTENTS_URL = "https://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/A_summry.htm"
_WOAH_SITE = "https://www.woah.org/"
_WOAH_DISEASE_URL = re.compile(r"https://www\.woah\.org/en/disease/[^/?#\s]+/")
_INDEX_STEM = re.compile(r"__index_p(\d+)$")
_CHAPTER = re.compile(r"Chapter\s+(\d+(?:\.\d+)+)\.?")
_ADOPTED = re.compile(r"^(.*?)\s*\(((?:version )?adopted[^()]*)\)$", re.I)

MANIFEST_CSV = Path("data") / "derived_references.csv"
# `rows` pins a derived table's row count (blank = not pinned; Task 4h, ADD-6); every input row of one derived id
# carries the same value.
MANIFEST_COLUMNS = ["derived_capture_id", "input", "input_sha256", "rule", "rows"]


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


# ---------------------------------------------------------------- WOAH indexes (Task 4h; ADD-6)

def _collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


class _Anchors(HTMLParser):
    """Every <a href> with its text (nested tags' text included; entities decoded), and every table row as its cells,
    each cell (text, [(href, link text)])."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links: list[tuple[str, str]] = []
        self.rows: list[list[tuple[str, list[str]]]] = []
        self._a: list | None = None
        self._row: list | None = None
        self._cell: list | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            self._a = [href, []] if href is not None else None
        elif tag == "tr":
            self._end_row()
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._end_cell()
            self._cell = [[], []]

    def handle_endtag(self, tag):
        if tag == "a" and self._a is not None:
            link = (self._a[0], _collapse("".join(self._a[1])))
            self.links.append(link)
            if self._cell is not None:
                self._cell[1].append(link)
            self._a = None
        elif tag in ("td", "th"):
            self._end_cell()
        elif tag in ("tr", "table"):
            self._end_row()

    def handle_data(self, data):
        if self._a is not None:
            self._a[1].append(data)
        if self._cell is not None:
            self._cell[0].append(data)

    def _end_cell(self):
        if self._cell is not None and self._row is not None:
            self._row.append((_collapse("".join(self._cell[0])), self._cell[1]))
        self._cell = None

    def _end_row(self):
        self._end_cell()
        if self._row:
            self.rows.append(self._row)
        self._row = None

    def close(self):
        super().close()
        self._end_row()


def _anchors(html: str) -> _Anchors:
    p = _Anchors()
    p.feed(html)
    p.close()
    return p


def woah_index_links(html: str) -> list[tuple[str, str]]:
    """(link text, absolute url) of every WOAH disease-page link (https://www.woah.org/en/disease/<slug>/) on an
    animal-diseases index page, in page order; the text is the link text as shown (entities decoded, whitespace
    collapsed). DerivedError on a disease link with no text."""
    out = []
    for href, text in _anchors(html).links:
        url = urljoin(_WOAH_SITE, href.strip())
        if not _WOAH_DISEASE_URL.fullmatch(url):
            continue
        if not text:
            raise DerivedError(f"WOAH index: disease link {url} has no link text")
        out.append((text, url))
    return out


def woah_disease_index(paths, pages: int = WOAH_INDEX_PAGES) -> pd.DataFrame:
    """One row per distinct disease URL over the index pages (title as shown, url, index_page), first occurrence kept.
    `paths` must be the captures `..__index_p01` .. `..__index_pNN` (NN = `pages`), in that order; a page with no
    disease link stops the build (a block or empty page)."""
    nums = []
    for p in paths:
        m = _INDEX_STEM.search(Path(p).stem)
        nums.append(int(m.group(1)) if m else None)
    if nums != list(range(1, pages + 1)):
        raise DerivedError(f"WOAH index: needs the {pages} index pages p01-p{pages:02d} in order as inputs, got "
                           f"{[Path(p).name for p in paths]}")
    rows, seen = [], set()
    for n, p in zip(nums, paths):
        links = woah_index_links(C.decode_html(Path(p).read_bytes()))
        if not links:
            raise DerivedError(f"WOAH index page {n}: no disease link (a block or empty page)")
        for title, url in links:
            if url not in seen:
                seen.add(url)
                rows.append([title, url, str(n)])
    return pd.DataFrame(rows, columns=WOAH_INDEX_COLUMNS)


def woah_manual_contents(path, base_url: str = WOAH_MANUAL_CONTENTS_URL) -> pd.DataFrame:
    """Every `Chapter x.y.z.` row of the Terrestrial Manual contents page: chapter number, title as printed with a
    trailing "(version adopted in ...)" moved verbatim (without its brackets) to `adopted`, and the chapter link (the
    row's first link with text: WOAH leaves empty links to superseded PDFs, sometimes before it) made absolute against
    `base_url`. DerivedError when no chapter row is found, a chapter number repeats, or a chapter row
    has no link or no title."""
    rows, seen = [], set()
    for cells in _anchors(C.decode_html(Path(path).read_bytes())).rows:
        for i, (text, _) in enumerate(cells):
            m = _CHAPTER.fullmatch(text)
            if m:
                break
        else:
            continue
        chapter = m.group(1)
        if chapter in seen:
            raise DerivedError(f"WOAH Terrestrial Manual contents: chapter {chapter} appears more than once")
        seen.add(chapter)
        rest = [c for c in cells[i + 1:] if c[0] or c[1]]
        hrefs = [h for _, links in cells[i:] for h, t in links if t]
        if not hrefs:
            raise DerivedError(f"WOAH Terrestrial Manual contents: chapter {chapter} has no link")
        title = _collapse(" ".join(t for t, _ in rest))
        adopted = ""
        a = _ADOPTED.match(title)
        if a:
            title, adopted = a.group(1), a.group(2)
        if not title:
            raise DerivedError(f"WOAH Terrestrial Manual contents: chapter {chapter} has no title")
        rows.append([chapter, title, adopted, urljoin(base_url, hrefs[0].strip())])
    if not rows:
        raise DerivedError("WOAH Terrestrial Manual contents: no 'Chapter x.y.z.' row found")
    return pd.DataFrame(rows, columns=WOAH_MANUAL_COLUMNS)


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
