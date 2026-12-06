"""Capture the pre-registered PubMed record set of each disease for the endemicity legs of manual 9.4 (Task 4d;
ruling P2-R48; deviation addendum ADD-3). Design and formats: zrh.literature.

Run from the repository root:
  python -I src/04d_capture_literature.py [--ids <file>] [--exclude <file>] [--write-queries | --dry-run]

--ids <file>      disease_ids to capture, one per line (default: the full run's batch, data/extraction/full/pass1 and
                  pass2 batch.txt, which must agree; zrh.runs)
--exclude <file>  disease_ids to leave out, one per line (the controller's `no_target` ids)
--write-queries   add a default-terms row to data/literature_queries.csv for each id that has none (an existing row
                  is never changed), then stop; the controller edits the terms and commits the file before any search
--dry-run         syntax check of the STORED rows (ruling P2-R53): per id, PubMed's whole-window count and the 11
                  per-year counts (ruling P2-R55), with the query translation, warnings and errors (esearch only,
                  retmax 0; no record is read); refuses an id with no stored row or a row off the template; exit 1 if
                  PubMed drops a term in any search; writes nothing

A capture run needs a query row for every id, each `query` equal to the template applied to its `terms`, and (in a
git checkout) data/literature_queries.csv committed with no uncommitted change. A `captured` row is never searched
again; a `failed` one is retried. Rows go to data/reference_captures.csv after every disease (zrh.capture columns;
other rows kept as they are); do not run this while src/04_capture_reference.py is writing that file. E-utilities
requests carry tool=zrh_study12 and no e-mail address or other personal detail, at most 3 a second across all
diseases. Each disease is searched by publication year 2016-2026, at most 100 records a year (ruling P2-R55;
zrh.literature). A capture any of whose searches or fetches fails, whose efetch falls short, or whose terms PubMed
drops is `failed` and is retried on the next run.
"""
import argparse
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh import capture as C  # noqa: E402
from zrh import literature as L  # noqa: E402
from zrh.runs import run_batch, run_paths  # noqa: E402


def _read_ids(path: str) -> list[str]:
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    return list(dict.fromkeys(x.strip() for x in lines if x.strip()))


def queries_committed(root: Path) -> bool:
    """True when data/literature_queries.csv is tracked by git with no uncommitted change; outside a git checkout
    (for example the archived code) True, as there is nothing to compare against."""
    rel = L.QUERIES_CSV.as_posix()
    try:
        inside = subprocess.run(["git", "-C", str(root), "rev-parse", "--is-inside-work-tree"], capture_output=True,
                                text=True)
        if inside.returncode != 0:
            return True
        tracked = subprocess.run(["git", "-C", str(root), "ls-files", "--error-unmatch", rel], capture_output=True)
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain", "--", rel], capture_output=True,
                               text=True)
    except FileNotFoundError:
        return True
    return tracked.returncode == 0 and dirty.stdout.strip() == ""


def parse_args(argv=None):
    ap = argparse.ArgumentParser(description="Pre-registered PubMed capture per disease (manual 9.4; ADD-3).")
    ap.add_argument("--ids", help="file of disease_ids, one per line (default: the full run's batch)")
    ap.add_argument("--exclude", help="file of disease_ids to leave out (the no_target ids)")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--write-queries", action="store_true", help="create missing query rows, then stop")
    mode.add_argument("--dry-run", action="store_true", help="print per-year counts only; write nothing")
    return ap.parse_args(argv)


def _fail(msg: str) -> int:
    print(f"ERROR: {msg}", file=sys.stderr)
    return 1


def main(argv=None, root: Path = REPO_ROOT, fetcher=None, throttle=None, today=None, committed=None) -> int:
    args = parse_args(argv)
    root = Path(root)
    register = pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False)
    if L.SOURCE_ID not in set(register["source_id"]):
        return _fail(f"{L.SOURCE_ID} is not in data/source_register.csv; register it first")
    synonyms = pd.read_csv(root / "data" / "disease_synonyms.csv", dtype=str, keep_default_na=False)
    ids = _read_ids(args.ids) if args.ids else sorted(run_batch(run_paths(root, "full")))
    if args.exclude:
        drop = set(_read_ids(args.exclude))
        ids = [d for d in ids if d not in drop]
    unknown = [d for d in ids if d not in set(synonyms["disease_id"])]
    if unknown:
        return _fail(f"disease_id(s) not in data/disease_synonyms.csv: {unknown}")
    try:
        queries = L.read_queries(root)
    except ValueError as e:
        return _fail(str(e))

    if args.write_queries:
        added = L.write_queries(root, ids, synonyms)
        print(f"{len(added)} query row(s) added to {L.QUERIES_CSV.as_posix()} ({len(ids) - len(added)} already "
              "there, unchanged); edit the terms if needed and commit the file before any search")
        return 0

    by_id = {r["disease_id"]: r for r in queries.to_dict("records")}
    fetch = fetcher or L.http_get
    throttle = throttle or L.Throttle()
    missing = [d for d in ids if d not in by_id]
    if args.dry_run:  # the stored rows only (ruling P2-R53; review M5): nothing is built, nothing is written
        if missing:
            return _fail(f"no stored query row in {L.QUERIES_CSV.as_posix()} for {missing}; run --write-queries "
                         "first (the dry run checks the stored terms only)")
        problems = L.query_problems(queries[queries["disease_id"].isin(ids)])
        if problems:
            return _fail("\n".join(problems))
        bad = 0
        for d in ids:
            terms, query = by_id[d]["terms"], by_id[d]["query"]
            try:
                window, years, _ = L.count_searches(terms, fetch, throttle, 0)
            except Exception as exc:
                bad += 1
                print(f"{d}: FAILED {type(exc).__name__}: {exc}\n  query: {query}")
                continue
            per_year = "; ".join(f"{y}: {years[y]['count']}" for y in L.YEARS)
            print(f"{d}: count {window['count']}\n  query: {query}\n  per-year counts: {per_year}\n"
                  f"  query translation: {window['translation']}\n"
                  f"  warnings: {' | '.join(window['warnings']) or 'none'}\n"
                  f"  errors: {' | '.join(window['errors']) or 'none'}")
            for y in L.YEARS:
                es = years[y]
                print(f"  {y}: count {es['count']} | query translation: {es['translation']} | warnings: "
                      f"{' | '.join(es['warnings']) or 'none'} | errors: {' | '.join(es['errors']) or 'none'}")
            dropped = L.dropped_terms(window, years)
            if dropped:
                bad += 1
                print(f"  TERM DROPPED: {' | '.join(dropped)} (edit the terms before committing)")
        print(f"dry run: {len(ids)} id(s), {bad} with a dropped term or a failed search; nothing written")
        return 1 if bad else 0

    if missing:
        return _fail(f"no query row for {missing}; run --write-queries, check the terms and commit "
                     f"{L.QUERIES_CSV.as_posix()} first")
    problems = L.query_problems(queries[queries["disease_id"].isin(ids)])
    if problems:
        return _fail("\n".join(problems))
    if not (committed or queries_committed)(root):
        return _fail(f"{L.QUERIES_CSV.as_posix()} has uncommitted changes or is not tracked; commit it before any "
                     "search (pre-registration, ADD-3)")

    captures_path = root / C.CAPTURES_CSV
    captures = C.read_captures(root)
    status = dict(zip(captures["capture_id"], captures["status"]))
    rows = []
    for d in ids:
        cid = C.capture_id(L.SOURCE_ID, d)
        if status.get(cid) == "captured":
            continue
        rows.append(L.capture_disease(d, by_id[d]["terms"], root, fetcher=fetch, throttle=throttle, today=today))
        captures = L.merge_rows(captures, rows[-1:])
        captures_path.parent.mkdir(parents=True, exist_ok=True)
        captures.to_csv(captures_path, index=False)
        print(f"{d}: {rows[-1]['status']} ({rows[-1]['note']})")
    mine = captures[captures["source_id"] == L.SOURCE_ID]
    problems = C.validate_captures(mine, register, root)
    for msg in problems:
        print("PROBLEM:", msg, file=sys.stderr)
    counts = mine[mine["disease_id"].isin(ids)]["status"].value_counts()
    print(f"{L.SOURCE_ID}: " + "; ".join(f"{s}: {int(counts.get(s, 0))}" for s in sorted(C.STATUSES))
          + f"; {len(rows)} searched in this run")
    return 1 if problems or any(r["status"] != "captured" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
