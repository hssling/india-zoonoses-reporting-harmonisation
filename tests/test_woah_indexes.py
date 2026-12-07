"""Task 4h (addendum ADD-6): the WOAH animal-diseases index (14 pages) and the Terrestrial Manual contents page as
citable captures, so a coder can evidence manual 9.3 `woah=no_page` for any disease. Two derived tables
(`woah_disease_pages__index`, `woah_terrestrial_manual__contents`) are built by src/04e_derive_references.py; they and
the 15 raw captures are whole-source references (zrh.passcheck.WHOLE_SOURCE_CAPTURE_IDS). Unit tests use tiny
synthetic pages under tmp_path; the integration tests read the real captures and are skipped when they are absent.
No network."""
import importlib.util

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh import capture as C
from zrh import derived as D
from zrh.capture import CAPTURE_COLUMNS, validate_captures
from zrh.passcheck import WHOLE_SOURCE_CAPTURE_IDS, WHOLE_SOURCE_CAPTURE_SOURCES, capture_reference_problems
from zrh.schema import UNIVERSE_SOURCES
from zrh.sources import sha256_file

IDX, MAN = "woah_disease_pages__index", "woah_terrestrial_manual__contents"
RAW = [f"woah_disease_pages__index_p{n:02d}" for n in range(1, 15)] + ["woah_terrestrial_manual__contents_2024"]
INDEX_URL = "https://www.woah.org/en/what-we-do/animal-health-and-welfare/animal-diseases/?_paged={}"
CONTENTS_URL = "https://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/A_summry.htm"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / "src" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------- index pages (synthetic html)

def _card(slug, title, extra=""):
    return (f'<article class="cards"><h3 class="cards__title">\n\t<a href="https://www.woah.org/en/disease/{slug}/" '
            f'title="{title}" data-seo-target>\n\t\t{title}{extra}\n\t</a></h3></article>')


def _index_page(cards, nav=True):
    head = ('<!doctype html><html><head><meta charset="UTF-8"><title>Animal diseases</title></head><body>'
            '<nav><a href="https://www.woah.org/en/what-we-do/">What we do</a></nav>')
    other = '<a href="https://www.woah.org/en/document/disease-list/">Disease list</a>' if nav else ""
    return head + "".join(cards) + other + "</body></html>"


def _write_index(tmp_path, pages):
    out = []
    for n, cards in enumerate(pages, start=1):
        p = tmp_path / f"woah_disease_pages__index_p{n:02d}.html"
        p.write_text(_index_page(cards), encoding="utf-8")
        out.append(p)
    return out


def test_index_links_reads_disease_cards_only_with_text_as_shown():
    html = _index_page([_card("anthrax", "Anthrax"), _card("aujeszkys-disease", "Aujeszky&#8217;s disease"),
                        _card("bluetongue", "  Blue\n\ttongue  ")])
    assert D.woah_index_links(html) == [
        ("Anthrax", "https://www.woah.org/en/disease/anthrax/"),
        ("Aujeszky’s disease", "https://www.woah.org/en/disease/aujeszkys-disease/"),
        ("Blue tongue", "https://www.woah.org/en/disease/bluetongue/")]


def test_index_links_resolves_relative_links_and_keeps_nested_text():
    html = _index_page(['<a href="/en/disease/rabies/"><span>Rabies</span> <em>(lyssa)</em></a>'])
    assert D.woah_index_links(html) == [("Rabies (lyssa)", "https://www.woah.org/en/disease/rabies/")]


def test_index_links_refuses_an_empty_link_text():
    with pytest.raises(D.DerivedError, match="no link text"):
        D.woah_index_links(_index_page(['<a href="https://www.woah.org/en/disease/rabies/"> </a>']))


def test_disease_index_one_row_per_url_first_occurrence(tmp_path):
    paths = _write_index(tmp_path, [[_card("anthrax", "Anthrax"), _card("rabies", "Rabies")],
                                    [_card("rabies", "Rabies (again)"), _card("glanders", "Glanders")],
                                    [_card("zebra", "Zebra disease")]])
    df = D.woah_disease_index(paths, pages=3)
    assert list(df.columns) == D.WOAH_INDEX_COLUMNS == ["title", "url", "index_page"]
    assert df.values.tolist() == [["Anthrax", "https://www.woah.org/en/disease/anthrax/", "1"],
                                  ["Rabies", "https://www.woah.org/en/disease/rabies/", "1"],
                                  ["Glanders", "https://www.woah.org/en/disease/glanders/", "2"],
                                  ["Zebra disease", "https://www.woah.org/en/disease/zebra/", "3"]]


def test_disease_index_needs_every_page_in_order(tmp_path):
    paths = _write_index(tmp_path, [[_card("a", "A")], [_card("b", "B")], [_card("c", "C")]])
    assert D.WOAH_INDEX_PAGES == 14
    with pytest.raises(D.DerivedError, match="14 index pages"):
        D.woah_disease_index(paths)  # the default needs all 14
    with pytest.raises(D.DerivedError, match="index pages"):
        D.woah_disease_index(paths[:1] + paths[2:], pages=3)
    with pytest.raises(D.DerivedError, match="index pages"):
        D.woah_disease_index([paths[1], paths[0], paths[2]], pages=3)
    other = tmp_path / "woah_disease_pages__rabies.html"
    other.write_text(_index_page([_card("x", "X")]), encoding="utf-8")
    with pytest.raises(D.DerivedError, match="index pages"):
        D.woah_disease_index(paths[:2] + [other], pages=3)


def test_disease_index_refuses_a_page_without_disease_links(tmp_path):
    paths = _write_index(tmp_path, [[_card("a", "A")], []])
    with pytest.raises(D.DerivedError, match="page 2.*no disease link"):
        D.woah_disease_index(paths, pages=2)


# ---------------------------------------------------------------- Terrestrial Manual contents (synthetic html)

def _contents_page(rows, charset="windows-1252"):
    body = "".join(rows)
    return (f'<html><head><meta http-equiv="Content-Type" content="text/html; charset={charset}"></head><body>'
            f'<table><tr><td colspan="2"><b>PART 3 SPECIFIC RECOMMENDATIONS</b></td></tr>{body}</table>'
            '</body></html>').encode("cp1252" if charset == "windows-1252" else "utf-8")


def _ch(num, title, href, suffix=""):
    return (f'<tr><td valign="top"><p>Chapter {num}.</p></td><td><p><a href="{href}">{title}</a>'
            f'{suffix}</p></td></tr>')


def test_manual_contents_rows_title_adopted_and_absolute_url(tmp_path):
    page = tmp_path / "woah_terrestrial_manual__contents_2024.html"
    page.write_bytes(_contents_page([
        _ch("3.1.1", "Anthrax", "3.01.01_ANTHRAX.pdf", " (version adopted in May 2023)"),
        _ch("3.1.18", "Rabies (infection with rabies virus and other lyssaviruses)", "3.01.18_RABIES.pdf"),
        '<tr><td><p>Chapter 3.9.1.</p></td><td><p><a href="/fileadmin/x/3.09.01_ASF.pdf">African\n swine '
        'fever (infection with African swine fever virus)</a> (version adopted in May 2019)</p></td></tr>',
        '<tr><td>Guideline 3.10.1.</td><td><a href="g.pdf">Not a chapter</a></td></tr>']))
    df = D.woah_manual_contents(page, base_url=CONTENTS_URL)
    assert list(df.columns) == D.WOAH_MANUAL_COLUMNS == ["chapter", "title", "adopted", "url"]
    base = "https://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/"
    assert df.values.tolist() == [
        ["3.1.1", "Anthrax", "version adopted in May 2023", base + "3.01.01_ANTHRAX.pdf"],
        ["3.1.18", "Rabies (infection with rabies virus and other lyssaviruses)", "", base + "3.01.18_RABIES.pdf"],
        ["3.9.1", "African swine fever (infection with African swine fever virus)", "version adopted in May 2019",
         "https://www.woah.org/fileadmin/x/3.09.01_ASF.pdf"]]


def test_manual_contents_refuses_no_chapter_or_a_repeated_chapter(tmp_path):
    page = tmp_path / "c.html"
    page.write_bytes(_contents_page(['<tr><td>Foreword</td><td><a href="f.pdf">Foreword</a></td></tr>']))
    with pytest.raises(D.DerivedError, match="no .Chapter"):
        D.woah_manual_contents(page, base_url=CONTENTS_URL)
    page.write_bytes(_contents_page([_ch("3.1.1", "Anthrax", "a.pdf"), _ch("3.1.1", "Anthrax again", "b.pdf")]))
    with pytest.raises(D.DerivedError, match="3.1.1.*more than once"):
        D.woah_manual_contents(page, base_url=CONTENTS_URL)


def test_manual_contents_refuses_a_chapter_row_without_link_or_title(tmp_path):
    page = tmp_path / "c.html"
    page.write_bytes(_contents_page(['<tr><td>Chapter 3.1.1.</td><td>Anthrax</td></tr>']))
    with pytest.raises(D.DerivedError, match="3.1.1.*link"):
        D.woah_manual_contents(page, base_url=CONTENTS_URL)
    page.write_bytes(_contents_page(['<tr><td>Chapter 3.1.1.</td><td><a href="old.pdf"></a>Anthrax</td></tr>']))
    with pytest.raises(D.DerivedError, match="3.1.1.*link"):  # an empty link is not the chapter link
        D.woah_manual_contents(page, base_url=CONTENTS_URL)


def test_manual_contents_skips_an_empty_link_to_a_superseded_pdf(tmp_path):
    # as WOAH prints chapter 3.6.8: an empty link to the 2023 PDF before the titled link, and a missing final period
    page = tmp_path / "c.html"
    page.write_bytes(_contents_page([
        '<tr><td><p>Chapter 3.6.8</p></td><td><p><a href="../2023/3.06.09_EQUINE_RHINO.pdf"></a><a href="2024_3.06.08.pdf">'
        'Equine rhinopneumonitis</a> (<strong>version adopted in May 2024</strong>)</p></td><td>&nbsp;</td></tr>']))
    assert D.woah_manual_contents(page, base_url=CONTENTS_URL).values.tolist() == [
        ["3.6.8", "Equine rhinopneumonitis", "version adopted in May 2024",
         "https://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/2024_3.06.08.pdf"]]


# ---------------------------------------------------------------- the 04e script: pinned row counts, real builders

REGISTER = pd.DataFrame([{"source_id": s, "side": "benchmark", "fetch_method": "portal"}
                         for s in ("woah_disease_pages", "woah_terrestrial_manual", "taylor_2001",
                                   "wahis_animal_reports")])


def _cap(cid, local, sha, url):
    sid, did = cid.split("__", 1)
    return {"capture_id": cid, "source_id": sid, "disease_id": did, "url": url, "expect": "html",
            "access_date": "2026-12-07", "local_file": local, "sha256": sha, "wayback_url": "", "status": "captured",
            "note": "fetched"}


def _woah_root(tmp_path, index_rows=None, manual_rows=None, pages=14):
    """A root whose manifest holds only the two WOAH derived ids (both real builders), 14 index pages of 2 diseases
    each (page 2 repeats one of page 1) and a contents page of 3 chapters."""
    root = tmp_path / "root"
    (root / "data").mkdir(parents=True)
    REGISTER.to_csv(root / "data" / "source_register.csv", index=False)
    caps_dir = root / "data_raw" / "captures"
    caps_dir.mkdir(parents=True)
    caps, man = [], []
    for n in range(1, pages + 1):
        cid = f"woah_disease_pages__index_p{n:02d}"
        cards = [_card(f"d{n:02d}a", f"Disease {n:02d} a"), _card(f"d{n:02d}b", f"Disease {n:02d} b")]
        if n == 2:
            cards.append(_card("d01a", "Disease 01 a"))
        p = caps_dir / f"{cid}.html"
        p.write_text(_index_page(cards), encoding="utf-8")
        caps.append(_cap(cid, f"data_raw/captures/{cid}.html", sha256_file(p), INDEX_URL.format(n)))
        man.append({"derived_capture_id": IDX, "input": cid, "input_sha256": sha256_file(p), "rule": "index",
                    "rows": "" if index_rows is None else str(index_rows)})
    cid = "woah_terrestrial_manual__contents_2024"
    p = caps_dir / f"{cid}.html"
    p.write_bytes(_contents_page([_ch("3.1.1", "Anthrax", "a.pdf", " (version adopted in May 2023)"),
                                  _ch("3.1.2", "Aujeszky’s disease", "b.pdf"),
                                  _ch("3.1.18", "Rabies", "r.pdf")]))
    caps.append(_cap(cid, f"data_raw/captures/{cid}.html", sha256_file(p), CONTENTS_URL))
    man.append({"derived_capture_id": MAN, "input": cid, "input_sha256": sha256_file(p), "rule": "contents",
                "rows": "" if manual_rows is None else str(manual_rows)})
    for c in caps:
        (root / "data_local" / "text" / c["capture_id"]).mkdir(parents=True)
        (root / "data_local" / "text" / c["capture_id"] / "p001.txt").write_text("x", encoding="utf-8")
    pd.DataFrame(caps, columns=CAPTURE_COLUMNS).to_csv(root / "data" / "reference_captures.csv", index=False)
    pd.DataFrame(man, columns=D.MANIFEST_COLUMNS).to_csv(root / "data" / "derived_references.csv", index=False)
    return root


def _woah_builders(mod):
    return {k: mod.BUILDERS[k] for k in (IDX, MAN)}


def test_04e_builders_include_the_woah_tables():
    mod = _load("der04e_h", "04e_derive_references.py")
    assert {IDX, MAN} <= set(mod.BUILDERS)


def test_04e_derives_both_woah_tables_with_pinned_counts(tmp_path, capsys):
    mod = _load("der04e_h", "04e_derive_references.py")
    root = _woah_root(tmp_path, index_rows=28, manual_rows=3)
    assert mod.main([], root=root, builders=_woah_builders(mod)) == 0
    reg = pd.read_csv(root / "data" / "reference_captures.csv", dtype=str, keep_default_na=False)
    assert validate_captures(reg, REGISTER, root) == []
    reg = reg.set_index("capture_id")
    i = reg.loc[IDX]
    assert (i["source_id"], i["disease_id"], i["expect"], i["status"]) == ("woah_disease_pages", "index", "csv",
                                                                           "captured")
    assert i["url"] == INDEX_URL.format(1) and i["access_date"] == "2026-12-07"
    p1 = sha256_file(root / "data_raw/captures/woah_disease_pages__index_p01.html")
    assert i["note"].startswith(f"derived by src/04e_derive_references.py from woah_disease_pages__index_p01 "
                                f"sha256 {p1}; woah_disease_pages__index_p02 sha256 ")
    assert i["note"].endswith("; rows 28; pages: csv p001")
    df = pd.read_csv(root / "data_raw" / "captures" / f"{IDX}.csv", dtype=str, keep_default_na=False)
    assert len(df) == 28 and df["url"].is_unique
    assert df.iloc[0].tolist() == ["Disease 01 a", "https://www.woah.org/en/disease/d01a/", "1"]
    assert df.iloc[-1].tolist() == ["Disease 14 b", "https://www.woah.org/en/disease/d14b/", "14"]
    m = reg.loc[MAN]
    assert (m["source_id"], m["disease_id"], m["expect"]) == ("woah_terrestrial_manual", "contents", "csv")
    assert m["note"].endswith("; rows 3; pages: csv p001")
    page = (root / "data_local" / "text" / MAN / "p001.txt").read_text(encoding="utf-8")
    assert page.split("\n")[0] == "chapter\ttitle\tadopted\turl"
    assert "3.1.2\tAujeszky’s disease\t\thttps://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/b.pdf" \
        in page.split("\n")
    assert mod.main(["--check"], root=root, builders=_woah_builders(mod)) == 0


def test_04e_stops_when_the_row_count_differs_from_the_manifest(tmp_path, capsys):
    mod = _load("der04e_h", "04e_derive_references.py")
    root = _woah_root(tmp_path, index_rows=208, manual_rows=3)
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert mod.main([], root=root, builders=_woah_builders(mod)) == 1
    err = capsys.readouterr().err
    assert IDX in err and "28 rows" in err and "208" in err
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap  # nothing written


def test_04e_stops_on_conflicting_row_pins(tmp_path, capsys):
    mod = _load("der04e_h", "04e_derive_references.py")
    root = _woah_root(tmp_path, index_rows=28, manual_rows=3)
    man = pd.read_csv(root / "data" / "derived_references.csv", dtype=str, keep_default_na=False)
    man.loc[0, "rows"] = "27"
    man.to_csv(root / "data" / "derived_references.csv", index=False)
    assert mod.main([], root=root, builders=_woah_builders(mod)) == 1
    assert "rows" in capsys.readouterr().err
    man.loc[0, "rows"] = "many"
    man.to_csv(root / "data" / "derived_references.csv", index=False)
    assert mod.main([], root=root, builders=_woah_builders(mod)) == 1


def test_04e_stops_unless_all_14_index_pages_are_inputs(tmp_path, capsys):
    mod = _load("der04e_h", "04e_derive_references.py")
    root = _woah_root(tmp_path, manual_rows=3)
    man = pd.read_csv(root / "data" / "derived_references.csv", dtype=str, keep_default_na=False)
    man = man[man["input"] != "woah_disease_pages__index_p07"]
    man.to_csv(root / "data" / "derived_references.csv", index=False)
    assert mod.main([], root=root, builders=_woah_builders(mod)) == 1
    assert "index pages" in capsys.readouterr().err


def test_derived_csv_rows_are_allowed_only_for_the_derived_ids(tmp_path):
    root = _woah_root(tmp_path)
    bad = pd.DataFrame([_cap("woah_disease_pages__rabies", "", "", "https://x.test/r") | {"expect": "csv",
                                                                                           "status": "failed"}],
                       columns=CAPTURE_COLUMNS)
    assert any("bad expect" in p for p in validate_captures(bad, REGISTER))
    ok = bad.assign(capture_id=IDX, disease_id="index")
    assert validate_captures(ok, REGISTER) == []
    assert C.DERIVED_CSV_CAPTURES == (IDX, MAN)
    assert C.reference_expects("woah_disease_pages") == ("pdf", "html")  # a target is never csv


# ---------------------------------------------------------------- passcheck: whole-source capture ids

def _basis(disease, reference):
    return pd.DataFrame([{"disease_id": disease, "field": "zoonotic_ref", "value": "no", "basis": "woah=no_page",
                          "reference": reference, "note": ""}], columns=UNIVERSE_SOURCES)


def _pc_root(tmp_path, status="captured"):
    root = tmp_path / "pc"
    (root / "data").mkdir(parents=True)
    (root / "data" / "source_register.csv").write_bytes((REPO_ROOT / "data" / "source_register.csv").read_bytes())
    rows = [_cap(cid, "x", "y", "https://x.test") | {"status": status} for cid in [IDX, MAN] + RAW]
    rows.append(_cap("woah_disease_pages__brucellosis", "x", "y", "https://x.test"))
    pd.DataFrame(rows, columns=CAPTURE_COLUMNS).to_csv(root / "data" / "reference_captures.csv", index=False)
    return root


def test_whole_source_capture_ids_are_explicit():
    assert WHOLE_SOURCE_CAPTURE_IDS == (IDX, MAN, *RAW)
    assert WHOLE_SOURCE_CAPTURE_SOURCES == ("taylor_2001", "wahis_animal_reports", "idsp_outbreak_archive")


def test_rabies_may_cite_the_woah_indexes(tmp_path):
    root = _pc_root(tmp_path)
    assert capture_reference_problems(_basis("rabies", f"{IDX} p1; {MAN} p1"), root) == []
    for cid in RAW:
        assert capture_reference_problems(_basis("rabies", f"{cid} p1"), root) == [], cid


def test_rabies_citing_another_diseases_woah_page_still_fails(tmp_path):
    root = _pc_root(tmp_path)
    probs = capture_reference_problems(_basis("rabies", "woah_disease_pages__brucellosis p1"), root)
    assert len(probs) == 1 and "brucellosis" in probs[0] and "rabies" in probs[0]
    probs = capture_reference_problems(_basis("rabies", f"{IDX} p1; woah_disease_pages__brucellosis"), root)
    assert len(probs) == 1 and "brucellosis" in probs[0]


def test_woah_index_citations_keep_the_other_checks(tmp_path):
    root = _pc_root(tmp_path, status="failed")
    probs = capture_reference_problems(_basis("rabies", f"{IDX} p1"), root)
    assert len(probs) == 1 and "failed" in probs[0]
    probs = capture_reference_problems(_basis("rabies", "woah_disease_pages__index_p15 p1"), root)
    assert len(probs) == 1 and "no row" in probs[0]


# ---------------------------------------------------------------- integration: the real captures

INDEX_FILES = [REPO_ROOT / "data_raw" / "captures" / f"woah_disease_pages__index_p{n:02d}.html" for n in range(1, 15)]
CONTENTS_FILE = REPO_ROOT / "data_raw" / "captures" / "woah_terrestrial_manual__contents_2024.html"


@pytest.mark.skipif(not all(p.exists() for p in INDEX_FILES), reason="WOAH index pages not captured on this machine")
def test_real_index_has_208_diseases():
    df = D.woah_disease_index(INDEX_FILES)
    assert len(df) == 208 and df["url"].is_unique
    assert df.groupby(df["index_page"].astype(int)).size().tolist() == [15] * 13 + [13]
    assert df.iloc[0].tolist() == ["Abalone viral ganglioneuritis (Abalone herpesvirus)",
                                   "https://www.woah.org/en/disease/abalone-viral-ganglioneuritis-abalone-herpesvirus/",
                                   "1"]
    assert "Aujeszky’s disease" in set(df["title"])


# The contents page as the author saved it on 7 Dec 2026 (ruling P2-R72): 122 chapter rows (121 printed "Chapter x.y.z."
# and one, 3.8.2, without the final period); the <title> still reads "2021 - 6eme edition", the rows are the 2024 edition.
CONTENTS_SHA256 = "9c184703172d6162ce69d7a5462e0551e0437d2c30574bac80f4b7298c596805"
TAHM = "https://www.woah.org/fileadmin/Home/eng/Health_standards/tahm/"


@pytest.mark.skipif(not CONTENTS_FILE.exists(), reason="Terrestrial Manual contents page not captured on this machine")
def test_real_manual_contents_has_122_chapters():
    assert sha256_file(CONTENTS_FILE) == CONTENTS_SHA256
    df = D.woah_manual_contents(CONTENTS_FILE).set_index("chapter")
    assert len(df) == 122 and df.index.is_unique and df["url"].is_unique
    counts = df.groupby(df.index.str.split(".").str[0]).size().to_dict()
    assert counts == {"1": 10, "2": 16, "3": 96}
    assert df.loc["3.1.19"].tolist() == ["Rabies (infection with rabies virus and other lyssaviruses)",
                                         "version adopted in May 2023", TAHM + "3.01.19_RABIES.pdf"]
    assert df.loc["3.6.8"].tolist() == ["Equine rhinopneumonitis (infection with Varicellovirus equidalpha1)",
                                        "version adopted in May 2024",
                                        TAHM + "202405_Chapter_3.06.08_EQUINE_RHINO.pdf"]
    assert df.loc["3.10.5"].tolist() == ["Zoonoses transmissible from non-human primates",
                                         "version adopted in May 2021", TAHM + "3.10.05_NONHUMAN_PRIMATES.pdf"]
    assert df.loc["3.8.2", "title"] == "Caprine arthritis/encephalitis and Maedi-visna"
    assert df.loc["3.3.9", "title"] == "Marek’s disease"  # &rsquo; on the page
    assert df.loc["3.4.6", "adopted"] == "" and df.loc["3.2.1", "adopted"] == "version adopted in 2022"
    assert int((df["adopted"] == "").sum()) == 6


def test_committed_manifest_pins_the_woah_inputs():
    man = D.read_manifest(REPO_ROOT)
    idx = man[man["derived_capture_id"] == IDX]
    assert idx["input"].tolist() == RAW[:14]
    assert set(idx["rows"]) == {"208"}
    con = man[man["derived_capture_id"] == MAN]
    assert con[["input", "input_sha256", "rows"]].values.tolist() == [[RAW[14], CONTENTS_SHA256, "122"]]
    assert set(man.loc[~man["derived_capture_id"].isin([IDX, MAN]), "rows"]) == {""}
    caps = C.read_captures(REPO_ROOT).set_index("capture_id")
    for _, m in man[man["derived_capture_id"].isin([IDX, MAN])].iterrows():
        if m["input"] in caps.index:
            assert caps.loc[m["input"], "sha256"] == m["input_sha256"]
