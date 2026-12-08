"""Write the author re-check workbook for six adjudicated pilot ratings (ruling R67 (e); author decision, 6 Dec 2026).

Run: python -I src/03b_recheck_workbook.py [--run {pilot,full}]   (default and `--pilot`: the pilot; ruling P2-R1)

Full run (ruling P2-R6): no hard-coded list. The rows come from the flags that 03_author_agreement.py --run full
held back in data/extraction/full/adjudicated/pending/<table>_flags.json, read with the pending (else final)
adjudicated tables: sheet `recheck` has every I7 rating and every rating resting on a flagged fact; sheet
`recheck_facts` has every facts row flagged by I3 (governing source) or I5 (OCR-only quote), for `keep` or
`element_not_supported`. Re-check cycles (ruling P2-R9): cycle 1 is
data_local/author/full/recheck_author_check.xlsx, cycle k >= 2 recheck_author_check_<k>.xlsx. 03b first applies
every returned cycle (03_author_agreement.py --run full --recheck; a cycle still blank refuses, naming it), then
writes the next cycle only from the flags still pending, through the same writer and guards, or nothing when none is
pending; it never rewrites or edits an existing workbook. The list below is the pilot's only.

Universe re-check (Hold C2, ruling P2-R80): `--run full --table universe` writes data_local/author/full/
recheck_universe.xlsx (cycle k >= 2: recheck_universe_<k>.xlsx) from the controller's committed flag list
data/extraction/full/adjudicated/universe_recheck_flags.csv (read only; disease_id, column, flag, rule, evidence):
sheet `recheck_universe`, one row per flagged cell with its adjudicated value, author cells blank, written through
zrh.xlsafe, once (never overwritten), logged `recheck_written` with its sha256. It refuses, writing nothing, on a flag
naming an unknown disease_id, a column that is not a universe re-check column (the compared columns and
`exclusion_reason`) or a repeated cell. 03_author_agreement.py --run full --table universe --recheck applies the
returned cycles; cycle k >= 2 asks for (a) every flag row whose (disease_id, column) no earlier cycle workbook holds
(ruling P2-R85: rows the controller appended later reach the author even when the final table exists), then (b) the
`in_scope` / `exclusion_reason` cells the final-table gate still holds; nothing, and no workbook, when both are empty.

Reads the adjudicated pilot tables (data/extraction/pilot/adjudicated/facts.csv, ratings.csv) and the two ratings
passes, and writes a NEW workbook data_local/author/recheck_author_check.xlsx (sheet `recheck`, author cells
blank). It is written once: an existing file is never overwritten (zrh.workbook.write_recheck_workbook; R17, R59).
The three author check workbooks are not opened. No pilot pass or adjudicated value is changed; the author's
re-check entries are read back with zrh.workbook.read_recheck_workbook.

The six ratings:
- scrub_typhus D6 and rabies D8: their agreed rationales do not state the adjudicated facts (final review I7);
- rabies D5, D6, D7, D9: they rest on animal-side facts from napre_2021, accepted at rank 3 on the animal side by
  the author's ruling on final review I3 (a) (DEV-8), so each is re-checked at that rank.
"""
import argparse
import importlib.util
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.adjudication import rating_fact_mismatches  # noqa: E402
from zrh.runs import add_run_argument, log_release, run_paths  # noqa: E402
from zrh.schema import NOT_CLASSIFIED  # noqa: E402
from zrh.workbook import (UNIVERSE_FLAG_COLS, recheck_fact_rows, recheck_rows, universe_flag_problems,  # noqa: E402
                          universe_recheck_rows, write_recheck_workbook, write_universe_recheck_workbook)

I7_ITEMS = (("scrub_typhus", "6"), ("rabies", "8"))
NAPRE_ITEMS = (("rabies", "5"), ("rabies", "6"), ("rabies", "7"), ("rabies", "9"))
JOINT_SOURCE = "napre_2021"
OUT = Path("data_local") / "author" / "recheck_author_check.xlsx"


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def reasons(facts: pd.DataFrame, ratings: pd.DataFrame) -> list[tuple[str, str, str]]:
    """(disease_id, dimension, reason) for the six ratings, in the order of the author's decision."""
    mism = rating_fact_mismatches(facts, ratings)
    out = []
    for d, dim in I7_ITEMS:
        found = [f"{m['side']} {m['kind']} {m['detail']}" for m in mism
                 if (m["disease_id"], m["dimension"]) == (d, dim)]
        if not found:
            raise SystemExit(f"{d} D{dim}: no rationale-vs-facts item found; the re-check list is out of date")
        out.append((d, dim, "Final review I7: the agreed rationale does not state the adjudicated facts ("
                    + "; ".join(found) + "). Author's decision of 6 Dec 2026: re-adjudicate this rating. Is the "
                    "rating still right on the adjudicated facts? Enter the rating and, in author_note, the corrected "
                    "rationale (manual 13.2)."))
    for d, dim in NAPRE_ITEMS:
        rows = facts[(facts["disease_id"] == d) & (facts["dimension"] == dim) & (facts["side"] == "animal")
                     & (facts["source_id"] == JOINT_SOURCE)]
        if not len(rows):
            raise SystemExit(f"{d} D{dim}: no animal-side {JOINT_SOURCE} fact; the re-check list is out of date")
        cited = "; ".join(f"{r['element'] + '=' if r['element'] else ''}{r['value']} p{r['pdf_page']}"
                          for _, r in rows.iterrows())
        out.append((d, dim, f"Rests on animal-side facts from {JOINT_SOURCE} ({cited}), flagged under final review "
                    "I3 (a) and accepted by the author's ruling of 6 Dec 2026 (DEV-8: a jointly issued instrument "
                    "governs both sides at its rank; napre_2021 is rank 3 on the animal side). Author's decision of "
                    "6 Dec 2026: re-check the rating at that rank, by rule 2.4 A (the strongest animal-side rank "
                    "with a provision on this dimension; pcicda_act_2009 is rank 1) and 2.1 (only passages that "
                    "assign a duty or procedure to animal-health actors)."))
    return out


def default_out(root: Path, run: str = "pilot") -> Path:
    """The re-check workbook of a run (pilot: <root>/OUT)."""
    return run_paths(root, run).author_dir / OUT.name


def _table(paths, table: str) -> pd.DataFrame:
    """A full run's adjudicated table: the pending one while it is held back, else the final one."""
    path = paths.pending_dir / f"{table}.csv"
    path = path if path.exists() else paths.adjudicated_dir / f"{table}.csv"
    if not path.exists():
        raise SystemExit(f"no adjudicated {table} table (pending or final); run 03_author_agreement.py --run full")
    return _read(path)


def full_items(facts_flags: dict, ratings_flags: dict) -> tuple[list[tuple[str, str, str]], dict]:
    """The re-check rows of a full run from its raised flags (ruling P2-R6; no hard-coded list):
    ratings items (disease_id, dimension, reason): every I7 rating, and every rating resting on a flagged fact of
    its disease and dimension; facts items {(disease_id, side, dimension, element): [flag texts]} for I3 and I5."""
    reasons_by: dict[tuple[str, str], list[str]] = {}
    for m in ratings_flags.get("rationale_vs_facts", []):
        if m.get("kind") == "not_checked":
            raise SystemExit(f"ratings were not checked against the facts ({m.get('detail')}); run "
                             "03_author_agreement.py --run full for facts and ratings first")
        reasons_by.setdefault((m["disease_id"], m["dimension"]), []).append(
            f"Final review I7: the rationale does not state the adjudicated facts ({m['side'] or '-'} {m['kind']} "
            f"{m['detail']}). Enter the rating and, in author_note, the corrected rationale (manual 13.2).")
    fact_flags: dict[tuple[str, str, str, str], list[str]] = {}
    for kind, label in (("governing_source", "I3"), ("ocr_unconfirmed", "I5")):
        for g in facts_flags.get(kind, []):
            k = (g["disease_id"], g["side"], g["dimension"], g["element"])
            what = g.get("issue") or g.get("status", "")
            fact_flags.setdefault(k, []).append(f"{label} {kind}: {what} ({g['source_id']} p{g['pdf_page']})")
    for (d, side, dim, el), texts in sorted(fact_flags.items()):
        reasons_by.setdefault((d, dim), []).append(
            f"Rests on the {side}-side fact {el or '-'} flagged by {'; '.join(texts)}; see sheet recheck_facts "
            "(keep, or element_not_supported to withdraw it). Re-check the rating on the facts that stand and "
            "enter the corrected rationale in author_note (manual 13.2).")
    items = [(d, dim, " ".join(reasons_by[(d, dim)]))
             for d, dim in sorted(reasons_by, key=lambda k: (k[0], int(k[1]) if k[1].isdigit() else 99))]
    return items, fact_flags


def _agreement_runner():
    """03_author_agreement.py, loaded as a module: 03b applies the returned cycles with the same code (P2-R9)."""
    spec = importlib.util.spec_from_file_location("author_agreement_runner_03b",
                                                  Path(__file__).resolve().parent / "03_author_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main_full(root: Path, out: Path | None = None) -> int:
    """Full run (P2-R6, P2-R9): apply every returned re-check cycle first (03_author_agreement --run full --recheck;
    a cycle still blank refuses, naming it), then write the next cycle's workbook from the flags still pending, or
    nothing when no flag is pending. An existing workbook is never rewritten or edited."""
    if out is not None:
        raise SystemExit("--out is for the pilot; a full run names its cycles itself (recheck_author_check[_<k>].xlsx)")
    paths = run_paths(root, "full")
    cycles = paths.recheck_cycles()
    if cycles:  # the pending flags must be those left after every returned cycle
        _agreement_runner().adjudicate_tables(root, ("facts", "ratings"), "full", recheck=True)
    flags = {}
    for table in ("facts", "ratings"):
        path = paths.pending_dir / f"{table}_flags.json"
        if path.exists():
            flags[table] = json.loads(path.read_text(encoding="utf-8"))["flags"]
    if not flags:
        print(f"no pending flags in {paths.pending_dir.relative_to(root).as_posix()}/ after {len(cycles)} re-check "
              "cycle(s); no re-check workbook written")
        return 0
    items, fact_flags = full_items(flags.get("facts", {}), flags.get("ratings", {}))
    facts, ratings = _table(paths, "facts"), _table(paths, "ratings")
    passes = [_read(paths.pass_dir(p) / "ratings.csv") for p in ("pass1", "pass2")]
    try:
        rows = recheck_rows(ratings, facts, *passes, items)
        frows = recheck_fact_rows(facts, fact_flags)
    except ValueError as e:
        raise SystemExit(f"re-check rows: {e}")
    out = paths.recheck_book(len(cycles) + 1)
    write_recheck_workbook(rows, out, facts_rows=frows)
    print(f"wrote re-check cycle {len(cycles) + 1}, {out.name} ({len(rows)} ratings, {len(frows)} facts): "
          + ", ".join(f"{r.disease_id} D{r.dimension}" for r in rows.itertuples()))
    return 0


UNIVERSE_FLAGS = "universe_recheck_flags.csv"
SCOPE_COLUMNS = ("in_scope", "exclusion_reason")


def main_universe(root: Path, out: Path | None = None, reask: Path | None = None) -> int:
    """Full run, `--table universe` (Hold C2, ruling P2-R80): apply every returned universe re-check cycle first
    (03_author_agreement --run full --table universe --recheck; a cycle still blank refuses, naming it), then write
    the next cycle's workbook. Cycle 1 holds every row of the controller's flag CSV
    (data/extraction/full/adjudicated/universe_recheck_flags.csv, read only) with the cell's adjudicated value;
    cycle k >= 2 holds (a) every flag row whose (disease_id, column) is in no earlier cycle workbook, in flag-CSV
    order (ruling P2-R85), then (b) the `in_scope` / `exclusion_reason` cells of the diseases the final-table gate
    still holds in adjudicated/pending/universe_flags.json (their flag rows, else a gate row), de-duplicated against
    (a); nothing when both are empty. A flag naming an unknown disease_id, a column that is not a universe re-check column or a repeated cell
    refuses before anything is written. An existing workbook is never rewritten; the write is logged
    (`recheck_written`, sha256). With `reask` (a committed CSV in the flag CSV's columns): the next cycle holds
    exactly those cells, which may have been asked in an earlier cycle (the later cycle wins when applied); at
    least one earlier cycle must exist and an empty file is refused."""
    if out is not None:
        raise SystemExit("--out is for the pilot; a full run names its cycles itself (recheck_universe[_<k>].xlsx)")
    paths = run_paths(root, "full")
    cycles = paths.universe_recheck_cycles()
    if cycles:  # the pending flags must be those left after every returned cycle
        _agreement_runner().adjudicate_tables(root, ("universe",), "full", recheck=True)
    flags_path = paths.adjudicated_dir / UNIVERSE_FLAGS
    if not flags_path.exists():
        raise SystemExit(f"no {flags_path.relative_to(root).as_posix()}; the controller lists the cells to re-check there")
    flags = _read(flags_path)
    universe = _table(paths, "universe")
    if reask is not None:
        if not cycles:
            raise SystemExit("--reask needs an earlier cycle; write cycle 1 from the flag CSV first")
        flags = _read(Path(reask))
        if flags.empty:
            raise SystemExit(f"{Path(reask).name} is empty; nothing to re-ask")
        problems = universe_flag_problems(flags, universe)
        if problems:
            raise SystemExit(f"{Path(reask).name} cannot be used, nothing written:\n" + "\n".join(problems))
        cycles_written = len(cycles)
        rows = universe_recheck_rows(flags, universe)
        book = paths.universe_recheck_book(cycles_written + 1)
        write_universe_recheck_workbook(rows, book)
        log_release(paths.release_log, "universe", "recheck_written", book)
        print(f"wrote universe re-check cycle {cycles_written + 1} (re-ask), {book.name} ({len(rows)} cells)")
        return 0
    problems = universe_flag_problems(flags, universe)
    if problems:
        raise SystemExit(f"{flags_path.name} cannot be used, nothing written:\n" + "\n".join(problems))
    if cycles:
        # (a) flag rows whose cell no earlier cycle workbook (as on disk) holds, in flag-CSV order (ruling P2-R85),
        # then (b) the cells the final-table gate still holds, de-duplicated against (a)
        covered = set()
        for book in cycles:
            prev = pd.read_excel(book, sheet_name="recheck_universe", dtype=str, keep_default_na=False)
            covered |= set(zip(prev["disease_id"], prev["column"]))
        new = flags[pd.Series([(d, c) not in covered for d, c in zip(flags["disease_id"], flags["column"])],
                              index=flags.index, dtype=bool)]
        held_path = paths.pending_dir / "universe_flags.json"
        held = (sorted({g["disease_id"] for g in json.loads(held_path.read_text(encoding="utf-8"))
                        ["flags"]["scope_unresolved"]}) if held_path.exists() else [])
        have = set(zip(new["disease_id"], new["column"]))
        keep = flags[flags["disease_id"].isin(held) & flags["column"].isin(SCOPE_COLUMNS)]
        keep = keep[pd.Series([(d, c) not in have for d, c in zip(keep["disease_id"], keep["column"])],
                              index=keep.index, dtype=bool)]
        have |= set(zip(keep["disease_id"], keep["column"]))
        extra = [{"disease_id": d, "column": c, "flag": "G_scope_gate", "rule": "universe final-table gate",
                  "evidence": "in_scope must be yes or no; no needs an exclusion_reason, yes has none "
                              f"(enter `none` for a blank reason; `{NOT_CLASSIFIED}` leaves it blank)"}
                 for d in held for c in SCOPE_COLUMNS if (d, c) not in have]
        flags = pd.concat([new, keep, pd.DataFrame(extra, columns=UNIVERSE_FLAG_COLS)], ignore_index=True)
        if flags.empty:
            print(f"no pending universe flags after {len(cycles)} re-check cycle(s); no re-check workbook written")
            return 0
    rows = universe_recheck_rows(flags, universe)
    book = paths.universe_recheck_book(len(cycles) + 1)
    write_universe_recheck_workbook(rows, book)
    log_release(paths.release_log, "universe", "recheck_written", book)
    print(f"wrote universe re-check cycle {len(cycles) + 1}, {book.name} ({len(rows)} cells)")
    return 0


def main(root: Path = REPO_ROOT, out: Path | None = None, run: str = "pilot", table: str | None = None,
         reask: Path | None = None) -> int:
    root, paths = Path(root), run_paths(root, run)
    if table == "universe":
        if run != "full":
            raise SystemExit("--table universe is for the full run (--run full)")
        return main_universe(root, out, reask)
    if run == "full":
        return main_full(root, out)
    out = default_out(root, run) if out is None else Path(out)
    adj = paths.adjudicated_dir
    facts, ratings = _read(adj / "facts.csv"), _read(adj / "ratings.csv")
    passes = [_read(paths.pass_dir(p) / "ratings.csv") for p in ("pass1", "pass2")]
    rows = recheck_rows(ratings, facts, *passes, reasons(facts, ratings))
    write_recheck_workbook(rows, out)
    print(f"wrote {out} ({len(rows)} rows): "
          + ", ".join(f"{r.disease_id} D{r.dimension}" for r in rows.itertuples()))
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path,
                    help=f"default: <repo>/{OUT.as_posix()} (full run: data_local/author/full/{OUT.name})")
    ap.add_argument("--table", choices=("universe",),
                    help="universe re-check (full run only, ruling P2-R80); without it the facts/ratings re-check")
    ap.add_argument("--reask", type=Path,
                    help="universe only: a CSV (flag CSV columns) of cells to ask again as the next cycle")
    add_run_argument(ap, default="pilot")
    a = ap.parse_args(argv)
    if a.reask is not None and a.table != "universe":
        ap.error("--reask is for --table universe")
    return a


if __name__ == "__main__":
    a = parse_args()
    sys.exit(main(out=a.out, run=a.run, table=a.table, reask=a.reask))
