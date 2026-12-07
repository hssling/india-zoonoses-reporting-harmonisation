"""Phase 2 Task 1: the full run's author blind check is released, returned and logged before any disagreement is
shown (plan section 6, R16, R60; Review Focus 2). Synthetic fixtures only; data_local/author/ is never touched.
"""
import importlib.util
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.runs import blinding_documented, log_release, run_paths
from zrh.sources import sha256_file
from zrh.workbook import blind_complete, write_blind_workbook

SRC = Path(__file__).resolve().parents[1] / "src"
QUOTE = "the quick brown fox jumps over the lazy dog today"
OCR_QUOTE = "notify the district surveillance officer within one week"
SOURCE = "idsp_tot_manual_2020"  # human-side governing source (manual 2.2)
RATIONALE = "H=absent; A=absent; rule=G5"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COMPARE = _load("compare_runner_blind", "02_compare_passes.py")
RELEASE = _load("release_runner_blind", "02c_release_disagreements.py")
AGREE = _load("agree_runner_blind", "03_author_agreement.py")


def _fact(d, dim, el, value, ex, quote=QUOTE, page="1"):
    return {"disease_id": d, "side": "human", "dimension": dim, "element": el, "value": value, "quote": quote,
            "source_id": SOURCE, "pdf_page": page, "extractor": ex}


def _passes():
    def rows(ex, b_value):
        return pd.DataFrame([_fact("disease_a", "4", "", "weekly", ex),
                             _fact("disease_a", "5", "tier", "confirmed", ex, quote=OCR_QUOTE, page="2"),
                             _fact("disease_b", "4", "", b_value, ex)])
    return rows("pass1", "24h"), rows("pass2", "immediate")


PASS_TEXT = {"weekly", "confirmed", "24h", "immediate", QUOTE, OCR_QUOTE, RATIONALE}


def _root(tmp_path):
    (tmp_path / "data").mkdir()
    pd.DataFrame([{"source_id": SOURCE, "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv",
                                                                   index=False)
    pd.DataFrame({"disease_id": ["disease_a", "disease_b"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv",
                                                                    index=False)
    sdir = tmp_path / "data_local" / "text" / SOURCE
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    (sdir / "p002.txt").write_text("x", encoding="utf-8")  # sparse native text: the quote is in the OCR only
    (sdir / "p002.ocr.txt").write_text(OCR_QUOTE, encoding="utf-8")
    full = run_paths(tmp_path, "full")
    for name, df in zip(("pass1", "pass2"), _passes()):
        full.pass_dir(name).mkdir(parents=True)
        df.to_csv(full.pass_dir(name) / "facts.csv", index=False)
        (full.pass_dir(name) / "batch_facts.txt").write_text("disease_a\ndisease_b\n", encoding="utf-8")
    return tmp_path


def _fill(path, sheet, values: dict, entry="author_direct"):
    """Fill the author columns of `sheet`; `values` maps a key tuple (row's first columns) to the author value."""
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    head = [c.value for c in ws[1]]
    value_col = "author_value" if "author_value" in head else (
        "author_decision" if "author_decision" in head else "author_confirmed")
    for row in ws.iter_rows(min_row=2):
        rec = {h: ("" if c.value is None else str(c.value)) for h, c in zip(head, row)}
        ws.cell(row=row[0].row, column=head.index(value_col) + 1, value=values(rec))
        ws.cell(row=row[0].row, column=head.index("author_note") + 1, value="checked on the page")
        ws.cell(row=row[0].row, column=head.index("decision_entry") + 1, value=entry)
    wb.save(path)


def _blind_truth(rec):
    return {"4": "weekly", "5": "confirmed"}[rec["dimension"]]


def _sheets(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    try:
        return {n: [[("" if c is None else str(c)) for c in r] for r in wb[n].iter_rows(values_only=True)]
                for n in wb.sheetnames}
    finally:
        wb.close()


# ---------------------------------------------------------------- the blind workbook

def test_blind_workbook_has_no_ai_content(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    path = run_paths(root, "full").author_dir / "facts_blind.xlsx"
    sheets = _sheets(path)
    assert list(sheets) == ["blind_sample"]
    head, *rows = sheets["blind_sample"]
    assert head == ["disease_id", "side", "dimension", "element", "cited", "author_value", "author_note",
                    "decision_entry"]
    assert len(rows) == 2  # the two agreed units (one per dimension x side stratum)
    cells = {c for r in rows for c in r}
    assert not cells & PASS_TEXT
    assert {r[4] for r in rows} == {f"{SOURCE} p1", f"{SOURCE} p2"}  # citation only (R16)


def test_write_blind_workbook_keeps_only_key_and_citation(tmp_path):
    sample = pd.DataFrame([{"disease_id": "d1", "dimension": "3", "cited": "S1 p2", "value": "aligned",
                            "rating": "aligned", "rationale": RATIONALE, "pass1": "aligned", "pass2": "aligned",
                            "quote_pass1": QUOTE, "rationale_pass2": RATIONALE, "source_id_pass2": "S9"}])
    p = tmp_path / "ratings_blind.xlsx"
    write_blind_workbook(sample, p)
    head, row = _sheets(p)["blind_sample"]
    assert head == ["disease_id", "dimension", "cited", "author_value", "author_note", "decision_entry"]
    assert row == ["d1", "3", "S1 p2", "", "", ""]
    with pytest.raises(SystemExit, match="written once"):
        write_blind_workbook(sample, p)  # never rewritten, filled or not


def test_ocr_confirm_not_in_blind_file(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    blind = full.author_dir / "facts_blind.xlsx"
    assert "ocr_confirm" not in _sheets(blind)
    _fill(blind, "blind_sample", _blind_truth)
    RELEASE.main(root=root, run="full", table="facts")
    dis = _sheets(full.author_dir / "facts_disagreements.xlsx")
    assert list(dis) == ["disagreements", "ocr_confirm"]
    head, *rows = dis["ocr_confirm"]
    assert len(rows) == 1 and OCR_QUOTE in rows[0]
    head, *rows = dis["disagreements"]
    assert len(rows) == 1 and {"24h", "immediate"} <= set(rows[0])


# ---------------------------------------------------------------- release sequence

def test_release_refused_before_blind_returned(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    blind = full.author_dir / "facts_blind.xlsx"
    assert not blind_complete(blind)
    with pytest.raises(SystemExit, match="not returned"):
        RELEASE.main(root=root, run="full", table="facts")
    _fill(blind, "blind_sample", _blind_truth, entry="")  # values in, decision_entry blank: still not returned
    assert not blind_complete(blind)
    with pytest.raises(SystemExit, match="not returned"):
        RELEASE.main(root=root, run="full", table="facts")
    _fill(blind, "blind_sample", lambda r: "")  # decision_entry in, a value blank
    assert not blind_complete(blind)
    with pytest.raises(SystemExit, match="not returned"):
        RELEASE.main(root=root, run="full", table="facts")
    assert not (full.author_dir / "facts_disagreements.xlsx").exists()
    log = pd.read_csv(full.release_log, dtype=str)
    assert list(log["event"]) == ["blind_written"]
    assert not blind_complete(full.author_dir / "absent.xlsx")
    with pytest.raises(SystemExit):
        RELEASE.main(root=root, run="pilot", table="facts")  # the pilot has no release sequence


def test_release_logs_order(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    blind = full.author_dir / "facts_blind.xlsx"
    written_sha = sha256_file(blind)
    _fill(blind, "blind_sample", _blind_truth)
    assert blind_complete(blind)
    returned_sha = sha256_file(blind)
    assert RELEASE.main(root=root, run="full", table="facts") == 0
    dis = full.author_dir / "facts_disagreements.xlsx"
    log = pd.read_csv(full.release_log, dtype=str, keep_default_na=False)
    assert list(log["event"]) == ["blind_written", "blind_returned", "disagreements_written"]
    assert list(log["table"]) == ["facts"] * 3
    assert list(log["sha256"]) == [written_sha, returned_sha, sha256_file(dis)]
    assert list(log["utc_time"]) == sorted(log["utc_time"])
    assert all(not Path(f).is_absolute() for f in log["file"])  # no local paths in the public log
    assert [Path(f).name for f in log["file"]] == ["facts_blind.xlsx", "facts_blind.xlsx", "facts_disagreements.xlsx"]
    with pytest.raises(SystemExit, match="written once|already"):
        RELEASE.main(root=root, run="full", table="facts")  # a second release is refused and not logged
    assert len(pd.read_csv(full.release_log, dtype=str)) == 3
    assert blinding_documented(full.release_log, "facts")


def test_blinding_documented_requires_author_direct(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    blind = full.author_dir / "facts_blind.xlsx"
    _fill(blind, "blind_sample", _blind_truth, entry="tool_entered")
    RELEASE.main(root=root, run="full", table="facts")
    assert not blinding_documented(full.release_log, "facts")  # not entered by the author directly
    assert not blinding_documented(full.release_log, "ratings")  # nothing logged for that table
    assert not blinding_documented(full.compare_dir / "absent.csv", "facts")


def test_blinding_documented_requires_the_order(tmp_path):
    log = tmp_path / "log.csv"
    blind, dis = tmp_path / "facts_blind.xlsx", tmp_path / "facts_disagreements.xlsx"
    write_blind_workbook(pd.DataFrame([{"disease_id": "d1", "dimension": "4", "cited": "S1 p1"}]), blind)
    _fill(blind, "blind_sample", lambda r: "weekly")
    dis.write_bytes(b"stand-in")
    log_release(log, "facts", "blind_written", blind)
    log_release(log, "facts", "blind_returned", blind)
    log_release(log, "facts", "disagreements_written", dis)
    assert blinding_documented(log, "facts")
    for order in (["blind_written", "disagreements_written", "blind_returned"],
                  ["blind_returned", "blind_written", "disagreements_written"],
                  ["blind_written", "blind_returned"],
                  ["blind_written", "blind_returned", "disagreements_written", "blind_written"]):
        bad = tmp_path / f"bad_{len(order)}_{order[1]}.csv"
        for ev in order:
            log_release(bad, "facts", ev, dis if ev.startswith("disagreements") else blind)
        assert not blinding_documented(bad, "facts"), order
    with pytest.raises(ValueError):
        log_release(log, "facts", "blind_peeked", blind)
    _fill(blind, "blind_sample", lambda r: "24h")  # the blind file changed after it was returned
    assert not blinding_documented(log, "facts")


# ---------------------------------------------------------------- adjudication of a full run

def test_full_agreement_records_blinding_documented(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    _fill(full.author_dir / "facts_blind.xlsx", "blind_sample", _blind_truth)
    RELEASE.main(root=root, run="full", table="facts")
    dis = full.author_dir / "facts_disagreements.xlsx"
    _fill(dis, "disagreements", lambda r: "24h")
    _fill(dis, "ocr_confirm", lambda r: "yes")
    assert AGREE.main(root=root, tables=("facts",), run="full") == 0
    out = json.loads((full.outputs_dir / "author_agreement_facts.json").read_text(encoding="utf-8"))
    assert out["blinding_documented"] is True
    assert out["decision_entry_counts"] == {"author_direct": 3}
    assert out["blind_sample"]["author_vs_pass1"]["percent_agreement"] == 1.0
    assert out["disagreements"]["author_chose_pass1"] == 1
    adj = pd.read_csv(full.adjudicated_dir / "facts.csv", dtype=str, keep_default_na=False)
    assert len(adj) == 3 and set(adj["adjudication"]) == {"agreed", "author"}
    assert not (root / "outputs" / "author_agreement_facts.json").exists()
    assert not (root / "data" / "extraction" / "pilot").exists()
    log = pd.read_csv(full.release_log, dtype=str, keep_default_na=False)
    assert list(log["event"]) == ["blind_written", "blind_returned", "disagreements_written",
                                  "disagreements_returned"]
    assert log["sha256"].iloc[-1] == sha256_file(dis)
    AGREE.main(root=root, tables=("facts",), run="full")  # a rerun on the same returned file logs nothing new
    assert len(pd.read_csv(full.release_log, dtype=str)) == 4


def test_full_agreement_refuses_without_a_released_disagreement_file(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    full = run_paths(root, "full")
    _fill(full.author_dir / "facts_blind.xlsx", "blind_sample", _blind_truth)
    with pytest.raises(SystemExit, match="disagreements"):
        AGREE.main(root=root, tables=("facts",), run="full")


def test_release_refusal_names_every_blank_cell(tmp_path):
    """Promoted minor: the refusal lists each blank blind cell by csv_line (header = line 1) and column."""
    root = _root(tmp_path)
    COMPARE.main(root=root, run="full", table="facts")
    blind = run_paths(root, "full").author_dir / "facts_blind.xlsx"
    _fill(blind, "blind_sample", lambda r: "" if r["dimension"] == "5" else "weekly")
    with pytest.raises(SystemExit) as e:
        RELEASE.main(root=root, run="full", table="facts")
    msg = str(e.value)
    head, *rows = _sheets(blind)["blind_sample"]
    want = [2 + i for i, r in enumerate(rows) if r[2] == "5"]  # the dimension-5 units, left blank
    listed = [int(x.split(":")[0].split()[1]) for x in msg.splitlines() if x.startswith("csv_line ")]
    assert want and listed == want  # exactly the blank units, none of the filled ones
    assert all(f"csv_line {n}: author_value" in msg.splitlines() for n in want)  # value blank, note and entry filled
