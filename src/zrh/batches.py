"""Batch split and concatenation of the blind passes (Task 4g; rulings P2-R64, P2-R51; addendum ADD-5).

Stage B (P2-R64) is run in batch subfolders, `<pass>/stageB_batches/bNN/`, one fresh dispatch per batch with the
unchanged docs/UNIVERSE_STAGE_B_PROMPT.md; Task 5 runs in `<pass>/batches/bNN/` (plan Task 5 step 1). `split` writes
the same `batch.txt` into each batch folder of BOTH passes, the pass's batch file (all ids; batch.txt for the universe, batch_facts.txt for facts) and the plan file
`<run dir>/batches_<table>.csv` (`batch,disease_id,literature_records`). `concat` joins ONE pass's batch outputs into
that pass's folder: stage B's universe.csv and universe_sources.csv, and notes.md under a `## Batch bNN` header each;
Task 5's facts.csv and ratings.csv only (P2-R51: the batch folders' universe, State and notes files stay where they
are and are not compared).

Batching rule (P2-R64, deterministic): ids in alphabetical order, greedy, at most `max_ids` (10) diseases and at most
`max_records` (1,500) captured literature records per batch; a new batch starts when adding the next id would exceed
either cap; an id over `max_records` on its own is a batch of its own; an id with no literature capture counts 0.

A disease's literature records are the records its capture holds (after the 100-a-year cap of ruling P2-R55), not
PubMed's hit count. zrh.literature.capture_disease records that number in the capture's register note only (`...; <n>
records in <p> text page(s) of 25; ...`; the page-1 header carries the hit counts, not <n>), so it is read from the
note and checked against the note's own per-year counts (n = sum of min(count, 100); a captured row always has it,
because a short fetch fails the capture).

Refusals are SystemExit naming the problem; nothing is written unless every check passes, and no existing file is
ever overwritten with different content. Pass isolation: `concat` for one pass reads only that pass's folder (and the
repository's data files its checks need), never the other pass's.
"""
from __future__ import annotations

import csv
import io
import re
from pathlib import Path

import pandas as pd

from zrh.capture import LITERATURE_SOURCES, read_captures
from zrh.passcheck import check_pass, check_universe_stage
from zrh.runs import BATCH_FILE, batch_problems, facts_batch_problems, pass_batch_file

MAX_IDS = 10
MAX_RECORDS = 1500
YEAR_CAP = 100  # zrh.literature.YEAR_CAP (ruling P2-R55); not imported, to keep requests out of this module
LIT_SOURCE = LITERATURE_SOURCES[0]
QUERIES_CSV = Path("data") / "literature_queries.csv"
PLAN_COLUMNS = ["batch", "disease_id", "literature_records"]
PASS_NAMES = ("pass1", "pass2")
# Per table: the batch subfolder, the files a batch must hold, the files concatenated into the pass folder.
BATCH_ROOTS = {"universe": "stageB_batches", "facts": "batches"}
REQUIRED = {"universe": ("universe.csv", "universe_sources.csv", "notes.md"), "facts": ("facts.csv", "ratings.csv")}
CONCAT_CSV = {"universe": ("universe.csv", "universe_sources.csv"), "facts": ("facts.csv", "ratings.csv")}
NOTES = "notes.md"
# The pass self-check each batch must pass before it is concatenated (02b --stage universe; 02b), called directly.
BATCH_CHECKS = {"universe": check_universe_stage, "facts": check_pass}
_BATCH_DIR = re.compile(r"^b\d+$")
_RECORDS = re.compile(r"; (\d+) records in (\d+) text page\(s\) of \d+")
_YEARS = re.compile(r"per-year counts ((?:\d{4}: \d+(?:; )?)+)")


# ---------------------------------------------------------------- planner

def plan_batches(ids, records: dict[str, int], max_ids: int = MAX_IDS,
                 max_records: int = MAX_RECORDS) -> list[list[str]]:
    """The P2-R64 rule: ids sorted, greedy in that order; a new batch starts when adding the next id would exceed
    `max_ids` ids or `max_records` records (reaching a cap exactly is allowed); an id whose own count exceeds
    `max_records` is alone in its batch; an id absent from `records` counts 0."""
    ids = [str(x) for x in ids]
    if len(set(ids)) != len(ids):
        raise ValueError(f"repeated ids: {sorted({x for x in ids if ids.count(x) > 1})}")
    if max_ids < 1 or max_records < 0:
        raise ValueError(f"caps must be max_ids >= 1 and max_records >= 0 (got {max_ids}, {max_records})")
    bad = {k: v for k, v in records.items() if not isinstance(v, int) or v < 0}
    if bad:
        raise ValueError(f"record counts must be non-negative integers: {bad}")
    out: list[list[str]] = []
    cur: list[str] = []
    total = 0
    for d in sorted(ids):
        n = records.get(d, 0)
        if n > max_records:
            if cur:
                out.append(cur)
            out.append([d])
            cur, total = [], 0
            continue
        if cur and (len(cur) + 1 > max_ids or total + n > max_records):
            out.append(cur)
            cur, total = [], 0
        cur.append(d)
        total += n
    if cur:
        out.append(cur)
    return out


def batch_names(n: int) -> list[str]:
    """b01, b02, ... (three digits from 100 batches on, so the names sort in batch order)."""
    width = max(2, len(str(n)))
    return [f"b{i:0{width}d}" for i in range(1, n + 1)]


# ---------------------------------------------------------------- literature record counts

def records_from_note(note: str, capture_id: str = "") -> int:
    """The number of records a literature capture holds, from its register note (zrh.literature.capture_disease),
    checked against the note's per-year counts. SystemExit when the note does not say it or disagrees."""
    m = _RECORDS.search(str(note))
    if not m:
        raise SystemExit(f"{capture_id}: the register note does not record '<n> records in <p> text page(s)'; "
                         "the number of captured records cannot be read")
    n = int(m.group(1))
    y = _YEARS.search(str(note))
    if y:
        counts = [int(c) for c in re.findall(r"\d{4}: (\d+)", y.group(1))]
        expected = sum(min(c, YEAR_CAP) for c in counts)
        if expected != n:
            raise SystemExit(f"{capture_id}: the note records {n} records but its per-year counts give {expected} "
                             f"(at most {YEAR_CAP} a year)")
    return n


def _queried_ids(root: Path) -> set[str]:
    path = Path(root) / QUERIES_CSV
    if not path.exists():
        return set()
    return set(pd.read_csv(path, dtype=str, keep_default_na=False)["disease_id"])


def literature_record_counts(root: Path, ids=None) -> dict[str, int]:
    """{disease_id: records captured} for every literature capture (source pubmed_india_2016_2026), restricted to
    `ids` when given. SystemExit when a listed id's literature capture is not `captured`, or when an id that has a
    literature query (data/literature_queries.csv) has no capture row yet. An id with no query has no literature
    capture by design (the 36 no-target ids) and is simply absent from the result."""
    caps = read_captures(root)
    lit = caps[caps["source_id"] == LIT_SOURCE]
    want = None if ids is None else {str(x) for x in ids}
    if want is not None:
        lit = lit[lit["disease_id"].isin(want)]
    repeated = sorted(lit["disease_id"][lit["disease_id"].duplicated()])
    if repeated:
        raise SystemExit(f"literature captures: more than one row for {repeated}")
    bad = [f"{r['disease_id']} ({r['status']})" for _, r in lit.iterrows() if r["status"] != "captured"]
    if bad:
        raise SystemExit(f"literature capture not 'captured' for: {', '.join(sorted(bad))}; re-run "
                         "src/04d_capture_literature.py before splitting")
    queried = _queried_ids(root) if want is None else _queried_ids(root) & want
    missing = sorted(queried - set(lit["disease_id"]))
    if missing:
        raise SystemExit(f"{missing}: queried in {QUERIES_CSV.as_posix()} but the literature capture has no row "
                         f"for these {len(missing)} id(s); the capture has not finished")
    return {r["disease_id"]: records_from_note(r["note"], r["capture_id"]) for _, r in lit.iterrows()}


# ---------------------------------------------------------------- split

def _ids_text(ids) -> str:
    return "".join(f"{d}\n" for d in ids)


def _plan_csv(plan: list[list[str]], names: list[str], records: dict[str, int]) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(PLAN_COLUMNS)
    for name, batch in zip(names, plan):
        for d in batch:
            w.writerow([name, d, records.get(d, 0)])
    return buf.getvalue()


def _check_target(path: Path, data: bytes, what: str) -> list[str]:
    if path.exists() and (not path.is_file() or path.read_bytes() != data):
        return [f"{path}: already exists with different content ({what}); never overwritten"]
    return []


def split(root: Path, table: str, ids, pass_dirs, max_ids: int = MAX_IDS,
          max_records: int = MAX_RECORDS) -> list[list[str]]:
    """Plan the batches of `ids` (plan_batches with the literature record counts) and write, for BOTH passes, each
    batch's `batch.txt` into `<pass>/<stageB_batches|batches>/bNN/` and the pass's table-specific batch file (all
    ids; zrh.runs.pass_batch_file: batch.txt for the universe, batch_facts.txt for facts; P2-R88), plus the plan
    file `<run dir>/batches_<table>.csv`. Refuses (nothing written) if a batch folder holds any file other than
    an identical batch.txt, a batch folder outside the plan exists, or the pass batch file or the plan file differs.
    Returns the plan."""
    if table not in BATCH_ROOTS:
        raise SystemExit(f"unknown table {table!r} (one of {', '.join(BATCH_ROOTS)})")
    ids = [str(x).strip() for x in ids if str(x).strip()]
    if len(set(ids)) != len(ids):
        raise SystemExit(f"repeated ids in the id list: {sorted({x for x in ids if ids.count(x) > 1})}")
    p1, p2 = (Path(p) for p in pass_dirs)
    if (p1.name, p2.name) != PASS_NAMES:
        raise SystemExit(f"--pass-dirs must name the pass1 and the pass2 folder, in that order (got {p1.name}, "
                         f"{p2.name})")
    if p1.resolve().parent != p2.resolve().parent:
        raise SystemExit("the two pass folders must sit in the same run folder")
    records = literature_record_counts(root, ids)
    try:
        plan = plan_batches(ids, records, max_ids, max_records)
    except ValueError as exc:
        raise SystemExit(str(exc)) from exc
    names = batch_names(len(plan))
    writes: list[tuple[Path, bytes]] = []
    problems: list[str] = []
    for p in (p1, p2):
        broot = p / BATCH_ROOTS[table]
        if broot.exists():
            stray = sorted(e.name for e in broot.iterdir() if e.name not in names)
            if stray:
                problems.append(f"{broot}: holds {stray}, which the plan does not have")
        for name, batch in zip(names, plan):
            folder = broot / name
            data = _ids_text(batch).encode("utf-8")
            if folder.exists():
                other = sorted(e.name for e in folder.iterdir() if e.name != BATCH_FILE)
                if other:
                    problems.append(f"{folder}: already holds {other}; a batch folder with pass output is never "
                                    "re-split")
            problems.extend(_check_target(folder / BATCH_FILE, data, "batch.txt"))
            writes.append((folder / BATCH_FILE, data))
        data = _ids_text(sorted(ids)).encode("utf-8")
        pass_file = pass_batch_file(table)
        problems.extend(_check_target(p / pass_file, data, f"the pass's {pass_file}"))
        writes.append((p / pass_file, data))
    plan_path = p1.resolve().parent / f"batches_{table}.csv"
    data = _plan_csv(plan, names, records).encode("utf-8")
    problems.extend(_check_target(plan_path, data, "the batch plan"))
    writes.append((plan_path, data))
    if problems:
        raise SystemExit("split refused (nothing written):\n" + "\n".join(problems))
    for path, data in writes:
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    return plan


# ---------------------------------------------------------------- concat

def _read_ids(path: Path) -> list[str]:
    return [x.strip() for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]


def _read_csv_rows(path: Path) -> tuple[list[str] | None, list[list[str]]]:
    with open(path, newline="", encoding="utf-8-sig") as fh:
        rows = list(csv.reader(fh))
    return (rows[0], rows[1:]) if rows else (None, [])


def _csv_bytes(header: list[str], rows: list[list[str]]) -> bytes:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def _notes_bytes(parts: list[tuple[str, str]]) -> bytes:
    blocks = []
    for name, text in parts:
        body = text.replace("\r\n", "\n").replace("\r", "\n").strip("\n").rstrip()
        blocks.append(f"## Batch {name}\n\n{body}\n" if body else f"## Batch {name}\n")
    return "\n".join(blocks).encode("utf-8")


def _batch_dirs(broot: Path) -> tuple[list[Path], list[str]]:
    if not broot.is_dir():
        return [], [f"{broot}: no batch folder"]
    entries = sorted(broot.iterdir(), key=lambda e: e.name)
    stray = [e.name for e in entries if not (e.is_dir() and _BATCH_DIR.match(e.name))]
    dirs = sorted((e for e in entries if e.is_dir() and _BATCH_DIR.match(e.name)), key=lambda e: int(e.name[1:]))
    problems = [f"{broot}: holds {stray}, which is not a batch folder bNN"] if stray else []
    if not dirs:
        problems.append(f"{broot}: no batch folder bNN")
    return dirs, problems


def concat(root: Path, table: str, pass_dir: Path) -> list[Path]:
    """Concatenate one pass's batch outputs into the pass folder (stage B: universe.csv, universe_sources.csv,
    notes.md; Task 5: facts.csv and ratings.csv only). Refuses, writing nothing, when a batch lacks a required file
    or its batch.txt, fails its pass check (zrh.passcheck.check_universe_stage / check_pass, as 02b runs them) or its
    batch rule, holds rows of a disease outside its batch.txt or of another extractor than the pass, when two
    batches hold the same disease_id, when the union of the batch ids differs from the pass's batch file (batch.txt for the universe, batch_facts.txt
    for facts), when a
    file's header differs between batches, or when a target exists with different content. Rows go in batch order,
    then file order; same inputs give the same bytes (UTF-8, LF, minimal quoting). Returns the files written (an
    identical existing target is left as it is)."""
    if table not in BATCH_ROOTS:
        raise SystemExit(f"unknown table {table!r} (one of {', '.join(BATCH_ROOTS)})")
    root, pass_dir = Path(root), Path(pass_dir)
    if pass_dir.name not in PASS_NAMES:
        raise SystemExit(f"{pass_dir}: the pass folder must be pass1 or pass2")
    ex = pass_dir.name
    problems: list[str] = []
    pass_file = pass_batch_file(table)
    if not (pass_dir / pass_file).exists():
        raise SystemExit(f"concat refused: {pass_dir / pass_file} is missing (split writes it)")
    pass_ids = set(_read_ids(pass_dir / pass_file))
    dirs, problems = _batch_dirs(pass_dir / BATCH_ROOTS[table])
    if not dirs:
        raise SystemExit("concat refused (nothing written):\n" + "\n".join(problems))
    owner: dict[str, str] = {}
    batch_ids: dict[str, set[str]] = {}
    for b in dirs:
        missing = [f for f in (BATCH_FILE,) + REQUIRED[table] if not (b / f).is_file()]
        if missing:
            problems.append(f"{b.name}: missing {missing}")
            continue
        ids = _read_ids(b / BATCH_FILE)
        batch_ids[b.name] = set(ids)
        for d in ids:
            if d in owner:
                problems.append(f"{b.name}: {d} is also in batch {owner[d]} (a disease in more than one batch)")
            else:
                owner[d] = b.name
        problems.extend(f"{b.name}: {p}" for p in BATCH_CHECKS[table](b, root))
        if table == "facts":
            facts = pd.read_csv(b / "facts.csv", dtype=str, keep_default_na=False)
            ratings = pd.read_csv(b / "ratings.csv", dtype=str, keep_default_na=False)
            if "disease_id" in facts.columns and "disease_id" in ratings.columns:
                problems.extend(f"{b.name}: {p}" for p in
                                facts_batch_problems(set(ids), facts["disease_id"], ratings, "facts.csv"))
                problems.extend(f"{b.name}: {p}" for p in batch_problems(set(ids), ratings["disease_id"],
                                                                         "ratings.csv"))
    if not problems and set(owner) != pass_ids:
        problems.append(f"the batches' ids differ from {pass_dir / pass_file}: in {pass_file} only "
                        f"{sorted(pass_ids - set(owner))}; in the batches only {sorted(set(owner) - pass_ids)}")
    outputs: list[tuple[Path, bytes]] = []
    if not problems:
        for name in CONCAT_CSV[table]:
            header, rows = None, []
            for b in dirs:
                h, r = _read_csv_rows(b / name)
                if h is None:
                    problems.append(f"{b.name}: {name} is empty (no header)")
                    continue
                if header is None:
                    header = h
                elif h != header:
                    problems.append(f"{b.name}: {name} header {h} differs from {dirs[0].name}'s {header}")
                    continue
                col = {c: i for i, c in enumerate(h)}
                for k, row in enumerate(r, start=2):
                    if "disease_id" in col and len(row) > col["disease_id"] \
                            and row[col["disease_id"]] not in batch_ids[b.name]:
                        problems.append(f"{b.name}: {name} line {k} is for {row[col['disease_id']]}, which is not "
                                        "in this batch's batch.txt")
                    if "extractor" in col and len(row) > col["extractor"] and row[col["extractor"]] != ex:
                        problems.append(f"{b.name}: {name} line {k} has extractor {row[col['extractor']]!r}; this "
                                        f"is {ex}'s folder")
                rows.extend(r)
            if header is not None:
                outputs.append((pass_dir / name, _csv_bytes(header, rows)))
        if table == "universe":
            parts = [(b.name, (b / NOTES).read_bytes().decode("utf-8")) for b in dirs]
            outputs.append((pass_dir / NOTES, _notes_bytes(parts)))
    for path, data in outputs:
        problems.extend(_check_target(path, data, f"the concatenated {path.name}"))
    if problems:
        raise SystemExit("concat refused (nothing written):\n" + "\n".join(problems))
    written = []
    for path, data in outputs:
        if not path.exists():
            path.write_bytes(data)
            written.append(path)
    return written
