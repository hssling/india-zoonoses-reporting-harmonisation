"""R67 (e): the author re-check workbook for adjudicated ratings (a NEW file, written once, read back fail-closed).

Synthetic fixtures only: the real data_local/author workbooks are never opened here.
"""
import importlib.util
import shutil
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.workbook import (RECHECK_AUTHOR_COLS, RECHECK_COLS, RECHECK_SHEET, read_recheck_workbook, recheck_rows,
                          write_recheck_workbook)

FACTS = pd.DataFrame([
    {"disease_id": "d1", "side": "human", "dimension": "5", "element": "tier", "value": "confirmed+suspected",
     "quote": "q", "source_id": "src_h", "pdf_page": "10", "extractor": "pass1", "adjudication": "agreed"},
    {"disease_id": "d1", "side": "animal", "dimension": "5", "element": "tier", "value": "confirmed",
     "quote": "q", "source_id": "src_joint", "pdf_page": "91", "extractor": "pass1", "adjudication": "agreed"},
    {"disease_id": "d1", "side": "human", "dimension": "8", "element": "unit", "value": "individual_case",
     "quote": "q", "source_id": "src_h", "pdf_page": "3", "extractor": "author", "adjudication": "author"},
    {"disease_id": "d1", "side": "human", "dimension": "8", "element": "data_link", "value": "planned_link",
     "quote": "q", "source_id": "src_h", "pdf_page": "4", "extractor": "pass1", "adjudication": "agreed"},
])
RATINGS = pd.DataFrame([
    {"disease_id": "d1", "dimension": "5", "rating": "partly_aligned", "rationale": "H=tier:confirmed+suspected; "
     "A=tier:confirmed; rule=D5", "extractor": "pass1", "adjudication": "agreed"},
    {"disease_id": "d1", "dimension": "8", "rating": "not_aligned", "rationale": "H=unit:individual_case; A=absent; "
     "rule=D8; link=planned_link", "extractor": "author", "adjudication": "author"},
])
P1 = RATINGS.drop(columns="adjudication").assign(rationale=["p1 r5", "p1 r8"])
P2 = RATINGS.drop(columns="adjudication").assign(rationale=["p2 r5", "=p2 r8"])
ITEMS = [("d1", "5", "joint source now governs the animal side"), ("d1", "8", "stale rationale")]


def _rows():
    return recheck_rows(RATINGS, FACTS, P1, P2, ITEMS)


def test_one_row_per_rating_with_its_facts_and_both_pass_rationales():
    rows = _rows()
    assert list(rows.columns) == RECHECK_COLS
    assert rows[["disease_id", "dimension"]].values.tolist() == [["d1", "5"], ["d1", "8"]]
    r5, r8 = rows.iloc[0], rows.iloc[1]
    assert r5["adjudicated_rating"] == "partly_aligned" and r5["adjudicated_rationale"].startswith("H=tier")
    assert r5["human_facts"] == "tier=confirmed+suspected (src_h p10)"
    assert r5["animal_facts"] == "tier=confirmed (src_joint p91)"
    assert (r5["rationale_pass1"], r5["rationale_pass2"]) == ("p1 r5", "p2 r5")
    assert r5["recheck_reason"] == "joint source now governs the animal side"
    assert r8["human_facts"] == "data_link=planned_link (src_h p4) | unit=individual_case (src_h p3)"
    assert r8["animal_facts"] == "no adjudicated facts row"
    assert r8["adjudication"] == "author"


def test_unknown_rating_is_refused():
    with pytest.raises(ValueError, match="no adjudicated rating"):
        recheck_rows(RATINGS, FACTS, P1, P2, [("d1", "9", "x")])


def test_written_once_with_blank_author_cells_and_formula_safe_text(tmp_path):
    path = tmp_path / "recheck_author_check.xlsx"
    write_recheck_workbook(_rows(), path)
    df = pd.read_excel(path, sheet_name=RECHECK_SHEET, dtype=str, keep_default_na=False)
    assert list(df.columns) == RECHECK_COLS + RECHECK_AUTHOR_COLS
    assert len(df) == 2 and (df[RECHECK_AUTHOR_COLS] == "").all().all()
    ws = openpyxl.load_workbook(path)[RECHECK_SHEET]
    col = RECHECK_COLS.index("rationale_pass2") + 1
    assert ws.cell(row=3, column=col).data_type == "s"  # "=p2 r8" stays text
    with pytest.raises(SystemExit, match="not overwriting"):
        write_recheck_workbook(_rows(), path)  # even an unfilled re-check workbook is never rewritten


def test_refuses_a_filled_or_unreadable_or_relaid_existing_file(tmp_path):
    path = tmp_path / "recheck_author_check.xlsx"
    write_recheck_workbook(_rows(), path)
    wb = openpyxl.load_workbook(path)
    wb[RECHECK_SHEET].title = "renamed"  # R59: author work under another sheet name
    wb.save(path)
    with pytest.raises(SystemExit, match="not overwriting"):
        write_recheck_workbook(_rows(), path)
    bad = tmp_path / "bad.xlsx"
    bad.write_bytes(b"not a workbook")  # R17
    with pytest.raises(SystemExit, match="cannot be opened"):
        write_recheck_workbook(_rows(), bad)
    assert bad.read_bytes() == b"not a workbook"


def _fill(path, entries):
    wb = openpyxl.load_workbook(path)
    ws = wb[RECHECK_SHEET]
    head = [c.value for c in ws[1]]
    for r, values in entries.items():
        for col, v in values.items():
            ws.cell(row=r, column=head.index(col) + 1, value=v)
    wb.save(path)


def test_read_back_a_filled_workbook(tmp_path):
    path = tmp_path / "recheck_author_check.xlsx"
    write_recheck_workbook(_rows(), path)
    _fill(path, {2: {"author_value": " aligned ", "author_note": "ok", "decision_entry": "author_entered"},
                 3: {"author_value": "not_aligned", "author_note": "kept", "decision_entry": "author_entered"}})
    df = read_recheck_workbook(path)
    assert df[["disease_id", "dimension", "author_value"]].values.tolist() == [["d1", "5", "aligned"],
                                                                              ["d1", "8", "not_aligned"]]
    assert df["adjudicated_rating"].tolist() == ["partly_aligned", "not_aligned"]


def test_read_back_fails_closed(tmp_path):
    path = tmp_path / "recheck_author_check.xlsx"
    with pytest.raises(ValueError, match="not found"):
        read_recheck_workbook(path)
    write_recheck_workbook(_rows(), path)
    with pytest.raises(ValueError, match="blank author cell"):
        read_recheck_workbook(path)
    assert len(read_recheck_workbook(path, require_complete=False)) == 2  # pending re-check can be inspected
    _fill(path, {2: {"author_value": "same", "author_note": "n", "decision_entry": "e"},
                 3: {"author_value": "aligned", "author_note": "n", "decision_entry": "e"}})
    with pytest.raises(ValueError, match=r"row 2: bad rating 'same'"):
        read_recheck_workbook(path)
    wb = openpyxl.load_workbook(path)
    wb[RECHECK_SHEET].delete_cols(RECHECK_COLS.index("dimension") + 1)
    wb.save(path)
    with pytest.raises(ValueError, match="lacks column"):
        read_recheck_workbook(path)


def _runner():
    spec = importlib.util.spec_from_file_location(
        "recheck_runner", Path(__file__).resolve().parents[1] / "src" / "03b_recheck_workbook.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_runner_on_a_copy_of_the_pilot_tables_writes_the_six_ratings_once(tmp_path):
    """The runner on COPIES of the committed pilot CSVs, writing into tmp_path (never data_local/author)."""
    repo = Path(__file__).resolve().parents[1]
    for rel in ("adjudicated/facts.csv", "pass1/ratings.csv", "pass2/ratings.csv"):
        dst = tmp_path / "data" / "extraction" / "pilot" / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(repo / "data" / "extraction" / "pilot" / rel, dst)
    # The adjudicated ratings as they were when the workbook was written (v0.1.1, before the author's re-check,
    # R69): the committed ratings.csv now carries the author's rationales, which the I7 reasons would not flag.
    shutil.copy(repo / "tests" / "fixtures" / "pilot_ratings_before_recheck.csv",
                tmp_path / "data" / "extraction" / "pilot" / "adjudicated" / "ratings.csv")
    run = _runner()
    assert run.main(root=tmp_path) == 0
    out = tmp_path / "data_local" / "author" / "recheck_author_check.xlsx"
    df = read_recheck_workbook(out, require_complete=False)
    assert df[["disease_id", "dimension"]].values.tolist() == [
        ["scrub_typhus", "6"], ["rabies", "8"], ["rabies", "5"], ["rabies", "6"], ["rabies", "7"], ["rabies", "9"]]
    assert (df[RECHECK_AUTHOR_COLS] == "").all().all()
    assert "I7" in df.loc[0, "recheck_reason"] and "respiratory" in df.loc[0, "recheck_reason"]
    assert all("napre_2021" in r and "DEV-8" in r for r in df.loc[2:, "recheck_reason"])
    assert "napre_2021 p91" in df.loc[2, "animal_facts"]
    assert df.loc[5, "animal_facts"] == "mandatory (napre_2021 p87)"  # D9 has no element: no "-=" prefix
    assert "(mandatory p87)" in df.loc[5, "recheck_reason"]
    with pytest.raises(SystemExit, match="not overwriting"):
        run.main(root=tmp_path)
