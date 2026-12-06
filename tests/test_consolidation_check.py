"""Fix round 1 (b): src/04c_verify_consolidation.py rebuilds each provision serial 65 amends and compares it with the
India Code text (author decision of 6 Dec 2026). Synthetic texts under tmp_path only."""
import csv
import hashlib
import importlib.util
from pathlib import Path

import pytest

_spec = importlib.util.spec_from_file_location(
    "verify_consolidation", Path(__file__).resolve().parents[1] / "src" / "04c_verify_consolidation.py")
V = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(V)

AMENDING = ("THE SCHEDULE\n(1)\n(2)\n65. 2009 27 The Test Act, 2009. (A) In section 2, in clause (b), for the words "
            "“old words”, the words “new words” shall be substituted. (B) In section 4, in "
            "sub-section (1), after the words “the anchor”, the words “at once” shall be "
            "inserted. (O) For the Schedule, the following Schedule shall be substituted, namely:—\n")
PRS_2009 = ("1. Short title. - (1) This Act may be called the Test Act.\n"
            "2. Definitions. - In this Act, - (a) \"animal\" means any cow; (b) \"disease\" means old words here; "
            "(c) \"owner\" means a keeper.\n"
            "4. Duty to report. - (1) Every keeper shall report the anchor to the officer. (2) Nothing else.\n")
INDIA_CODE = ("1. Short title.—(1) This Act may be called the Test Act.\n"
              "2. Definitions.—In this Act,— (a) “animal” means any cow; (b) “disease” "
              "means 1[new words] here;\n(c) “owner” means a keeper.\n"
              "4. Duty to report.—(1) Every keeper shall report the anchor 2[at once] to the officer.\n"
              "(2) Nothing else.\n"
              "1. Subs. by Act 8 of 2026, s. 2 and Sch. (w.e.f. 1-7-2026).\n2. Ins. by s. 2 and Sch., ibid.\n")


ACCEPTED_HEADER = "provision,item,before,rebuilt_form,india_code_form,after,cause,ruling\n"


def _root(tmp_path, india_code=INDIA_CODE, prs=PRS_2009, gazette="", amending=AMENDING, gazette_ocr=None,
          accepted=ACCEPTED_HEADER):
    if accepted is not None:   # Hold H fix round 1 (M2): the accepted-differences file is required
        (tmp_path / "data").mkdir(parents=True, exist_ok=True)
        (tmp_path / "data" / "consolidation_accepted_differences.csv").write_text(accepted, encoding="utf-8")
    for sid, text in ((V.AMENDING, amending), (V.PRS_2009, prs), (V.GAZETTE_2009, gazette),
                      (V.INDIA_CODE, india_code)):
        d = tmp_path / "data_local" / "text" / sid
        d.mkdir(parents=True)
        (d / "p001.txt").write_text(text, encoding="utf-8")
    if gazette_ocr is not None:
        (tmp_path / "data_local" / "text" / V.GAZETTE_2009 / "p001.ocr.txt").write_text(gazette_ocr, encoding="utf-8")
    return tmp_path


def _rows(root):
    with open(root / "outputs" / "full" / "consolidation_check.csv", encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_a_faithful_consolidation_matches_and_exits_0(tmp_path, capsys):
    root = _root(tmp_path)
    assert V.main([], root) == 0
    rows = _rows(root)
    assert [r["provision"] for r in rows] == ["s.2(b)", "s.2", "s.4(1)", "s.4"]
    assert {r["status"] for r in rows} == {"match"}
    assert list(rows[0]) == ["provision", "item", "operation_result", "status", "note", "gazette_ocr_result",
                             "gazette_ocr_note"]
    assert [r["operation_result"] for r in rows] == ["applied", "", "applied", ""]
    assert {r["gazette_ocr_result"] for r in rows if r["operation_result"]} == {"no_ocr_text"}
    # the Gazette text of 2009 is empty here, so the PRS copy is the base and every note says so
    assert all(f"{V.PRS_2009} (PRS copy, native text), because the native text of {V.GAZETTE_2009} is empty"
               in r["note"] for r in rows)
    assert "4 rows; 4 match; 0 accepted_editorial; 0 not matched" in capsys.readouterr().out


def test_a_differing_word_is_a_mismatch_named_and_exits_1(tmp_path, capsys):
    root = _root(tmp_path, india_code=INDIA_CODE.replace("2[at once]", "2[at one time]"))
    assert V.main([], root) == 1
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.4"]["status"] == "mismatch" and by["s.4(1)"]["status"] == "mismatch"
    assert "rebuilt 'once' vs India Code 'one time'" in by["s.4"]["note"]
    assert by["s.2"]["status"] == "match"
    assert "NOT MATCHED: s.4 (B): mismatch" in capsys.readouterr().out


def test_every_word_level_difference_is_listed(tmp_path):
    ic = INDIA_CODE.replace("any cow", "any cattle").replace("a keeper", "the keeper")
    root = _root(tmp_path, india_code=ic)
    assert V.main([], root) == 1
    note = {r["provision"]: r for r in _rows(root)}["s.2"]["note"]
    assert note.startswith("whole section: 2 word-level difference(s)")
    assert "rebuilt 'cow;' vs India Code 'cattle;'" in note and "rebuilt 'a' vs India Code 'the'" in note


def test_amending_words_missing_from_the_2009_text_are_reported_not_applied(tmp_path):
    root = _root(tmp_path, prs=PRS_2009.replace("old words", "older words"))
    assert V.main([], root) == 1
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.2(b)"]["status"] == "base_words_not_found"
    assert "'old words' found 0 times" in by["s.2(b)"]["note"]
    assert by["s.2"]["status"] == "mismatch" and "(items (A) could not be applied)" in by["s.2"]["note"]


def test_the_2009_gazette_text_is_the_base_when_it_has_text(tmp_path):
    root = _root(tmp_path, prs="", gazette=PRS_2009)
    assert V.main([], root) == 0
    assert all(f"2009 base: {V.GAZETTE_2009} (Gazette text)" in r["note"] for r in _rows(root))


def test_a_section_missing_from_the_india_code_text_is_not_found(tmp_path):
    root = _root(tmp_path, india_code=INDIA_CODE.split("4. Duty")[0])
    assert V.main([], root) == 1
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.4"]["status"] == "not_found" and "India Code text" in by["s.4"]["note"]


def test_no_input_text_is_changed(tmp_path):
    root = _root(tmp_path, india_code=INDIA_CODE.replace("at once", "later"))
    files = sorted((root / "data_local").rglob("*.txt"))
    before = [hashlib.sha256(f.read_bytes()).hexdigest() for f in files]
    V.main([], root)
    assert [hashlib.sha256(f.read_bytes()).hexdigest() for f in files] == before


def test_normalisation_ignores_case_whitespace_quotes_dashes_and_anchors():
    assert V.norm("“Animal”  Means\n‘X’ — in-charge") == V.norm('"animal" means "x" - in charge')
    assert V.norm("( b ) x ,y") == "(b) x,y"   # no space before , . ; : ) or after (; none is added


def test_headings_without_a_full_stop_or_with_one_inside_are_sections():
    text = ("9. Contents of certificate - Every certificate. 27. Powers to hold post-mortem examination. - 1) Where "
            "x. 30. Village Officers, etc., to assist. - All officers.")
    assert list(V.sections(text)) == ["9", "27", "30"]


def test_a_clause_run_on_after_or_is_found():
    sec = "7. x. (3) no animal shall be moved unless (a) it is vaccinated; or (b) it is certified."
    assert sec[V._unit_start(sec, "b"):].startswith("(b) it is")


def test_unrecognised_amending_wording_stops_the_check(tmp_path, capsys):
    root = _root(tmp_path, amending=AMENDING.replace("shall be substituted. (B)", "is replaced. (B)"))
    assert V.main([], root) == 1
    assert "amendment wording not recognised" in capsys.readouterr().err
    assert not (root / "outputs" / "full" / "consolidation_check.csv").exists()


# ---- fix round 2 (ruling P2-R32): the Gazette OCR as a diagnostic beside the native-text base ----

# The 2009 Gazette as OCR reads it: marginal headings, joined words, a misread number, and Schedule items after s.4.
GAZETTE_OCR = ("1. (1) This Act may be called the Test Act.\nDefinitions.\n2. In this Act,- (a) \"animal\" means any cow;\n"
               "(b) \"disease\" means oldwords here; (c) \"owner\" means a keeper.\nDuty to\n"
               "4. (1) Every keeper shall report theanchor to the officer.\n(2) Nothing else.\n"
               "THE SCHEDULE\n1. Anthrax.\n3, Bluetongue.\n")


def test_the_gazette_ocr_is_a_diagnostic_column_and_never_changes_the_status(tmp_path):
    prs = PRS_2009.replace("(2) Nothing else.", "2) Nothing else.")     # a defect of the PRS base, as in s.27
    root = _root(tmp_path, prs=prs, gazette_ocr=GAZETTE_OCR)
    assert V.main([], root) == 1                                   # the native-text base decides the exit status
    by = {(r["provision"], r["item"]): r for r in _rows(root)}
    sec4 = by[("s.4", "(B)")]
    assert sec4["status"] == "mismatch" and sec4["gazette_ocr_result"] == "india_code_form"
    assert "'2)' vs '(2)': Gazette OCR has the india code form" in sec4["gazette_ocr_note"]
    op = by[("s.4(1)", "(B)")]
    assert op["operation_result"] == "applied" and op["status"] == "mismatch"   # its own result stays visible
    assert op["gazette_ocr_result"] == "base_words_found"
    assert by[("s.2(b)", "(A)")]["gazette_ocr_result"] == "base_words_found"
    assert by[("s.2", "(A)")]["status"] == "match" and by[("s.2", "(A)")]["gazette_ocr_result"] == "not_applicable"
    assert all("2009 base: pcicda_act_2009 (PRS copy, native text)" in r["note"] for r in by.values())


def test_base_words_missing_from_the_base_are_looked_up_in_the_gazette_ocr(tmp_path):
    root = _root(tmp_path, prs=PRS_2009.replace("old words", "older words"), gazette_ocr=GAZETTE_OCR)
    assert V.main([], root) == 1
    op = {(r["provision"], r["item"]): r for r in _rows(root)}[("s.2(b)", "(A)")]
    assert op["operation_result"] == op["status"] == "base_words_not_found"
    assert op["gazette_ocr_result"] == "base_words_found" and "'oldwords'" in op["gazette_ocr_note"]


def test_gazette_ocr_sections_take_the_longest_rising_run_of_numbers():
    secs = V.gazette_ocr_sections([GAZETTE_OCR])
    assert list(secs) == ["1", "2", "4"]                       # Schedule items "1." and "3," fall out of the run
    assert secs["4"].startswith("4(1)everykeeper") and "anthrax" in secs["4"]
