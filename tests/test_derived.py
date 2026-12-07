"""Task 4f (ADD-4; ruling P2-R61): derived reference tables for stage B, the Taylor 2001 species list with its bold
(= zoonotic) flag and the WAHIS India table as the union of two exports. Unit tests use tiny synthetic files in
tmp_path; the integration tests read the author's real files and are skipped when they are absent. No network."""
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh import capture as C
from zrh import derived as D
from zrh.capture import CAPTURE_COLUMNS, run_targets, validate_captures
from zrh.sources import sha256_file

# ---------------------------------------------------------------- Taylor line parser (fake spans, no PDF)

RUNNING = [(1, [("TimesNewRomanPS-BoldMT", "Appendix to "), ("TimesNewRomanPS-BoldItal", "Phil. Trans.")]),
           (1, [("TimesNewRomanPS-BoldMT", "July 29 2001"), ("TimesNewRomanPSMT", " ")]),
           (1, [("TimesNewRomanPSMT", "1 ")])]
PREAMBLE = [(1, [("TimesNewRomanPSMT", "Appendix A List of 1415 species ... Zoonotic species are shown in bold")]),
            (1, [("Arial-ItalicMT", "Not a species: before the first group header")])]


def _hdr(page, text):
    return (page, [("Arial-BoldMT", text + " ")])


def _sp(page, name, bold=False, upright=False):
    font = {(False, False): "Arial-ItalicMT", (True, False): "Arial-BoldItalicMT", (False, True): "ArialMT",
            (True, True): "Arial-BoldMT"}[(bold, upright)]
    return (page, [(font, name + "  ")])


def _lines():
    return (RUNNING + PREAMBLE
            + [_hdr(1, "Bacteria (and Rickettsia)"), _sp(1, "Bacillus anthracis", bold=True),
               _sp(1, "Abiotrophia defectiva"), (1, [("ArialNarrow", " ")])]
            + [(2, [("TimesNewRomanPS-BoldMT", "Appendix to Phil.")]), (2, [("TimesNewRomanPSMT", "2 ")]),
               _sp(2, "Corynebacterium bovis", bold=True)]
            + [_hdr(2, "Fungi"), _sp(2, "Aspergillus flavus"),
               _hdr(2, "Helminths"), _sp(2, "Ancylostoma  caninum", bold=True),
               _hdr(3, "Protozoa"), _sp(3, "Babesia microti", bold=True),
               _hdr(3, "Viruses (and prions)"), _sp(3, "Rabies virus", bold=True, upright=True),
               _sp(3, "Measles virus", upright=True)])


def test_parse_taylor_lines_groups_bold_and_pages():
    df = D.parse_taylor_lines(_lines(), total=None, zoonotic=None)
    assert list(df.columns) == D.TAYLOR_COLUMNS == ["group", "species", "zoonotic", "appendix_page"]
    assert df.values.tolist() == [
        ["bacteria", "Bacillus anthracis", "yes", "1"], ["bacteria", "Abiotrophia defectiva", "no", "1"],
        ["bacteria", "Corynebacterium bovis", "yes", "2"], ["fungi", "Aspergillus flavus", "no", "2"],
        ["helminths", "Ancylostoma caninum", "yes", "2"], ["protozoa", "Babesia microti", "yes", "3"],
        ["viruses", "Rabies virus", "yes", "3"], ["viruses", "Measles virus", "no", "3"]]


def test_parse_taylor_lines_pins_the_totals():
    D.parse_taylor_lines(_lines(), total=8, zoonotic=5)
    with pytest.raises(D.DerivedError, match="8 species"):
        D.parse_taylor_lines(_lines(), total=9, zoonotic=5)
    with pytest.raises(D.DerivedError, match="5 bold"):
        D.parse_taylor_lines(_lines(), total=8, zoonotic=4)
    with pytest.raises(D.DerivedError):
        D.parse_taylor_lines(_lines())  # the default pins are Taylor's published 1415 / 868


def test_parse_taylor_lines_refuses_a_mixed_bold_line():
    lines = _lines() + [(3, [("Arial-BoldItalicMT", "Hantaan "), ("Arial-ItalicMT", "virus")])]
    with pytest.raises(D.DerivedError, match="mixes bold"):
        D.parse_taylor_lines(lines, total=None, zoonotic=None)
    # a whitespace-only span in another font is not a mixed line
    ok = _lines() + [(3, [("Arial-BoldMT", "Hantaan virus"), ("ArialMT", "  ")])]
    assert D.parse_taylor_lines(ok, total=None, zoonotic=None).iloc[-1].tolist() == [
        "viruses", "Hantaan virus", "yes", "3"]


@pytest.mark.parametrize("missing", list(D.TAYLOR_GROUPS))
def test_parse_taylor_lines_refuses_a_missing_group_header(missing):
    lines = [ln for ln in _lines() if "".join(t for _, t in ln[1]).strip() != missing]
    with pytest.raises(D.DerivedError, match="group header"):
        D.parse_taylor_lines(lines, total=None, zoonotic=None)


def test_parse_taylor_lines_refuses_a_repeated_group_header():
    with pytest.raises(D.DerivedError, match="more than once"):
        D.parse_taylor_lines(_lines() + [_hdr(3, "Fungi")], total=None, zoonotic=None)


def test_taylor_pdf_lines_reads_fonts_from_a_generated_pdf(tmp_path):
    fitz = pytest.importorskip("fitz")
    doc = fitz.open()
    page = doc.new_page()
    y = 72
    for text, font in (("July 29 2001", "hebo"), ("Bacteria (and Rickettsia)", "hebo"), ("Bacillus anthracis", "hebo"),
                       ("Abiotrophia defectiva", "helv"), ("Fungi", "hebo"), ("Helminths", "hebo"),
                       ("Protozoa", "hebo"), ("Viruses (and prions)", "hebo"), ("Rabies virus", "hebo")):
        page.insert_text((72, y), text, fontname=font, fontsize=10)
        y += 20
    pdf = tmp_path / "t.pdf"
    doc.save(pdf)
    lines = D.taylor_pdf_lines(pdf)
    assert all(p == 1 for p, _ in lines)
    df = D.taylor_species(pdf, total=3, zoonotic=2)
    assert df.values.tolist() == [["bacteria", "Bacillus anthracis", "yes", "1"],
                                  ["bacteria", "Abiotrophia defectiva", "no", "1"],
                                  ["viruses", "Rabies virus", "yes", "1"]]


# ---------------------------------------------------------------- WAHIS union (synthetic csv files)

HEADER = "Year,Semester,Region,Country,Disease,Animal category,Occurence code,Disease status"


def _csv(path, rows, bom=False):
    text = "\n".join([HEADER] + rows) + "\n"
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
    return path


INDIA = ["2026,Jan-Jun-2026,Asia,India,Rabies,Domestic,,Present",
         "2025,Jan-Jun-2025,Asia,India,\"Avian influenza (Inf. with), poultry\",Domestic,Zone,Present",
         "2025,Jul-Dec-2025,Asia,India,Rabies,Domestic,,Present",
         "2016,Jan-Jun-2016,Asia,India,Anthrax,Wild,,Absent"]
WORLD = ["2026,Jan-Jun-2026,Asia,India,Rabies,Domestic,,Present",
         "2025,Jul-Dec-2025,Asia,India,Rabies,Domestic,,Present",
         "2025,Jul-Dec-2025,Asia,India,Anthrax,Domestic,,Present",            # world only
         "2025,Jul-Dec-2025,Asia,Nepal,Rabies,Domestic,,Present",             # not India
         "2015,Jul-Dec-2015,Asia,India,Glanders,Domestic,,Present",           # before the India file's first year
         "2016,Jan-Jun-2016,Asia,India,Anthrax,Wild,,Absent"]


def test_read_wahis_india_filters_country_and_year_in_chunks(tmp_path):
    p = _csv(tmp_path / "w.csv", WORLD, bom=True)
    df = D.read_wahis_india(p, min_year=2016, chunksize=2)
    assert list(df.columns) == D.WAHIS_COLUMNS
    assert sorted(df["Disease"]) == ["Anthrax", "Anthrax", "Rabies", "Rabies"]
    assert len(D.read_wahis_india(p, chunksize=2)) == 5  # no year floor: Glanders 2015 kept


def test_read_wahis_india_refuses_another_header(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text("Year,Semester,Country,Disease\n2025,Jan-Jun-2025,India,Rabies\n", encoding="utf-8")
    with pytest.raises(D.DerivedError, match="header"):
        D.read_wahis_india(p)


def test_wahis_union_dedupes_keeps_one_sided_rows_and_sorts(tmp_path):
    india, world = _csv(tmp_path / "i.csv", INDIA, bom=True), _csv(tmp_path / "w.csv", WORLD)
    df = D.wahis_union(india, world, chunksize=2)
    assert list(df.columns) == D.WAHIS_COLUMNS
    assert df[["Semester", "Disease", "Animal category"]].values.tolist() == [
        ["Jan-Jun-2026", "Rabies", "Domestic"],
        ["Jul-Dec-2025", "Anthrax", "Domestic"], ["Jul-Dec-2025", "Rabies", "Domestic"],
        ["Jan-Jun-2025", "Avian influenza (Inf. with), poultry", "Domestic"],
        ["Jan-Jun-2016", "Anthrax", "Wild"]]
    assert df.loc[3, "Occurence code"] == "Zone" and df.loc[0, "Occurence code"] == ""  # values unchanged
    a, b = D.read_wahis_india(india), D.read_wahis_india(world, min_year=2016)
    only_a, only_b = D.one_sided_keys(a, b)
    assert only_a == [("Jan-Jun-2025", "Avian influenza (Inf. with), poultry", "Domestic")]
    assert only_b == [("Jul-Dec-2025", "Anthrax", "Domestic")]


def test_wahis_union_stops_on_a_conflicting_key(tmp_path):
    india = _csv(tmp_path / "i.csv", INDIA)
    world = _csv(tmp_path / "w.csv", WORLD + ["2025,Jul-Dec-2025,Asia,India,Rabies,Domestic,,Absent"])
    with pytest.raises(D.DerivedError, match="Jul-Dec-2025.*Rabies"):
        D.wahis_union(india, world)


def test_union_wahis_refuses_an_unknown_semester():
    df = pd.DataFrame([["2025", "Q1-2025", "Asia", "India", "Rabies", "Domestic", "", "Present"]],
                      columns=D.WAHIS_COLUMNS)
    with pytest.raises(D.DerivedError, match="semester"):
        D.union_wahis([df])


def test_derived_csv_bytes_has_no_bom_and_lf(tmp_path):
    df = D.wahis_union(_csv(tmp_path / "i.csv", INDIA, bom=True), _csv(tmp_path / "w.csv", WORLD))
    data = D.derived_csv_bytes(df)
    assert not data.startswith(b"\xef\xbb\xbf") and b"\r" not in data and data.endswith(b"\n")
    assert data.splitlines()[0].decode() == HEADER
    back = pd.read_csv(__import__("io").BytesIO(data), dtype=str, keep_default_na=False)
    assert back.equals(df.reset_index(drop=True))


def test_text_pages_repeat_the_header():
    df = pd.DataFrame({"group": ["bacteria"] * 5, "species": list("abcde"), "zoonotic": ["no"] * 5,
                       "appendix_page": ["1"] * 5})
    pages, spans = D.text_pages(df, rows_per_page=2)
    assert len(pages) == 3 and spans == [("csv", 1, 3)]
    assert all(p.split("\n")[0] == "group\tspecies\tzoonotic\tappendix_page" for p in pages)
    assert D.pages_note(spans) == "csv p001-p003"
    assert D.pages_note([("csv", 1, 1)]) == "csv p001"


# ---------------------------------------------------------------- the 04e script (fake builders)

REGISTER = pd.DataFrame([{"source_id": s, "side": "benchmark", "fetch_method": "portal"}
                         for s in ("taylor_2001", "wahis_animal_reports", "woah_disease_pages")])
TAY, WAH = "taylor_2001__pathogen_database_bold", "wahis_animal_reports__india_union_2015_2026"
COMPANION = "data_raw/author_downloads/wahis_companion/world.csv"


def _load04e():
    spec = importlib.util.spec_from_file_location("der04e", REPO_ROOT / "src" / "04e_derive_references.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _cap(sid, did, local, sha, expect, url, note="author download"):
    return {"capture_id": f"{sid}__{did}", "source_id": sid, "disease_id": did, "url": url, "expect": expect,
            "access_date": "2026-12-06", "local_file": local, "sha256": sha, "wayback_url": "", "status": "captured",
            "note": note}


def _script_root(tmp_path):
    root = tmp_path
    (root / "data").mkdir()
    REGISTER.to_csv(root / "data" / "source_register.csv", index=False)
    caps_dir = root / "data_raw" / "captures"
    caps_dir.mkdir(parents=True)
    tay = caps_dir / "taylor_2001__pathogen_database.pdf"
    tay.write_bytes(b"%PDF-fake taylor")
    ind = _csv(caps_dir / "wahis_animal_reports__india_six_monthly_2016_2026.csv", INDIA, bom=True)
    wld = root / COMPANION
    wld.parent.mkdir(parents=True)
    _csv(wld, WORLD)
    for cid in ("taylor_2001__pathogen_database", "wahis_animal_reports__india_six_monthly_2016_2026"):
        (root / "data_local" / "text" / cid).mkdir(parents=True)
        (root / "data_local" / "text" / cid / "p001.txt").write_text("x", encoding="utf-8")
    caps = pd.DataFrame([
        _cap("woah_disease_pages", "rabies", "", "", "html", "https://example.test/r") | {"status": "failed",
                                                                                        "note": "HTTP 500"},
        _cap("taylor_2001", "pathogen_database", "data_raw/captures/taylor_2001__pathogen_database.pdf",
             sha256_file(tay), "pdf", "https://example.test/taylor.pdf"),
        _cap("wahis_animal_reports", "india_six_monthly_2016_2026",
             "data_raw/captures/wahis_animal_reports__india_six_monthly_2016_2026.csv", sha256_file(ind), "csv",
             "https://example.test/wahis", "author download; pages: csv p001-p001")], columns=CAPTURE_COLUMNS)
    caps.to_csv(root / "data" / "reference_captures.csv", index=False)
    man = pd.DataFrame([
        {"derived_capture_id": TAY, "input": "taylor_2001__pathogen_database", "input_sha256": sha256_file(tay),
         "rule": "bold = zoonotic"},
        {"derived_capture_id": WAH, "input": "wahis_animal_reports__india_six_monthly_2016_2026",
         "input_sha256": sha256_file(ind), "rule": "union"},
        {"derived_capture_id": WAH, "input": COMPANION, "input_sha256": sha256_file(wld), "rule": "union"}],
        columns=D.MANIFEST_COLUMNS)
    man.to_csv(root / "data" / "derived_references.csv", index=False)
    return root


def _fake_taylor(paths):
    assert len(paths) == 1 and paths[0].name == "taylor_2001__pathogen_database.pdf"
    df = pd.DataFrame([["bacteria", "Bacillus anthracis", "yes", "1"], ["viruses", "Measles virus", "no", "8"]],
                      columns=D.TAYLOR_COLUMNS)
    return df, ["zoonotic yes 1"]


def _builders(mod):
    return {TAY: _fake_taylor, WAH: mod.BUILDERS[WAH]}


def _register(root):
    return pd.read_csv(root / "data" / "reference_captures.csv", dtype=str, keep_default_na=False)


def test_04e_writes_files_pages_and_register_rows(tmp_path, capsys):
    mod = _load04e()
    assert set(mod.BUILDERS) == {TAY, WAH, "woah_disease_pages__index", "woah_terrestrial_manual__contents"}
    root = _script_root(tmp_path)
    before = (root / "data" / "reference_captures.csv").read_bytes()
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    after = (root / "data" / "reference_captures.csv").read_bytes()
    assert after.startswith(before)  # existing rows byte for byte
    reg = _register(root).set_index("capture_id")
    assert len(reg) == 5
    w = reg.loc[WAH]
    csv_path = root / "data_raw" / "captures" / f"{WAH}.csv"
    data = csv_path.read_bytes()
    assert not data.startswith(b"\xef\xbb\xbf") and b"\r" not in data
    ind_sha = sha256_file(root / "data_raw/captures/wahis_animal_reports__india_six_monthly_2016_2026.csv")
    wld_sha = sha256_file(root / COMPANION)
    assert w.to_dict() == {
        "source_id": "wahis_animal_reports", "disease_id": "india_union_2015_2026",
        "url": "https://example.test/wahis", "expect": "csv", "access_date": "2026-12-06",
        "local_file": f"data_raw/captures/{WAH}.csv", "sha256": sha256_file(csv_path), "wayback_url": "",
        "status": "captured",
        "note": (f"derived by src/04e_derive_references.py from wahis_animal_reports__india_six_monthly_2016_2026 "
                 f"sha256 {ind_sha}; {COMPANION} sha256 {wld_sha}; rows 5; pages: csv p001")}
    t = reg.loc[TAY]
    assert t["note"].endswith("; rows 2; zoonotic yes 1; pages: csv p001") and t["expect"] == "csv"
    assert t["url"] == "https://example.test/taylor.pdf" and t["source_id"] == "taylor_2001"
    page = (root / "data_local" / "text" / TAY / "p001.txt").read_text(encoding="utf-8")
    assert page.split("\n") == ["group\tspecies\tzoonotic\tappendix_page", "bacteria\tBacillus anthracis\tyes\t1",
                                "viruses\tMeasles virus\tno\t8"]
    assert validate_captures(_register(root), REGISTER, root) == []
    assert "rows 5" in capsys.readouterr().out


def test_04e_rerun_is_idempotent_and_check_passes(tmp_path):
    mod = _load04e()
    root = _script_root(tmp_path)
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap
    assert mod.main(["--check"], root=root, builders=_builders(mod)) == 0
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap


def test_04e_check_writes_nothing_and_fails_when_not_derived_or_tampered(tmp_path, capsys):
    mod = _load04e()
    root = _script_root(tmp_path)
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert mod.main(["--check"], root=root, builders=_builders(mod)) == 1
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    (root / "data_local" / "text" / TAY / "p001.txt").write_text("edited", encoding="utf-8")
    assert mod.main(["--check"], root=root, builders=_builders(mod)) == 1
    assert "p001" in capsys.readouterr().err


def test_04e_refuses_an_input_whose_hash_differs_from_the_manifest(tmp_path, capsys):
    mod = _load04e()
    root = _script_root(tmp_path)
    (root / COMPANION).write_bytes((root / COMPANION).read_bytes() + b"2026,Jan-Jun-2026,Asia,India,X,Wild,,Absent\n")
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert mod.main([], root=root, builders=_builders(mod)) == 1
    assert "differs from the manifest" in capsys.readouterr().err
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap  # nothing written, Taylor neither


def test_04e_refuses_a_bad_manifest(tmp_path, capsys):
    mod = _load04e()
    root = _script_root(tmp_path)
    man = pd.read_csv(root / "data" / "derived_references.csv", dtype=str, keep_default_na=False)
    man.loc[0, "derived_capture_id"] = "taylor_2001__other"
    man.to_csv(root / "data" / "derived_references.csv", index=False)
    assert mod.main([], root=root, builders=_builders(mod)) == 1
    assert "taylor_2001__other" in capsys.readouterr().err
    (root / "data" / "derived_references.csv").unlink()
    assert mod.main([], root=root, builders=_builders(mod)) == 1


def test_04e_refuses_to_change_an_existing_derived_row(tmp_path, capsys):
    mod = _load04e()
    root = _script_root(tmp_path)
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    reg = _register(root)
    reg.loc[reg["capture_id"] == TAY, "access_date"] = "2026-12-05"
    reg.to_csv(root / "data" / "reference_captures.csv", index=False)
    snap = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    assert mod.main([], root=root, builders=_builders(mod)) == 1
    assert TAY in capsys.readouterr().err
    assert {p: p.read_bytes() for p in root.rglob("*") if p.is_file()} == snap


def test_04_capture_reference_keeps_derived_rows_without_a_target(tmp_path):
    mod = _load04e()
    root = _script_root(tmp_path)
    assert mod.main([], root=root, builders=_builders(mod)) == 0
    caps = _register(root)
    targets = pd.DataFrame([{"source_id": "taylor_2001", "disease_id": "pathogen_database",
                             "url": "https://example.test/taylor.pdf", "expect": "pdf"},
                            {"source_id": "wahis_animal_reports", "disease_id": "india_six_monthly_2016_2026",
                             "url": "https://example.test/wahis", "expect": "csv"}], columns=C.TARGET_COLUMNS)

    def no_fetch(url):
        raise AssertionError(f"fetched {url}")
    out = run_targets(targets, caps, root, fetcher=no_fetch)
    for cid in (TAY, WAH):
        assert out.set_index("capture_id").loc[cid].to_dict() == caps.set_index("capture_id").loc[cid].to_dict()
    assert validate_captures(out, REGISTER, root) == []
    # and through the script itself: the derived rows stay captured and unlisted in the author block
    spec = importlib.util.spec_from_file_location("cap04", REPO_ROOT / "src" / "04_capture_reference.py")
    cap04 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cap04)
    targets.to_csv(root / "data" / "reference_targets.csv", index=False)
    assert TAY not in cap04.author_block(out) and WAH not in cap04.author_block(out)


# ---------------------------------------------------------------- integration: the author's real files

TAYLOR_PDF = REPO_ROOT / "data_raw" / "captures" / "taylor_2001__pathogen_database.pdf"
WAHIS_INDIA = REPO_ROOT / "data_raw" / "captures" / "wahis_animal_reports__india_six_monthly_2016_2026.csv"
WAHIS_WORLD = REPO_ROOT / "data_raw" / "author_downloads" / "wahis_companion" / "wahis_world_export_2026-12-06T2301.csv"


@pytest.mark.skipif(not TAYLOR_PDF.exists(), reason="Taylor 2001 appendix not captured on this machine")
def test_taylor_real_appendix_counts():
    df = D.taylor_species(TAYLOR_PDF)
    assert (len(df), int((df["zoonotic"] == "yes").sum())) == (1415, 868)
    by = df.groupby("group")["zoonotic"].agg(lambda s: (len(s), int((s == "yes").sum()))).to_dict()
    assert by == {"bacteria": (538, 270), "fungi": (307, 116), "helminths": (287, 274), "protozoa": (66, 43),
                  "viruses": (217, 165)}
    assert list(dict.fromkeys(df["group"])) == ["bacteria", "fungi", "helminths", "protozoa", "viruses"]


# The keys one export has and the other lacks (India rows, Year >= 2015), pinned from the controller's check and the
# 6 Dec 2026 run (ADD-4).
WAHIS_INDIA_ONLY = [
    ("Jan-Jun-2018", "Eastern equine encephalitis virus (Inf. with) (Eastern equine encephalomyelitis) (2006-)", "Wild"),
    ("Jan-Jun-2020", "Classical swine fever virus (Inf. with)", "Wild"),
    ("Jan-Jun-2022", "Influenza A viruses of high pathogenicity (Inf. with) (non-poultry including wild birds) (2017-)",
     "Domestic"),
    ("Jan-Jun-2024", "Yellow head virus genotype 1 (Inf. with) (2019-)", "Domestic"),
    ("Jul-Dec-2016", "Marteilia refringens (Inf. with)", "Domestic"),
    ("Jul-Dec-2019", "Pullorum disease", "Wild")]
WAHIS_WORLD_ONLY = [
    ("Jan-Jun-2015", "Nairobi sheep disease", "Wild"),
    ("Jan-Jun-2016", "Epizootic haematopoietic necrosis virus (Inf. with)", "Domestic"),
    ("Jan-Jun-2017", "Bonamia exitiosa (Inf. with)", "Wild"),
    ("Jul-Dec-2018", "Western equine encephalitis virus (Inf. with) (Western equine encephalomyelitis) (2006-)",
     "Domestic"),
    ("Jul-Dec-2019", "Salmonid alphavirus (Inf. with)(2014-)", "Domestic"),
    ("Jul-Dec-2020", "Mycoplasma mycoides subsp. mycoides (Inf. with) (Contagious bovine pleuropneumonia)", "Domestic"),
    ("Jul-Dec-2021", "Haemorrhagic septicaemia (Pasteurella multocida serotypes 6:b and 6:e)", "Wild"),
    ("Jul-Dec-2022", "Coxiella burnetii (Inf. with) (Q fever)", "Wild"),
    ("Jul-Dec-2023", "Bovine pestiviruses (Inf. with) (Bovine viral diarrhoea)", "Domestic"),
    ("Jul-Dec-2024", "Aujeszky's disease virus (Inf. with)", "Domestic")]


@pytest.mark.skipif(not (WAHIS_INDIA.exists() and WAHIS_WORLD.exists()), reason="WAHIS exports not on this machine")
def test_wahis_real_union():
    india = D.read_wahis_india(WAHIS_INDIA)
    assert int(india["Year"].astype(int).min()) == 2015 and len(india) == 5077
    world = D.read_wahis_india(WAHIS_WORLD, min_year=2015)
    only_india, only_world = D.one_sided_keys(india, world)
    assert (len(only_india), len(only_world)) == (6, 10)
    assert only_india == WAHIS_INDIA_ONLY and only_world == WAHIS_WORLD_ONLY
    df = D.union_wahis([india, world])  # raises on any conflicting key: 0 conflicts
    assert len(df) == 5087
    years = df["Year"].astype(int)
    assert (int((years <= 2025).sum()), int((years == 2026).sum())) == (5081, 6)


def test_committed_manifest_pins_the_inputs():
    man = D.read_manifest(REPO_ROOT)
    assert man.loc[man["derived_capture_id"].isin([TAY, WAH]),
                   ["derived_capture_id", "input", "input_sha256"]].values.tolist() == [
        [TAY, "taylor_2001__pathogen_database", "e405c4715304d070a384c772367ee1394c14c7431140d0f15ae44f46b2638c55"],
        [WAH, "wahis_animal_reports__india_six_monthly_2016_2026",
         "5b0b95e49574b7a6c6009cb696e342d2edae9096d0af95fc121052e5d1597af7"],
        [WAH, "data_raw/author_downloads/wahis_companion/wahis_world_export_2026-12-06T2301.csv",
         "0a3d3c295c22224ffbef9b9e48ed804cbb3218ed0b18b4ec915539fd4c5cad76"]]
    assert set(man["derived_capture_id"]) == set(_load04e().BUILDERS)
    caps = C.read_captures(REPO_ROOT).set_index("capture_id")
    for _, m in man.iterrows():  # a capture-id input carries the hash its register row records
        if m["input"] in caps.index:
            assert caps.loc[m["input"], "sha256"] == m["input_sha256"]
