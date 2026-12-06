"""Pre-registered PubMed capture for the endemicity legs of coding manual 9.4 (Task 4d; ruling P2-R48; ADD-3).

One capture per disease, capture id `pubmed_india_2016_2026__<disease_id>` (zrh.capture), of the PubMed records the
pre-registered query returns: `(<terms>) AND (India[mh] OR India[tiab]) AND ("2016/01/01"[dp] : "2026/12/31"[dp])`.
`terms` come from data/literature_queries.csv (`disease_id,terms,query`), written with default terms by
`write_queries` (never overwriting a row) and edited by the controller before the file is committed and searched.

Search: NCBI E-utilities esearch (usehistory, publication-date order, at most 1000 ids; the total count recorded),
then efetch of the abstracts as XML, at most 3 requests a second, with `tool=zrh_study12` and no e-mail address or
other personal detail, under a fixed User-Agent that names the tool only.

Capture: the efetch XML (the esearch XML when there are no hits) is saved as data_raw/captures/<capture_id>.xml (the
esearch answer also as <capture_id>.esearch.xml), and its records as text pages data_local/text/<capture_id>/pNNN.txt,
25 records a page, sorted by PMID descending, each record its `PMID`, `year`, `title`, `journal` and `abstract`
lines. Page 1 starts with a header line giving the query, the search date and the total count (and, above the cap,
that only the first 1000 were captured). A query with no hits is still captured (header only), so "no report" is
evidenced. No network access happens in this module unless the default fetcher is used.
"""
from __future__ import annotations

import datetime
import re
import time
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd

from zrh import capture as C
from zrh import sources as S

SOURCE_ID = "pubmed_india_2016_2026"
QUERY_TEMPLATE = '({terms}) AND (India[mh] OR India[tiab]) AND ("2016/01/01"[dp] : "2026/12/31"[dp])'
QUERY_COLUMNS = ["disease_id", "terms", "query"]
QUERIES_CSV = Path("data") / "literature_queries.csv"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "zrh_study12"
USER_AGENT = TOOL  # names the tool only: no e-mail address, no person, no institution
RETMAX_CAP = 1000
PAGE_RECORDS = 25
MAX_PER_SECOND = 3
EXPECT = "xml"
PUBMED_SEARCH_URL = "https://pubmed.ncbi.nlm.nih.gov/?term="
RECORD_FIELDS = ("PMID", "year", "title", "journal", "abstract")
LEADING_WORDS = re.compile(r"^\s*(?:infection|infestation)\s+with\s+", re.I)
# Footnote markers printed on list entries (as in the stage A checker, ADD-2/Task 4c); `*` is also PubMed's
# truncation wildcard, so it never reaches a phrase.
FOOTNOTE_MARKS = "†‡*^¹²³⁰⁴⁵⁶⁷⁸⁹"


# ---------------------------------------------------------------- queries

def build_query(terms: str) -> str:
    """The pre-registered query for one disease's search terms (PubMed syntax)."""
    return QUERY_TEMPLATE.format(terms=terms)


def _clean_name(name: str) -> str:
    s = str(name)
    prev = None
    while prev != s:  # innermost bracketed parts first, so nested brackets go too
        prev, s = s, re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", s)
    s = re.split(r"[(\[]", s, maxsplit=1)[0]  # an unclosed bracket: drop from it to the end
    s = s.replace(")", " ").replace("]", " ").replace('"', " ")
    s = s.translate({ord(c): None for c in FOOTNOTE_MARKS})
    s = LEADING_WORDS.sub("", s)
    return re.sub(r"\s+", " ", s).strip(" .,;:")


def default_terms(disease_id: str, synonyms: pd.DataFrame) -> str:
    """The distinct printed names of `disease_id` in the synonym table, bracketed parts and a leading "Infection
    with" / "Infestation with" removed (footnote markers, double quotes and end punctuation too), each as a quoted
    [tiab] phrase, OR-joined, sorted without regard to case. ValueError when the id has no usable name."""
    names: dict[str, str] = {}
    for v in synonyms.loc[synonyms["disease_id"] == disease_id, "name_variant"]:
        c = _clean_name(v)
        if c:
            names.setdefault(c.casefold(), c)
    if not names:
        raise ValueError(f"{disease_id}: no printed name in data/disease_synonyms.csv to build default terms from")
    return " OR ".join(f'"{names[k]}"[tiab]' for k in sorted(names))


def read_queries(root: Path) -> pd.DataFrame:
    path = Path(root) / QUERIES_CSV
    if not path.exists():
        return pd.DataFrame(columns=QUERY_COLUMNS)
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    if list(df.columns) != QUERY_COLUMNS:
        raise ValueError(f"{QUERIES_CSV.as_posix()}: header must be {','.join(QUERY_COLUMNS)}")
    return df


def query_problems(queries: pd.DataFrame) -> list[str]:
    """A row whose `query` is not the template applied to its `terms`, empty terms, or a repeated disease_id."""
    out = [f"{QUERIES_CSV.as_posix()}: {d} has {n} rows" for d, n in queries["disease_id"].value_counts().items()
           if n > 1]
    for _, r in queries.iterrows():
        if not str(r["terms"]).strip():
            out.append(f"{QUERIES_CSV.as_posix()}: {r['disease_id']} has empty terms")
        elif r["query"] != build_query(r["terms"]):
            out.append(f"{QUERIES_CSV.as_posix()}: {r['disease_id']} query is not the template applied to its terms; "
                       f"it must be {build_query(r['terms'])!r}")
    return out


def write_queries(root: Path, ids, synonyms: pd.DataFrame) -> list[str]:
    """Append a default row for each id that has none; an existing row is never changed. Returns the ids added."""
    root = Path(root)
    path = root / QUERIES_CSV
    have = read_queries(root)
    known = set(have["disease_id"])
    new = []
    for d in ids:
        if d in known:
            continue
        terms = default_terms(d, synonyms)
        new.append({"disease_id": d, "terms": terms, "query": build_query(terms)})
        known.add(d)
    if not new:
        return []
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = pd.DataFrame(new, columns=QUERY_COLUMNS)
    if path.exists():  # append: the bytes of every existing row stay as they are
        text = path.read_bytes().decode("utf-8")
        eol = "\r\n" if "\r\n" in text else "\n"
        with open(path, "a", encoding="utf-8", newline="") as fh:
            if text and not text.endswith(("\n", "\r")):
                fh.write(eol)
            fh.write(rows.to_csv(index=False, header=False, lineterminator=eol))
    else:
        rows.to_csv(path, index=False, lineterminator="\n")
    return [r["disease_id"] for r in new]


# ---------------------------------------------------------------- E-utilities

class Throttle:
    """At most `per_second` requests a second (NCBI's limit without an API key is 3)."""

    def __init__(self, per_second: int = MAX_PER_SECOND, clock=time.monotonic, sleep=time.sleep):
        self.gap, self.clock, self.sleep, self.last = 1.0 / per_second + 0.01, clock, sleep, None

    def wait(self) -> None:
        if self.last is not None:
            left = self.gap - (self.clock() - self.last)
            if left > 0:
                self.sleep(left)
        self.last = self.clock()


def http_get(url: str, params: dict) -> bytes:
    """The default fetcher: one GET with the fixed User-Agent (no personal detail anywhere in the request)."""
    import requests
    resp = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=S.TIMEOUT * 2)
    resp.raise_for_status()
    return resp.content


def esearch_params(query: str) -> dict:
    return {"db": "pubmed", "term": query, "usehistory": "y", "retmax": str(RETMAX_CAP), "sort": "pub_date",
            "tool": TOOL}


def efetch_params(webenv: str, query_key: str, retmax: int) -> dict:
    return {"db": "pubmed", "query_key": query_key, "WebEnv": webenv, "retstart": "0", "retmax": str(retmax),
            "rettype": "abstract", "retmode": "xml", "tool": TOOL}


def _xml(data: bytes):
    """Parse an E-utilities answer. The standard parser never fetches an external entity and expat >= 2.4.1 limits
    entity expansion; a document that declares its own entities is refused all the same (PubMed declares none)."""
    if b"<!ENTITY" in data:
        raise ValueError("the answer declares XML entities; refused")
    return ET.fromstring(data)


def parse_esearch(data: bytes) -> dict:
    root = _xml(data)
    err = root.findtext("ERROR")
    if err:
        raise ValueError(f"esearch error: {err}")
    count = root.findtext("Count")
    if count is None or not count.strip().isdigit():
        raise ValueError("esearch answer has no Count")
    warnings = [f"{el.tag}: {' '.join(el.itertext()).strip()}"
                for lst in ("ErrorList", "WarningList") for e in root.findall(lst) for el in e
                if " ".join(el.itertext()).strip()]
    return {"count": int(count), "webenv": root.findtext("WebEnv") or "", "query_key": root.findtext("QueryKey") or "",
            "ids": [i.text.strip() for i in root.findall("IdList/Id") if i.text], "warnings": warnings}


def _text(el) -> str:
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip() if el is not None else ""


def _year(art) -> str:
    """The issue's publication year (its MedlineDate when it has no Year), else the electronic or book date."""
    for path in (".//Journal/JournalIssue/PubDate/Year", ".//Journal/JournalIssue/PubDate/MedlineDate",
                 ".//ArticleDate/Year", ".//Book/PubDate/Year"):
        m = re.search(r"\d{4}", art.findtext(path) or "")
        if m:
            return m.group(0)
    return ""


def parse_efetch(data: bytes) -> list[dict]:
    """One dict per PubMed record (journal article or book record) with the RECORD_FIELDS."""
    out = []
    for art in _xml(data):
        if art.tag not in ("PubmedArticle", "PubmedBookArticle"):
            continue
        pmid = _text(art.find("MedlineCitation/PMID")) or _text(art.find("BookDocument/PMID"))
        title = _text(art.find(".//ArticleTitle")) or _text(art.find(".//BookTitle"))
        journal = _text(art.find(".//Journal/Title")) or _text(art.find(".//Journal/ISOAbbreviation")) \
            or _text(art.find(".//Book/BookTitle"))
        parts = []
        for a in art.findall(".//Abstract/AbstractText"):
            t = _text(a)
            if t:
                parts.append(f"{a.get('Label')}: {t}" if a.get("Label") else t)
        out.append({"PMID": pmid, "year": _year(art), "title": title, "journal": journal,
                    "abstract": " ".join(parts)})
    return out


# ---------------------------------------------------------------- text pages

def _pmid_key(rec: dict):
    p = str(rec["PMID"])
    return (1, int(p)) if p.isdigit() else (0, 0)


def header_line(query: str, search_date: str, count: int, captured: int) -> str:
    line = f"PubMed query: {query} | search date: {search_date} | total count: {count}"
    if count > RETMAX_CAP:
        line += (f" | captured: the first {captured} of {count} records (cap {RETMAX_CAP}; PubMed publication-date "
                 "order)")
    return line


def text_pages(query: str, search_date: str, count: int, records: list[dict], warnings=()) -> list[str]:
    """The text pages of one capture: records sorted by PMID descending, PAGE_RECORDS a page; page 1 starts with the
    header line (and a line of PubMed's warnings, if any). No records: one page with the header only."""
    head = [header_line(query, search_date, count, len(records))]
    if warnings:
        head.append("PubMed warnings: " + " | ".join(warnings))
    recs = sorted(records, key=_pmid_key, reverse=True)
    blocks = ["\n".join(f"{f}: {r[f]}" for f in RECORD_FIELDS) for r in recs]
    pages = [blocks[i:i + PAGE_RECORDS] for i in range(0, len(blocks), PAGE_RECORDS)] or [[]]
    out = []
    for i, page in enumerate(pages):
        parts = (["\n".join(head)] if i == 0 else []) + page
        out.append("\n\n".join(parts) + "\n")
    return out


# ---------------------------------------------------------------- capture

def search_url(query: str) -> str:
    return PUBMED_SEARCH_URL + quote_plus(query)


def _row(disease_id: str, query: str, search_date: str, **kw) -> dict:
    row = {c: "" for c in C.CAPTURE_COLUMNS}
    row.update(capture_id=C.capture_id(SOURCE_ID, disease_id), source_id=SOURCE_ID, disease_id=disease_id,
               url=search_url(query), expect=EXPECT, access_date=search_date)
    row.update(kw)
    return row


def search(query: str, fetcher, throttle: Throttle) -> tuple[dict, bytes, bytes | None]:
    """(esearch result, esearch bytes, efetch bytes or None when there are no hits)."""
    throttle.wait()
    es_raw = fetcher(EUTILS + "esearch.fcgi", esearch_params(query))
    es = parse_esearch(es_raw)
    n = min(es["count"], RETMAX_CAP)
    if n == 0:
        return es, es_raw, None
    if not es["webenv"] or not es["query_key"]:
        raise ValueError("esearch answer has no WebEnv/QueryKey (usehistory)")
    throttle.wait()
    return es, es_raw, fetcher(EUTILS + "efetch.fcgi", efetch_params(es["webenv"], es["query_key"], n))


def capture_disease(disease_id: str, query: str, root: Path, fetcher=None, throttle: Throttle | None = None,
                    today: datetime.date | None = None) -> dict:
    """Search and capture one disease; returns its capture row (status `captured` or `failed`, never raises)."""
    root = Path(root)
    search_date = (today or datetime.date.today()).isoformat()
    cid = C.capture_id(SOURCE_ID, disease_id)
    try:
        es, es_raw, ef_raw = search(query, fetcher or http_get, throttle or Throttle())
        records = parse_efetch(ef_raw) if ef_raw is not None else []
    except Exception as exc:
        return _row(disease_id, query, search_date, status="failed", note=f"{type(exc).__name__}: {exc}")
    dest_dir = root / C.CAPTURE_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{cid}.{EXPECT}"
    dest.write_bytes(ef_raw if ef_raw is not None else es_raw)
    (dest_dir / f"{cid}.esearch.xml").write_bytes(es_raw)
    tdir = root / C.TEXT_DIR / cid
    tdir.mkdir(parents=True, exist_ok=True)
    for old in tdir.glob("p*.txt"):  # pages of an earlier failed attempt
        old.unlink()
    pages = text_pages(query, search_date, es["count"], records, es["warnings"])
    for i, page in enumerate(pages, start=1):
        (tdir / f"p{i:03d}.txt").write_text(page, encoding="utf-8")
    note = (f"E-utilities esearch+efetch (tool={TOOL}); total count {es['count']}; {len(records)} records in "
            f"{len(pages)} text page(s) of {PAGE_RECORDS}")
    if es["count"] == 0:
        note += "; no hits: header-only capture (evidence of no report)"
    if es["count"] > RETMAX_CAP:
        note += (f"; count above the cap of {RETMAX_CAP}: only the first {RETMAX_CAP} in PubMed publication-date "
                 "order were captured")
    expected = min(es["count"], RETMAX_CAP)
    if ef_raw is not None and len(records) != expected:
        note += f"; efetch returned {len(records)} records for {expected} ids"
    if es["warnings"]:
        note += "; PubMed warnings: " + " | ".join(es["warnings"])
    return _row(disease_id, query, search_date, local_file=dest.resolve().relative_to(root.resolve()).as_posix(),
                sha256=S.sha256_file(dest), status="captured", note=note)


def merge_rows(captures: pd.DataFrame, rows: list[dict]) -> pd.DataFrame:
    """The capture table with `rows` replacing the rows of the same capture id in place (appended when new); every
    other row is kept as it is."""
    new = {r["capture_id"]: r for r in rows}
    out = [new.pop(r["capture_id"], r) for r in captures.to_dict("records")]
    return pd.DataFrame(out + list(new.values()), columns=C.CAPTURE_COLUMNS)
