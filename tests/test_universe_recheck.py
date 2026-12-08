"""Task 4i, ruling P2-R80 (Hold C2): the universe re-check cycle.

03b --run full --table universe writes recheck_universe[_<k>].xlsx from the controller's flag CSV; 03 --run full
--table universe --recheck applies every returned cycle, marks the cells `author_recheck` and holds the table back
(adjudicated/pending/) while an `in_scope` / `exclusion_reason` pair is unresolved. The passes and the author
workbooks of the earlier steps are stubbed (their own tests cover them); synthetic files under tmp_path only.
"""
import hashlib
import importlib.util
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.runs import release_events, run_paths
from zrh.schema import TABLES

SRC = Path(__file__).resolve().parents[1] / "src"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


AGREE = _load("agree_runner_ur", "03_author_agreement.py")
RECHECK = _load("recheck_runner_ur", "03b_recheck_workbook.py")

COLS = TABLES["universe"] + ["adjudication"]
BASE = {"zoonotic_ref": "woah=yes;taylor=no", "on_priority": "no", "on_idsp_p": "no", "on_idsp_l": "no",
        "on_animal_schedule": "no", "schedule_group": "", "benchmark_flags": "woah", "endemicity": "exotic",
        "host_stratum": "domestic", "in_scope": "yes", "exclusion_reason": "", "extractor": "pass1",
        "adjudication": "agreed"}
FLAG_COLS = ["disease_id", "column", "flag", "rule", "evidence"]


def _universe():
    rows = [{**BASE, "disease_id": "d_a"}, {**BASE, "disease_id": "d_b", "in_scope": "no",
                                            "exclusion_reason": "not_zoonotic", "zoonotic_ref": "woah=no;taylor=no"},
            {**BASE, "disease_id": "d_c"}]
    return pd.DataFrame(rows)[COLS].astype(str)


def _flags(rows=None):
    rows = rows if rows is not None else [
        ("d_a", "zoonotic_ref", "U2_page_rule", "manual 9.3", ""), ("d_a", "in_scope", "U1_in_scope_unresolved", "9.2", ""),
        ("d_a", "exclusion_reason", "U1_in_scope_unresolved", "9.2", "see WOAH page"),
        ("d_b", "host_stratum", "U4_host_stratum", "DEV-13", "=SUM(1)")]
    return pd.DataFrame(rows, columns=FLAG_COLS)


def _root(tmp_path, flags=None, universe=None):
    full = run_paths(tmp_path, "full")
    full.adjudicated_dir.mkdir(parents=True)
    (_universe() if universe is None else universe).to_csv(full.adjudicated_dir / "universe.csv", index=False)
    (_flags() if flags is None else flags).to_csv(full.adjudicated_dir / "universe_recheck_flags.csv", index=False)
    return tmp_path, full


def _stub_agreement(monkeypatch, root, universe=None):
    """The steps before the re-check (passes, blind and disagreement workbooks, adjudication) are stubbed: the
    adjudicated universe of the earlier step is what the re-check starts from."""
    full = run_paths(root, "full")
    adj = (_universe() if universe is None else universe).copy()
    book = full.author_dir / "universe_disagreements.xlsx"
    book.parent.mkdir(parents=True, exist_ok=True)
    book.write_bytes(b"stub")
    stats = {"n_units": 1, "percent_agreement": 1.0}
    monkeypatch.setattr(AGREE, "load_pass_pair", lambda *a, **k: (pd.DataFrame(), pd.DataFrame()))
    monkeypatch.setattr(AGREE, "_released_disagreements", lambda paths, table: book)
    monkeypatch.setattr(AGREE, "read_blind_workbook", lambda *a, **k: pd.DataFrame({"decision_entry": ["author_direct"]}))
    monkeypatch.setattr(AGREE, "read_disagreement_workbook",
                        lambda *a, **k: (pd.DataFrame({"decision_entry": ["sidda_entered"]}), None))
    monkeypatch.setattr(AGREE, "author_agreement",
                        lambda *a, **k: {"n_units": 1, "author_vs_pass1": stats, "author_vs_pass2": stats})
    monkeypatch.setattr(AGREE, "adjudicate", lambda *a, **k: (adj.copy(), {"n": 0}))
    monkeypatch.setattr(AGREE, "validate_table", lambda *a, **k: [])
    (root / "data").mkdir(exist_ok=True)
    pd.DataFrame({"disease_id": ["d_a"]}).to_csv(root / "data" / "disease_synonyms.csv", index=False)
    monkeypatch.setattr(RECHECK, "_agreement_runner", lambda: AGREE)


def _fill(path, value, note="checked", entry="sidda_entered"):
    wb = openpyxl.load_workbook(path)
    ws = wb["recheck_universe"]
    head = [c.value for c in ws[1]]
    for row in ws.iter_rows(min_row=2):
        rec = {h: ("" if c.value is None else str(c.value)) for h, c in zip(head, row)}
        for col, v in (("author_value", value(rec)), ("author_note", note), ("decision_entry", entry)):
            ws.cell(row=row[0].row, column=head.index(col) + 1, value=v)
    wb.save(path)


def _decide(rec):
    return {("d_a", "zoonotic_ref"): "woah=no;taylor=no", ("d_a", "in_scope"): "no",
            ("d_a", "exclusion_reason"): "not_zoonotic",
            ("d_b", "host_stratum"): "domestic"}[(rec["disease_id"], rec["column"])]


def _book(full, k=1):
    return full.author_dir / ("recheck_universe.xlsx" if k == 1 else f"recheck_universe_{k}.xlsx")


def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def _written(tmp_path, monkeypatch):
    root, full = _root(tmp_path)
    _stub_agreement(monkeypatch, root)
    assert RECHECK.main(root=root, run="full", table="universe") == 0
    return root, full


def _apply(root):
    return AGREE.main(root=root, tables=("universe",), run="full", recheck=True)


def test_universe_recheck_workbook_written_once(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    book = _book(full)
    df = pd.read_excel(book, sheet_name="recheck_universe", dtype=str, keep_default_na=False)
    assert list(df.columns) == ["disease_id", "column", "flag", "rule", "evidence", "adjudicated_value",
                                "author_value", "author_note", "decision_entry"]
    assert len(df) == 4 and (df[["author_value", "author_note", "decision_entry"]] == "").all().all()
    assert df.loc[df["column"] == "zoonotic_ref", "adjudicated_value"].tolist() == ["woah=yes;taylor=no"]
    assert df.loc[3, "evidence"] == "'=SUM(1)"  # written through zrh.xlsafe
    before = _sha(book)
    with pytest.raises(SystemExit) as e:  # cycle 1 is out but still blank: refused, nothing rewritten
        RECHECK.main(root=root, run="full", table="universe")
    assert "recheck_universe.xlsx" in str(e.value)
    assert _sha(book) == before and not _book(full, 2).exists()


@pytest.mark.parametrize("bad", [("nope", "in_scope"), ("d_a", "extractor"), ("d_a", "nonsense")])
def test_universe_recheck_refuses_unknown_id_or_column(tmp_path, monkeypatch, bad):
    flags = _flags([("d_a", "in_scope", "U1", "r", "")] + [(*bad, "U1", "r", "")])
    root, full = _root(tmp_path, flags=flags)
    _stub_agreement(monkeypatch, root)
    with pytest.raises(SystemExit) as e:
        RECHECK.main(root=root, run="full", table="universe")
    assert bad[1] in str(e.value) or bad[0] in str(e.value)
    assert not _book(full).exists()


def test_universe_recheck_refuses_duplicate_cell(tmp_path, monkeypatch):
    root, full = _root(tmp_path, flags=_flags([("d_a", "in_scope", "U1", "r", ""), ("d_a", "in_scope", "U2", "r", "")]))
    _stub_agreement(monkeypatch, root)
    with pytest.raises(SystemExit) as e:
        RECHECK.main(root=root, run="full", table="universe")
    assert "duplicate" in str(e.value)
    assert not _book(full).exists()


def test_universe_recheck_apply_overrides_and_marks_author_recheck(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    _fill(_book(full), _decide)
    assert _apply(root) == 0
    u = pd.read_csv(full.adjudicated_dir / "universe.csv", dtype=str, keep_default_na=False).set_index("disease_id")
    assert u.loc["d_a", "zoonotic_ref"] == "woah=no;taylor=no" and u.loc["d_a", "in_scope"] == "no"
    assert u.loc["d_a", "exclusion_reason"] == "not_zoonotic" and u.loc["d_a", "adjudication"] == "author_recheck"
    assert u.loc["d_b", "adjudication"] == "author_recheck" and u.loc["d_c", "adjudication"] == "agreed"
    assert u.loc["d_b", "host_stratum"] == "domestic"
    rec = json.loads((full.outputs_dir / "author_agreement_universe.json").read_text(encoding="utf-8"))["recheck"]
    assert rec["n_cells"] == 4 and rec["n_changed"] == 3  # d_b host_stratum is unchanged
    assert rec["decision_entry_counts"] == {"sidda_entered": 4}
    assert rec["files"] == [{"name": "recheck_universe.xlsx", "sha256": _sha(_book(full))}]
    assert not (full.adjudicated_dir / "pending").exists() or not list((full.adjudicated_dir / "pending").iterdir())


@pytest.mark.parametrize("what", ["blank_value", "blank_note", "blank_entry", "invalid"])
def test_universe_recheck_refuses_blank_or_invalid_author_value(tmp_path, monkeypatch, what):
    root, full = _written(tmp_path, monkeypatch)
    kw = {"blank_note": {"note": ""}, "blank_entry": {"entry": ""}}.get(what, {})
    _fill(_book(full), (lambda r: "") if what == "blank_value" else
          (lambda r: "maybe" if r["column"] == "in_scope" else _decide(r)), **kw)
    before = (full.adjudicated_dir / "universe.csv").read_bytes()
    with pytest.raises(SystemExit) as e:
        _apply(root)
    assert "recheck_universe.xlsx" in str(e.value)
    assert (full.adjudicated_dir / "universe.csv").read_bytes() == before
    assert not release_events(full.release_log, "universe") or all(
        ev["event"] != "recheck_returned" for ev in release_events(full.release_log, "universe"))


def test_universe_recheck_later_cycle_wins(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    # cycle 1 leaves d_a in_scope=no without a reason: held
    _fill(_book(full), lambda r: "no" if r["column"] == "in_scope" else
          ("not_classified" if r["column"] == "exclusion_reason" else _decide(r)))
    with pytest.raises(SystemExit):  # in_scope=no without a reason: held
        _apply(root)
    assert RECHECK.main(root=root, run="full", table="universe") == 0  # cycle 2 for the held row(s)
    book2 = _book(full, 2)
    df = pd.read_excel(book2, sheet_name="recheck_universe", dtype=str, keep_default_na=False)
    assert set(df["disease_id"]) == {"d_a"} and set(df["column"]) <= {"in_scope", "exclusion_reason"}
    _fill(book2, lambda r: "no" if r["column"] == "in_scope" else "not_zoonotic")
    assert _apply(root) == 0
    u = pd.read_csv(full.adjudicated_dir / "universe.csv", dtype=str, keep_default_na=False).set_index("disease_id")
    assert u.loc["d_a", "exclusion_reason"] == "not_zoonotic" and u.loc["d_a", "zoonotic_ref"] == "woah=no;taylor=no"
    assert not (full.adjudicated_dir / "pending" / "universe.csv").exists()
    rec = json.loads((full.outputs_dir / "author_agreement_universe.json").read_text(encoding="utf-8"))["recheck"]
    assert [f["name"] for f in rec["files"]] == ["recheck_universe.xlsx", "recheck_universe_2.xlsx"]


def test_universe_gate_holds_unresolved_in_scope(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    _fill(_book(full), lambda r: "no" if r["column"] == "in_scope" else
          ("not_classified" if r["column"] == "exclusion_reason" else _decide(r)))
    with pytest.raises(SystemExit) as e:
        _apply(root)
    assert "03b_recheck_workbook.py --run full --table universe" in str(e.value)
    pend = full.adjudicated_dir / "pending"
    assert (pend / "universe.csv").exists() and (pend / "universe_flags.json").exists()
    assert "d_a" in (pend / "universe_flags.json").read_text(encoding="utf-8")
    assert not (full.adjudicated_dir / "universe.csv").exists()
    assert not (full.outputs_dir / "author_agreement_universe.json").exists()


def test_universe_gate_holds_yes_with_exclusion_reason(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    _fill(_book(full), lambda r: "yes" if r["column"] == "in_scope" else
          ("not_zoonotic" if r["column"] == "exclusion_reason" else _decide(r)))
    with pytest.raises(SystemExit):
        _apply(root)
    assert (full.adjudicated_dir / "pending" / "universe.csv").exists()


def test_universe_recheck_logs_written_and_returned(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    ev = [e for e in release_events(full.release_log, "universe") if e["event"] == "recheck_written"]
    assert len(ev) == 1 and ev[0]["file"].endswith("recheck_universe.xlsx") and ev[0]["sha256"] == _sha(_book(full))
    _fill(_book(full), _decide)
    sha = _sha(_book(full))
    _apply(root)
    _apply(root)  # a rerun of the same version logs nothing more
    ret = [e for e in release_events(full.release_log, "universe") if e["event"] == "recheck_returned"]
    assert len(ret) == 1 and ret[0]["sha256"] == sha


def test_without_recheck_the_universe_path_is_unchanged(tmp_path, monkeypatch):
    root, full = _root(tmp_path)
    _stub_agreement(monkeypatch, root)
    assert AGREE.main(root=root, tables=("universe",), run="full") == 0
    u = pd.read_csv(full.adjudicated_dir / "universe.csv", dtype=str, keep_default_na=False)
    assert set(u["adjudication"]) == {"agreed"}
    assert "recheck" not in json.loads((full.outputs_dir / "author_agreement_universe.json").read_text("utf-8"))


# Task 4j, ruling P2-R85: cycle k >= 2 also carries flag rows no earlier cycle workbook holds.
NEW_ROWS = [("d_c", "endemicity", "U7_disease_card", "card", "new evidence"),
            ("d_c", "host_stratum", "U7_disease_card", "card", "")]


def _cell_set(path):
    df = pd.read_excel(path, sheet_name="recheck_universe", dtype=str, keep_default_na=False)
    return list(zip(df["disease_id"], df["column"])), df


def _cycle1_applied(tmp_path, monkeypatch):
    root, full = _written(tmp_path, monkeypatch)
    _fill(_book(full), _decide)
    assert _apply(root) == 0
    assert (full.adjudicated_dir / "universe.csv").exists()
    return root, full


def _append_flags(full, rows):
    path = full.adjudicated_dir / "universe_recheck_flags.csv"
    pd.concat([pd.read_csv(path, dtype=str, keep_default_na=False), pd.DataFrame(rows, columns=FLAG_COLS)]
              ).to_csv(path, index=False)


def test_cycle_k_includes_new_flag_rows(tmp_path, monkeypatch):
    root, full = _cycle1_applied(tmp_path, monkeypatch)
    _append_flags(full, NEW_ROWS)
    assert RECHECK.main(root=root, run="full", table="universe") == 0  # final table exists, nothing pending
    cells, df = _cell_set(_book(full, 2))
    assert cells == [("d_c", "endemicity"), ("d_c", "host_stratum")]
    assert df["adjudicated_value"].tolist() == ["exotic", "domestic"]
    assert (df[["author_value", "author_note", "decision_entry"]] == "").all().all()
    ev = [e for e in release_events(full.release_log, "universe") if e["event"] == "recheck_written"]
    assert len(ev) == 2 and ev[1]["file"].endswith("recheck_universe_2.xlsx")


def test_cycle_k_new_rows_plus_gate_rows_deduplicated(tmp_path, monkeypatch):
    # d_c is in_scope=no without a reason in the adjudicated universe, so the gate holds it after cycle 1 resolved
    # d_a; the controller then appends an endemicity row and an in_scope row for d_c. The in_scope cell is both new
    # and gate-held and must appear once, in part (a); the gate adds only the missing exclusion_reason cell.
    uni = _universe()
    uni.loc[uni["disease_id"] == "d_c", ["in_scope", "exclusion_reason"]] = ["no", ""]
    root, full = _root(tmp_path, universe=uni)
    _stub_agreement(monkeypatch, root, universe=uni)
    assert RECHECK.main(root=root, run="full", table="universe") == 0
    _fill(_book(full), _decide)
    with pytest.raises(SystemExit):  # d_c held by the gate
        _apply(root)
    assert "d_c" in (full.adjudicated_dir / "pending" / "universe_flags.json").read_text(encoding="utf-8")
    _append_flags(full, [("d_c", "endemicity", "U7_disease_card", "card", ""),
                         ("d_c", "in_scope", "U7_disease_card", "card", "")])
    assert RECHECK.main(root=root, run="full", table="universe") == 0
    cells, df = _cell_set(_book(full, 2))
    assert cells == [("d_c", "endemicity"), ("d_c", "in_scope"), ("d_c", "exclusion_reason")]
    assert df["flag"].tolist() == ["U7_disease_card", "U7_disease_card", "G_scope_gate"]


def test_cycle_k_nothing_when_all_flag_rows_covered_and_gate_clear(tmp_path, monkeypatch, capsys):
    root, full = _cycle1_applied(tmp_path, monkeypatch)
    assert RECHECK.main(root=root, run="full", table="universe") == 0
    assert "no pending universe flags" in capsys.readouterr().out
    assert not _book(full, 2).exists()


# ---------------------------------------------------------------- re-ask (cells already asked in an earlier cycle)

def test_reask_writes_next_cycle_with_exactly_the_listed_cells(tmp_path, monkeypatch):
    root, full = _cycle1_applied(tmp_path, monkeypatch)
    reask = tmp_path / "reask.csv"
    pd.DataFrame([("d_a", "in_scope", "R_reask", "manual 9.2", "re-ask")], columns=FLAG_COLS).to_csv(reask, index=False)
    assert RECHECK.main(root=root, run="full", table="universe", reask=reask) == 0
    cells, df = _cell_set(_book(full, 2))
    assert cells == [("d_a", "in_scope")]          # asked in cycle 1, asked again
    assert df["adjudicated_value"].tolist() == ["no"]  # the value after cycle 1
    ev = [e for e in release_events(full.release_log, "universe") if e["event"] == "recheck_written"]
    assert len(ev) == 2 and ev[1]["file"].endswith("recheck_universe_2.xlsx")
    _fill(_book(full, 2), lambda rec: "no", note="re-asked")
    assert _apply(root) == 0  # cycles 1-2 apply; the re-asked cell takes cycle 2's entry
    meta = json.loads((full.outputs_dir / "author_agreement_universe.json").read_text(encoding="utf-8"))
    assert meta["recheck"]["n_cells"] == 4  # 4 cells: the re-asked one counted once


@pytest.mark.parametrize("rows,msg", [([], "empty"), ([("d_x", "in_scope", "R", "r", "")], "d_x")])
def test_reask_refuses_empty_or_unknown(tmp_path, monkeypatch, rows, msg):
    root, full = _cycle1_applied(tmp_path, monkeypatch)
    reask = tmp_path / "reask.csv"
    pd.DataFrame(rows, columns=FLAG_COLS).to_csv(reask, index=False)
    with pytest.raises(SystemExit, match=msg):
        RECHECK.main(root=root, run="full", table="universe", reask=reask)
    assert not _book(full, 2).exists()


def test_reask_needs_an_earlier_cycle(tmp_path, monkeypatch):
    root, full = _root(tmp_path)
    _stub_agreement(monkeypatch, root)
    reask = tmp_path / "reask.csv"
    pd.DataFrame([("d_a", "in_scope", "R", "r", "")], columns=FLAG_COLS).to_csv(reask, index=False)
    with pytest.raises(SystemExit, match="earlier cycle"):
        RECHECK.main(root=root, run="full", table="universe", reask=reask)
