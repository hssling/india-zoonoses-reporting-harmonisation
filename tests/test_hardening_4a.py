"""Task 4a pre-full-run hardening C1-C3 (C4 is in test_primary.py); synthetic files under tmp_path only."""
import pandas as pd
import pytest
from test_capture import QUOTE, _fact_for, _real_root
from test_full_recheck import AGREE, RECHECK, _cycle1_leaves_a_flag

from zrh.passcheck import _CAPTURE_TOKEN, load_checked_pass, load_pass_pair, universe_sources_problems
from zrh.schema import TABLES, UNIVERSE_SOURCES


# ---- C1a: load_checked_pass checks the capture files of every capture it cites (P2-R13)

def _pass_with_capture(root, cid):
    out = root / "data" / "extraction" / "pilot" / "pass1"
    out.mkdir(parents=True)
    for t, cols in TABLES.items():
        pd.DataFrame(columns=cols).to_csv(out / f"{t}.csv", index=False)
    _fact_for("rabies", cid, element="schedule").to_csv(out / "facts.csv", index=False)


@pytest.mark.parametrize("tamper", ["file", "missing_file", "missing_text"])
def test_load_checked_pass_checks_cited_capture_files(tmp_path, tamper):
    root, cid = _real_root(tmp_path, tamper=tamper)
    _pass_with_capture(root, cid)
    with pytest.raises(SystemExit, match=cid):
        load_checked_pass(root, "facts", "pass1", strict=False)


def test_load_checked_pass_accepts_an_intact_capture(tmp_path):
    root, cid = _real_root(tmp_path)
    _pass_with_capture(root, cid)
    assert len(load_checked_pass(root, "facts", "pass1", strict=False)) == 1


def test_load_checked_pass_names_a_cited_capture_with_no_row(tmp_path):
    root, cid = _real_root(tmp_path)
    _pass_with_capture(root, "woah_disease_pages__zz")
    with pytest.raises(SystemExit, match="woah_disease_pages__zz"):
        load_checked_pass(root, "facts", "pass1", strict=False)


# ---- C1b: a full-run universe pass is held to the universe_sources.csv check before it is used

def _universe_pass(root, name, with_basis):
    (root / "data").mkdir(exist_ok=True)
    pd.DataFrame({"disease_id": ["d1"]}).to_csv(root / "data" / "disease_synonyms.csv", index=False)
    pd.DataFrame([{"source_id": "idsp_tot_manual_2020", "side": "human"}]).to_csv(
        root / "data" / "source_register.csv", index=False)
    out = root / "data" / "extraction" / "full" / name
    out.mkdir(parents=True)
    row = {c: "not_classified" for c in TABLES["universe"]}
    row.update(disease_id="d1", schedule_group="", extractor=name, endemicity="endemic")
    pd.DataFrame([row], columns=TABLES["universe"]).to_csv(out / "universe.csv", index=False)
    if with_basis:
        pd.DataFrame([{"disease_id": "d1", "field": "endemicity", "value": "endemic", "basis": "b",
                       "reference": "PMID 1", "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
            out / "universe_sources.csv", index=False)


def test_full_universe_pair_needs_the_basis_file_of_each_pass(tmp_path):
    _universe_pass(tmp_path, "pass1", True)
    _universe_pass(tmp_path, "pass2", False)
    with pytest.raises(SystemExit) as e:
        load_pass_pair(tmp_path, "universe", "full")
    assert "pass2" in str(e.value) and "universe_sources.csv" in str(e.value)
    assert "pass1:" not in str(e.value)


def test_full_universe_pair_with_both_basis_files_loads(tmp_path):
    _universe_pass(tmp_path, "pass1", True)
    _universe_pass(tmp_path, "pass2", True)
    p1, p2 = load_pass_pair(tmp_path, "universe", "full")
    assert len(p1) == len(p2) == 1


def test_full_universe_basis_row_problem_names_file_and_row(tmp_path):
    _universe_pass(tmp_path, "pass1", True)
    _universe_pass(tmp_path, "pass2", True)
    bad = tmp_path / "data" / "extraction" / "full" / "pass1" / "universe_sources.csv"
    pd.DataFrame([{"disease_id": "d1", "field": "endemicity", "value": "endemic", "basis": "b",
                   "reference": "woah_dissease_pagess__rabies", "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
        bad, index=False)
    with pytest.raises(SystemExit) as e:
        load_pass_pair(tmp_path, "universe", "full")
    assert "pass1" in str(e.value) and "universe_sources.csv row 0" in str(e.value)


# ---- C2: a still-blank re-check cycle is refused before anything is logged (Task 1 N-1)

def test_blank_recheck_cycle_is_refused_and_not_logged(tmp_path):
    root, full, book, _ = _cycle1_leaves_a_flag(tmp_path)
    RECHECK.main(root=root, run="full")
    book2 = full.author_dir / "recheck_author_check_2.xlsx"
    before = full.release_log.read_text(encoding="utf-8")
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    assert book2.name in str(e.value) and "blank" in str(e.value)
    assert full.release_log.read_text(encoding="utf-8") == before
    assert book2.name not in before


# ---- C3: the capture-id token also catches `<id>.<2-4 letters>` unless it is a real file extension (Task 2 N2)

def test_capture_token_catches_an_id_followed_by_a_dot_suffix():
    ids = {"woah_disease_pages__rabies.p3": ["woah_disease_pages__rabies"],
           "woah_disease_pages__rabies.page": ["woah_disease_pages__rabies"],
           "woah_disease_pages__rabies.xyz": ["woah_disease_pages__rabies"],
           "woah_disease_pages__rabies.": ["woah_disease_pages__rabies"],
           "see woah_disease_pages__rabies.Next": ["woah_disease_pages__rabies"]}
    for text, want in ids.items():
        assert _CAPTURE_TOKEN.findall(text) == want, text


def test_capture_token_still_exempts_real_file_names():
    for text in ("supplement AAa2009__27.pdf", "x__y.html", "x__y.xlsx", "x__y.CSV", "a__b.docx", "a__b.png"):
        assert _CAPTURE_TOKEN.findall(text) == [], text


def test_dot_suffix_capture_with_no_row_fails_the_basis_check(tmp_path):
    root, cid = _real_root(tmp_path)
    out = root / "out"
    out.mkdir()
    u = pd.DataFrame([{c: "" for c in TABLES["universe"]}])
    u.loc[0, ["disease_id", "zoonotic_ref"]] = ["rabies", "yes"]
    for ref, bad in (("woah_disease_pages__nipah.page", True), ("woah_disease_pages__nipah.pdf", False)):
        pd.DataFrame([{"disease_id": "rabies", "field": "zoonotic_ref", "value": "yes", "basis": "b",
                       "reference": f"{ref} and {cid}", "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
            out / "universe_sources.csv", index=False)
        probs = universe_sources_problems(out, u, root)
        assert bool(any("woah_disease_pages__nipah" in p for p in probs)) is bad, (ref, probs)


# ---- fix round 1 (P2-R23) I2: the capture FILES cited only in universe_sources.csv are checked in a full run

def _cap_universe_pass(root, name, cid):
    (root / "data" / "extraction" / "full").mkdir(parents=True, exist_ok=True)
    out = root / "data" / "extraction" / "full" / name
    out.mkdir()
    row = {c: "not_classified" for c in TABLES["universe"]}
    row.update(disease_id="rabies", schedule_group="", extractor=name, zoonotic_ref="yes")
    pd.DataFrame([row], columns=TABLES["universe"]).to_csv(out / "universe.csv", index=False)
    pd.DataFrame([{"disease_id": "rabies", "field": "zoonotic_ref", "value": "yes", "basis": "b",
                   "reference": cid, "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
        out / "universe_sources.csv", index=False)


@pytest.mark.parametrize("tamper", [None, "file", "missing_file", "missing_text"])
def test_full_universe_pair_checks_capture_files_cited_in_the_basis_file(tmp_path, tamper):
    root, cid = _real_root(tmp_path, tamper=tamper)
    _cap_universe_pass(root, "pass1", cid)
    _cap_universe_pass(root, "pass2", cid)
    if tamper is None:
        assert len(load_pass_pair(root, "universe", "full")[0]) == 1
        return
    with pytest.raises(SystemExit) as e:
        load_pass_pair(root, "universe", "full")
    assert cid in str(e.value) and "universe_sources.csv" in str(e.value) and "pass1" in str(e.value)


def test_capture_token_covers_more_extensions():
    for ext in ("gif", "tif", "tiff", "rtf", "odt", "ods", "log", "bak", "xlsm", "svg", "bmp", "webp", "eml"):
        assert _CAPTURE_TOKEN.findall(f"x__y.{ext}") == [], ext
