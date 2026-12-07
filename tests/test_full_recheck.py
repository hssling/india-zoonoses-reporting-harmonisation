"""Task 1 fix round 1, ruling P2-R6: the full run's re-check cycle (flag -> pending -> re-check workbook -> final).

03 --run full stops on any I3/I5/I7 flag, writing the provisional tables and the flags under
data/extraction/full/adjudicated/pending/; 03b --run full builds the re-check workbook from those flags (no
hard-coded list); 03 --run full --recheck applies it, re-runs the checks and writes the final tables only when the
flags are clear. Synthetic files under tmp_path only; data_local/author/ of the repo is never touched.
"""
import importlib.util
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.runs import run_paths

SRC = Path(__file__).resolve().parents[1] / "src"
QUOTE = "the quick brown fox jumps over the lazy dog today"
OCR_QUOTE = "notify the district surveillance officer within one week"
SOURCE = "idsp_tot_manual_2020"
RATIONALES = {("disease_a", "4"): "H=24h; A=absent; rule=D4",            # wrong: the fact is weekly (I7)
              ("disease_a", "5"): "H=tier:confirmed; A=absent; rule=D5",
              ("disease_b", "4"): "H=24h; A=absent; rule=D4"}
FIXED = {("disease_a", "4"): "H=weekly; A=absent; rule=D4", ("disease_a", "5"): "H=tier:confirmed; A=absent; rule=D5"}


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COMPARE = _load("compare_runner_rc", "02_compare_passes.py")
RELEASE = _load("release_runner_rc", "02c_release_disagreements.py")
AGREE = _load("agree_runner_rc", "03_author_agreement.py")
RECHECK = _load("recheck_runner_rc", "03b_recheck_workbook.py")


def _fact(d, dim, el, value, ex, quote=QUOTE, page="1"):
    return {"disease_id": d, "side": "human", "dimension": dim, "element": el, "value": value, "quote": quote,
            "source_id": SOURCE, "pdf_page": page, "extractor": ex}


def _ratings(ex):
    return pd.DataFrame([{"disease_id": d, "dimension": str(dim), "rating": "partly_aligned",
                          "rationale": RATIONALES.get((d, str(dim)), "H=absent; A=absent; rule=G5"), "extractor": ex}
                         for d in ("disease_a", "disease_b") for dim in range(1, 11)])


def _root(tmp_path):
    (tmp_path / "data").mkdir()
    pd.DataFrame([{"source_id": SOURCE, "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv",
                                                                   index=False)
    pd.DataFrame({"disease_id": ["disease_a", "disease_b"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv",
                                                                    index=False)
    sdir = tmp_path / "data_local" / "text" / SOURCE
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    (sdir / "p002.txt").write_text("x", encoding="utf-8")
    (sdir / "p002.ocr.txt").write_text(OCR_QUOTE, encoding="utf-8")
    full = run_paths(tmp_path, "full")
    for name, b in (("pass1", "24h"), ("pass2", "immediate")):
        d = full.pass_dir(name)
        d.mkdir(parents=True)
        pd.DataFrame([_fact("disease_a", "4", "", "weekly", name),
                      _fact("disease_a", "5", "tier", "confirmed", name, quote=OCR_QUOTE, page="2"),
                      _fact("disease_b", "4", "", b, name)]).to_csv(d / "facts.csv", index=False)
        _ratings(name).to_csv(d / "ratings.csv", index=False)
        (d / "batch_facts.txt").write_text("disease_a\ndisease_b\n", encoding="utf-8")
    return tmp_path


def _fill(path, sheet, value, note=lambda r: "checked on the page", entry="author_direct"):
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    head = [c.value for c in ws[1]]
    col = next(c for c in ("author_value", "author_decision", "author_confirmed") if c in head)
    for row in ws.iter_rows(min_row=2):
        rec = {h: ("" if c.value is None else str(c.value)) for h, c in zip(head, row)}
        ws.cell(row=row[0].row, column=head.index(col) + 1, value=value(rec))
        ws.cell(row=row[0].row, column=head.index("author_note") + 1, value=note(rec))
        ws.cell(row=row[0].row, column=head.index("decision_entry") + 1, value=entry)
    wb.save(path)


def _released(tmp_path):
    """Steps 1-3 of the release for facts and ratings; the author leaves the OCR confirmation blank (I5)."""
    root = _root(tmp_path)
    full = run_paths(root, "full")
    ratings = _ratings("pass1").set_index(["disease_id", "dimension"])["rating"]
    for table in ("facts", "ratings"):
        COMPARE.main(root=root, run="full", table=table)
    _fill(full.author_dir / "facts_blind.xlsx", "blind_sample", lambda r: {"4": "weekly", "5": "confirmed"}[
        r["dimension"]])
    _fill(full.author_dir / "ratings_blind.xlsx", "blind_sample", lambda r: ratings[(r["disease_id"],
                                                                                      r["dimension"])])
    for table in ("facts", "ratings"):
        RELEASE.main(root=root, run="full", table=table)
    _fill(full.author_dir / "facts_disagreements.xlsx", "disagreements", lambda r: "24h")
    return root, full


def _sheet(path, name):
    return pd.read_excel(path, sheet_name=name, dtype=str, keep_default_na=False)


def test_flags_send_the_tables_to_pending_and_stop(tmp_path):
    root, full = _released(tmp_path)
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full")
    msg = str(e.value)
    assert "ocr_unconfirmed" in msg and "rationale_vs_facts" in msg
    assert "03b_recheck_workbook.py --run full" in msg and "--recheck" in msg
    pending = full.adjudicated_dir / "pending"
    assert (pending / "facts.csv").exists() and (pending / "ratings.csv").exists()
    flags = json.loads((pending / "facts_flags.json").read_text(encoding="utf-8"))
    assert [f["disease_id"] for f in flags["flags"]["ocr_unconfirmed"]] == ["disease_a"]
    rflags = json.loads((pending / "ratings_flags.json").read_text(encoding="utf-8"))
    assert {(f["disease_id"], f["dimension"]) for f in rflags["flags"]["rationale_vs_facts"]} == {("disease_a", "4")}
    assert not (full.adjudicated_dir / "facts.csv").exists() and not (full.adjudicated_dir / "ratings.csv").exists()
    assert not (full.outputs_dir / "author_agreement_facts.json").exists()


def test_recheck_cycle_writes_the_final_tables_once_the_flags_clear(tmp_path):
    root, full = _released(tmp_path)
    with pytest.raises(SystemExit):
        AGREE.main(root=root, tables=("facts", "ratings"), run="full")
    assert RECHECK.main(root=root, run="full") == 0
    book = full.author_dir / "recheck_author_check.xlsx"
    assert book.exists() and not (root / "data_local" / "author" / "recheck_author_check.xlsx").exists()
    rows = _sheet(book, "recheck")
    # I7 (disease_a D4) and the rating resting on the OCR-flagged fact (disease_a D5); no hard-coded list
    assert rows[["disease_id", "dimension"]].values.tolist() == [["disease_a", "4"], ["disease_a", "5"]]
    assert "I7" in rows.loc[0, "recheck_reason"] and "I5" in rows.loc[1, "recheck_reason"]
    frows = _sheet(book, "recheck_facts")
    assert frows[["disease_id", "side", "dimension", "element"]].values.tolist() == [
        ["disease_a", "human", "5", "tier"]]
    assert "ocr_unconfirmed" in frows.loc[0, "flags"] and (frows[["author_value", "decision_entry"]] == "").all().all()
    before = book.read_bytes()
    with pytest.raises(SystemExit, match="recheck_author_check.xlsx"):
        RECHECK.main(root=root, run="full")  # cycle 1 is not returned: no cycle 2, cycle 1 untouched
    assert book.read_bytes() == before and not (full.author_dir / "recheck_author_check_2.xlsx").exists()
    _fill(book, "recheck", lambda r: r["adjudicated_rating"], note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "keep")  # the author confirmed the OCR quote against the page image
    assert AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True) == 0
    facts = pd.read_csv(full.adjudicated_dir / "facts.csv", dtype=str, keep_default_na=False)
    ratings = pd.read_csv(full.adjudicated_dir / "ratings.csv", dtype=str, keep_default_na=False)
    assert len(facts) == 3
    r = ratings.set_index(["disease_id", "dimension"])
    assert r.loc[("disease_a", "4"), "rationale"] == FIXED[("disease_a", "4")]
    assert r.loc[("disease_a", "4"), "adjudication"] == "author_recheck"
    assert not (full.adjudicated_dir / "pending").exists() or not any((full.adjudicated_dir / "pending").iterdir())
    out = json.loads((full.outputs_dir / "author_agreement_facts.json").read_text(encoding="utf-8"))
    assert out["flags"]["ocr_unconfirmed"] == [] and out["recheck"]["n_facts"] == 1
    assert out["recheck"]["entry_provenance"] == "author_direct" and out["blinding_documented"] is True
    rout = json.loads((full.outputs_dir / "author_agreement_ratings.json").read_text(encoding="utf-8"))
    assert rout["flags"]["rationale_vs_facts"] == [] and rout["recheck"]["n_ratings"] == 2


def test_recheck_that_leaves_a_flag_stops_again_naming_it(tmp_path):
    root, full = _released(tmp_path)
    with pytest.raises(SystemExit):
        AGREE.main(root=root, tables=("facts", "ratings"), run="full")
    RECHECK.main(root=root, run="full")
    book = full.author_dir / "recheck_author_check.xlsx"
    # the author withdraws the OCR fact but keeps a D5 rationale that still states it
    _fill(book, "recheck", lambda r: r["adjudicated_rating"], note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "element_not_supported")
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    msg = str(e.value)
    assert "ratings" in msg and "rationale_vs_facts" in msg and "ocr_unconfirmed" not in msg
    facts = pd.read_csv(full.adjudicated_dir / "facts.csv", dtype=str, keep_default_na=False)  # facts are clear
    row = facts[(facts["dimension"] == "5")].iloc[0]
    assert row["value"] == "element_not_supported" and row["extractor"] == "author"
    assert (full.adjudicated_dir / "pending" / "ratings.csv").exists()
    assert not (full.adjudicated_dir / "ratings.csv").exists()


def test_recheck_runner_refuses_without_flags_and_recheck_needs_its_workbook(tmp_path):
    root, full = _released(tmp_path)
    assert RECHECK.main(root=root, run="full") == 0  # no flag pending: nothing written
    assert not list(full.author_dir.glob("recheck_author_check*.xlsx"))
    with pytest.raises(SystemExit, match="re-check workbook"):
        AGREE.main(root=root, tables=("facts",), run="full", recheck=True)


def test_a_held_table_replaces_a_stale_final_one(tmp_path):
    root, full = _released(tmp_path)
    full.adjudicated_dir.mkdir(parents=True, exist_ok=True)
    (full.adjudicated_dir / "facts.csv").write_text("stale\n", encoding="utf-8")
    full.outputs_dir.mkdir(parents=True, exist_ok=True)
    (full.outputs_dir / "author_agreement_facts.json").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit):
        AGREE.main(root=root, tables=("facts",), run="full")
    assert not (full.adjudicated_dir / "facts.csv").exists()
    assert not (full.outputs_dir / "author_agreement_facts.json").exists()
    assert (full.pending_dir / "facts.csv").exists()


# ---------------------------------------------------------------- ruling P2-R7: a full-run re-check may change a rating

def _to_recheck(tmp_path):
    root, full = _released(tmp_path)
    with pytest.raises(SystemExit):
        AGREE.main(root=root, tables=("facts", "ratings"), run="full")
    RECHECK.main(root=root, run="full")
    return root, full, full.author_dir / "recheck_author_check.xlsx"


def test_full_recheck_may_change_a_rating_and_logs_the_change(tmp_path):
    root, full, book = _to_recheck(tmp_path)
    new = {("disease_a", "4"): "not_aligned", ("disease_a", "5"): "partly_aligned"}  # D4 changed, D5 kept
    _fill(book, "recheck", lambda r: new[(r["disease_id"], r["dimension"])],
          note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "keep")
    assert AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True) == 0
    r = pd.read_csv(full.adjudicated_dir / "ratings.csv", dtype=str, keep_default_na=False).set_index(
        ["disease_id", "dimension"])
    assert r.loc[("disease_a", "4"), "rating"] == "not_aligned"
    assert r.loc[("disease_a", "4"), "rationale"] == FIXED[("disease_a", "4")]
    assert r.loc[("disease_a", "5"), "rating"] == "partly_aligned"
    out = json.loads((full.outputs_dir / "author_agreement_ratings.json").read_text(encoding="utf-8"))
    assert out["changes"] == [{"disease_id": "disease_a", "dimension": "4", "old_value": "partly_aligned",
                               "new_value": "not_aligned", "author_note": FIXED[("disease_a", "4")],
                               "cycle": 1}]
    assert out["cells_changed_by_author"] == 1 and out["recheck"]["ratings_changed"] == 1
    assert out["flags"]["rationale_vs_facts"] == []  # I7 re-run on the changed rating
    fout = json.loads((full.outputs_dir / "author_agreement_facts.json").read_text(encoding="utf-8"))
    assert fout["changes"] == [] and fout["cells_changed_by_author"] == 0


def test_full_recheck_refuses_a_value_outside_the_rating_vocabulary(tmp_path):
    root, full, book = _to_recheck(tmp_path)
    _fill(book, "recheck", lambda r: "mostly_aligned" if r["dimension"] == "4" else "partly_aligned",
          note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "keep")
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    assert "recheck row 2" in str(e.value) and "mostly_aligned" in str(e.value)
    assert not (full.adjudicated_dir / "ratings.csv").exists()


def test_full_recheck_change_still_meets_the_rationale_check(tmp_path):
    root, full, book = _to_recheck(tmp_path)
    _fill(book, "recheck", lambda r: "not_aligned", note=lambda r: RATIONALES[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "keep")
    with pytest.raises(SystemExit) as e:  # D4's note still states 24h: the changed rating stays flagged (I7)
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    assert "ratings" in str(e.value) and "rationale_vs_facts" in str(e.value)


def test_pilot_recheck_still_refuses_a_changed_rating(tmp_path):
    from zrh.workbook import RECHECK_AUTHOR_COLS, RECHECK_COLS, RECHECK_SHEET
    book = tmp_path / "re.xlsx"
    row = {c: "" for c in RECHECK_COLS + RECHECK_AUTHOR_COLS}
    row.update(disease_id="d1", dimension="3", author_value="not_aligned", author_note="H=a; A=b; rule=D3")
    with pd.ExcelWriter(book, engine="openpyxl") as xw:
        pd.DataFrame([row]).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
    adj = pd.DataFrame({"disease_id": ["d1"], "dimension": ["3"], "rating": ["partly_aligned"], "rationale": ["o"],
                        "extractor": ["pass1"], "adjudication": ["agreed"]})
    with pytest.raises(ValueError, match="changes the rating"):
        AGREE.apply_recheck_file(adj, book)  # the pilot call (R69 provenance): no change allowed


# ---------------------------------------------------------------- ruling P2-R9: numbered re-check cycles

def _sha(path):
    from zrh.sources import sha256_file
    return sha256_file(path)


def _cycle1_leaves_a_flag(tmp_path):
    """Cycle 1: the author withdraws the OCR fact (I5) and fixes D4, but the D5 note still states the withdrawn
    fact, so D5 fails I7 and the ratings are held again."""
    root, full, book = _to_recheck(tmp_path)
    _fill(book, "recheck", lambda r: r["adjudicated_rating"], note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    _fill(book, "recheck_facts", lambda r: "element_not_supported")
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    return root, full, book, str(e.value)


def test_held_again_message_names_the_next_cycle(tmp_path):
    root, full, book, msg = _cycle1_leaves_a_flag(tmp_path)
    assert "03b_recheck_workbook.py --run full" in msg and "recheck_author_check_2.xlsx" in msg
    assert "--recheck" in msg


def test_second_cycle_keeps_the_first_cycle_decisions(tmp_path):
    root, full, book, _ = _cycle1_leaves_a_flag(tmp_path)
    sha1 = _sha(book)
    assert RECHECK.main(root=root, run="full") == 0
    assert _sha(book) == sha1  # cycle 1 is never rewritten or edited
    book2 = full.author_dir / "recheck_author_check_2.xlsx"
    rows = _sheet(book2, "recheck")
    assert rows[["disease_id", "dimension"]].values.tolist() == [["disease_a", "5"]]  # only the remaining flag
    assert rows.loc[0, "adjudicated_rating"] == "partly_aligned" and "I7" in rows.loc[0, "recheck_reason"]
    assert len(_sheet(book2, "recheck_facts")) == 0  # the facts are clear after cycle 1
    _fill(book2, "recheck", lambda r: "not_determinable", note=lambda r: "H=absent; A=absent; rule=D5")
    assert AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True) == 0
    facts = pd.read_csv(full.adjudicated_dir / "facts.csv", dtype=str, keep_default_na=False)
    assert facts[facts["dimension"] == "5"].iloc[0]["value"] == "element_not_supported"  # cycle 1 decision kept
    r = pd.read_csv(full.adjudicated_dir / "ratings.csv", dtype=str, keep_default_na=False).set_index(
        ["disease_id", "dimension"])
    assert r.loc[("disease_a", "4"), "rationale"] == FIXED[("disease_a", "4")]  # cycle 1
    assert r.loc[("disease_a", "5"), "rating"] == "not_determinable"  # cycle 2 overrides cycle 1 for D5
    assert r.loc[("disease_a", "5"), "rationale"] == "H=absent; A=absent; rule=D5"
    fout = json.loads((full.outputs_dir / "author_agreement_facts.json").read_text(encoding="utf-8"))
    rout = json.loads((full.outputs_dir / "author_agreement_ratings.json").read_text(encoding="utf-8"))
    assert [(c["dimension"], c["new_value"], c["cycle"]) for c in fout["changes"]] == [
        ("5", "element_not_supported", 1)]
    assert [(c["dimension"], c["old_value"], c["new_value"], c["cycle"]) for c in rout["changes"]] == [
        ("5", "partly_aligned", "not_determinable", 2)]
    assert fout["cells_changed_by_author"] == 1 and rout["cells_changed_by_author"] == 1
    log = pd.read_csv(full.release_log, dtype=str, keep_default_na=False)
    applied = log[log["event"] == "recheck_returned"]
    assert {Path(f).name for f in applied["file"]} == {book.name, book2.name}
    assert set(applied["sha256"]) == {sha1, _sha(book2)}
    # nothing is pending any more: 03b writes no cycle 3
    assert RECHECK.main(root=root, run="full") == 0
    assert not (full.author_dir / "recheck_author_check_3.xlsx").exists()


def test_a_blank_second_cycle_is_refused_naming_it(tmp_path):
    root, full, book, _ = _cycle1_leaves_a_flag(tmp_path)
    RECHECK.main(root=root, run="full")
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    assert "recheck_author_check_2.xlsx" in str(e.value) and "blank" in str(e.value)
    with pytest.raises(SystemExit, match="recheck_author_check_2.xlsx"):
        RECHECK.main(root=root, run="full")  # no cycle 3 while cycle 2 is out
    assert not (full.author_dir / "recheck_author_check_3.xlsx").exists()


def test_missing_recheck_facts_sheet_fails_closed_when_facts_are_pending(tmp_path):
    root, full, book = _to_recheck(tmp_path)
    wb = openpyxl.load_workbook(book)
    del wb["recheck_facts"]
    wb.save(book)
    _fill(book, "recheck", lambda r: r["adjudicated_rating"], note=lambda r: FIXED[(r["disease_id"], r["dimension"])])
    with pytest.raises(SystemExit) as e:
        AGREE.main(root=root, tables=("facts", "ratings"), run="full", recheck=True)
    assert "recheck_facts" in str(e.value) and book.name in str(e.value)
