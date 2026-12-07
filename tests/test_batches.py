"""Task 4g (rulings P2-R64, P2-R51, P2-R65; addendum ADD-5): stage B and Task 5 run in batch subfolders, split by a
deterministic rule and concatenated into the pass folders under the same checks; whole-source captures may be cited
by any disease. Synthetic folders under tmp_path; the P2-R65 tests copy the real register rows of the whole-source
captures into a synthetic root (the real register may be growing while the tests run, so it is read with retries
and never written)."""
import importlib.util
import time
from pathlib import Path

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh import batches as B
from zrh.capture import CAPTURE_COLUMNS
from zrh.passcheck import WHOLE_SOURCE_CAPTURE_SOURCES, capture_reference_problems, check_universe_stage
from zrh.runs import run_paths
from zrh.schema import TABLES, UNIVERSE_SOURCES

LIT = "pubmed_india_2016_2026"
REG_SOURCE = "woah_disease_pages"
QUOTE = "the quick brown fox jumps over the lazy dog today"
HUMAN_SRC = "idsp_tot_manual_2020"  # a human-side governing source (manual 2.2)


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, REPO_ROOT / "src" / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


CLI = _load("batches_runner", "05_batches.py")


# ---------------------------------------------------------------- planner (pure)

def test_planner_ten_id_cap_alphabetical():
    ids = [f"d{i:02d}" for i in range(25)][::-1]
    plan = B.plan_batches(ids, {})
    assert [len(b) for b in plan] == [10, 10, 5]
    assert sum(plan, []) == sorted(ids)


def test_planner_exactly_ten_is_allowed_eleven_splits():
    ten = [f"d{i:02d}" for i in range(10)]
    assert B.plan_batches(ten, {}) == [ten]
    assert B.plan_batches(ten + ["d10"], {}) == [ten, ["d10"]]


def test_planner_record_cap_exactly_1500_is_allowed():
    assert B.plan_batches(["a", "b"], {"a": 700, "b": 800}) == [["a", "b"]]
    assert B.plan_batches(["a", "b"], {"a": 700, "b": 801}) == [["a"], ["b"]]
    assert B.plan_batches(["a", "b", "c"], {"a": 1500, "b": 0, "c": 0}) == [["a", "b", "c"]]


def test_planner_oversize_id_is_a_batch_of_its_own():
    rec = {"a": 100, "b": 2000, "c": 100}
    assert B.plan_batches(["c", "b", "a"], rec) == [["a"], ["b"], ["c"]]
    assert B.plan_batches(["b", "c"], rec) == [["b"], ["c"]]
    assert B.plan_batches(["a", "b"], rec) == [["a"], ["b"]]
    assert B.plan_batches(["b"], rec) == [["b"]]


def test_planner_greedy_in_order_never_reorders_to_fill():
    # a+b = 1400; c (200) would exceed, so c starts a new batch even though d (50) would still fit after b
    rec = {"a": 700, "b": 700, "c": 200, "d": 50}
    assert B.plan_batches(["a", "b", "c", "d"], rec) == [["a", "b"], ["c", "d"]]


def test_planner_absent_id_counts_zero_and_caps_are_parameters():
    assert B.plan_batches(["a", "b", "c"], {"b": 5}, max_ids=2) == [["a", "b"], ["c"]]
    assert B.plan_batches(["a", "b", "c"], {"a": 3, "b": 3, "c": 3}, max_records=6) == [["a", "b"], ["c"]]


def test_planner_refuses_bad_input():
    with pytest.raises(ValueError, match="repeated"):
        B.plan_batches(["a", "a"], {})
    with pytest.raises(ValueError):
        B.plan_batches(["a"], {"a": -1})
    with pytest.raises(ValueError):
        B.plan_batches(["a"], {}, max_ids=0)
    assert B.plan_batches([], {}) == []


def test_batch_names():
    assert B.batch_names(3) == ["b01", "b02", "b03"]
    assert B.batch_names(100)[-1] == "b100" and B.batch_names(100)[0] == "b001"


# ---------------------------------------------------------------- literature record counts

def _note(per_year, n=None, pages=1):
    counts = "; ".join(f"{y}: {c}" for y, c in zip(range(2016, 2027), per_year))
    n = sum(min(c, 100) for c in per_year) if n is None else n
    return (f"E-utilities esearch+efetch by year (tool=zrh_study12); per-year counts {counts}; whole window "
            f"{sum(per_year)}; {n} records in {pages} text page(s) of 25; window query translation: x")


def _cap_row(cid, source, disease, status="captured", note=""):
    r = {c: "" for c in CAPTURE_COLUMNS}
    r.update(capture_id=cid, source_id=source, disease_id=disease, status=status, note=note, expect="xml")
    return r


def _lit_root(tmp_path, rows, queried):
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows, columns=CAPTURE_COLUMNS).to_csv(tmp_path / "data" / "reference_captures.csv", index=False)
    pd.DataFrame([{"disease_id": d, "terms": f'"{d}"[tiab]', "query": "q"} for d in queried]).to_csv(
        tmp_path / "data" / "literature_queries.csv", index=False)
    return tmp_path


def _lit(d, per_year, **kw):
    return _cap_row(f"{LIT}__{d}", LIT, d, note=_note(per_year, **kw))


def test_literature_counts_are_the_captured_records_not_the_hit_count(tmp_path):
    years = [0] * 11
    big = [250, 3] + years[2:]      # 253 hits, 103 captured (100-a-year cap)
    root = _lit_root(tmp_path, [_lit("a", big), _lit("b", years),
                                _cap_row(f"{REG_SOURCE}__a", REG_SOURCE, "a", note="11 records in 1 text page(s)")],
                     ["a", "b"])
    assert B.literature_record_counts(root) == {"a": 103, "b": 0}
    assert B.literature_record_counts(root, ["a"]) == {"a": 103}


def test_literature_counts_refuse_a_capture_that_is_not_captured(tmp_path):
    rows = [_lit("a", [1] * 11), _cap_row(f"{LIT}__b", LIT, "b", status="failed", note="esearch: timeout")]
    root = _lit_root(tmp_path, rows, ["a", "b"])
    with pytest.raises(SystemExit, match=r"b.*failed"):
        B.literature_record_counts(root, ["a", "b"])
    assert B.literature_record_counts(root, ["a"]) == {"a": 11}
    with pytest.raises(SystemExit, match="failed"):
        B.literature_record_counts(root)


def test_literature_counts_refuse_a_queried_id_with_no_capture_yet(tmp_path):
    root = _lit_root(tmp_path, [_lit("a", [1] * 11)], ["a", "b"])
    with pytest.raises(SystemExit, match=r"b.*no row"):
        B.literature_record_counts(root, ["a", "b", "c"])  # c has no query: no literature capture by design
    assert B.literature_record_counts(root, ["a", "c"]) == {"a": 11}


def test_literature_counts_refuse_an_unreadable_or_inconsistent_note(tmp_path):
    root = _lit_root(tmp_path, [_cap_row(f"{LIT}__a", LIT, "a", note="captured by hand")], ["a"])
    with pytest.raises(SystemExit, match="records in"):
        B.literature_record_counts(root)
    root = _lit_root(tmp_path, [_lit("a", [150] + [0] * 10, n=150)], ["a"])  # the cap would give 100
    with pytest.raises(SystemExit, match="100"):
        B.literature_record_counts(root)


def _read_real_register():
    """The real data/reference_captures.csv, retried: another process may be rewriting it while the tests run."""
    last = None
    for _ in range(20):
        try:
            df = pd.read_csv(REPO_ROOT / "data" / "reference_captures.csv", dtype=str, keep_default_na=False)
            if list(df.columns) == CAPTURE_COLUMNS:
                return df
        except Exception as exc:  # a half-written file
            last = exc
        time.sleep(0.25)
    raise AssertionError(f"could not read the real register: {last}")


def test_every_real_captured_literature_row_has_a_readable_record_count():
    df = _read_real_register()
    lit = df[(df["source_id"] == LIT) & (df["status"] == "captured")]
    if not len(lit):
        pytest.skip("no literature capture in the register yet")
    for _, r in lit.iterrows():
        n = B.records_from_note(r["note"], r["capture_id"])
        assert n >= 0


# ---------------------------------------------------------------- split

def _root(tmp_path, ids):
    root = tmp_path / "repo"
    (root / "data").mkdir(parents=True)
    pd.DataFrame({"disease_id": list(ids)}).to_csv(root / "data" / "disease_synonyms.csv", index=False)
    pd.DataFrame([{"source_id": REG_SOURCE, "side": "benchmark"}, {"source_id": HUMAN_SRC, "side": "human"}]).to_csv(
        root / "data" / "source_register.csv", index=False)
    pd.DataFrame(columns=CAPTURE_COLUMNS).to_csv(root / "data" / "reference_captures.csv", index=False)
    pd.DataFrame(columns=["disease_id", "terms", "query"]).to_csv(root / "data" / "literature_queries.csv",
                                                                  index=False)
    sdir = root / "data_local" / "text" / HUMAN_SRC
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    return root


def _ids_file(tmp_path, ids):
    f = tmp_path / "ids.txt"
    f.write_text("".join(f"{d}\n" for d in ids), encoding="utf-8")
    return f


def _passes(root):
    p = run_paths(root, "full")
    return p.pass_dir("pass1"), p.pass_dir("pass2")


def _tree(folder: Path) -> dict:
    return {f.relative_to(folder).as_posix(): f.read_bytes() for f in sorted(Path(folder).rglob("*")) if f.is_file()}


def test_split_writes_identical_batches_to_both_passes_and_a_plan(tmp_path):
    ids = [f"d{i:02d}" for i in range(12)]
    root = _root(tmp_path, ids)
    p1, p2 = _passes(root)
    plan = B.split(root, "universe", ids[::-1], (p1, p2))
    assert plan == [ids[:10], ids[10:]]
    for p in (p1, p2):
        assert (p / "batch.txt").read_text(encoding="utf-8") == "".join(f"{d}\n" for d in ids)
        assert (p / "stageB_batches" / "b01" / "batch.txt").read_text(encoding="utf-8") == \
            "".join(f"{d}\n" for d in ids[:10])
        assert (p / "stageB_batches" / "b02" / "batch.txt").read_bytes() == b"d10\nd11\n"
    assert _tree(p1) == _tree(p2)
    plan_csv = (p1.parent / "batches_universe.csv").read_text(encoding="utf-8")
    assert plan_csv.splitlines()[0] == "batch,disease_id,literature_records"
    assert plan_csv.splitlines()[1] == "b01,d00,0" and plan_csv.splitlines()[-1] == "b02,d11,0"
    # a re-run with the same input changes nothing and is allowed
    before = _tree(p1.parent)
    assert B.split(root, "universe", ids, (p1, p2)) == plan
    assert _tree(p1.parent) == before


def test_split_uses_the_literature_records(tmp_path):
    root = _root(tmp_path, ["a", "b", "c"])
    _lit_root(root, [_lit("a", [100] * 9 + [0, 0]), _lit("b", [100] * 7 + [0] * 4), _lit("c", [1] * 11)],
              ["a", "b", "c"])
    p1, p2 = _passes(root)
    assert B.split(root, "universe", ["a", "b", "c"], (p1, p2)) == [["a"], ["b", "c"]]
    lines = (p1.parent / "batches_universe.csv").read_text(encoding="utf-8").splitlines()
    assert lines[1:] == ["b01,a,900", "b02,b,700", "b02,c,11"]


def test_split_facts_goes_to_the_task5_batches_folder(tmp_path):
    root = _root(tmp_path, ["a", "b"])
    p1, p2 = _passes(root)
    B.split(root, "facts", ["a", "b"], (p1, p2), max_ids=1)
    for p in (p1, p2):
        assert (p / "batches" / "b01" / "batch.txt").read_bytes() == b"a\n"
        assert (p / "batches" / "b02" / "batch.txt").read_bytes() == b"b\n"
        assert not (p / "stageB_batches").exists()
    assert (p1.parent / "batches_facts.csv").exists()


def test_split_facts_coexists_with_universe_batch(tmp_path):
    """P2-R88: the pass-level batch file is table-specific; the universe's batch.txt (306 ids) is left byte-identical."""
    root = _root(tmp_path, ["a", "b", "c"])
    p1, p2 = _passes(root)
    for p in (p1, p2):
        p.mkdir(parents=True)
        (p / "batch.txt").write_bytes(b"a\nb\nc\nz\n")
    before = {p.name: (p / "batch.txt").read_bytes() for p in (p1, p2)}
    B.split(root, "facts", ["a", "b"], (p1, p2), max_ids=1)
    for p in (p1, p2):
        assert (p / "batch.txt").read_bytes() == before[p.name]
        assert (p / "batch_facts.txt").read_bytes() == b"a\nb\n"
        assert (p / "batches" / "b01" / "batch.txt").read_bytes() == b"a\n"
    assert B.split(root, "facts", ["a", "b"], (p1, p2), max_ids=1) == [["a"], ["b"]]  # re-run is allowed
    with pytest.raises(SystemExit, match="batch_facts.txt"):
        B.split(root, "facts", ["a", "c"], (p1, p2), max_ids=1)


def test_pass_batch_file_mapping():
    from zrh.runs import pass_batch_file
    assert pass_batch_file("universe") == "batch.txt"
    assert pass_batch_file("facts") == pass_batch_file("ratings") == "batch_facts.txt"
    with pytest.raises(ValueError):
        pass_batch_file("state_matrix")


@pytest.mark.parametrize("case", ["other_file", "different_batch", "pass_batch", "stray_batch", "plan_file"])
def test_split_refuses_to_overwrite_and_writes_nothing(tmp_path, case):
    ids = ["a", "b", "c"]
    root = _root(tmp_path, ids)
    p1, p2 = _passes(root)
    if case == "other_file":
        (p2 / "stageB_batches" / "b01").mkdir(parents=True)
        (p2 / "stageB_batches" / "b01" / "universe.csv").write_text("pass output", encoding="utf-8")
    elif case == "different_batch":
        (p1 / "stageB_batches" / "b01").mkdir(parents=True)
        (p1 / "stageB_batches" / "b01" / "batch.txt").write_text("a\n", encoding="utf-8")
    elif case == "pass_batch":
        p2.mkdir(parents=True)
        (p2 / "batch.txt").write_text("a\nb\n", encoding="utf-8")
    elif case == "stray_batch":
        (p1 / "stageB_batches" / "b02").mkdir(parents=True)
    else:
        p1.parent.mkdir(parents=True, exist_ok=True)
        (p1.parent / "batches_universe.csv").write_text("batch,disease_id,literature_records\n", encoding="utf-8")
    before = _tree(p1.parent)
    with pytest.raises(SystemExit):
        B.split(root, "universe", ids, (p1, p2))
    assert _tree(p1.parent) == before


def test_split_refuses_repeated_ids_and_wrong_pass_folders(tmp_path):
    root = _root(tmp_path, ["a"])
    p1, p2 = _passes(root)
    with pytest.raises(SystemExit, match="repeated"):
        B.split(root, "universe", ["a", "a"], (p1, p2))
    with pytest.raises(SystemExit, match="pass1"):
        B.split(root, "universe", ["a"], (p2, p1))
    with pytest.raises(SystemExit, match="same"):
        B.split(root, "universe", ["a"], (p1, tmp_path / "elsewhere" / "pass2"))
    assert not p1.parent.exists()


def test_split_refuses_unfinished_literature_capture(tmp_path):
    root = _root(tmp_path, ["a", "b"])
    _lit_root(root, [_lit("a", [1] * 11)], ["a", "b"])
    p1, p2 = _passes(root)
    with pytest.raises(SystemExit, match="b"):
        B.split(root, "universe", ["a", "b"], (p1, p2))
    assert not p1.parent.exists()


# ---------------------------------------------------------------- concat (universe, stage B)

def _urow(d, ex, **kw):
    r = {c: "not_classified" for c in TABLES["universe"]}
    r.update(disease_id=d, on_priority="no", on_idsp_p="yes", on_idsp_l="no", on_animal_schedule="no",
             schedule_group="", extractor=ex)
    r.update(kw)
    return r


def _fill_universe(batch_dir: Path, ex: str, notes="# Notes\n\nnone\n", sources=(), **kw):
    ids = [x for x in (batch_dir / "batch.txt").read_text(encoding="utf-8").split() if x]
    pd.DataFrame([_urow(d, ex, **kw) for d in ids], columns=TABLES["universe"]).to_csv(
        batch_dir / "universe.csv", index=False)
    pd.DataFrame(list(sources), columns=UNIVERSE_SOURCES).to_csv(batch_dir / "universe_sources.csv", index=False)
    if notes is not None:
        (batch_dir / "notes.md").write_text(notes, encoding="utf-8")


def _staged(tmp_path, ids=("a", "b", "c"), max_ids=2):
    root = _root(tmp_path, ids)
    p1, p2 = _passes(root)
    plan = B.split(root, "universe", list(ids), (p1, p2), max_ids=max_ids)
    for p in (p1, p2):
        for b in sorted((p / "stageB_batches").iterdir()):
            _fill_universe(b, p.name, notes=f"# Notes\n\n{b.name} {p.name}\n")
    return root, p1, p2, plan


def test_concat_universe_joins_batches_in_order(tmp_path):
    root, p1, p2, plan = _staged(tmp_path)
    basis = {"disease_id": "c", "field": "endemicity", "value": "endemic", "basis": "human leg",
             "reference": "PMID 1, see \"x\"", "note": "two\nlines"}
    _fill_universe(p1 / "stageB_batches" / "b02", "pass1", notes=None, sources=[basis], endemicity="endemic")
    (p1 / "stageB_batches" / "b02" / "notes.md").write_bytes(b"# Notes\r\n\r\nb02 pass1\r\n\r\n")  # CRLF
    written = B.concat(root, "universe", p1)
    assert sorted(x.name for x in written) == ["notes.md", "universe.csv", "universe_sources.csv"]
    u = pd.read_csv(p1 / "universe.csv", dtype=str, keep_default_na=False)
    assert list(u["disease_id"]) == ["a", "b", "c"] and list(u.columns) == TABLES["universe"]
    s = pd.read_csv(p1 / "universe_sources.csv", dtype=str, keep_default_na=False)
    assert s.to_dict("records") == [basis]
    assert (p1 / "notes.md").read_text(encoding="utf-8") == \
        "## Batch b01\n\n# Notes\n\nb01 pass1\n\n## Batch b02\n\n# Notes\n\nb02 pass1\n"
    assert check_universe_stage(p1, root) == []          # 02b --stage universe on the concatenation
    assert not (p2 / "universe.csv").exists()            # pass1 only


def test_concat_is_byte_stable_and_idempotent(tmp_path):
    root, p1, _, _ = _staged(tmp_path / "x")
    B.concat(root, "universe", p1)
    first = _tree(p1)
    assert B.concat(root, "universe", p1) == []           # identical targets: nothing rewritten
    assert _tree(p1) == first
    root2, q1, _, _ = _staged(tmp_path / "y")
    B.concat(root2, "universe", q1)
    assert _tree(q1) == first
    raw = (p1 / "universe.csv").read_bytes()
    assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")


def _refused(root, table, pass_dir, match):
    before = _tree(pass_dir)
    with pytest.raises(SystemExit, match=match):
        B.concat(root, table, pass_dir)
    assert _tree(pass_dir) == before


def test_concat_refuses_a_missing_batch_file(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    (p1 / "stageB_batches" / "b02" / "notes.md").unlink()
    _refused(root, "universe", p1, r"b02.*notes\.md")


def test_concat_refuses_a_batch_that_fails_its_check(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    _fill_universe(p1 / "stageB_batches" / "b01", "pass1", on_priority="")
    _refused(root, "universe", p1, r"b01.*blank")


def test_concat_refuses_a_disease_in_two_batches(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    (p1 / "stageB_batches" / "b02" / "batch.txt").write_text("b\nc\n", encoding="utf-8")
    _fill_universe(p1 / "stageB_batches" / "b02", "pass1")
    _refused(root, "universe", p1, r"two batches|more than one batch")
    root, p1, _, _ = _staged(tmp_path / "rows")
    basis = {"disease_id": "a", "field": "endemicity", "value": "endemic", "basis": "x", "reference": "PMID 1",
             "note": ""}
    _fill_universe(p1 / "stageB_batches" / "b02", "pass1", sources=[basis])  # a is b01's disease
    _refused(root, "universe", p1, r"b02.*a")


def test_concat_refuses_a_union_that_differs_from_the_pass_batch(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    (p1 / "batch.txt").write_text("a\nb\nc\nd\n", encoding="utf-8")
    _refused(root, "universe", p1, r"batch\.txt.*\['d'\]")
    (p1 / "batch.txt").unlink()
    _refused(root, "universe", p1, "batch.txt")


def test_concat_refuses_different_headers(tmp_path, monkeypatch):
    root, p1, _, _ = _staged(tmp_path)
    monkeypatch.setitem(B.BATCH_CHECKS, "universe", lambda folder, root: [])
    path = p1 / "stageB_batches" / "b02" / "universe_sources.csv"
    path.write_text(path.read_text(encoding="utf-8").replace(",note", ",remark"), encoding="utf-8")
    _refused(root, "universe", p1, r"header")


def test_concat_refuses_another_pass_extractor(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    _fill_universe(p1 / "stageB_batches" / "b02", "pass2")
    _refused(root, "universe", p1, r"extractor")


def test_concat_refuses_a_target_that_differs_and_writes_nothing(tmp_path):
    root, p1, _, _ = _staged(tmp_path)
    (p1 / "notes.md").write_text("something else\n", encoding="utf-8")
    _refused(root, "universe", p1, r"notes\.md")
    assert not (p1 / "universe.csv").exists()


def test_concat_refuses_no_batches_and_stray_entries(tmp_path):
    root = _root(tmp_path, ["a"])
    p1, _ = _passes(root)
    p1.mkdir(parents=True)
    (p1 / "batch.txt").write_text("a\n", encoding="utf-8")
    _refused(root, "universe", p1, "no batch")
    root, p1, _, _ = _staged(tmp_path / "s")
    (p1 / "stageB_batches" / "b02_old").mkdir()
    _refused(root, "universe", p1, "b02_old")


def test_concat_reads_only_its_own_pass(tmp_path):
    root, p1, p2, _ = _staged(tmp_path)
    for f in p2.rglob("*.csv"):
        f.write_text("garbage", encoding="utf-8")
    (p2 / "batch.txt").write_text("zzz\n", encoding="utf-8")
    before = _tree(p2)
    B.concat(root, "universe", p1)
    assert _tree(p2) == before
    import shutil
    shutil.rmtree(p2)
    (p1 / "universe.csv").unlink()
    (p1 / "universe_sources.csv").unlink()
    (p1 / "notes.md").unlink()
    B.concat(root, "universe", p1)
    assert not p2.exists()


# ---------------------------------------------------------------- concat (facts, Task 5; P2-R51)

def _fill_facts(batch_dir: Path, ex: str, g1=()):
    ids = [x for x in (batch_dir / "batch.txt").read_text(encoding="utf-8").split() if x]
    facts = [{"disease_id": d, "side": "human", "dimension": "4", "element": "", "value": "weekly", "quote": QUOTE,
              "source_id": HUMAN_SRC, "pdf_page": "1", "extractor": ex} for d in ids if d not in g1]
    ratings = [{"disease_id": d, "dimension": str(k), "rating": "not_applicable" if d in g1 else "not_determinable",
                "rationale": "", "extractor": ex} for d in ids for k in range(1, 11)]
    pd.DataFrame(facts, columns=TABLES["facts"]).to_csv(batch_dir / "facts.csv", index=False)
    pd.DataFrame(ratings, columns=TABLES["ratings"]).to_csv(batch_dir / "ratings.csv", index=False)
    pd.DataFrame([_urow(d, ex) for d in ids], columns=TABLES["universe"]).to_csv(batch_dir / "universe.csv",
                                                                                 index=False)
    pd.DataFrame(columns=TABLES["state_matrix"]).to_csv(batch_dir / "state_matrix.csv", index=False)
    pd.DataFrame(columns=UNIVERSE_SOURCES).to_csv(batch_dir / "universe_sources.csv", index=False)
    (batch_dir / "notes.md").write_text("none\n", encoding="utf-8")


def _facts_staged(tmp_path, g1=()):
    root = _root(tmp_path, ["a", "b", "c"])
    p1, p2 = _passes(root)
    B.split(root, "facts", ["a", "b", "c"], (p1, p2), max_ids=2)
    for p in (p1, p2):
        for b in sorted((p / "batches").iterdir()):
            _fill_facts(b, p.name, g1=g1)
    return root, p1, p2


def test_concat_facts_takes_only_facts_and_ratings(tmp_path):
    root, p1, _ = _facts_staged(tmp_path, g1=("c",))
    written = B.concat(root, "facts", p1)
    assert sorted(x.name for x in written) == ["facts.csv", "ratings.csv"]
    assert not (p1 / "universe.csv").exists() and not (p1 / "notes.md").exists()
    f = pd.read_csv(p1 / "facts.csv", dtype=str, keep_default_na=False)
    assert list(f["disease_id"]) == ["a", "b"]               # c is G1: no facts row (P2-R5)
    r = pd.read_csv(p1 / "ratings.csv", dtype=str, keep_default_na=False)
    assert list(r["disease_id"].unique()) == ["a", "b", "c"] and len(r) == 30


def test_concat_facts_against_batch_facts(tmp_path):
    root, p1, _ = _facts_staged(tmp_path)
    (p1 / "batch.txt").write_text("a\nb\nc\nd\ne\n", encoding="utf-8")  # a universe file: ignored for facts
    assert sorted(x.name for x in B.concat(root, "facts", p1)) == ["facts.csv", "ratings.csv"]
    (p1 / "facts.csv").unlink()
    (p1 / "ratings.csv").unlink()
    (p1 / "batch_facts.txt").write_text("a\nb\nc\nd\n", encoding="utf-8")
    _refused(root, "facts", p1, r"batch_facts\.txt.*\['d'\]")
    (p1 / "batch_facts.txt").unlink()
    _refused(root, "facts", p1, "batch_facts.txt")


def test_concat_facts_refuses_a_batch_that_fails_the_pass_check(tmp_path):
    root, p1, _ = _facts_staged(tmp_path)
    path = p1 / "batches" / "b02" / "facts.csv"
    path.write_text(path.read_text(encoding="utf-8").replace("lazy dog", "lazy cat"), encoding="utf-8")
    _refused(root, "facts", p1, r"b02.*quote")
    root, p1, _ = _facts_staged(tmp_path / "r")
    path = p1 / "batches" / "b01" / "ratings.csv"
    lines = path.read_text(encoding="utf-8").splitlines()
    path.write_text("\n".join(lines[:-1]) + "\n", encoding="utf-8")  # b has 9 ratings
    _refused(root, "facts", p1, r"b01")


def test_concat_facts_refuses_a_missing_ratings_file(tmp_path):
    root, p1, _ = _facts_staged(tmp_path)
    (p1 / "batches" / "b01" / "ratings.csv").unlink()
    _refused(root, "facts", p1, r"b01.*ratings\.csv")


# ---------------------------------------------------------------- CLI

def test_cli_split_and_concat(tmp_path, capsys):
    root = _root(tmp_path, ["a", "b", "c"])
    ids = _ids_file(tmp_path, ["c", "", "a", "b"])
    p1, p2 = _passes(root)
    assert CLI.main(["split", "--table", "universe", "--ids", str(ids), "--max-ids", "2"], root=root) == 0
    assert (p2 / "stageB_batches" / "b02" / "batch.txt").read_bytes() == b"c\n"
    for b in sorted((p1 / "stageB_batches").iterdir()):
        _fill_universe(b, "pass1")
    assert CLI.main(["concat", "--table", "universe", "--pass-dir", str(p1)], root=root) == 0
    assert (p1 / "universe.csv").exists()
    (p1 / "notes.md").write_text("changed\n", encoding="utf-8")
    assert CLI.main(["concat", "--table", "universe", "--pass-dir", str(p1)], root=root) == 1
    assert "REFUSED" in capsys.readouterr().out


def test_cli_split_with_explicit_pass_dirs(tmp_path):
    root = _root(tmp_path, ["a"])
    ids = _ids_file(tmp_path, ["a"])
    run = tmp_path / "elsewhere"
    assert CLI.main(["split", "--table", "facts", "--ids", str(ids), "--pass-dirs", str(run / "pass1"),
                     str(run / "pass2")], root=root) == 0
    assert (run / "pass2" / "batches" / "b01" / "batch.txt").read_bytes() == b"a\n"
    assert (run / "batches_facts.csv").exists()


# ---------------------------------------------------------------- P2-R65 whole-source citations

WHOLE = ["taylor_2001__pathogen_database_bold", "wahis_animal_reports__india_union_2015_2026",
         "taylor_2001__pathogen_database", "wahis_animal_reports__india_six_monthly_2016_2026",
         "idsp_outbreak_archive__weekly_outbreaks_index"]
OTHER = "woah_disease_pages__brucellosis"


def _real_rows_root(tmp_path):
    """A synthetic root holding the REAL register rows of the cited captures and the real source register."""
    df = _read_real_register()
    rows = df[df["capture_id"].isin(WHOLE + [OTHER])]
    assert sorted(rows["capture_id"]) == sorted(WHOLE + [OTHER])
    root = tmp_path / "r65"
    (root / "data").mkdir(parents=True)
    rows.to_csv(root / "data" / "reference_captures.csv", index=False)
    (root / "data" / "source_register.csv").write_bytes((REPO_ROOT / "data" / "source_register.csv").read_bytes())
    return root, rows


def _basis(disease, reference):
    return pd.DataFrame([{"disease_id": disease, "field": "zoonotic_ref", "value": "yes", "basis": "x",
                          "reference": reference, "note": ""}], columns=UNIVERSE_SOURCES)


def test_whole_source_list_is_explicit():
    assert WHOLE_SOURCE_CAPTURE_SOURCES == ("taylor_2001", "wahis_animal_reports", "idsp_outbreak_archive")


def test_rabies_may_cite_whole_source_captures(tmp_path):
    root, rows = _real_rows_root(tmp_path)
    assert set(rows.loc[rows["capture_id"].isin(WHOLE), "source_id"]) == set(WHOLE_SOURCE_CAPTURE_SOURCES)
    assert (rows["disease_id"] != "rabies").all()
    for cid in WHOLE:
        assert capture_reference_problems(_basis("rabies", f"{cid} p3"), root) == [], cid
    assert capture_reference_problems(_basis("rabies", " and ".join(WHOLE)), root) == []


def test_rabies_citing_another_diseases_woah_page_still_fails(tmp_path):
    root, _ = _real_rows_root(tmp_path)
    probs = capture_reference_problems(_basis("rabies", f"{OTHER} p1"), root)
    assert len(probs) == 1 and "brucellosis" in probs[0] and "rabies" in probs[0]
    probs = capture_reference_problems(_basis("rabies", f"{WHOLE[0]}; {OTHER}"), root)
    assert len(probs) == 1 and OTHER in probs[0]


def test_whole_source_captures_keep_the_other_checks(tmp_path):
    root, rows = _real_rows_root(tmp_path)
    caps = rows.copy()
    caps.loc[caps["capture_id"] == WHOLE[0], "status"] = "failed"
    caps.to_csv(root / "data" / "reference_captures.csv", index=False)
    assert any("failed" in p for p in capture_reference_problems(_basis("rabies", WHOLE[0]), root))
    assert any("no row" in p for p in capture_reference_problems(_basis("rabies", "taylor_2001__no_such"), root))


def test_the_list_is_by_source_not_by_disease_id(tmp_path):
    root, rows = _real_rows_root(tmp_path)
    fake = rows[rows["capture_id"] == OTHER].copy()
    fake["capture_id"], fake["disease_id"] = "woah_disease_pages__pathogen_database", "pathogen_database"
    pd.concat([rows, fake]).to_csv(root / "data" / "reference_captures.csv", index=False)
    probs = capture_reference_problems(_basis("rabies", "woah_disease_pages__pathogen_database"), root)
    assert len(probs) == 1 and "pathogen_database" in probs[0]
