"""Task 4d (ruling P2-R48; addendum ADD-3): the pre-registered PubMed capture for the endemicity legs (manual 9.4).

A fake fetcher stands in for NCBI E-utilities: no test touches the network, and none reads the repository's
data/reference_captures.csv or data/literature_queries.csv (every root is a temporary folder).
"""
import importlib.util
import re
from datetime import date
from pathlib import Path

import pandas as pd
import pytest

from zrh import capture as C
from zrh import literature as L
from zrh.sources import sha256_file

SRC = Path(__file__).resolve().parents[1] / "src"
DAY = date(2026, 12, 7)


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


RUNNER = _load("literature_runner", "04d_capture_literature.py")


# ---------------------------------------------------------------- fakes

TRANSLATION = '"rabies"[Title/Abstract] AND ("india"[MeSH Terms] OR "india"[Title/Abstract])'
TERMS = '"Rabies"[tiab]'
WINDOW = '("2016/01/01"[dp] : "2026/12/31"[dp])'


def _esearch(count, ids, warnings="", translation=TRANSLATION):
    idlist = "".join(f"<Id>{i}</Id>" for i in ids)
    return (f'<?xml version="1.0" encoding="UTF-8" ?>\n<!DOCTYPE eSearchResult PUBLIC "-//NLM//DTD esearch 20060628//EN"'
            f' "https://eutils.ncbi.nlm.nih.gov/eutils/dtd/20060628/esearch.dtd">\n<eSearchResult><Count>{count}</Count>'
            f"<RetMax>{len(ids)}</RetMax><RetStart>0</RetStart>"
            f"<IdList>{idlist}</IdList>{warnings}<QueryTranslation>{translation}</QueryTranslation></eSearchResult>"
            ).encode()


def _article(pmid):
    year = pmid // 100000
    return (f"<PubmedArticle><MedlineCitation Status=\"MEDLINE\"><PMID Version=\"1\">{pmid}</PMID><Article>"
            f"<Journal><Title>Journal {pmid % 3}</Title><JournalIssue><PubDate><Year>{year}</Year>"
            f"</PubDate></JournalIssue></Journal><ArticleTitle>Title of <i>record</i>   {pmid}.</ArticleTitle>"
            f"<Abstract><AbstractText Label=\"BACKGROUND\">Cases in India {pmid}.</AbstractText>"
            f"<AbstractText Label=\"RESULTS\">Locally acquired.</AbstractText></Abstract></Article>"
            f"</MedlineCitation></PubmedArticle>")


def _efetch(pmids):
    return ('<?xml version="1.0" ?>\n<!DOCTYPE PubmedArticleSet PUBLIC "-//NLM//DTD PubMedArticle, 1st January 2025//EN"'
            ' "https://dtd.nlm.nih.gov/ncbi/pubmed/out/pubmed_250101.dtd">\n<PubmedArticleSet>'
            + "".join(_article(p) for p in pmids) + "</PubmedArticleSet>").encode()


def _year_of(term):
    m = re.search(r'\("(\d{4})/01/01"\[dp\] : "(\d{4})/12/31"\[dp\]\)$', term)
    assert m, term
    return None if m.group(1) != m.group(2) else int(m.group(1))


class Fake:
    """E-utilities stand-in. `counts`: hits per year (an int: the same in every year). Year Y's PMIDs are
    Y*100000 + 1.. (so a higher PMID is a later one). Per year (or "window"): `warnings` the WarningList/ErrorList
    XML, `efetch` an efetch answer, `short` a number of records to leave out, `fail_search` / `fail_fetch` an
    exception. Records every request."""

    def __init__(self, counts, warnings=None, efetch=None, short=None, fail_search=None, fail_fetch=None):
        self.counts = counts if isinstance(counts, dict) else {y: counts for y in L.YEARS}
        self.warnings, self.efetch, self.short = warnings or {}, efetch or {}, short or {}
        self.fail_search, self.fail_fetch, self.calls = fail_search or {}, fail_fetch or {}, []

    def ids(self, y):
        return [y * 100000 + i for i in range(1, self.counts.get(y, 0) + 1)]

    def __call__(self, url, params):
        self.calls.append((url, dict(params)))
        if url.endswith("esearch.fcgi"):
            y = _year_of(params["term"])
            key = "window" if y is None else y
            if key in self.fail_search:
                raise self.fail_search[key]
            count = sum(self.counts.values()) if y is None else self.counts.get(y, 0)
            ids = [] if y is None else self.ids(y)[::-1][:int(params["retmax"])]  # any order: the capture sorts
            return _esearch(count, ids, warnings=self.warnings.get(key, ""))
        if url.endswith("efetch.fcgi"):
            pmids = [int(p) for p in params["id"].split(",")]
            y = pmids[0] // 100000
            if y in self.fail_fetch:
                raise self.fail_fetch[y]
            if y in self.efetch:
                return self.efetch[y]
            return _efetch(pmids[self.short.get(y, 0):])
        raise AssertionError(url)

    def kinds(self):
        return [c[0].rsplit("/", 1)[1].split(".")[0] for c in self.calls]


class NoWait(L.Throttle):
    def __init__(self):
        super().__init__(clock=lambda: 0.0, sleep=lambda s: None)


def _root(tmp_path, ids=("rabies", "brucellosis")):
    (tmp_path / "data").mkdir()
    pd.DataFrame([{"source_id": L.SOURCE_ID, "side": "benchmark"}]).to_csv(
        tmp_path / "data" / "source_register.csv", index=False)
    syn = [{"disease_id": d, "name_variant": d.capitalize(), "source_id": L.SOURCE_ID} for d in ids]
    pd.DataFrame(syn).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    return tmp_path


def _capture(tmp_path, counts, **kw):
    root = _root(tmp_path)
    fake = Fake(counts, **kw)
    row = L.capture_disease("rabies", TERMS, root, fetcher=fake, throttle=NoWait(), today=DAY)
    return root, fake, row


def _pages(root):
    tdir = root / C.TEXT_DIR / f"{L.SOURCE_ID}__rabies"
    return [p.read_text(encoding="utf-8") for p in sorted(tdir.glob("p*.txt"))]


# ---------------------------------------------------------------- queries

def test_query_template_is_exact():
    assert L.build_query('"Rabies"[tiab] OR "Hydrophobia"[tiab]') == (
        '("Rabies"[tiab] OR "Hydrophobia"[tiab]) AND (India[mh] OR India[tiab]) AND '
        '("2016/01/01"[dp] : "2026/12/31"[dp])')


def test_default_terms_from_the_printed_names():
    syn = pd.DataFrame([
        {"disease_id": "rabies", "name_variant": "Rabies"},
        {"disease_id": "rabies", "name_variant": "rabies"},
        {"disease_id": "rabies", "name_variant": "Infection with rabies virus"},
        {"disease_id": "rabies", "name_variant": "Human Rabies"},
        {"disease_id": "rabies", "name_variant": "Rabies, animal"},
        {"disease_id": "echinococcosis", "name_variant": "Infestation with Echinococcus multilocularis"},
        {"disease_id": "echinococcosis", "name_variant": "Echinococcus granulosus (Hydatidosis)"},
        {"disease_id": "echinococcosis", "name_variant": "Echinococcosis/hydatidosis/granulosis/multiloculosis."},
        {"disease_id": "red_sea_bream", "name_variant": "Infection with Megalocytivirus pagrus 1 (infectious spleen "
                                                         "and kidney necrosis virus [ISKNV], red sea bream [RSIV]†)"},
        {"disease_id": "brucellosis", "name_variant": "Brucellosis* (Brucella abortus, B. melitensis, B. suis)"},
    ])
    assert L.default_terms("rabies", syn) == ('"Human Rabies"[tiab] OR "Rabies"[tiab] OR "rabies virus"[tiab] OR '
                                              '"Rabies, animal"[tiab]')  # case-blind order; first spelling kept
    assert L.default_terms("echinococcosis", syn) == (
        '"Echinococcosis/hydatidosis/granulosis/multiloculosis"[tiab] OR "Echinococcus granulosus"[tiab] OR '
        '"Echinococcus multilocularis"[tiab]')
    assert L.default_terms("red_sea_bream", syn) == '"Megalocytivirus pagrus 1"[tiab]'
    assert L.default_terms("brucellosis", syn) == '"Brucellosis"[tiab]'
    with pytest.raises(ValueError):
        L.default_terms("absent", syn)


def test_write_queries_never_overwrites_an_existing_row(tmp_path):
    root = _root(tmp_path)
    path = root / L.QUERIES_CSV
    edited = '"Rabies"[tiab] OR "hydrophobia"[tiab]'
    path.write_text("disease_id,terms,query\r\n" + pd.DataFrame(
        [{"disease_id": "rabies", "terms": edited, "query": L.build_query(edited)}]).to_csv(
        index=False, header=False, lineterminator="\r\n"), encoding="utf-8", newline="")
    before = path.read_bytes()
    syn = pd.read_csv(root / "data" / "disease_synonyms.csv", dtype=str)
    assert L.write_queries(root, ["rabies", "brucellosis"], syn) == ["brucellosis"]
    after = path.read_bytes()
    assert after.startswith(before)  # the existing row keeps its exact bytes
    q = L.read_queries(root)
    assert list(q["disease_id"]) == ["rabies", "brucellosis"]
    assert q.loc[0, "terms"] == edited
    assert q.loc[1, "terms"] == '"Brucellosis"[tiab]' and q.loc[1, "query"] == L.build_query('"Brucellosis"[tiab]')
    assert L.write_queries(root, ["rabies", "brucellosis"], syn) == []
    assert path.read_bytes() == after
    assert L.query_problems(q) == []


def test_query_rows_must_follow_the_template():
    q = pd.DataFrame([{"disease_id": "rabies", "terms": '"Rabies"[tiab]', "query": '"Rabies"[tiab] AND India'},
                      {"disease_id": "q_fever", "terms": "", "query": ""},
                      {"disease_id": "q_fever", "terms": "x", "query": L.build_query("x")}])
    probs = L.query_problems(q)
    assert any("rabies query is not the template" in p for p in probs)
    assert any("q_fever has empty terms" in p for p in probs)
    assert any("q_fever has 2 rows" in p for p in probs)


# ---------------------------------------------------------------- capture (stratified by year, ruling P2-R55)

def test_per_year_query_strings_are_exact(tmp_path):
    assert L.YEARS == tuple(range(2016, 2027))
    assert L.year_query(TERMS, 2016) == ('("Rabies"[tiab]) AND (India[mh] OR India[tiab]) AND '
                                         '("2016/01/01"[dp] : "2016/12/31"[dp])')
    assert L.year_query('"A"[tiab] OR "B"[tiab]', 2026) == ('("A"[tiab] OR "B"[tiab]) AND (India[mh] OR India[tiab]) '
                                                            'AND ("2026/01/01"[dp] : "2026/12/31"[dp])')
    root, fake, row = _capture(tmp_path, 1)
    terms_sent = [c[1]["term"] for c in fake.calls if c[0].endswith("esearch.fcgi")]
    assert terms_sent == [L.build_query(TERMS)] + [L.year_query(TERMS, y) for y in L.YEARS]


def test_pages_of_25_grouped_by_year_with_a_header(tmp_path):
    counts = {y: 0 for y in L.YEARS} | {2016: 30, 2018: 10, 2026: 12}
    root, fake, row = _capture(tmp_path, counts)
    pages = _pages(root)
    assert len(pages) == 3  # 52 records, 25 a page
    head = pages[0].split("\n\n")[0].splitlines()
    assert head[0] == (f"PubMed query: {L.year_query(TERMS, 'YYYY')} for YYYY = 2016 to 2026, one search per year "
                       "| search date: 2026-12-07")
    assert head[1] == ("per-year counts: 2016: 30; 2017: 0; 2018: 10; 2019: 0; 2020: 0; 2021: 0; 2022: 0; 2023: 0; "
                       "2024: 0; 2025: 0; 2026: 12 | at most 100 records a year, highest PMIDs first")
    assert head[2] == f"whole window 2016-2026: count 52 | query translation: {TRANSLATION}"
    assert head[3] == f"2016: count 30 | query translation: {TRANSLATION}" and len(head) == 14
    text = "".join(pages)
    pmids = [int(ln.split(": ")[1]) for ln in text.splitlines() if ln.startswith("PMID: ")]
    assert pmids == ([201600000 + i for i in range(30, 0, -1)] + [201800000 + i for i in range(10, 0, -1)]
                     + [202600000 + i for i in range(12, 0, -1)])  # years in order, PMID descending within a year
    assert [sum(ln.startswith("PMID: ") for ln in p.splitlines()) for p in pages] == [25, 25, 2]
    assert "\n\n2016: 30 records (of 30)\n\n" in pages[0] and pages[1].startswith("2016 (continued)\n\n")
    assert "\n\n2017: 0 records\n\n" in pages[1] and "\n\n2018: 10 records (of 10)\n\n" in pages[1]
    assert pages[2].startswith("2026 (continued)\n\n")
    first = pages[0].split("\n\n")[2].splitlines()
    assert first == ["PMID: 201600030", "year: 2016", "title: Title of record 201600030.", "journal: Journal 0",
                     "abstract: BACKGROUND: Cases in India 201600030. RESULTS: Locally acquired."]
    assert row["status"] == "captured" and row["expect"] == "xml" and row["access_date"] == "2026-12-07"
    assert row["capture_id"] == f"{L.SOURCE_ID}__rabies"
    assert row["local_file"] == f"data_raw/captures/{L.SOURCE_ID}__rabies.xml"
    assert row["sha256"] == sha256_file(root / row["local_file"])
    assert row["url"] == L.search_url(L.build_query(TERMS))
    assert "2016: 30; 2017: 0" in row["note"] and "whole window 52" in row["note"]
    assert fake.kinds() == ["esearch"] * 12 + ["efetch"] * 3  # no efetch for a year without hits
    archive = (root / row["local_file"]).read_text(encoding="utf-8")
    assert archive.count("<answer ") == 15 and 'label="efetch 2018"' in archive


def test_at_most_100_records_a_year_highest_pmids(tmp_path):
    counts = {y: 0 for y in L.YEARS} | {2020: 250, 2021: 100}
    root, fake, row = _capture(tmp_path, counts)
    fetched = [c[1]["id"].split(",") for c in fake.calls if c[0].endswith("efetch.fcgi")]
    assert [len(f) for f in fetched] == [100, 100]
    assert fetched[0] == [str(202000000 + i) for i in range(250, 150, -1)]  # the 100 highest PMIDs of 2020
    assert all(c[1]["retmax"] == str(L.ID_POOL) for c in fake.calls[1:] if c[0].endswith("esearch.fcgi"))
    text = "".join(_pages(root))
    lines = text.splitlines()
    assert "2020: 100 records (of 250)" in lines and "2021: 100 records (of 100)" in lines
    assert _pages(root)[4].startswith("2021: 100 records (of 100)\n\nPMID: ")  # a heading never ends a page
    assert sum(ln.startswith("PMID: ") for ln in text.splitlines()) == 200
    assert "years above the cap of 100 (highest PMIDs captured): 2020" in row["note"]


def test_a_year_with_no_hits_and_a_disease_with_none(tmp_path):
    root, fake, row = _capture(tmp_path, 0)
    pages = _pages(root)
    assert len(pages) == 1
    blocks = pages[0].rstrip("\n").split("\n\n")
    assert blocks[1:] == [f"{y}: 0 records" for y in L.YEARS]
    assert row["status"] == "captured" and "no hits in any year" in row["note"]
    assert fake.kinds() == ["esearch"] * 12


@pytest.mark.parametrize("where", ["search", "fetch"])
def test_one_failing_year_fails_the_row(tmp_path, where):
    kw = {"fail_search": {2019: OSError("timed out")}} if where == "search" else {
        "fail_fetch": {2019: OSError("timed out")}}
    root, fake, row = _capture(tmp_path, 3, **kw)
    assert row["status"] == "failed" and "2019" in row["note"] and "timed out" in row["note"]
    assert row["local_file"] == "" and row["sha256"] == ""
    _nothing_saved(root)


def test_pubmed_warnings_and_translation_are_recorded(tmp_path):
    root, fake, row = _capture(tmp_path, 2, warnings={2017: "<WarningList><OutputMessage>Some note.</OutputMessage>"
                                                              "</WarningList>"})
    head = _pages(root)[0].split("\n\n")[0].splitlines()
    assert head[4] == f"2017: count 2 | query translation: {TRANSLATION} | PubMed warnings: OutputMessage: Some note."
    assert row["status"] == "captured"
    assert f"window query translation: {TRANSLATION}" in row["note"]
    assert "2017: OutputMessage: Some note." in row["note"]


def _nothing_saved(root):
    cid = f"{L.SOURCE_ID}__rabies"
    assert list((root / C.CAPTURE_DIR).glob(f"{cid}*")) == []
    assert list((root / C.TEXT_DIR).glob(f"{cid}/*")) == []


@pytest.mark.parametrize("lists, dropped", [
    ("<ErrorList><PhraseNotFound>\"Rabies\"[tiab]</PhraseNotFound></ErrorList>", "PhraseNotFound"),
    ("<ErrorList><FieldNotFound>tiabx</FieldNotFound></ErrorList>", "FieldNotFound"),
    ("<WarningList><QuotedPhraseNotFound>\"Rabies\"[tiab]</QuotedPhraseNotFound></WarningList>",
     "QuotedPhraseNotFound"),
    ("<WarningList><PhraseIgnored>of</PhraseIgnored></WarningList>", "PhraseIgnored"),
])
@pytest.mark.parametrize("count, where", [(0, 2022), (4, 2022), (4, "window")])
def test_a_term_pubmed_dropped_fails_the_capture(tmp_path, lists, dropped, count, where):
    root, fake, row = _capture(tmp_path, count, warnings={where: lists})
    assert row["status"] == "failed" and row["local_file"] == "" and row["sha256"] == ""
    assert row["note"].startswith("term dropped: ") and f"{where}: {dropped}" in row["note"]
    assert f"query translation: {TRANSLATION}" in row["note"]
    _nothing_saved(root)
    assert fake.kinds() == ["esearch"] * 12  # nothing fetched once a term is dropped


def test_efetch_error_answer_is_failed_and_retried(tmp_path, capsys):
    # the reviewer's probe: Count 5, then an E-utilities error answer from efetch
    root = _root(tmp_path)
    err = b"<eFetchResult><ERROR>Unable to obtain query #1</ERROR></eFetchResult>"
    row = L.capture_disease("rabies", TERMS, root, fetcher=Fake({2016: 5}, efetch={2016: err}), throttle=NoWait(),
                            today=DAY)
    assert row["status"] == "failed" and "Unable to obtain query #1" in row["note"] and row["local_file"] == ""
    _nothing_saved(root)
    ids = _ids_file(root, ["rabies"])
    _run(root, ["--ids", ids, "--write-queries"], Fake(5))
    assert _run(root, ["--ids", ids], Fake(5, efetch={2020: err})) == 1
    assert C.read_captures(root)["status"].tolist() == ["failed"]
    good = Fake(5)
    assert _run(root, ["--ids", ids], good) == 0  # a failed row is searched again
    assert C.read_captures(root)["status"].tolist() == ["captured"] and good.kinds().count("efetch") == 11


@pytest.mark.parametrize("answer", [
    b"<eFetchResult><ERROR>Unable to obtain query #1</ERROR></eFetchResult>",
    b"<PubmedArticleSet><ERROR>Something failed</ERROR></PubmedArticleSet>",
    b"not xml at all <",
    b"<SomethingElse/>",
])
def test_an_unusable_efetch_answer_is_failed(tmp_path, answer):
    root, fake, row = _capture(tmp_path, 3, efetch={2024: answer})
    assert row["status"] == "failed" and row["local_file"] == "" and "2024 efetch" in row["note"]
    _nothing_saved(root)


def test_a_short_efetch_is_failed(tmp_path):
    root, fake, row = _capture(tmp_path, 30, short={2021: 1})
    assert row["status"] == "failed" and "2021 efetch returned 29 records for 30 ids" in row["note"]
    _nothing_saved(root)
    (tmp_path / "cap").mkdir()
    root2, _, capped = _capture(tmp_path / "cap", 150, short={2016: 2})
    assert capped["status"] == "failed" and "2016 efetch returned 98 records for 100 ids" in capped["note"]


def test_no_email_or_personal_detail_in_any_request(tmp_path):
    root, fake, row = _capture(tmp_path, 3)
    assert len(fake.calls) == 23
    for url, params in fake.calls:
        assert url.startswith(L.EUTILS)
        assert params["tool"] == "zrh_study12"
        assert not {k.lower() for k in params} & {"email", "api_key"}
        assert not any("@" in str(v) for v in params.values())
    assert L.USER_AGENT == "zrh_study12" and "@" not in L.USER_AGENT


def test_failed_search_is_a_failed_row(tmp_path):
    root = _root(tmp_path)

    def broken(url, params):
        raise OSError("network down")

    row = L.capture_disease("rabies", TERMS, root, fetcher=broken, throttle=NoWait(), today=DAY)
    assert row["status"] == "failed" and "network down" in row["note"] and row["local_file"] == ""


def test_entity_declarations_are_refused():
    with pytest.raises(ValueError, match="entities"):
        L.parse_esearch(b'<!DOCTYPE x [<!ENTITY a "b">]><eSearchResult><Count>1</Count></eSearchResult>')


def test_throttle_keeps_three_requests_a_second():
    now = [0.0]
    slept = []

    def sleep(s):
        slept.append(s)
        now[0] += s

    t = L.Throttle(clock=lambda: now[0], sleep=sleep)
    stamps = []
    for _ in range(7):
        t.wait()
        stamps.append(now[0])
    assert all(b - a >= 1 / 3 for a, b in zip(stamps, stamps[1:]))
    assert stamps[3] - stamps[0] >= 1.0


def test_one_throttle_spans_every_request_of_a_run(tmp_path):
    root = _root(tmp_path)
    now, stamps = [0.0], []

    class Recording(L.Throttle):
        def wait(self):
            super().wait()
            stamps.append(now[0])

    def sleep(s):
        now[0] += s

    ids = _ids_file(root, ["rabies", "brucellosis"])
    fake = Fake(2)
    _run(root, ["--ids", ids, "--write-queries"], fake)
    assert RUNNER.main(["--ids", ids], root=root, fetcher=fake, throttle=Recording(clock=lambda: now[0], sleep=sleep),
                       today=DAY, committed=lambda r: True) == 0
    assert len(stamps) == len(fake.calls) == 2 * 23
    assert all(b - a >= 1 / 3 for a, b in zip(stamps, stamps[1:]))


def test_capture_ids_are_valid_under_validate_captures(tmp_path):
    root, _, row = _capture(tmp_path, 30)
    caps = L.merge_rows(C.read_captures(root), [row])
    register = pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False)
    assert C.validate_captures(caps, register, root) == []
    assert C.is_capture_id(row["capture_id"]) and C.base_source_id(row["capture_id"]) == L.SOURCE_ID


def test_merge_rows_replaces_in_place_and_keeps_other_rows():
    other = {c: "" for c in C.CAPTURE_COLUMNS} | {"capture_id": "woah_disease_pages__rabies", "status": "captured"}
    old = {c: "" for c in C.CAPTURE_COLUMNS} | {"capture_id": f"{L.SOURCE_ID}__rabies", "status": "failed"}
    new = dict(old, status="captured")
    added = dict(old, capture_id=f"{L.SOURCE_ID}__q_fever")
    out = L.merge_rows(pd.DataFrame([old, other], columns=C.CAPTURE_COLUMNS), [new, added])
    assert list(out["capture_id"]) == [f"{L.SOURCE_ID}__rabies", "woah_disease_pages__rabies", f"{L.SOURCE_ID}__q_fever"]
    assert list(out["status"]) == ["captured", "captured", "failed"]


# ---------------------------------------------------------------- the runner

def _ids_file(root, ids, name="ids.txt"):
    p = root / name
    p.write_text("".join(f"{i}\n" for i in ids), encoding="utf-8")
    return str(p)


def _run(root, argv, fake, committed=True):
    return RUNNER.main(argv, root=root, fetcher=fake, throttle=NoWait(), today=DAY,
                       committed=lambda r: committed)


def test_runner_write_queries_then_stop(tmp_path, capsys):
    root = _root(tmp_path)
    fake = Fake(5)
    assert _run(root, ["--ids", _ids_file(root, ["rabies", "brucellosis"]), "--write-queries"], fake) == 0
    assert list(L.read_queries(root)["disease_id"]) == ["rabies", "brucellosis"]
    assert fake.calls == [] and not (root / C.CAPTURES_CSV).exists()


def test_runner_dry_run_writes_nothing(tmp_path, capsys):
    root = _root(tmp_path)
    ids = _ids_file(root, ["rabies"])
    _run(root, ["--ids", ids, "--write-queries"], Fake(0))
    before = (root / L.QUERIES_CSV).read_bytes()
    fake = Fake({y: (5 if y == 2019 else 1) for y in L.YEARS},
                warnings={2019: "<WarningList><OutputMessage>Note.</OutputMessage></WarningList>"})
    assert _run(root, ["--ids", ids, "--dry-run"], fake) == 0
    out = capsys.readouterr().out
    assert "rabies: count 15" in out and L.build_query('"Rabies"[tiab]') in out
    assert ("per-year counts: 2016: 1; 2017: 1; 2018: 1; 2019: 5; 2020: 1; 2021: 1; 2022: 1; 2023: 1; 2024: 1; "
            "2025: 1; 2026: 1") in out
    assert (f"  2019: count 5 | query translation: {TRANSLATION} | warnings: OutputMessage: Note. | errors: none"
            in out)
    assert "errors: none" in out and "TERM DROPPED" not in out
    assert fake.kinds() == ["esearch"] * 12 and {c[1]["retmax"] for c in fake.calls} == {"0"}
    assert (root / L.QUERIES_CSV).read_bytes() == before
    assert not (root / C.CAPTURES_CSV).exists() and not (root / C.CAPTURE_DIR).exists()


def test_runner_dry_run_reports_dropped_terms_and_errors(tmp_path, capsys):
    root = _root(tmp_path)
    ids = _ids_file(root, ["rabies"])
    _run(root, ["--ids", ids, "--write-queries"], Fake(0))
    fake = Fake(0, warnings={2023: "<ErrorList><PhraseNotFound>\"Rabies\"[tiab]</PhraseNotFound></ErrorList>"})
    assert _run(root, ["--ids", ids, "--dry-run"], fake) == 1
    out = capsys.readouterr().out
    assert '2023: count 0 | query translation' in out and 'errors: PhraseNotFound: "Rabies"[tiab]' in out
    assert 'TERM DROPPED: 2023: PhraseNotFound: "Rabies"[tiab]' in out


def test_runner_dry_run_refuses_ids_without_a_stored_row(tmp_path, capsys):
    root = _root(tmp_path)
    fake = Fake(5)
    assert _run(root, ["--ids", _ids_file(root, ["rabies"]), "--dry-run"], fake) == 1
    err = capsys.readouterr().err
    assert "no stored query row" in err and "['rabies']" in err
    assert fake.calls == []
    path = root / L.QUERIES_CSV
    path.write_text('disease_id,terms,query\nrabies,"""Rabies""[tiab]",wrong\n', encoding="utf-8")
    assert _run(root, ["--ids", _ids_file(root, ["rabies"]), "--dry-run"], fake) == 1
    assert "rabies query is not the template" in capsys.readouterr().err
    assert fake.calls == []


def test_runner_needs_committed_query_rows_for_every_id(tmp_path, capsys):
    root = _root(tmp_path)
    fake = Fake(5)
    ids = _ids_file(root, ["rabies", "brucellosis"])
    assert _run(root, ["--ids", ids], fake) == 1  # no query rows yet
    assert "--write-queries" in capsys.readouterr().err
    _run(root, ["--ids", ids, "--write-queries"], fake)
    assert _run(root, ["--ids", ids], fake, committed=False) == 1
    assert "commit" in capsys.readouterr().err
    assert fake.calls == []


def test_runner_captures_and_skips_captured_rows(tmp_path, capsys):
    root = _root(tmp_path, ids=("rabies", "brucellosis", "q_fever"))
    fake = Fake(4)
    ids = _ids_file(root, ["rabies", "brucellosis", "q_fever"])
    exclude = _ids_file(root, ["q_fever"], name="no_target.txt")
    _run(root, ["--ids", ids, "--write-queries"], fake)
    assert _run(root, ["--ids", ids, "--exclude", exclude], fake) == 0
    caps = C.read_captures(root)
    assert list(caps["capture_id"]) == [f"{L.SOURCE_ID}__rabies", f"{L.SOURCE_ID}__brucellosis"]
    assert set(caps["status"]) == {"captured"}
    n = len(fake.calls)
    assert _run(root, ["--ids", ids, "--exclude", exclude], fake) == 0
    assert len(fake.calls) == n  # a captured row is never searched again
    assert C.read_captures(root).equals(caps)


def test_runner_refuses_unknown_ids_and_an_unregistered_source(tmp_path, capsys):
    root = _root(tmp_path)
    fake = Fake(1)
    assert _run(root, ["--ids", _ids_file(root, ["no_such_id"]), "--write-queries"], fake) == 1
    assert "no_such_id" in capsys.readouterr().err
    pd.DataFrame([{"source_id": "other", "side": "benchmark"}]).to_csv(root / "data" / "source_register.csv",
                                                                       index=False)
    assert _run(root, ["--ids", _ids_file(root, ["rabies"]), "--write-queries"], fake) == 1
    assert L.SOURCE_ID in capsys.readouterr().err


def test_a_reference_target_still_cannot_be_xml(tmp_path):
    row = C.capture_one({"source_id": "woah_disease_pages", "disease_id": "rabies", "url": "https://x.example/",
                         "expect": "xml"}, tmp_path, fetcher=lambda url: b"<x/>")
    assert row["status"] == "failed" and "bad target" in row["note"]
    assert "xml" in C.EXPECTS and "xml" not in C.TARGET_EXPECTS


def test_record_year_and_book_records():
    data = ("<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>7</PMID><Article><Journal><Title>J</Title>"
            "<JournalIssue><PubDate><MedlineDate>2019 Nov-Dec</MedlineDate></PubDate></JournalIssue></Journal>"
            "<ArticleTitle>T</ArticleTitle><ArticleDate><Year>2018</Year></ArticleDate></Article></MedlineCitation>"
            "</PubmedArticle><PubmedBookArticle><BookDocument><PMID>8</PMID><Book><BookTitle>B</BookTitle><PubDate>"
            "<Year>2020</Year></PubDate></Book></BookDocument></PubmedBookArticle></PubmedArticleSet>").encode()
    assert L.parse_efetch(data) == [
        {"PMID": "7", "year": "2019", "title": "T", "journal": "J", "abstract": ""},
        {"PMID": "8", "year": "2020", "title": "B", "journal": "B", "abstract": ""}]


# ---------------------------------------------------------------- M1, M2: literature rows in the shared capture table

def _cap_row(source, disease, expect):
    return {c: "" for c in C.CAPTURE_COLUMNS} | {"capture_id": C.capture_id(source, disease), "source_id": source,
                                                  "disease_id": disease, "expect": expect, "status": "failed"}


def test_xml_only_on_literature_capture_rows():
    register = pd.DataFrame({"source_id": [L.SOURCE_ID, "woah_disease_pages"]})
    assert L.SOURCE_ID in C.LITERATURE_SOURCES
    ok = pd.DataFrame([_cap_row(L.SOURCE_ID, "rabies", "xml"), _cap_row("woah_disease_pages", "rabies", "html"),
                       _cap_row("woah_disease_pages", "q_fever", "pdf")], columns=C.CAPTURE_COLUMNS)
    assert C.validate_captures(ok, register) == []
    bad = pd.DataFrame([_cap_row(L.SOURCE_ID, "rabies", "html"), _cap_row("woah_disease_pages", "rabies", "xml")],
                       columns=C.CAPTURE_COLUMNS)
    probs = C.validate_captures(bad, register)
    assert len(probs) == 2
    assert any(f"{L.SOURCE_ID}__rabies: bad expect 'html'" in p for p in probs)
    assert any("woah_disease_pages__rabies: bad expect 'xml'" in p for p in probs)


def test_reference_author_block_never_lists_literature_rows():
    ref = _load("reference_capture_runner", "04_capture_reference.py")
    caps = pd.DataFrame([_cap_row(L.SOURCE_ID, "rabies", "xml"), _cap_row("woah_disease_pages", "q_fever", "html")],
                        columns=C.CAPTURE_COLUMNS)
    block = ref.author_block(caps)
    assert "woah_disease_pages__q_fever" in block and L.SOURCE_ID not in block
    assert "None outstanding." in ref.author_block(caps.iloc[:1])


def test_a_short_id_list_fails_the_row(tmp_path):
    class ShortIds(Fake):
        def __call__(self, url, params):
            out = super().__call__(url, params)
            if url.endswith("esearch.fcgi") and "2025/01/01" in params["term"]:
                out = out.replace(b"<Id>202500001</Id>", b"")
            return out

    root = _root(tmp_path)
    row = L.capture_disease("rabies", TERMS, root, fetcher=ShortIds(3), throttle=NoWait(), today=DAY)
    assert row["status"] == "failed" and "2025: esearch gave 2 ids for a count of 3" in row["note"]
    _nothing_saved(root)
