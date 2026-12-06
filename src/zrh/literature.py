"""Pre-registered PubMed capture for the endemicity legs of coding manual 9.4 (Task 4d; ruling P2-R48; ADD-3).

One capture per disease, capture id `pubmed_india_2016_2026__<disease_id>` (zrh.capture), of the PubMed records the
pre-registered query returns: `(<terms>) AND (India[mh] OR India[tiab]) AND ("2016/01/01"[dp] : "2026/12/31"[dp])`.
`terms` come from data/literature_queries.csv (`disease_id,terms,query`), written with default terms by
`write_queries` (never overwriting a row) and edited by the controller before the file is committed and searched.

Search (ruling P2-R55, stratified by year so that the endemic class, reports in 3 or more calendar years, can be
shown): per disease one esearch over the whole window (count only) and one per publication year 2016-2026 with the
same terms and India filter and `"YYYY/01/01"[dp] : "YYYY/12/31"[dp]`; each year's count, QueryTranslation, warnings
and errors are kept; then one efetch per year of the abstracts (XML) of at most 100 records, the highest PMIDs of the
year. At most 3 requests a second across everything, with `tool=zrh_study12` and no e-mail address or other personal
detail, under a fixed User-Agent that names the tool only.

Capture: every E-utilities answer, verbatim as escaped text with its request, in one file
data_raw/captures/<capture_id>.xml; text pages data_local/text/<capture_id>/pNNN.txt of 25 records, grouped by year
(2016 first; within a year PMID descending; a year with no hits is the line `YYYY: 0 records`), each record its
`PMID`, `year`, `title`, `journal` and `abstract` lines. Page 1 starts with the header: the query template with the
stored terms, the search date, the 11 per-year counts, the whole-window count, and each search's query translation,
warnings and errors. A disease with no hits is still captured (header and year lines only), so "no report" is
evidenced.

Fail closed (review I1, I2; rulings P2-R54, P2-R55): the whole row is `failed`, nothing is saved, and a re-run
retries it, when any search or fetch fails or answers with an error, when a year's efetch does not return exactly the
PMIDs asked for, or when PubMed reports a term as not found or ignored in any search (any ErrorList item; a
PhraseIgnored or QuotedPhraseNotFound warning). No network access happens in this module unless the default fetcher
is used.
"""
from __future__ import annotations

import datetime
import re
import time
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape, quoteattr
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd

from zrh import capture as C
from zrh import sources as S

SOURCE_ID = C.LITERATURE_SOURCES[0]  # "pubmed_india_2016_2026"
QUERY_TEMPLATE = '({terms}) AND (India[mh] OR India[tiab]) AND ("2016/01/01"[dp] : "2026/12/31"[dp])'
QUERY_COLUMNS = ["disease_id", "terms", "query"]
QUERIES_CSV = Path("data") / "literature_queries.csv"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "zrh_study12"
USER_AGENT = TOOL  # names the tool only: no e-mail address, no person, no institution
# Ruling P2-R55: one search per publication year, at most YEAR_CAP records a year (the highest PMIDs among the
# first ID_POOL ids esearch returns).
YEARS = tuple(range(2016, 2027))
YEAR_CAP = 100
ID_POOL = 10000
PAGE_RECORDS = 25
MAX_PER_SECOND = 3
EXPECT = C.LITERATURE_EXPECT  # "xml"
PUBMED_SEARCH_URL = "https://pubmed.ncbi.nlm.nih.gov/?term="
RECORD_FIELDS = ("PMID", "year", "title", "journal", "abstract")
LEADING_WORDS = re.compile(r"^\s*(?:infection|infestation)\s+with\s+", re.I)
# Footnote markers printed on list entries (as in the stage A checker, ADD-2/Task 4c); `*` is also PubMed's
# truncation wildcard, so it never reaches a phrase.
FOOTNOTE_MARKS = "†‡*^¹²³⁰⁴⁵⁶⁷⁸⁹"


# ---------------------------------------------------------------- queries

def build_query(terms: str) -> str:
    """The pre-registered whole-window query for one disease's search terms (PubMed syntax); the stored `query`."""
    return QUERY_TEMPLATE.format(terms=terms)


YEAR_TEMPLATE = '({terms}) AND (India[mh] OR India[tiab]) AND ("{year}/01/01"[dp] : "{year}/12/31"[dp])'


def year_query(terms: str, year) -> str:
    """The query of one publication year (ruling P2-R55): the same terms and India filter, [dp] = that year."""
    return YEAR_TEMPLATE.format(terms=terms, year=year)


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


def esearch_params(query: str, retmax: int = ID_POOL) -> dict:
    """One esearch: the ids only (no history), at most `retmax` of them; retmax 0 gives the count alone."""
    return {"db": "pubmed", "term": query, "retmax": str(retmax), "tool": TOOL}


def efetch_params(pmids) -> dict:
    """One efetch of the abstracts of the given PMIDs, as XML."""
    return {"db": "pubmed", "id": ",".join(pmids), "rettype": "abstract", "retmode": "xml", "tool": TOOL}


def _xml(data: bytes):
    """Parse an E-utilities answer. The standard parser never fetches an external entity and expat >= 2.4.1 limits
    entity expansion; a document that declares its own entities is refused all the same (PubMed declares none)."""
    if b"<!ENTITY" in data:
        raise ValueError("the answer declares XML entities; refused")
    return ET.fromstring(data)


# PubMed's messages that a term of the query was not used: every ErrorList item (PhraseNotFound, FieldNotFound, ...)
# and these WarningList items. OutputMessage and other warnings are recorded but do not fail a capture.
DROPPED_WARNINGS = ("PhraseIgnored", "QuotedPhraseNotFound")


def _items(root, name: str) -> list[str]:
    return [f"{el.tag}: {_text(el)}" for lst in root.findall(name) for el in lst if _text(el)]


def parse_esearch(data: bytes) -> dict:
    """Count, history keys, ids, QueryTranslation, `errors` (ErrorList), `warnings` (WarningList) and `dropped` (the
    messages that a term was not used: all errors, and the DROPPED_WARNINGS)."""
    root = _xml(data)
    if root.tag != "eSearchResult":
        raise ValueError(f"esearch answer is <{root.tag}>, not <eSearchResult>")
    err = _text(root.find("ERROR"))
    if err:
        raise ValueError(f"esearch error: {err}")
    count = root.findtext("Count")
    if count is None or not count.strip().isdigit():
        raise ValueError("esearch answer has no Count")
    errors, warnings = _items(root, "ErrorList"), _items(root, "WarningList")
    dropped = errors + [w for w in warnings if w.split(":", 1)[0] in DROPPED_WARNINGS]
    return {"count": int(count), "webenv": root.findtext("WebEnv") or "", "query_key": root.findtext("QueryKey") or "",
            "ids": [i.text.strip() for i in root.findall("IdList/Id") if i.text],
            "translation": _text(root.find("QueryTranslation")), "errors": errors, "warnings": warnings,
            "dropped": dropped}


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
    """One dict per PubMed record (journal article or book record) with the RECORD_FIELDS. ValueError when the
    answer is not a <PubmedArticleSet> or holds an ERROR element (review I1)."""
    root = _xml(data)
    if root.tag != "PubmedArticleSet":
        err = _text(root.find(".//ERROR"))
        raise ValueError(f"efetch answer is <{root.tag}>, not <PubmedArticleSet>" + (f": {err}" if err else ""))
    err = [_text(e) for e in root.iter("ERROR")]
    if err:
        raise ValueError(f"efetch error: {' | '.join(err)}")
    out = []
    for art in root:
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


def newest(ids, n: int = YEAR_CAP) -> list[str]:
    """The `n` highest PMIDs, highest first (ruling P2-R55: newest PMIDs first within a year)."""
    return sorted(set(ids), key=lambda p: (1, int(p)) if p.isdigit() else (0, 0), reverse=True)[:n]


def _messages(es: dict) -> str:
    out = f"query translation: {es['translation']}"
    if es["warnings"]:
        out += " | PubMed warnings: " + "; ".join(es["warnings"])
    if es["errors"]:
        out += " | PubMed errors: " + "; ".join(es["errors"])
    return out


def header_lines(terms: str, search_date: str, window: dict, years: dict[int, dict]) -> list[str]:
    """Page 1's header (ruling P2-R55; review I2): the query template with the stored terms, the search date, the 11
    per-year counts, the whole-window count, and each search's PubMed query translation, warnings and errors."""
    counts = "; ".join(f"{y}: {years[y]['count']}" for y in YEARS)
    out = [f"PubMed query: {year_query(terms, 'YYYY')} for YYYY = {YEARS[0]} to {YEARS[-1]}, one search per year | "
           f"search date: {search_date}",
           f"per-year counts: {counts} | at most {YEAR_CAP} records a year, highest PMIDs first",
           f"whole window {YEARS[0]}-{YEARS[-1]}: count {window['count']} | {_messages(window)}"]
    for y in YEARS:
        es = years[y]
        line = f"{y}: count {es['count']} | {_messages(es)}"
        if es["count"] > ID_POOL:
            line += f" | the {YEAR_CAP} highest PMIDs were chosen among the first {ID_POOL} ids PubMed returned"
        out.append(line)
    return out


def text_pages(terms: str, search_date: str, window: dict, years: dict[int, dict],
               records: dict[int, list[dict]]) -> list[str]:
    """The text pages of one capture: years in order 2016-2026, each year's records sorted by PMID descending,
    PAGE_RECORDS records a page; a year starts with a line `YYYY: n records (of count)` (`YYYY: 0 records` when it has
    none) and a year that runs on to the next page repeats `YYYY (continued)`. Page 1 starts with the header."""
    pages: list[list[str]] = [["\n".join(header_lines(terms, search_date, window, years))]]
    n_on_page = 0
    for y in YEARS:
        recs = sorted(records.get(y, []), key=_pmid_key, reverse=True)
        count = years[y]["count"]
        if not recs:
            pages[-1].append(f"{y}: 0 records")
            continue
        if n_on_page == PAGE_RECORDS:  # a year's heading never ends a page
            pages.append([])
            n_on_page = 0
        pages[-1].append(f"{y}: {len(recs)} records (of {count})")
        for r in recs:
            if n_on_page == PAGE_RECORDS:
                pages.append([f"{y} (continued)"])
                n_on_page = 0
            pages[-1].append("\n".join(f"{f}: {r[f]}" for f in RECORD_FIELDS))
            n_on_page += 1
    return ["\n\n".join(p) + "\n" for p in pages]


# ---------------------------------------------------------------- capture

def search_url(query: str) -> str:
    return PUBMED_SEARCH_URL + quote_plus(query)


def _row(disease_id: str, query: str, search_date: str, **kw) -> dict:
    row = {c: "" for c in C.CAPTURE_COLUMNS}
    row.update(capture_id=C.capture_id(SOURCE_ID, disease_id), source_id=SOURCE_ID, disease_id=disease_id,
               url=search_url(query), expect=EXPECT, access_date=search_date)
    row.update(kw)
    return row


def esearch(query: str, fetcher, throttle: Throttle, retmax: int = ID_POOL) -> tuple[dict, bytes]:
    throttle.wait()
    raw = fetcher(EUTILS + "esearch.fcgi", esearch_params(query, retmax))
    return parse_esearch(raw), raw


def count_searches(terms: str, fetcher, throttle: Throttle, retmax: int = 0) -> tuple[dict, dict[int, dict], list]:
    """The whole-window esearch and one per year (count only when retmax is 0). Returns (window, {year: result},
    raw answers as (label, request params, bytes)). Raises on a failed search."""
    raw = []
    window, b = esearch(build_query(terms), fetcher, throttle, 0)
    raw.append(("esearch window", esearch_params(build_query(terms), 0), b))
    years = {}
    for y in YEARS:
        q = year_query(terms, y)
        try:
            years[y], b = esearch(q, fetcher, throttle, retmax)
        except Exception as exc:
            raise ValueError(f"{y} esearch: {type(exc).__name__}: {exc}") from exc
        raw.append((f"esearch {y}", esearch_params(q, retmax), b))
    return window, years, raw


def dropped_terms(window: dict, years: dict[int, dict]) -> list[str]:
    """Every message that PubMed did not use a term, in the whole-window search or any year's (review I2)."""
    return ([f"window: {m}" for m in window["dropped"]]
            + [f"{y}: {m}" for y in YEARS for m in years[y]["dropped"]])


def archive_xml(cid: str, search_date: str, raw: list) -> bytes:
    """One XML file holding every E-utilities answer of the capture verbatim (as escaped text), with its request."""
    parts = [f'<?xml version="1.0" encoding="UTF-8"?>\n<zrh_literature_capture capture_id={quoteattr(cid)} '
             f'search_date={quoteattr(search_date)} tool={quoteattr(TOOL)}>']
    for label, params, data in raw:
        req = "&".join(f"{k}={v}" for k, v in params.items())
        parts.append(f"<answer label={quoteattr(label)} request={quoteattr(req)}>"
                     f"{escape(data.decode('utf-8', errors='replace'))}</answer>")
    parts.append("</zrh_literature_capture>\n")
    return "\n".join(parts).encode("utf-8")


def capture_disease(disease_id: str, terms: str, root: Path, fetcher=None, throttle: Throttle | None = None,
                    today: datetime.date | None = None) -> dict:
    """Search and capture one disease, stratified by publication year (ruling P2-R55); returns its capture row
    (status `captured` or `failed`, never raises). A failure in any search or fetch, a short fetch, or a term PubMed
    dropped in any search makes the whole row `failed` and nothing is written (review I1, I2)."""
    root = Path(root)
    fetcher, throttle = fetcher or http_get, throttle or Throttle()
    search_date = (today or datetime.date.today()).isoformat()
    query = build_query(terms)
    cid = C.capture_id(SOURCE_ID, disease_id)

    def failed(why: str) -> dict:
        return _row(disease_id, query, search_date, status="failed", note=why)

    try:
        window, years, raw = count_searches(terms, fetcher, throttle, ID_POOL)
    except Exception as exc:
        return failed(f"esearch: {type(exc).__name__}: {exc}")
    dropped = dropped_terms(window, years)
    if dropped:
        return failed("term dropped: " + " | ".join(dropped) + f"; window {_messages(window)}"
                      + "; edit the terms in data/literature_queries.csv")
    records: dict[int, list[dict]] = {}
    for y in YEARS:
        got = len(set(years[y]["ids"]))
        if got != min(years[y]["count"], ID_POOL):
            return failed(f"{y}: esearch gave {got} ids for a count of {years[y]['count']} (short id list)")
        want = newest(years[y]["ids"])
        if not want:
            continue
        params = efetch_params(want)
        try:
            throttle.wait()
            data = fetcher(EUTILS + "efetch.fcgi", params)
            recs = parse_efetch(data)
        except Exception as exc:
            return failed(f"{y} efetch: {type(exc).__name__}: {exc}")
        if sorted(r["PMID"] for r in recs) != sorted(want):
            return failed(f"{y} efetch returned {len(recs)} records for {len(want)} ids (short or wrong fetch)")
        raw.append((f"efetch {y}", params, data))
        records[y] = recs
    dest_dir = root / C.CAPTURE_DIR
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{cid}.{EXPECT}"
    dest.write_bytes(archive_xml(cid, search_date, raw))
    tdir = root / C.TEXT_DIR / cid
    tdir.mkdir(parents=True, exist_ok=True)
    for old in tdir.glob("p*.txt"):  # stale pages, if any
        old.unlink()
    pages = text_pages(terms, search_date, window, years, records)
    for i, page in enumerate(pages, start=1):
        (tdir / f"p{i:03d}.txt").write_text(page, encoding="utf-8")
    n = sum(len(v) for v in records.values())
    capped = [str(y) for y in YEARS if years[y]["count"] > YEAR_CAP]
    note = (f"E-utilities esearch+efetch by year (tool={TOOL}); per-year counts "
            + "; ".join(f"{y}: {years[y]['count']}" for y in YEARS)
            + f"; whole window {window['count']}; {n} records in {len(pages)} text page(s) of {PAGE_RECORDS}")
    if not n:
        note += "; no hits in any year: header-only capture (evidence of no report)"
    if capped:
        note += f"; years above the cap of {YEAR_CAP} (highest PMIDs captured): {', '.join(capped)}"
    warned = [f"{y}: {w}" for y in YEARS for w in years[y]["warnings"]] + [f"window: {w}" for w in window["warnings"]]
    if warned:
        note += "; PubMed warnings: " + " | ".join(warned)
    note += f"; window query translation: {window['translation']}"
    return _row(disease_id, query, search_date, local_file=dest.resolve().relative_to(root.resolve()).as_posix(),
                sha256=S.sha256_file(dest), status="captured", note=note)


def merge_rows(captures: pd.DataFrame, rows: list[dict]) -> pd.DataFrame:
    """The capture table with `rows` replacing the rows of the same capture id in place (appended when new); every
    other row is kept as it is."""
    new = {r["capture_id"]: r for r in rows}
    out = [new.pop(r["capture_id"], r) for r in captures.to_dict("records")]
    return pd.DataFrame(out + list(new.values()), columns=C.CAPTURE_COLUMNS)
