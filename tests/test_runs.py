"""Phase 2 Task 1: run-scoped pipeline (pilot | full). A full run never touches the released pilot.

Synthetic fixtures only: the real author workbooks in data_local/author/ are never read or written by the tests.
"""
import importlib.util
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.runs import RUNS, run_paths

SRC = Path(__file__).resolve().parents[1] / "src"
QUOTE = "the quick brown fox jumps over the lazy dog today"
SOURCE = "idsp_tot_manual_2020"  # a human-side governing source (manual 2.2), so a strict full run accepts it


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COMPARE = _load("compare_runner_runs", "02_compare_passes.py")
AGREE = _load("agree_runner_runs", "03_author_agreement.py")
RECHECK = _load("recheck_runner_runs", "03b_recheck_workbook.py")


# ---------------------------------------------------------------- paths

def test_pilot_paths_unchanged(tmp_path):
    p = run_paths(tmp_path, "pilot")
    assert RUNS == ("pilot", "full")
    assert p.pass_dir("pass1") == tmp_path / "data" / "extraction" / "pilot" / "pass1"
    assert p.pass_dir("pass2") == tmp_path / "data" / "extraction" / "pilot" / "pass2"
    assert p.adjudicated_dir == tmp_path / "data" / "extraction" / "pilot" / "adjudicated"
    assert p.compare_dir == tmp_path / "data" / "extraction"
    assert p.outputs_dir == tmp_path / "outputs"
    assert p.author_dir == tmp_path / "data_local" / "author"
    assert p.release_log is None


def test_full_paths_separate(tmp_path):
    full, pilot = run_paths(tmp_path, "full"), run_paths(tmp_path, "pilot")
    assert full.pass_dir("pass1") == tmp_path / "data" / "extraction" / "full" / "pass1"
    assert full.adjudicated_dir == tmp_path / "data" / "extraction" / "full" / "adjudicated"
    assert full.compare_dir == tmp_path / "data" / "extraction" / "full"
    assert full.outputs_dir == tmp_path / "outputs" / "full"
    assert full.author_dir == tmp_path / "data_local" / "author" / "full"
    assert full.release_log == tmp_path / "data" / "extraction" / "full" / "author_release_log.csv"
    fdirs = [full.pass_dir("pass1"), full.pass_dir("pass2"), full.adjudicated_dir, full.compare_dir,
             full.outputs_dir, full.author_dir, full.release_log]
    pdirs = [pilot.pass_dir("pass1"), pilot.pass_dir("pass2"), pilot.adjudicated_dir, pilot.compare_dir,
             pilot.outputs_dir, pilot.author_dir]
    pilot_run_dir = tmp_path / "data" / "extraction" / "pilot"
    for f in fdirs:
        assert f not in pdirs, f
        # nothing of the full run sits inside a pilot directory of its own (passes, adjudicated tables) ...
        assert pilot_run_dir not in f.parents and f != pilot_run_dir, f
        for p in pdirs:
            assert p not in f.parents or p in (pilot.compare_dir, pilot.outputs_dir, pilot.author_dir), (f, p)
    # ... and the pilot writes its files directly into its shared roots, never into the full run's subfolders
    for p in pdirs:
        assert all(f not in p.parents and f != p for f in fdirs), p
    with pytest.raises(ValueError):
        run_paths(tmp_path, "pilot2")


# ---------------------------------------------------------------- CLI

@pytest.mark.parametrize("mod", [COMPARE, AGREE, RECHECK], ids=["02", "03", "03b"])
def test_pilot_flag_alias(mod):
    extra = ["--table", "facts"] if mod is COMPARE else []
    assert mod.parse_args(["--pilot"] + extra).run == "pilot"
    assert mod.parse_args(["--run", "pilot"] + extra).run == "pilot"
    assert mod.parse_args(["--run", "full"] + extra).run == "full"
    with pytest.raises(SystemExit):
        mod.parse_args(["--run", "pilot", "--pilot"] + extra)  # one or the other
    with pytest.raises(SystemExit):
        mod.parse_args(["--run", "other"] + extra)


def test_compare_and_agreement_need_a_run():
    with pytest.raises(SystemExit):
        COMPARE.parse_args(["--table", "facts"])
    with pytest.raises(SystemExit):
        AGREE.parse_args([])
    assert RECHECK.parse_args([]).run == "pilot"  # its documented pilot command keeps working (P2-R1)


# ---------------------------------------------------------------- full-run batch check

def _fact(d, value, ex, dim="4", el=""):
    return {"disease_id": d, "side": "human", "dimension": dim, "element": el, "value": value, "quote": QUOTE,
            "source_id": SOURCE, "pdf_page": "1", "extractor": ex}


def _full_root(tmp_path, p1_ids, p2_ids, batch):
    (tmp_path / "data").mkdir()
    pd.DataFrame([{"source_id": SOURCE, "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv",
                                                                   index=False)
    pd.DataFrame({"disease_id": sorted(set(p1_ids) | set(p2_ids) | set(batch))}).to_csv(
        tmp_path / "data" / "disease_synonyms.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / SOURCE
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    for name, ids in (("pass1", p1_ids), ("pass2", p2_ids)):
        d = run_paths(tmp_path, "full").pass_dir(name)
        d.mkdir(parents=True)
        pd.DataFrame([_fact(i, "weekly", name) for i in ids]).to_csv(d / "facts.csv", index=False)
        (d / "batch_facts.txt").write_text("\n".join(batch) + "\n", encoding="utf-8")
    return tmp_path


def test_facts_checks_read_batch_facts(tmp_path):
    """P2-R88: facts and ratings read batch_facts.txt; the universe reads batch.txt (306 ids stays valid)."""
    from zrh.runs import run_batch
    root = _full_root(tmp_path, ["disease_a", "disease_b"], ["disease_a", "disease_b"], ["disease_a", "disease_b"])
    full = run_paths(root, "full")
    for name in ("pass1", "pass2"):
        (full.pass_dir(name) / "batch.txt").write_text("disease_a\ndisease_b\ndisease_x\n", encoding="utf-8")
        (full.pass_dir(name) / "batch_facts.txt").write_text("disease_a\ndisease_b\n", encoding="utf-8")
    assert run_batch(full, "universe") == {"disease_a", "disease_b", "disease_x"}
    assert run_batch(full, "facts") == run_batch(full, "ratings") == {"disease_a", "disease_b"}
    assert COMPARE.main(root=root, run="full", table="facts") == 0
    (tmp_path / "other").mkdir()
    root2 = _full_root(tmp_path / "other", ["disease_a"], ["disease_a"], ["disease_a"])
    (run_paths(root2, "full").pass_dir("pass1") / "batch.txt").write_text("disease_a\n", encoding="utf-8")
    (run_paths(root2, "full").pass_dir("pass1") / "batch_facts.txt").unlink()
    with pytest.raises(SystemExit, match="batch_facts.txt"):  # the universe's batch.txt is not read for facts
        COMPARE.main(root=root2, run="full", table="facts")


def test_full_compare_refuses_batch_mismatch(tmp_path):
    root = _full_root(tmp_path, ["disease_a", "disease_b"], ["disease_a", "disease_z"], ["disease_a", "disease_b"])
    with pytest.raises(SystemExit) as e:
        COMPARE.main(root=root, run="full", table="facts")
    msg = str(e.value)
    assert "disease_b" in msg and "disease_z" in msg and "pass2" in msg
    assert "pass1" not in msg  # pass 1 matches its batch
    full = run_paths(root, "full")
    assert not (full.compare_dir / "compare_facts.csv").exists()  # stopped before anything was written
    assert not full.author_dir.exists()


def test_full_compare_refuses_a_missing_batch_file(tmp_path):
    root = _full_root(tmp_path, ["disease_a"], ["disease_a"], ["disease_a"])
    (run_paths(root, "full").pass_dir("pass1") / "batch_facts.txt").unlink()
    with pytest.raises(SystemExit, match="batch_facts.txt"):
        COMPARE.main(root=root, run="full", table="facts")


def test_full_compare_writes_only_into_the_full_run(tmp_path):
    root = _full_root(tmp_path, ["disease_a", "disease_b"], ["disease_a", "disease_b"], ["disease_a", "disease_b"])
    assert COMPARE.main(root=root, run="full", table="facts") == 0
    full = run_paths(root, "full")
    assert (full.compare_dir / "compare_facts.csv").exists()
    rel = json.loads((full.outputs_dir / "reliability_facts.json").read_text(encoding="utf-8"))
    assert rel["n_cells"] == 2
    assert sorted(p.name for p in full.author_dir.iterdir()) == ["facts_blind.xlsx"]
    assert not (root / "data" / "extraction" / "compare_facts.csv").exists()
    assert not (root / "outputs" / "reliability_facts.json").exists()
    assert not list((root / "data_local" / "author").glob("*.xlsx"))
    log = pd.read_csv(full.release_log, dtype=str, keep_default_na=False)
    assert list(log.columns) == ["table", "event", "file", "sha256", "utc_time"]
    assert list(log["event"]) == ["blind_written"]


def test_pilot_run_still_needs_pilot_paths(tmp_path):
    with pytest.raises(SystemExit):
        COMPARE.main(root=tmp_path, table="facts")  # no run chosen
    with pytest.raises(SystemExit, match="missing"):
        COMPARE.main(root=tmp_path, table="facts", run="pilot")  # no pilot passes here


# ---------------------------------------------------------------- Phase 1 deferred minors folded in

def test_governing_flags_name_the_csv_line():
    from zrh.governing import governing_issues, governing_problems
    reg = pd.DataFrame([{"source_id": "S1", "side": "human"}, {"source_id": SOURCE, "side": "human"}])
    rows = pd.DataFrame([_fact("d1", "weekly", "pass1"), _fact("d2", "weekly", "pass1") | {"source_id": "S1"}])
    (g,) = governing_issues(rows, reg)
    assert "row" not in g and g["csv_line"] == 3  # data row index 1 = CSV line 3 (1-based, header = line 1)
    assert governing_problems(rows, reg)[0].startswith("facts csv_line 3 (d2 ")


def test_adjudicated_universe_writes_not_classified_schedule_group_and_exclusion_reason_empty():
    from zrh.adjudication import adjudicate
    row = {"disease_id": "d1", "zoonotic_ref": "", "on_priority": "", "on_idsp_p": "yes", "on_idsp_l": "no",
           "on_animal_schedule": "yes", "schedule_group": "not_classified", "benchmark_flags": "",
           "endemicity": "", "host_stratum": "", "in_scope": "not_classified", "exclusion_reason": "not_classified",
           "extractor": "pass1"}
    u1, u2 = pd.DataFrame([row]), pd.DataFrame([row | {"extractor": "pass2"}])
    dis = pd.DataFrame(columns=["disease_id", "column", "author_decision", "author_note"])
    adj, _ = adjudicate(u1, u2, dis, "universe")
    assert adj.loc[0, "schedule_group"] == "" and adj.loc[0, "exclusion_reason"] == ""  # manual 9.1
    assert adj.loc[0, "on_idsp_p"] == "yes"


def test_r59_layout_guard_covers_the_ocr_sheet(tmp_path):
    from zrh.workbook import OCR_COLS, write_author_workbook
    ocr = pd.DataFrame([{c: "x" for c in OCR_COLS}])
    empty = pd.DataFrame({"disease_id": []})
    p = tmp_path / "f.xlsx"
    write_author_workbook(empty, empty, p, ocr=ocr)
    wb = openpyxl.load_workbook(p)
    ws = wb["ocr_confirm"]
    col = [c.value for c in ws[1]].index("author_confirmed") + 1
    ws.cell(row=2, column=col, value="yes")
    ws.cell(row=1, column=col, value="confirmed_by_me")  # renamed: guard_author_file alone would not see it
    wb.save(p)
    before = p.read_bytes()
    with pytest.raises(SystemExit, match="ocr_confirm.*author_confirmed"):
        write_author_workbook(empty, empty, p, ocr=ocr)
    assert p.read_bytes() == before


def test_recheck_runner_full_run_writes_under_the_full_author_folder(tmp_path):
    """P2-R1: 03b takes --run; a full run reads the full adjudicated tables and writes data_local/author/full."""
    full = run_paths(tmp_path, "full")
    rows = pd.DataFrame({"disease_id": ["d1"], "dimension": ["6"], "rating": ["aligned"], "rationale": ["r"],
                         "extractor": ["pass1"], "adjudication": ["agreed"]})
    full.adjudicated_dir.mkdir(parents=True)
    rows.to_csv(full.adjudicated_dir / "ratings.csv", index=False)
    pd.DataFrame([_fact("d1", "weekly", "pass1", dim="6", el="clinical")]).assign(adjudication="agreed").to_csv(
        full.adjudicated_dir / "facts.csv", index=False)
    for name in ("pass1", "pass2"):
        full.pass_dir(name).mkdir(parents=True)
        rows.drop(columns="adjudication").to_csv(full.pass_dir(name) / "ratings.csv", index=False)
    # a full run takes its rows from the run's pending flags (P2-R6), never from the pilot's list; none here, so it
    # writes nothing (P2-R9)
    assert RECHECK.main(root=tmp_path, run="full") == 0
    assert not full.author_dir.exists()
    assert not (tmp_path / "data_local" / "author" / "recheck_author_check.xlsx").exists()
    assert RECHECK.default_out(tmp_path, "full") == full.author_dir / "recheck_author_check.xlsx"
    assert RECHECK.default_out(tmp_path, "pilot") == tmp_path / "data_local" / "author" / "recheck_author_check.xlsx"


def test_full_run_recheck_takes_its_provenance_from_the_workbook(tmp_path):
    """A full-run re-check never borrows the pilot's 6 Dec 2026 statement: every author cell is required and the
    provenance is the workbook's own decision_entry."""
    from zrh.workbook import RECHECK_AUTHOR_COLS, RECHECK_COLS, RECHECK_SHEET
    book = tmp_path / "recheck_author_check.xlsx"
    row = {c: "" for c in RECHECK_COLS + RECHECK_AUTHOR_COLS}
    row.update(disease_id="d1", dimension="3", author_value="aligned", author_note="H=a; A=b; rule=D3")
    adj = pd.DataFrame({"disease_id": ["d1"], "dimension": ["3"], "rating": ["aligned"], "rationale": ["old"],
                        "extractor": ["pass1"], "adjudication": ["agreed"]})
    with pd.ExcelWriter(book, engine="openpyxl") as xw:
        pd.DataFrame([row]).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
    with pytest.raises(ValueError, match="blank author cell"):
        AGREE.apply_recheck_file(adj, book, provenance=None, entered=None)
    book.unlink()
    with pd.ExcelWriter(book, engine="openpyxl") as xw:
        pd.DataFrame([row | {"decision_entry": "author_direct"}]).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
    out, meta = AGREE.apply_recheck_file(adj, book, provenance=None, entered=None)
    assert meta["entry_provenance"] == "author_direct" and "entered" not in meta
    assert out.loc[0, "adjudication"] == "author_recheck"
    assert AGREE.recheck_paths(run_paths(tmp_path, "pilot")) == (
        tmp_path / "data_local" / "author" / "recheck_author_check.xlsx",
        tmp_path / "data" / "extraction" / "pilot" / "recheck_format_edits.csv")
    assert AGREE.recheck_paths(run_paths(tmp_path, "full")) == (
        tmp_path / "data_local" / "author" / "full" / "recheck_author_check.xlsx",
        tmp_path / "data" / "extraction" / "full" / "recheck_format_edits.csv")


# ---------------------------------------------------------------- fix round 1: P2-R5 facts batch rule, batch files

def _ratings(ids, ex, g1=(), not_g1_dim=None):
    """Ten ratings per disease; a G1 disease (manual 5, G1) has dimensions 1-9 `not_applicable` (D10 exempt)."""
    rows = []
    for d in ids:
        for dim in range(1, 11):
            r = "not_applicable" if d in g1 and dim <= 9 else "not_aligned"
            if d in g1 and dim == not_g1_dim:
                r = "aligned"
            rows.append({"disease_id": d, "dimension": str(dim), "rating": r, "rationale": "H=absent; A=absent",
                         "extractor": ex})
    return pd.DataFrame(rows)


def _with_ratings(root, ids, g1=(), not_g1_dim=None):
    for name in ("pass1", "pass2"):
        _ratings(ids, name, g1, not_g1_dim).to_csv(run_paths(root, "full").pass_dir(name) / "ratings.csv",
                                                   index=False)


def test_g1_disease_without_facts_rows_passes_the_facts_batch_check(tmp_path):
    batch = ["disease_a", "disease_g"]
    root = _full_root(tmp_path, ["disease_a"], ["disease_a"], batch)
    _with_ratings(root, batch, g1={"disease_g"})
    assert COMPARE.main(root=root, run="full", table="facts") == 0


def test_non_g1_disease_without_facts_rows_fails_naming_it_and_the_pass(tmp_path):
    batch = ["disease_a", "disease_g"]
    root = _full_root(tmp_path, ["disease_a", "disease_g"], ["disease_a"], batch)
    _with_ratings(root, batch, g1={"disease_g"}, not_g1_dim=3)  # dimension 3 rated: not G1-consistent
    with pytest.raises(SystemExit) as e:
        COMPARE.main(root=root, run="full", table="facts")
    msg = str(e.value)
    assert "pass2" in msg and "disease_g" in msg and "G1" in msg and "pass1" not in msg


def test_facts_extra_ids_are_always_fatal(tmp_path):
    batch = ["disease_a"]
    root = _full_root(tmp_path, ["disease_a", "disease_x"], ["disease_a"], batch)
    _with_ratings(root, batch)
    with pytest.raises(SystemExit) as e:
        COMPARE.main(root=root, run="full", table="facts")
    assert "pass1" in str(e.value) and "disease_x" in str(e.value)


def test_ratings_keep_exact_batch_equality(tmp_path):
    batch = ["disease_a", "disease_g"]
    root = _full_root(tmp_path, ["disease_a"], ["disease_a"], batch)
    _with_ratings(root, ["disease_a"])  # the G1 disease has no ratings: ratings must equal the batch
    with pytest.raises(SystemExit) as e:
        COMPARE.main(root=root, run="full", table="ratings")
    assert "disease_g" in str(e.value)


def test_the_two_batch_files_must_be_identical(tmp_path):
    root = _full_root(tmp_path, ["disease_a"], ["disease_a"], ["disease_a"])
    _with_ratings(root, ["disease_a"])
    (run_paths(root, "full").pass_dir("pass2") / "batch_facts.txt").write_text("disease_a\ndisease_c\n", encoding="utf-8")
    (run_paths(root, "full").pass_dir("pass1") / "batch_facts.txt").write_text("disease_a\ndisease_b\n", encoding="utf-8")
    for table in ("facts", "ratings"):
        with pytest.raises(SystemExit) as e:
            COMPARE.main(root=root, run="full", table=table)
        msg = str(e.value)
        assert "batch_facts.txt" in msg and "disease_b" in msg and "disease_c" in msg and "differ" in msg
