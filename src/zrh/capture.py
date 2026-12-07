"""Per-disease captures of reference web pages and PDFs (Phase 2 Task 2).

A capture is one saved page, PDF or spreadsheet cited for one disease, identified as `<source_id>__<disease_id>`.
Its text lives at data_local/text/<capture_id>/pNNN.txt (an HTML page is one page, cite pdf_page = 1), so the quote
check reads it exactly as it reads a registered source. A capture inherits the side and rank of its base source in
the register and in zrh.governing; the capture rows are data/reference_captures.csv. Raw files go to
data_raw/captures/ and text to data_local/text/, both gitignored and never committed. A spreadsheet or csv the
author saves (Task 4e: the WAHIS export, the Taylor 2001 appendix) becomes text pages of tab-separated rows, one
page per sheet or per ROWS_PER_PAGE data rows, each page starting with the sheet's header row; the capture's note
lists each sheet's pages.
"""
from __future__ import annotations

import codecs
import csv
import datetime
import io
import re
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd

from zrh import REPO_ROOT
from zrh import sources as S

SEP = "__"
CAPTURE_COLUMNS = ["capture_id", "source_id", "disease_id", "url", "expect", "access_date", "local_file",
                   "sha256", "wayback_url", "status", "note"]
TARGET_COLUMNS = ["source_id", "disease_id", "url", "expect"]
STATUSES = {"captured", "author_needed", "failed"}
# A reference target is a page or a PDF. A literature capture (src/04d_capture_literature.py, zrh.literature; Task
# 4d, ADD-3) is the PubMed record set saved as `xml`, and only a literature source's rows may be `xml` (review M1).
TARGET_EXPECTS = ("pdf", "html")
LITERATURE_SOURCES = ("pubmed_india_2016_2026",)
LITERATURE_EXPECT = "xml"
# Task 4e: two reference sources may also be a spreadsheet or csv file the author saves. Only these sources may; every
# other reference target stays pdf or html.
AUTHOR_FILE_EXPECTS = {"wahis_animal_reports": ("xlsx", "csv"), "taylor_2001": ("xlsx", "xls", "csv")}
SHEET_EXPECTS = ("xlsx", "xls", "csv")
# Task 4h (ADD-6): derived tables (src/04e_derive_references.py) of page sources; their rows are csv. Listed by capture
# id, so no target or other capture of these sources may be csv.
DERIVED_CSV_CAPTURES = ("woah_disease_pages__index", "woah_terrestrial_manual__contents")
EXPECTS = TARGET_EXPECTS + SHEET_EXPECTS + (LITERATURE_EXPECT,)
ROWS_PER_PAGE = 200
OLE_MAGIC = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1"
MIN_HTML_CHARS = 200
# An HTML page that is a script shell, a block page or a cookie wall carries no evidence; the author saves it from a
# browser instead (status author_needed).
REFUSAL_MARKERS = ("enable javascript", "access denied", "cookies")
CAPTURES_CSV = Path("data") / "reference_captures.csv"
TARGETS_CSV = Path("data") / "reference_targets.csv"
CAPTURE_DIR = Path("data_raw") / "captures"
AUTHOR_DIR = Path("data_raw") / "author_downloads"
TEXT_DIR = Path("data_local") / "text"


def reference_expects(source_id: str) -> tuple[str, ...]:
    """The `expect` values a reference target (src/04_capture_reference.py) of this source may take."""
    return TARGET_EXPECTS + AUTHOR_FILE_EXPECTS.get(str(source_id), ())


def target_expects(source_id: str) -> tuple[str, ...]:
    """The `expect` values a capture row of this source may take: xml for a literature source (review M1)."""
    return (LITERATURE_EXPECT,) if str(source_id) in LITERATURE_SOURCES else reference_expects(source_id)


def capture_id(source_id: str, disease_id: str) -> str:
    return f"{source_id}{SEP}{disease_id}"


def is_capture_id(sid: str) -> bool:
    return SEP in str(sid)


def base_source_id(sid: str) -> str:
    """The register source_id a capture id belongs to; any other id is returned unchanged."""
    return str(sid).split(SEP, 1)[0]


def read_captures(root: Path = REPO_ROOT) -> pd.DataFrame:
    """data/reference_captures.csv as strings; an empty frame with the columns when the file is absent."""
    path = Path(root) / CAPTURES_CSV
    if not path.exists():
        return pd.DataFrame(columns=CAPTURE_COLUMNS)
    return pd.read_csv(path, dtype=str, keep_default_na=False)


class _Html(HTMLParser):
    SKIP = {"script", "style", "noscript", "nav", "template"}
    BREAK = {"p", "div", "br", "li", "ul", "ol", "tr", "table", "section", "article", "main", "header",
             "footer", "aside", "h1", "h2", "h3", "h4", "h5", "h6", "dt", "dd", "blockquote", "pre"}

    def __init__(self):
        super().__init__()
        self.out: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self._skip += 1
        elif tag in self.BREAK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self._skip = max(0, self._skip - 1)
        elif tag in self.BREAK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self._skip:
            self.out.append(data)


def html_to_text(html: str) -> str:
    """Visible text of a page: script, style, nav and noscript dropped, whitespace collapsed, one block per line."""
    p = _Html()
    p.feed(html)
    p.close()
    lines = (re.sub(r"\s+", " ", ln).strip() for ln in "".join(p.out).split("\n"))
    return "\n".join(ln for ln in lines if ln)


_META_CHARSET = re.compile(rb"<meta[^>]+charset\s*=\s*[\"']?\s*([A-Za-z0-9_.:-]+)", re.I)


def decode_html(data: bytes) -> str:
    """Decode a page by its BOM, then its <meta charset>, then UTF-8 (a charset sent in the HTTP header is not
    available: the fetcher returns bytes only). Undecodable bytes become U+FFFD as a last resort."""
    for bom, enc in ((codecs.BOM_UTF8, "utf-8-sig"), (codecs.BOM_UTF16_LE, "utf-16"),
                     (codecs.BOM_UTF16_BE, "utf-16")):
        if data.startswith(bom):
            return data.decode(enc, errors="replace")
    m = _META_CHARSET.search(data[:4096])
    if m:
        try:
            return data.decode(m.group(1).decode("ascii"), errors="replace")
        except (LookupError, UnicodeError):
            pass
    return data.decode("utf-8", errors="replace")


def looks_html(data: bytes) -> bool:
    """Markup that is plainly HTML although it does not start with a doctype or <html> (for example a comment)."""
    head = data[:4096].lower()
    return any(t in head for t in (b"<html", b"<head", b"<body", b"<!doctype html"))


def refusal_reason(text: str) -> str:
    """Why an HTML page's text is not usable evidence, or '' when it is."""
    if len(text) < MIN_HTML_CHARS:
        return f"page text is {len(text)} characters (< {MIN_HTML_CHARS}): a script shell or empty page"
    low = text.lower()
    for m in REFUSAL_MARKERS:
        if m in low:
            return f"page text contains {m!r}: a script, block or cookie page"
    return ""


class SheetError(ValueError):
    """A spreadsheet or csv file that cannot be turned into text pages."""


def decode_text(data: bytes) -> str | None:
    """A csv file's text (BOM, then UTF-8, then Windows-1252), or None when the bytes are not text."""
    for bom, enc in ((codecs.BOM_UTF8, "utf-8-sig"), (codecs.BOM_UTF16_LE, "utf-16"),
                     (codecs.BOM_UTF16_BE, "utf-16")):
        if data.startswith(bom):
            try:
                return data.decode(enc)
            except UnicodeError:
                return None
    if b"\0" in data[:4096]:
        return None
    for enc in ("utf-8", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeError:
            pass
    return None


def sheet_kind(data: bytes) -> str:
    """xlsx (a zip), xls (an OLE file), text, or other: what a file is, judged only for a spreadsheet target."""
    if data.startswith(b"PK\x03\x04"):
        return "xlsx"
    if data.startswith(OLE_MAGIC):
        return "xls"
    return "text" if decode_text(data) is not None else "other"


def _cell_text(v) -> str:
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    elif isinstance(v, datetime.datetime):
        v = v.date() if v.time() == datetime.time() else v.isoformat(sep=" ")
    if isinstance(v, datetime.date):
        v = v.isoformat()
    return re.sub(r"[\t\r\n]+", " ", str(v))


def sheet_pages(sheets, rows_per_page: int = ROWS_PER_PAGE) -> tuple[list[str], list[tuple[str, int, int]]]:
    """Text pages of (sheet name, rows) pairs: rows as tab-separated lines, empty rows and trailing empty cells
    dropped; the first remaining row is the header, repeated at the top of every page of its sheet; at most
    `rows_per_page` rows below it. A sheet with no rows gives no page. Also returns (sheet, first page, last page)."""
    pages: list[str] = []
    spans: list[tuple[str, int, int]] = []
    for name, rows in sheets:
        lines = []
        for r in rows:
            cells = [_cell_text(v) for v in r]
            while cells and not cells[-1].strip():
                cells.pop()
            if any(c.strip() for c in cells):
                lines.append("\t".join(cells))
        if not lines:
            continue
        header, body = lines[0], lines[1:]
        first = len(pages) + 1
        for i in range(0, max(len(body), 1), rows_per_page):
            pages.append("\n".join([header] + body[i:i + rows_per_page]))
        spans.append((str(name), first, len(pages)))
    return pages, spans


def write_text_pages(tdir: Path, pages: list[str]) -> None:
    """Write `pages` as tdir/p001.txt, p002.txt, ... (UTF-8), first removing any earlier p*.txt in the folder."""
    tdir = Path(tdir)
    tdir.mkdir(parents=True, exist_ok=True)
    for old in tdir.glob("p*.txt"):
        old.unlink()
    for i, page in enumerate(pages, start=1):
        (tdir / f"p{i:03d}.txt").write_text(page, encoding="utf-8")


def _xlsx_sheets(data: bytes):
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    try:
        return [(ws.title, [list(r) for r in ws.iter_rows(values_only=True)]) for ws in wb.worksheets]
    finally:
        wb.close()


def _xls_sheets(data: bytes):
    try:
        import xlrd
    except ImportError:
        raise SheetError("an .xls file needs the xlrd package, which is not installed: install xlrd, or save the "
                         "file again as xlsx or csv") from None
    book = xlrd.open_workbook(file_contents=data)

    def cell(c):
        if c.ctype == xlrd.XL_CELL_DATE:
            return xlrd.xldate_as_datetime(c.value, book.datemode)
        return None if c.ctype == xlrd.XL_CELL_EMPTY else c.value
    return [(sh.name, [[cell(c) for c in sh.row(i)] for i in range(sh.nrows)]) for sh in book.sheets()]


def _csv_sheets(data: bytes):
    text = decode_text(data)
    if text is None:
        raise SheetError("the csv file is not text")
    try:
        dialect = csv.Sniffer().sniff(text[:8192], delimiters=",;\t")
    except csv.Error:
        dialect = csv.excel
    return [("csv", list(csv.reader(io.StringIO(text, newline=""), dialect)))]


def spreadsheet_pages(data: bytes, expect: str) -> tuple[list[str], list[tuple[str, int, int]]]:
    """Text pages of an xlsx, xls or csv file (sheet_pages); SheetError when it has no rows."""
    reader = {"xlsx": _xlsx_sheets, "xls": _xls_sheets, "csv": _csv_sheets}[expect]
    pages, spans = sheet_pages(reader(data))
    if not pages:
        raise SheetError("the file has no rows")
    return pages, spans


def _row(target: dict, cid: str, **kw) -> dict:
    row = {c: "" for c in CAPTURE_COLUMNS}
    row.update(capture_id=cid, source_id=str(target.get("source_id", "")).strip(),
               disease_id=str(target.get("disease_id", "")).strip(), url=str(target.get("url", "")).strip(),
               expect=str(target.get("expect", "")).strip(), access_date=datetime.date.today().isoformat())
    row.update(kw)
    return row


def _rel(path: Path, root: Path) -> str:
    return path.resolve().relative_to(Path(root).resolve()).as_posix()


def capture_one(target: dict, root: Path, fetcher=None, existing: dict | None = None, wayback=None,
                author_file: Path | None = None) -> dict:
    """Capture one target and return its capture row; never raises for a bad page or a failed download.

    `fetcher(url) -> bytes` defaults to the registered-source downloader (inject one in tests). `existing` is the
    current row of this capture id: a `captured` row is returned unchanged, with no fetch. `wayback(url) -> str`
    is called only for a captured row; None skips it (wayback_url stays empty). `author_file` ingests a file the
    author saved in a browser instead of fetching; when it is absent the row is returned as it stands.
    """
    root = Path(root)
    if existing and existing.get("status") == "captured":
        return dict(existing)
    sid, did = str(target.get("source_id", "")).strip(), str(target.get("disease_id", "")).strip()
    expect = str(target.get("expect", "")).strip()
    cid = capture_id(sid, did)
    url = str(target.get("url", "")).strip()
    allowed = reference_expects(sid)
    if not sid or not did or SEP in sid or SEP in did or expect not in allowed or not url:
        return _row(target, cid, status="failed",
                    note=f"bad target: source_id, disease_id (no '{SEP}'), url and expect {'|'.join(allowed)} "
                         "are required")
    if author_file is not None:
        if not Path(author_file).exists():
            return dict(existing) if existing else _row(target, cid, status="author_needed",
                                                        note="waiting for the author's download")
        data, how = Path(author_file).read_bytes(), "author download"
    else:
        try:
            data, how = (fetcher or S._download)(url), "fetched"
        except Exception as exc:
            return _row(target, cid, status="failed", note=f"{type(exc).__name__}: {exc}")
    dest_dir = root / CAPTURE_DIR
    text_dir = root / TEXT_DIR
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "download"
        tmp.write_bytes(data)
        kind = S.sniff_kind(tmp)
        if kind == "other" and looks_html(data):
            kind = "html"
        if kind == "other" and expect in SHEET_EXPECTS:
            kind = sheet_kind(data)
            if kind == "text" and expect == "csv":
                kind = "csv"
        if kind != expect:
            # an HTML page where a PDF was expected is a block or error page: the author saves it from a browser
            return _row(target, cid, status="author_needed" if kind == "html" else "failed",
                        note=f"{how}: expected {expect}, got {kind} (likely a block or error page)")
        if expect == "html":
            text = html_to_text(decode_html(data))
            why = refusal_reason(text)
            if why:
                return _row(target, cid, status="author_needed", note=f"{how}: {why}")
        if expect in SHEET_EXPECTS:
            try:
                pages, spans = spreadsheet_pages(data, expect)
            except Exception as exc:
                return _row(target, cid, status="failed",
                            note=f"text extraction failed: {type(exc).__name__}: {exc}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / f"{cid}.{expect}"
        dest.write_bytes(data)
    try:
        if expect == "html":
            tdir = text_dir / cid
            tdir.mkdir(parents=True, exist_ok=True)
            (tdir / "p001.txt").write_text(text, encoding="utf-8")
        elif expect in SHEET_EXPECTS:
            write_text_pages(text_dir / cid, pages)
        else:
            S.extract_text(cid, dest, text_dir)
    except Exception as exc:
        return _row(target, cid, status="failed", note=f"text extraction failed: {type(exc).__name__}: {exc}")
    wb = wayback(url) if wayback is not None else ""
    note = how
    if expect in SHEET_EXPECTS:
        note += "; pages: " + ", ".join(f"{n} p{a:03d}" + (f"-p{b:03d}" if b != a else "") for n, a, b in spans)
    if wb and not wb.lower().startswith("http"):  # sources.wayback_save reports failure as text, never a URL
        note, wb = f"{how}; wayback save failed: {wb}", ""
    return _row(target, cid, local_file=_rel(dest, root), sha256=S.sha256_file(dest), wayback_url=wb,
                status="captured", note=note)


def validate_captures(captures: pd.DataFrame, register: pd.DataFrame, root: Path | None = None) -> list[str]:
    """Problems with the capture table; with `root`, each captured file must exist and match its sha256."""
    if list(captures.columns) != CAPTURE_COLUMNS:
        return [f"captures: header must be {','.join(CAPTURE_COLUMNS)}"]
    problems: list[str] = []
    for cid in captures.loc[captures["capture_id"].duplicated(keep=False), "capture_id"].unique():
        problems.append(f"duplicate capture_id: {cid}")
    known = set(register["source_id"])
    for _, r in captures.iterrows():
        cid = r["capture_id"]
        if cid != capture_id(r["source_id"], r["disease_id"]):
            problems.append(f"{cid}: capture_id must be {capture_id(r['source_id'], r['disease_id'])!r}")
        if r["source_id"] not in known:
            problems.append(f"{cid}: base source {r['source_id']!r} is not in the register")
        if r["status"] not in STATUSES:
            problems.append(f"{cid}: bad status {r['status']!r}")
        allowed = target_expects(r["source_id"]) + (("csv",) if cid in DERIVED_CSV_CAPTURES else ())
        if r["expect"] not in allowed:
            problems.append(f"{cid}: bad expect {r['expect']!r} (a {r['source_id']!r} row takes "
                            f"{' or '.join(allowed)})")
        if r["wayback_url"] and not r["wayback_url"].lower().startswith("http"):
            problems.append(f"{cid}: wayback_url must be blank or a URL, not {r['wayback_url']!r}")
        if r["status"] == "captured":
            if not r["local_file"] or not r["sha256"]:
                problems.append(f"{cid}: captured row needs local_file and sha256")
            elif root is not None:
                p = Path(root) / r["local_file"]
                if not p.exists():
                    problems.append(f"{cid}: local_file missing on disk: {r['local_file']}")
                elif S.sha256_file(p) != r["sha256"]:
                    problems.append(f"{cid}: sha256 mismatch with {r['local_file']}")
                if not (Path(root) / TEXT_DIR / cid / "p001.txt").exists():
                    problems.append(f"{cid}: text extract missing (data_local/text/{cid}/p001.txt)")
    return problems


def resolve_source(source_id: str, register: pd.DataFrame, captures: pd.DataFrame) -> pd.Series:
    """The register row of a source; for a capture id, the register row of its base source (side and rank are
    inherited). KeyError naming the id when it is neither."""
    reg = register.set_index("source_id", drop=False)
    if source_id in reg.index:
        return reg.loc[source_id]
    caps = captures.set_index("capture_id", drop=False) if len(captures) else captures
    if len(captures) and source_id in caps.index:
        base = caps.loc[source_id, "source_id"]
        if base in reg.index:
            return reg.loc[base]
        raise KeyError(f"{source_id}: its base source {base!r} is not in the register")
    raise KeyError(f"{source_id}: neither a registered source nor a captured capture id")


def merge_block(text: str, start: str, end: str, block: str, title: str = "# Author downloads") -> str:
    """`text` with the block between the markers replaced (or appended); hand-written text is kept."""
    if not text:
        return f"{title}\n\n{block}\n"
    if start in text and end in text:
        head, rest = text.split(start, 1)
        return head + block + rest.split(end, 1)[1]
    return text.rstrip("\n") + "\n\n" + block + "\n"


def run_targets(targets: pd.DataFrame, captures: pd.DataFrame, root: Path, fetcher=None, wayback=None,
                ingest_author: bool = False, save=None) -> pd.DataFrame:
    """One capture row per target (target order), then any prior row whose target is gone. A `captured` row is never
    touched. A normal run fetches targets with no row or a `failed` row; `author_needed` rows wait for the author's
    file, which `ingest_author` reads from data_raw/author_downloads/<capture_id>.<expect>
    (a file of another type is not read). `save(frame)` is
    called after every target with the table so far, so a crash loses at most the target in progress."""
    root = Path(root)
    prior = {r["capture_id"]: r for r in captures.to_dict("records")}
    out: dict[str, dict] = {}
    for t in targets.to_dict("records"):
        cid = capture_id(str(t["source_id"]).strip(), str(t["disease_id"]).strip())
        old = prior.get(cid)
        if old and old["status"] == "captured":
            out[cid] = dict(old)
        elif ingest_author:
            found = sorted((root / AUTHOR_DIR).glob(f"{cid}.*")) if (root / AUTHOR_DIR).exists() else []
            found = [f for f in found if f.suffix.lstrip(".") == str(t["expect"]).strip()]
            out[cid] = capture_one(t, root, existing=old, wayback=wayback,
                                   author_file=found[0] if found else Path(root / AUTHOR_DIR / f"{cid}.none"))
        elif old and old["status"] == "author_needed":
            out[cid] = dict(old)
        else:
            out[cid] = capture_one(t, root, fetcher=fetcher, existing=old, wayback=wayback)
        if save is not None:
            rest = {k: v for k, v in prior.items() if k not in out}
            save(pd.DataFrame(list(out.values()) + list(rest.values()), columns=CAPTURE_COLUMNS))
    for cid, old in prior.items():
        out.setdefault(cid, dict(old))
    return pd.DataFrame(list(out.values()), columns=CAPTURE_COLUMNS)
