"""Run-scoped paths (pilot | full), the full run's batch check, and the author release log (Phase 2 Task 1).

The released pilot keeps its Phase 1 paths. A full run writes only under data/extraction/full/, outputs/full/ and
data_local/author/full/, so it never touches a pilot file.

Release log (full run only; plan section 6, R60): data/extraction/full/author_release_log.csv, one line per event,
`table,event,file,sha256,utc_time`, appended, never rewritten. `file` is relative to the log's folder (no local
paths in the public log). Events: blind_written (02_compare_passes), blind_returned and disagreements_written
(02c_release_disagreements), disagreements_returned and recheck_returned (03_author_agreement; one line per
re-check cycle applied, ruling P2-R9), and recheck_written (03b --table universe: the universe re-check workbook
written, ruling P2-R80). A blinded author-vs-AI claim is made only
when blinding_documented() is true.
"""
from __future__ import annotations

import argparse
import csv
import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

RUNS = ("pilot", "full")
RELEASE_EVENTS = ("blind_written", "blind_returned", "disagreements_written", "disagreements_returned",
                  "recheck_returned", "recheck_written")
# Re-check workbooks of a full run, one per cycle (ruling P2-R9): cycle 1 keeps the Phase 1 name, cycle k >= 2 is
# recheck_author_check_<k>.xlsx; all in the run's author folder.
RECHECK_STEM = "recheck_author_check"
UNIVERSE_RECHECK_STEM = "recheck_universe"
RELEASE_COLS = ["table", "event", "file", "sha256", "utc_time"]
BATCH_FILE = "batch.txt"
# The pass-level batch file is table-specific (ruling P2-R88): the universe keeps `batch.txt` (all candidate ids);
# facts and ratings (the in-scope ids, Task 5) use `batch_facts.txt`, so both tables live in the same pass folders.
# A batch folder (batches/bNN, stageB_batches/bNN) always has its own `batch.txt`.
PASS_BATCH_FILES = {"universe": BATCH_FILE, "facts": "batch_facts.txt", "ratings": "batch_facts.txt"}
PENDING = "pending"
# The entry a blind unit needs for a documented blinded claim: the author typed the value into the file directly.
AUTHOR_DIRECT = "author_direct"


@dataclass(frozen=True)
class RunPaths:
    run: str
    run_dir: Path            # holds the pass folders and the adjudicated folder
    adjudicated_dir: Path
    compare_dir: Path
    outputs_dir: Path
    author_dir: Path
    release_log: Path | None

    def pass_dir(self, name: str) -> Path:
        return self.run_dir / name

    def recheck_book(self, cycle: int) -> Path:
        """The re-check workbook of `cycle` (1-based; P2-R9)."""
        return self.author_dir / (f"{RECHECK_STEM}.xlsx" if cycle == 1 else f"{RECHECK_STEM}_{cycle}.xlsx")

    def universe_recheck_book(self, cycle: int) -> Path:
        """The universe re-check workbook of `cycle` (1-based; P2-R80, same naming rule as P2-R9)."""
        return self.author_dir / (f"{UNIVERSE_RECHECK_STEM}.xlsx" if cycle == 1
                                  else f"{UNIVERSE_RECHECK_STEM}_{cycle}.xlsx")

    def universe_recheck_cycles(self) -> list[Path]:
        """The universe re-check workbooks written so far, cycle 1, 2, ... up to the first that does not exist."""
        out = []
        while self.universe_recheck_book(len(out) + 1).exists():
            out.append(self.universe_recheck_book(len(out) + 1))
        return out

    def recheck_cycles(self) -> list[Path]:
        """The re-check workbooks written so far, cycle 1, 2, ... up to the first one that does not exist."""
        out = []
        while self.recheck_book(len(out) + 1).exists():
            out.append(self.recheck_book(len(out) + 1))
        return out

    @property
    def pending_dir(self) -> Path:
        """Full run (P2-R6): provisional adjudicated tables held back by a raised flag, with their flags."""
        return self.adjudicated_dir / PENDING


def run_paths(root: Path, run: str) -> RunPaths:
    """Where a run reads and writes. Pilot: the Phase 1 paths; full: separate folders, never inside a pilot one."""
    root = Path(root)
    ext = root / "data" / "extraction"
    if run == "pilot":
        return RunPaths("pilot", ext / "pilot", ext / "pilot" / "adjudicated", ext, root / "outputs",
                        root / "data_local" / "author", None)
    if run == "full":
        return RunPaths("full", ext / "full", ext / "full" / "adjudicated", ext / "full", root / "outputs" / "full",
                        root / "data_local" / "author" / "full", ext / "full" / "author_release_log.csv")
    raise ValueError(f"unknown run {run!r} (one of {', '.join(RUNS)})")


def add_run_argument(ap: argparse.ArgumentParser, default: str | None = None) -> None:
    """`--run {pilot,full}`, with `--pilot` kept as an alias of `--run pilot`. Without a default one is required."""
    g = ap.add_mutually_exclusive_group(required=default is None)
    g.add_argument("--run", choices=RUNS, default=default)
    g.add_argument("--pilot", dest="run", action="store_const", const="pilot", help="alias of --run pilot")


def resolve_run(run: str | None, pilot: bool = False) -> str:
    """The run a runner's main() was called for (`pilot=True` is the Phase 1 keyword); SystemExit if none or both
    disagree."""
    if pilot and run not in (None, "pilot"):
        raise SystemExit(f"pilot=True contradicts run={run!r}")
    run = "pilot" if pilot else run
    if run not in RUNS:
        raise SystemExit(f"choose a run: --run pilot or --run full (got {run!r})")
    return run


# ---------------------------------------------------------------- full-run batch check

def pass_batch_file(table: str) -> str:
    """The pass-level batch file name of a table: universe -> batch.txt; facts and ratings -> batch_facts.txt."""
    try:
        return PASS_BATCH_FILES[table]
    except KeyError:
        raise ValueError(f"no pass-level batch file for table {table!r} (one of {', '.join(PASS_BATCH_FILES)})") \
            from None


def read_batch(pass_dir: Path, table: str = "universe") -> set[str]:
    """The disease_ids of a pass's batch (the table's pass-level file, `pass_batch_file(table)`: batch.txt for the
    universe and for any folder that is not a pass folder, batch_facts.txt for facts and ratings; one id per line,
    written by the controller)."""
    path = Path(pass_dir) / pass_batch_file(table)
    if not path.exists():
        raise SystemExit(f"missing {path}: a full run compares a pass only against its batch (one disease_id per "
                         "line, written by the controller)")
    return {x.strip() for x in path.read_text(encoding="utf-8").splitlines() if x.strip()}


def batch_problems(batch: set[str], ids, name: str) -> list[str]:
    """A pass whose diseases differ from its batch: the missing and the extra disease_ids (never the intersection)."""
    have = set(ids)
    missing, extra = sorted(batch - have), sorted(have - batch)
    if not (missing or extra):
        return []
    return [f"{name}: missing from the pass {missing}; not in the batch {extra}"]


def run_batch(paths: RunPaths, table: str = "universe") -> set[str]:
    """The run's batch for `table`: pass1's and pass2's pass-level batch file (`pass_batch_file(table)`) must list
    the same disease_ids (fix round 1), else SystemExit naming the ids found in one file only."""
    b1, b2 = read_batch(paths.pass_dir("pass1"), table), read_batch(paths.pass_dir("pass2"), table)
    if b1 != b2:
        raise SystemExit(f"the two {pass_batch_file(table)} files differ: only in pass1 {sorted(b1 - b2)}; only in pass2 "
                         f"{sorted(b2 - b1)}; both passes must be given the same batch")
    return b1


# Manual 5, G1: a disease listed on neither Indian side has dimensions 1-9 `not_applicable` (D10 exempt, R30).
G1_DIMENSIONS = tuple(str(d) for d in range(1, 10))


def facts_batch_problems(batch: set[str], ids, ratings, name: str) -> list[str]:
    """The facts batch rule (ruling P2-R5): an id not in the batch is always fatal; a batch disease with NO facts row
    is allowed only when the same pass rates it G1-consistently (dimensions 1-9 all `not_applicable`; manual 2.3
    "absent: no facts row is written" and G1), otherwise fatal naming the id. `ratings` is the pass's ratings table
    (None if it has none)."""
    have = set(ids)
    out = []
    extra = sorted(have - batch)
    if extra:
        out.append(f"{name}: not in the batch {extra}")
    for d in sorted(batch - have):
        if ratings is None:
            out.append(f"{name}: {d} has no facts rows and the pass has no ratings.csv to show it is G1 "
                       "(dimensions 1-9 not_applicable)")
            continue
        got = {str(r["dimension"]): str(r["rating"]) for _, r in ratings[ratings["disease_id"] == d].iterrows()}
        bad = [dim for dim in G1_DIMENSIONS if got.get(dim) != "not_applicable"]
        if bad:
            out.append(f"{name}: {d} has no facts rows but is not rated G1 (dimensions 1-9 not_applicable); "
                       f"dimension(s) {bad} are {[got.get(dim, 'missing') for dim in bad]}")
    return out


# ---------------------------------------------------------------- release log

def _sha256(path: Path) -> str:
    from zrh.sources import sha256_file  # local import: zrh.sources pulls in requests
    return sha256_file(path)


def log_release(log: Path, table: str, event: str, path: Path) -> None:
    """Append one release event with the sha256 of `path` as it is now (the file must exist)."""
    if event not in RELEASE_EVENTS:
        raise ValueError(f"unknown release event {event!r} (one of {', '.join(RELEASE_EVENTS)})")
    log, path = Path(log), Path(path)
    rel = Path(os.path.relpath(path.resolve(), log.parent.resolve())).as_posix()
    row = {"table": table, "event": event, "file": rel, "sha256": _sha256(path),
           "utc_time": datetime.now(timezone.utc).isoformat(timespec="microseconds")}
    log.parent.mkdir(parents=True, exist_ok=True)
    new = not log.exists()
    with open(log, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=RELEASE_COLS)
        if new:
            w.writeheader()
        w.writerow(row)


def release_events(log: Path, table: str) -> list[dict]:
    """The logged events of one table, in log order ([] when there is no log)."""
    log = Path(log)
    if not log.exists():
        return []
    with open(log, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    return [r for r in rows if r["table"] == table]


def logged_file(log: Path, event: dict) -> Path:
    return (Path(log).parent / event["file"]).resolve()


def blinding_documented(log: Path, table: str) -> bool:
    """True only if the log shows the blind file returned before the disagreement file was created, and the blind
    file now is the one returned (same sha256) with every `decision_entry` = author_direct.

    Order: at least one blind_written, then a blind_returned of the same file, then disagreements_written; no
    blind_written after the return and no disagreements_written before it.
    """
    from zrh.workbook import read_blind_entries  # local import: zrh.workbook does not depend on this module
    ev = release_events(log, table)
    kinds = [e["event"] for e in ev]
    if "disagreements_written" not in kinds:
        return False
    first_dw = kinds.index("disagreements_written")
    returned = [i for i, k in enumerate(kinds[:first_dw]) if k == "blind_returned"]
    written = [i for i, k in enumerate(kinds) if k == "blind_written"]
    if not returned or not written or max(written) > returned[-1]:
        return False
    ret = ev[returned[-1]]
    if ret["file"] != ev[max(written)]["file"]:
        return False
    blind = logged_file(log, ret)
    if not blind.exists() or _sha256(blind) != ret["sha256"]:
        return False
    entries = read_blind_entries(blind)
    return len(entries) > 0 and all(e == AUTHOR_DIRECT for e in entries)
