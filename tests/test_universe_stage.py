"""Task 4d (ruling P2-R48; addendum ADD-3): the universe stage B instruction and its universe-only pass check.

Stage B codes only universe.csv, universe_sources.csv and notes.md for every candidate id, from
docs/UNIVERSE_STAGE_B_PROMPT.md (copied from the frozen docs/EXTRACTION_PROMPT.md). Synthetic fixtures only;
data/reference_captures.csv of the repository is never read here.
"""
import importlib.util
import json
import re
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.passcheck import check_pass, check_universe_stage
from zrh.runs import run_paths
from zrh.schema import TABLES, UNIVERSE_SOURCES

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "src"
DOCS = REPO / "docs"
REG_SOURCE = "woah_disease_pages"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CHECK = _load("check_pass_runner_stage_b", "02b_check_pass.py")
COMPARE = _load("compare_runner_stage_b", "02_compare_passes.py")
RELEASE = _load("release_runner_stage_b", "02c_release_disagreements.py")
AGREE = _load("agree_runner_stage_b", "03_author_agreement.py")


# ---------------------------------------------------------------- the instruction document

def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _blocks(text: str) -> list[str]:
    """Paragraphs, list items and code-fence pieces, each with its whitespace collapsed."""
    return [b for b in (_norm(x) for x in re.split(r"\n\s*\n|\n(?=\s*(?:- |\d+\. |```))", text)) if b]


# Blocks below the line that are not verbatim copies of the frozen prompt (each is listed in ADD-3 and in the
# Task 4d report): the role sentence without its ten-dimension clause, the three new "What to do" steps, the file
# count, the renumbered files, and the check paragraph without its quote sentence plus the stage B command.
CHANGED_PREFIXES = (
    "You are an independent document coder",
    "1. Read the manual (sections 1-2, 6.1, 8, 9 and 12 at least",
    "2. Fill the universe rows (below).",
    "3. Check your files (last section) and finish.",
    "## Output files (write all three into {OUTPUT_DIR})",
    "1. `universe.csv` — header:",
    "CSV files: UTF-8, comma-separated",
    "- `zoonotic_ref`, `endemicity`, `host_stratum`: only from the reference sources",
    "2. `notes.md` — plain text:",
    "3. `universe_sources.csv` — header:",
    "``` python -I src/02b_check_pass.py --stage universe \"{OUTPUT_DIR}\"",
)


def _stage_b_body() -> str:
    text = (DOCS / "UNIVERSE_STAGE_B_PROMPT.md").read_text(encoding="utf-8")
    head, body = text.split("\n---\n", 1)
    assert "ADD-3" in head and "docs/EXTRACTION_PROMPT.md" in head
    return body


def test_stage_b_prompt_is_copied_from_the_frozen_prompt():
    frozen = _norm((DOCS / "EXTRACTION_PROMPT.md").read_text(encoding="utf-8"))
    changed = [b for b in _blocks(_stage_b_body()) if b not in frozen]
    assert [b for b in changed if not b.startswith(CHANGED_PREFIXES)] == []
    assert len(changed) == len(CHANGED_PREFIXES), [b[:60] for b in changed]


def test_stage_b_changed_blocks_differ_only_as_listed():
    blocks = {b[:40]: b for b in _blocks(_stage_b_body())}
    frozen = _norm((DOCS / "EXTRACTION_PROMPT.md").read_text(encoding="utf-8"))
    role = next(b for k, b in blocks.items() if k.startswith("You are an independent"))
    dropped = ", and rate each disease on ten dimensions by applying a written rulebook."
    assert role.replace("verbatim.", "verbatim" + dropped) in frozen
    universe = next(b for k, b in blocks.items() if k.startswith("- `zoonotic_ref`, `endemicity`"))
    assert universe.replace("(file 3)", "(file 6)") in frozen
    csv_block = next(b for k, b in blocks.items() if k.startswith("CSV files: UTF-8, comma-separated"))
    old = "Set every `extractor` cell to the name of the last folder of {OUTPUT_DIR} (`pass1` or `pass2`)."
    new = ("Set every `extractor` cell to the name of your pass folder, `pass1` or `pass2` (the folder of {OUTPUT_DIR} "
           "that follows `data/extraction/full/`).")
    assert new in csv_block and csv_block.replace(new, old) in frozen  # ruling P2-R67, ADD-5 amendment
    check = next(b for k, b in blocks.items() if k.startswith("From the repository root"))
    assert check[:-1] + ". It validates every file first and then checks the quotes of the rows that passed " \
        "validation:" in frozen


def test_stage_b_prompt_asks_for_the_universe_files_only():
    body = _stage_b_body()
    for name in ("facts.csv", "ratings.csv", "state_matrix.csv", "ten dimensions", "D1-D10"):
        assert name not in body
    for name in ("universe.csv", "universe_sources.csv", "notes.md", "{DISEASES}", "{SOURCE_TEXT_DIRS}",
                 "{OUTPUT_DIR}"):
        assert name in body
    assert 'python -I src/02b_check_pass.py --stage universe "{OUTPUT_DIR}"' in body


# ---------------------------------------------------------------- the universe-only check

def _root(tmp_path, ids=("d1", "d2")):
    (tmp_path / "data").mkdir()
    pd.DataFrame({"disease_id": list(ids)}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    pd.DataFrame([{"source_id": REG_SOURCE, "side": "benchmark"}]).to_csv(
        tmp_path / "data" / "source_register.csv", index=False)
    return tmp_path


def _urow(d, ex, **kw):
    r = {c: "not_classified" for c in TABLES["universe"]}
    r.update(disease_id=d, on_priority="no", on_idsp_p="yes", on_idsp_l="no", on_animal_schedule="no",
             schedule_group="", extractor=ex)
    r.update(kw)
    return r


def _write_pass(folder: Path, rows, sources=(), notes="# Notes\n\nnone\n", batch=None):
    folder.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(list(rows), columns=TABLES["universe"]).to_csv(folder / "universe.csv", index=False)
    pd.DataFrame(list(sources), columns=UNIVERSE_SOURCES).to_csv(folder / "universe_sources.csv", index=False)
    if notes is not None:
        (folder / "notes.md").write_text(notes, encoding="utf-8")
    if batch is not None:
        (folder / "batch.txt").write_text("".join(f"{d}\n" for d in batch), encoding="utf-8")
    return folder


def test_clean_universe_stage_folder_passes(tmp_path):
    root = _root(tmp_path)
    out = _write_pass(root / "out", [_urow("d1", "pass1"), _urow("d2", "pass1")])
    assert check_universe_stage(out, root) == []
    # the full six-file check would demand facts, ratings and state_matrix: stage B is not held to it
    assert any("facts: missing" in p for p in check_pass(out, root))


def test_facts_ratings_or_state_files_are_a_problem(tmp_path):
    root = _root(tmp_path)
    out = _write_pass(root / "out", [_urow("d1", "pass1")])
    for t in ("facts", "ratings", "state_matrix"):
        pd.DataFrame(columns=TABLES[t]).to_csv(out / f"{t}.csv", index=False)
    probs = check_universe_stage(out, root)
    assert len(probs) == 3
    assert all("stage B writes only the three universe files" in p for p in probs)
    assert {p.split(":")[0] for p in probs} == {"facts", "ratings", "state_matrix"}


def test_missing_universe_files_are_named(tmp_path):
    root = _root(tmp_path)
    out = _write_pass(root / "out", [_urow("d1", "pass1")], notes=None)
    (out / "universe_sources.csv").unlink()
    probs = check_universe_stage(out, root)
    assert any(p.startswith("notes.md: missing") for p in probs)
    assert any(p.startswith("universe_sources.csv: missing") for p in probs)
    (out / "universe.csv").unlink()
    assert any(p.startswith("universe: missing file universe.csv") for p in check_universe_stage(out, root))


def test_universe_cells_and_basis_rows_are_checked(tmp_path):
    root = _root(tmp_path)
    blank = _urow("d1", "pass1", on_priority="")
    coded = _urow("d2", "pass1", endemicity="endemic")
    out = _write_pass(root / "out", [blank, coded])
    probs = check_universe_stage(out, root)
    assert any("blank ['on_priority']" in p for p in probs)                    # universe_problems
    assert any("no basis row for d2 endemicity" in p for p in probs)           # universe_sources_problems
    basis = {"disease_id": "d2", "field": "endemicity", "value": "endemic", "basis": "human leg",
             "reference": f"{REG_SOURCE}__d2 p1", "note": ""}
    _write_pass(out, [_urow("d1", "pass1"), coded], sources=[basis])
    probs = check_universe_stage(out, root)
    assert any("has no row in data/reference_captures.csv" in p for p in probs)  # capture-id check (P2-R13)
    assert any("is cited but has no row" in p for p in probs)                    # capture-file check


def test_cited_capture_files_are_checked(tmp_path):
    root = _root(tmp_path)
    cid = f"{REG_SOURCE}__d2"
    pd.DataFrame([{"capture_id": cid, "source_id": REG_SOURCE, "disease_id": "d2", "url": "https://x.example/",
                   "expect": "html", "access_date": "2026-12-06", "local_file": f"data_raw/captures/{cid}.html",
                   "sha256": "0" * 64, "wayback_url": "", "status": "captured", "note": ""}]).to_csv(
        root / "data" / "reference_captures.csv", index=False)
    basis = {"disease_id": "d2", "field": "endemicity", "value": "endemic", "basis": "human leg",
             "reference": f"{cid} p1", "note": ""}
    out = _write_pass(root / "out", [_urow("d1", "pass1"), _urow("d2", "pass1", endemicity="endemic")],
                      sources=[basis])
    probs = check_universe_stage(out, root)
    assert any("local_file missing on disk" in p for p in probs)


def test_full_run_universe_must_hold_exactly_the_batch(tmp_path):
    root = _root(tmp_path, ids=("d1", "d2", "d3"))
    folder = run_paths(root, "full").pass_dir("pass1")
    _write_pass(folder, [_urow("d1", "pass1"), _urow("d3", "pass1"), _urow("d3", "pass1")])
    probs = check_universe_stage(folder, root)
    assert any("batch.txt" in p and "missing" in p for p in probs)  # a full-run folder needs its batch
    (folder / "batch.txt").write_text("d1\nd2\n", encoding="utf-8")
    probs = check_universe_stage(folder, root)
    assert any("missing from the pass ['d2']; not in the batch ['d3']" in p for p in probs)
    assert any("d3 has 2 rows" in p for p in probs)
    _write_pass(folder, [_urow("d1", "pass1"), _urow("d2", "pass1")])
    assert check_universe_stage(folder, root) == []


def test_batch_outside_a_full_run_is_checked_when_present(tmp_path):
    root = _root(tmp_path)
    out = _write_pass(root / "out", [_urow("d1", "pass1")], batch=["d1", "d2"])
    assert any("missing from the pass ['d2']" in p for p in check_universe_stage(out, root))


def test_runner_stage_flag(tmp_path, capsys):
    root = _root(tmp_path)
    out = _write_pass(root / "out", [_urow("d1", "pass1")])
    assert CHECK.main(["--stage", "universe", str(out)], root=root) == 0
    assert capsys.readouterr().out.strip() == "OK"
    pd.DataFrame(columns=TABLES["facts"]).to_csv(out / "facts.csv", index=False)
    assert CHECK.main(["--stage", "universe", str(out)], root=root) == 1
    assert "stage B writes only" in capsys.readouterr().out
    # without --stage the six-file check runs exactly as before
    assert CHECK.main([str(out)], root=root) == 1
    printed = capsys.readouterr().out.strip().splitlines()
    assert printed == check_pass(out, root)


# ---------------------------------------------------------------- compare, release, adjudicate universe-only passes

def _full_root(tmp_path):
    root = _root(tmp_path)
    full = run_paths(root, "full")
    for name in ("pass1", "pass2"):
        rows = [_urow("d1", name, on_priority="yes"),
                _urow("d2", name, on_priority="no" if name == "pass1" else "yes")]
        _write_pass(full.pass_dir(name), rows, batch=["d1", "d2"])
        assert check_universe_stage(full.pass_dir(name), root) == []
        assert sorted(p.name for p in full.pass_dir(name).iterdir()) == ["batch.txt", "notes.md", "universe.csv",
                                                                         "universe_sources.csv"]
    return root


def _fill(path, sheet, value):
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    head = [c.value for c in ws[1]]
    col = "author_value" if "author_value" in head else "author_decision"
    for row in ws.iter_rows(min_row=2):
        rec = {h: ("" if c.value is None else str(c.value)) for h, c in zip(head, row)}
        ws.cell(row=row[0].row, column=head.index(col) + 1, value=value(rec))
        ws.cell(row=row[0].row, column=head.index("author_note") + 1, value="read on the list page")
        ws.cell(row=row[0].row, column=head.index("decision_entry") + 1, value="author_direct")
    wb.save(path)


TRUTH = {("d1", "on_priority"): "yes", ("d2", "on_priority"): "no"}


def test_universe_only_passes_compare_release_and_adjudicate(tmp_path):
    root = _full_root(tmp_path)
    full = run_paths(root, "full")
    assert COMPARE.main(root=root, run="full", table="universe") == 0
    cmp_ = pd.read_csv(full.compare_dir / "compare_universe.csv", dtype=str, keep_default_na=False)
    assert len(cmp_) == 8  # 2 diseases x 4 list columns; not_classified and empty cells are left out (R58)
    blind = full.author_dir / "universe_blind.xlsx"
    _fill(blind, "blind_sample", lambda r: TRUTH.get((r["disease_id"], r["column"]),
                                                     {"on_idsp_p": "yes"}.get(r["column"], "no")))
    assert RELEASE.main(root=root, run="full", table="universe") == 0
    dis = full.author_dir / "universe_disagreements.xlsx"
    _fill(dis, "disagreements", lambda r: TRUTH[(r["disease_id"], r["column"])])
    assert AGREE.main(root=root, tables=("universe",), run="full") == 0
    adj = pd.read_csv(full.adjudicated_dir / "universe.csv", dtype=str, keep_default_na=False)
    assert dict(zip(adj["disease_id"], adj["on_priority"])) == {"d1": "yes", "d2": "no"}
    out = json.loads((full.outputs_dir / "author_agreement_universe.json").read_text(encoding="utf-8"))
    assert out["blinding_documented"] is True
    for name in ("facts", "ratings", "state_matrix"):
        assert not (full.adjudicated_dir / f"{name}.csv").exists()
        assert not (full.pass_dir("pass1") / f"{name}.csv").exists()


def test_compare_refuses_universe_passes_with_different_diseases(tmp_path):
    root = _full_root(tmp_path)
    full = run_paths(root, "full")
    _write_pass(full.pass_dir("pass2"), [_urow("d1", "pass2", on_priority="yes")], batch=["d1", "d2"])
    with pytest.raises(SystemExit):
        COMPARE.main(root=root, run="full", table="universe")
