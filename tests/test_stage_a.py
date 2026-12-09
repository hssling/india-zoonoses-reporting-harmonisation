"""Task 4a: the stage A candidate-listing checker and the union of the two passes (synthetic files under tmp_path)."""
import csv
import importlib.util
import re
from pathlib import Path

import pandas as pd
import pytest

from zrh.stage_a import STAGE_A_COLUMNS, STAGE_A_SOURCES, check_stage_a

SRC = Path(__file__).resolve().parents[1] / "src"
PAGE = "Schedule of diseases. Anthrax; Foot-and-mouth disease; Rabies and the Q fever (Coxiella)."


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


UNION = _load("union_4b", "04b_stage_a_union.py")
CHECKER = _load("check_4a", "04a_check_stage_a.py")


# The csv line of the first row after _good_rows(): header + one row per stage A source + 1.
EXTRA_LINE = f"csv_line {len(STAGE_A_SOURCES) + 2}"


def _row(sid, name="Anthrax", part="Schedule", page="1", did="anthrax", prop="", extractor="stageA_pass1"):
    return dict(source_id=sid, list_part=part, printed_name=name, pdf_page=page, disease_id=did,
                proposed_id=prop, extractor=extractor)


def _root(tmp_path):
    (tmp_path / "data").mkdir(parents=True)
    pd.DataFrame([{"disease_id": "anthrax", "name_variant": "Anthrax", "source_id": "x"},
                  {"disease_id": "q_fever", "name_variant": "Q fever", "source_id": "x"},
                  {"disease_id": "rabies", "name_variant": "Rabies", "source_id": "x"}]).to_csv(
        tmp_path / "data" / "disease_synonyms.csv", index=False)
    for sid in STAGE_A_SOURCES:
        d = tmp_path / "data_local" / "text" / sid
        d.mkdir(parents=True)
        (d / "p001.txt").write_text(PAGE, encoding="utf-8")
    return tmp_path


def _write(folder, rows, notes=True):
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "candidates.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=STAGE_A_COLUMNS)
        w.writeheader()
        w.writerows(rows)
    if notes:
        (folder / "notes.md").write_text("none\n", encoding="utf-8")


def _folder(root, name="stageA_pass1"):
    return root / "data" / "extraction" / "full" / name


def _good_rows(extractor="stageA_pass1"):
    return [_row(sid, extractor=extractor) for sid in STAGE_A_SOURCES]


def _check(tmp_path, rows, name="stageA_pass1", notes=True):
    root = _root(tmp_path)
    rows = [{**r, "extractor": name} if r.get("extractor") == "stageA_pass1" else r for r in rows]
    _write(_folder(root, name), rows, notes)
    return check_stage_a(_folder(root, name), root)


def test_constants():
    assert len(STAGE_A_SOURCES) == 14 and STAGE_A_SOURCES[0] == "tiwari_2025_priority_zoonoses"
    assert STAGE_A_SOURCES[-1] == "usda_nlrad_2026"
    # DEV-9: the Schedule in force (Act 8 of 2026, serial 65(O)) first, then the 2009 Schedule as enacted (history)
    assert STAGE_A_SOURCES[4:6] == ("jan_vishwas_act_2026", "pcicda_act_2009_gazette")
    assert STAGE_A_COLUMNS == ["source_id", "list_part", "printed_name", "pdf_page", "disease_id", "proposed_id",
                               "extractor"]


def test_ok_case(tmp_path):
    assert _check(tmp_path, _good_rows()) == []


def test_name_not_on_page(tmp_path):
    rows = _good_rows() + [_row(STAGE_A_SOURCES[0], name="Smallpox", did="", prop="smallpox")]
    probs = _check(tmp_path, rows)
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "Smallpox" in probs[0]


def test_matching_is_case_punctuation_and_whitespace_tolerant(tmp_path):
    rows = _good_rows() + [_row(STAGE_A_SOURCES[0], name="  FOOT-AND-MOUTH   disease. ", did="",
                                prop="foot_and_mouth_disease"),
                           _row(STAGE_A_SOURCES[0], name="Coxiella)", part="p2", did="", prop="coxiella")]
    assert _check(tmp_path, rows) == []


def test_hyphen_across_line_break_still_found(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / STAGE_A_SOURCES[1] / "p001.txt").write_text(
        "Anthrax\nList:\nBrucel-\nlosis and Crimean-\nCongo haemorrhagic fever\nFoot-and-\nmouth disease\n", encoding="utf-8")
    rows = _good_rows() + [
        _row(STAGE_A_SOURCES[1], name="Brucellosis", did="", prop="brucellosis"),
        _row(STAGE_A_SOURCES[1], name="Crimean-Congo haemorrhagic fever", did="", prop="cchf"),
        _row(STAGE_A_SOURCES[1], name="Foot-and-mouth disease", did="", prop="fmd")]
    _write(_folder(root), rows)
    assert check_stage_a(_folder(root), root) == []


def test_ocr_page_is_accepted(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / STAGE_A_SOURCES[2] / "p002.ocr.txt").write_text("Scrub typhus", encoding="utf-8")
    rows = _good_rows() + [_row(STAGE_A_SOURCES[2], name="Scrub typhus", page="2", did="", prop="scrub_typhus")]
    _write(_folder(root), rows)
    assert check_stage_a(_folder(root), root) == []


def test_missing_page_file(tmp_path):
    rows = _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", page="7", did="rabies")]
    probs = _check(tmp_path, rows)
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "p007" in probs[0]


def test_bad_page_numbers(tmp_path):
    for bad in ("0", "-1", "x", "", "1.5"):
        probs = _check(tmp_path / f"b{bad or 'e'}", _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="rabies", page=bad)])
        assert len(probs) == 1 and "pdf_page" in probs[0], (bad, probs)


def test_wrong_extractor(tmp_path):
    rows = _good_rows()
    rows[3] = {**rows[3], "extractor": "pass1"}
    probs = _check(tmp_path, rows)
    assert len(probs) == 1 and "csv_line 5" in probs[0] and "extractor" in probs[0]
    probs = _check(tmp_path / "b", _good_rows(), name="stageA_other")
    assert any("stageA_pass1" in p and "stageA_pass2" in p for p in probs)
    # a row naming the other pass is also wrong
    probs = _check(tmp_path / "c", _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="rabies",
                                                          extractor="stageA_pass2")])
    assert len(probs) == 1 and "extractor" in probs[0]


def test_unknown_source(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row("not_a_source")])
    assert any(EXTRA_LINE in p and "not_a_source" in p for p in probs)


def test_both_ids_filled(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="rabies", prop="rabies")])
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "exactly one" in probs[0]


def test_neither_id_filled(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="", prop="")])
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "exactly one" in probs[0]


def test_bad_proposed_id(tmp_path):
    for bad in ("Q_fever", "q fever", "_q", "q__fever", "q-fever", "q_"):
        probs = _check(tmp_path / bad.replace(" ", "s"), _good_rows() + [
            _row(STAGE_A_SOURCES[0], name="Rabies", did="", prop=bad)])
        assert len(probs) == 1 and "proposed_id" in probs[0], (bad, probs)


def test_disease_id_not_in_synonym_table(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="no_such_id")])
    assert any(EXTRA_LINE in p and "no_such_id" in p for p in probs)


def test_disease_id_not_justified_by_the_synonym_table(tmp_path):
    # `Q fever` is on the page and q_fever is a real id, but the table maps `Rabies` only to rabies
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0], name="Rabies", did="q_fever")])
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "Rabies" in probs[0] and "synonym" in probs[0]
    # a name that is not a name_variant at all
    probs = _check(tmp_path / "b", _good_rows() + [_row(STAGE_A_SOURCES[0], name="Coxiella", did="q_fever")])
    assert len(probs) == 1 and "synonym" in probs[0]


def test_missing_source_is_named(tmp_path):
    rows = [r for r in _good_rows() if r["source_id"] not in ("eu_dir_2003_99", "usda_nlrad_2026")]
    probs = _check(tmp_path, rows)
    assert any("eu_dir_2003_99" in p and "no rows" in p for p in probs)
    assert any("usda_nlrad_2026" in p and "no rows" in p for p in probs)
    assert len(probs) == 2


def test_duplicate_row(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0])])
    assert len(probs) == 1 and EXTRA_LINE in probs[0] and "duplicate" in probs[0] and "csv_line 2" in probs[0]
    # the same name in another list part is a separate printed item
    assert _check(tmp_path / "b", _good_rows() + [_row(STAGE_A_SOURCES[0], part="Annex 2")]) == []


def test_header_notes_and_missing_files(tmp_path):
    root = _root(tmp_path)
    folder = _folder(root)
    folder.mkdir(parents=True)
    assert any("candidates.csv" in p and "missing" in p for p in check_stage_a(folder, root))
    (folder / "candidates.csv").write_text("source_id,printed_name\nx,y\n", encoding="utf-8")
    assert any("header" in p for p in check_stage_a(folder, root))
    _write(folder, _good_rows(), notes=False)
    probs = check_stage_a(folder, root)
    assert len(probs) == 1 and "notes.md" in probs[0]


def test_blank_name_and_short_row(tmp_path):
    probs = _check(tmp_path, _good_rows() + [_row(STAGE_A_SOURCES[0], name="  ", did="", prop="x")])
    assert any(EXTRA_LINE in p and "printed_name" in p for p in probs)
    root = _root(tmp_path / "s")
    _write(_folder(root), _good_rows())
    with open(_folder(root) / "candidates.csv", "a", encoding="utf-8") as fh:
        fh.write("only,three,cells\n")
    assert any(EXTRA_LINE in p and "cells" in p for p in check_stage_a(_folder(root), root))


def test_script_prints_ok_and_exits_one_on_problems(tmp_path, capsys):
    root = _root(tmp_path)
    _write(_folder(root), _good_rows())
    assert CHECKER.main([str(_folder(root))], root=root) == 0
    assert capsys.readouterr().out.strip() == "OK"
    _write(_folder(root), _good_rows() + [_row(STAGE_A_SOURCES[0], name="Smallpox", did="", prop="smallpox")])
    assert CHECKER.main([str(_folder(root))], root=root) == 1
    out = capsys.readouterr().out
    assert "Smallpox" in out and "1 problem" in out


# ------------------------------------------------------------------ union

CONFIRM_COLUMNS = ["pass", "csv_line", "source_id", "pdf_page", "printed_name", "checker_status", "result", "note",
                   "image_dpi"]


def _confirm(root, *rows):
    """The controller's page-image confirmations file (Task 4c fix round 2, P2-R40); rows are dicts with pass,
    csv_line, source_id, pdf_page, printed_name (`pass_` for pass) and optionally result (default "confirmed")."""
    d = root / "data" / "extraction" / "full"
    d.mkdir(parents=True, exist_ok=True)
    with open(d / "stageA_image_confirmations.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CONFIRM_COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({"checker_status": "problem", "result": "confirmed", "note": "synthetic", "image_dpi": "200",
                        **{k.rstrip("_"): str(v) for k, v in r.items()}})
    return root


def _both(tmp_path, rows1, rows2):
    root = _root(tmp_path)
    _write(_folder(root, "stageA_pass1"), rows1)
    _write(_folder(root, "stageA_pass2"), rows2)
    return _confirm(root)


def _compare(root):
    return pd.read_csv(root / "data" / "extraction" / "full" / "stageA_compare.csv", dtype=str,
                       keep_default_na=False)


def test_union_marks_one_pass_rows_and_mapping_disagreements(tmp_path, capsys):
    s = STAGE_A_SOURCES[0]
    r1 = _good_rows("stageA_pass1") + [
        _row(s, name="Rabies", did="rabies"),
        _row(s, name="Q fever", did="", prop="q_fever"),
        _row(s, name="Anthrax", part="Annex 2", did="anthrax", page="1")]
    r2 = [_row(x, extractor="stageA_pass2") for x in STAGE_A_SOURCES] + [
        _row(s, name="Rabies", did="", prop="rabies_x", extractor="stageA_pass2"),
        _row(s, name="Q fever", did="q_fever", extractor="stageA_pass2"),
        _row(s, name="Foot-and-mouth disease", did="", prop="fmd", extractor="stageA_pass2")]
    root = _both(tmp_path, r1, r2)
    assert UNION.main(root=root, run="full") == 0
    df = _compare(root)
    assert list(df.columns) == ["source_id", "list_part_pass1", "list_part_pass2", "printed_name", "pdf_page_pass1",
                                "pdf_page_pass2", "in_pass1", "in_pass2", "disease_id_pass1", "disease_id_pass2",
                                "proposed_id_pass1", "proposed_id_pass2", "mapping_agree", "ok_ocr_pass1",
                                "ok_ocr_pass2"]
    row = lambda sid, n: df[(df["source_id"] == sid) & (df["printed_name"].str.lower() == n)].iloc[0]  # noqa: E731
    assert row(s, "rabies")["mapping_agree"] == "no"
    assert row(s, "q fever")["mapping_agree"] == "yes"  # q_fever proposed by one pass, mapped by the other
    fmd = row(s, "foot-and-mouth disease")
    assert (fmd["in_pass1"], fmd["in_pass2"], fmd["mapping_agree"]) == ("no", "yes", "")
    assert fmd["list_part_pass1"] == "" and fmd["pdf_page_pass1"] == ""
    anth = row(s, "anthrax")  # same name in two list parts of pass 1 is one row, parts joined
    assert anth["in_pass2"] == "yes" and "Annex 2" in anth["list_part_pass1"] and "Schedule" in anth["list_part_pass1"]
    assert len(df) == len(set(zip(df["source_id"], df["printed_name"].str.lower())))
    out = capsys.readouterr().out
    assert "one pass only: 1" in out and "mapping disagreements: 1" in out
    assert "distinct mapped ids: 3" in out and "distinct proposals: 3" in out
    assert s in out


def test_union_refuses_a_failing_pass(tmp_path):
    bad = _good_rows("stageA_pass1") + [_row(STAGE_A_SOURCES[0], name="Smallpox", did="", prop="smallpox")]
    root = _both(tmp_path, bad, [_row(x, extractor="stageA_pass2") for x in STAGE_A_SOURCES])
    with pytest.raises(SystemExit, match="stageA_pass1"):
        UNION.main(root=root, run="full")
    assert not (root / "data" / "extraction" / "full" / "stageA_compare.csv").exists()


def test_union_is_full_run_only(tmp_path):
    root = _both(tmp_path, _good_rows("stageA_pass1"), [_row(x, extractor="stageA_pass2") for x in STAGE_A_SOURCES])
    with pytest.raises(SystemExit):
        UNION.main(root=root, run="pilot")


# ------------------------------------------------------------------ fix round 1 (P2-R23)

def test_name_with_no_letters_or_digits_is_a_problem(tmp_path):
    for bad in ("--", "...", "(", " . "):
        probs = _check(tmp_path / f"n{ord(bad[0])}", _good_rows() + [
            _row(STAGE_A_SOURCES[0], name=bad, did="", prop="x")])
        assert len(probs) == 1 and EXTRA_LINE in probs[0] and "no letters or digits" in probs[0], (bad, probs)


def test_same_name_on_two_pages_of_one_list_part_is_not_a_duplicate(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / STAGE_A_SOURCES[0] / "p002.txt").write_text(PAGE, encoding="utf-8")
    _write(_folder(root), _good_rows() + [_row(STAGE_A_SOURCES[0], page="2")])
    assert check_stage_a(_folder(root), root) == []
    _write(_folder(root), _good_rows() + [_row(STAGE_A_SOURCES[0], page="2"), _row(STAGE_A_SOURCES[0], page="2")])
    probs = check_stage_a(_folder(root), root)
    assert len(probs) == 1 and "duplicate" in probs[0]


def test_undecodable_page_is_a_named_problem(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / STAGE_A_SOURCES[0] / "p001.txt").write_bytes(b"Anthrax \xff\xfe bad")
    _write(_folder(root), _good_rows())
    probs = check_stage_a(_folder(root), root)
    assert len(probs) == 1 and "csv_line 2" in probs[0] and "p001" in probs[0] and "UTF-8" in probs[0]


def test_printed_name_broken_across_lines_matches(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / STAGE_A_SOURCES[1] / "p001.txt").write_text(
        "Anthrax\nBrucel-\nlosis\nFoot-and-\nmouth disease\n", encoding="utf-8")
    rows = _good_rows() + [
        _row(STAGE_A_SOURCES[1], name="Brucel-\nlosis", did="", prop="brucellosis"),
        _row(STAGE_A_SOURCES[1], name="Brucel- losis", part="p2", did="", prop="brucellosis"),
        _row(STAGE_A_SOURCES[1], name="Foot-and-\nmouth disease", did="", prop="fmd")]
    _write(_folder(root), rows)
    assert check_stage_a(_folder(root), root) == []


def test_padded_ids_do_not_cause_a_false_mapping_disagreement(tmp_path):
    s = STAGE_A_SOURCES[0]
    r1 = _good_rows("stageA_pass1") + [_row(s, name="Rabies", did="", prop="rabies_x")]
    r2 = [_row(x, extractor="stageA_pass2") for x in STAGE_A_SOURCES] + [
        _row(s, name="Rabies", did="", prop=" rabies_x ", extractor="stageA_pass2")]
    root = _both(tmp_path, r1, r2)
    UNION.main(root=root, run="full")
    df = _compare(root)
    assert df[df["printed_name"] == "Rabies"].iloc[0]["mapping_agree"] == "yes"
    assert df[df["printed_name"] == "Rabies"].iloc[0]["proposed_id_pass2"] == "rabies_x"


def test_union_prints_a_warning_list(tmp_path, capsys):
    s = STAGE_A_SOURCES[0]
    r1 = _good_rows("stageA_pass1") + [_row(s, name="Q fever", did="q_fever"), _row(s, name="Rabies", did="rabies")]
    r2 = [_row(x, extractor="stageA_pass2") for x in STAGE_A_SOURCES] + [
        _row(s, name="Rabies", did="rabies", extractor="stageA_pass2")]
    root = _both(tmp_path, r1, r2)
    root_page = root / "data_local" / "text" / s / "p001.txt"
    root_page.write_text(PAGE + " Q a", encoding="utf-8")
    r1.append(_row(s, name="Q", part="x", did="", prop="q"))
    _write(_folder(root, "stageA_pass1"), r1)
    assert UNION.main(root=root, run="full") == 0
    out = capsys.readouterr().out
    assert "WARNING" in out and "short one-word name" in out and "'Q'" in out
    assert "one pass only" in out and "Q fever" in out


def test_prompt_source_table_equals_stage_a_sources_in_order():
    """The source table of docs/UNIVERSE_STAGE_A_PROMPT.md and STAGE_A_SOURCES list the same ids in the same order."""
    text = (SRC.parent / "docs" / "UNIVERSE_STAGE_A_PROMPT.md").read_text(encoding="utf-8")
    ids = [m.group(1) for m in re.finditer(r"^\| `([a-z0-9_]+)` \|", text, flags=re.M)]
    assert tuple(ids) == STAGE_A_SOURCES


def test_a6_folder_checked_against_a6_sources(tmp_path):
    """ADD-11: an a6_pass folder is checked against the four A6 version sources, not the stage A sources."""
    from zrh.stage_a import A6_SOURCES
    root = _root(tmp_path)
    for sid in A6_SOURCES:
        d = root / "data_local" / "text" / sid
        d.mkdir(parents=True)
        (d / "p001.txt").write_text(PAGE, encoding="utf-8")
    folder = _folder(root, "a6_pass1")
    _write(folder, [_row(sid, extractor="a6_pass1") for sid in A6_SOURCES])
    assert CHECKER.main([str(folder)], root=root) == 0
    _write(folder, [_row(sid, extractor="a6_pass1") for sid in A6_SOURCES] +
           [_row("jan_vishwas_act_2026", extractor="a6_pass1", name="Rabies", did="rabies")])
    assert CHECKER.main([str(folder)], root=root) == 1
