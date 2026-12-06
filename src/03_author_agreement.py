"""Author adjudication: author-vs-AI agreement on the blind sample and the adjudicated tables.

Run: python -I src/03_author_agreement.py --run {pilot,full} [--table facts|ratings|universe] [--recheck]
(`--pilot` = `--run pilot`; default: all three tables; --recheck applies the author's re-check to the ratings, see
below). Paths per run: zrh.runs.run_paths.

Full run (Phase 2): reads the passes under every check (strict, batch check as 02_compare_passes.py), the returned
blind workbook data_local/author/full/<table>_blind.xlsx and the returned disagreement workbook
<table>_disagreements.xlsx (released by 02c_release_disagreements.py; refused if the release log has no
disagreements_written line for it), logs `disagreements_returned` (once per returned version), and writes
data/extraction/full/adjudicated/<table>.csv and outputs/full/author_agreement_<table>.json with
`blinding_documented` (zrh.runs.blinding_documented: the log shows the blind file returned before the disagreements
were released, unchanged since, every blind entry author_direct).
Flags in a full run (ruling P2-R6): any flag below keeps that table out of the final folder: the provisional table
goes to data/extraction/full/adjudicated/pending/<table>.csv with its flags in pending/<table>_flags.json, the other
tables are still processed, and the run exits non-zero naming the flags and the next command
(03b_recheck_workbook.py --run full). With --recheck the returned re-check workbook is applied (ratings sheet:
apply_recheck; `recheck_facts` sheet: keep or element_not_supported, zrh.adjudication.apply_facts_recheck), the
checks run again, and the final table is written only when its flags are clear; otherwise it is held again.

Pilot (released, v0.1.x):

Reads both passes (data/extraction/pilot/pass1|pass2/<table>.csv, under the same validation and quote checks as
02_compare_passes.py) and the filled author workbook data_local/author/<table>_author_check.xlsx (read only).
Writes data/extraction/pilot/adjudicated/<table>.csv (pass 1's row where the passes agree, the author's decision
where they disagree; column `adjudication` = agreed | author) and outputs/author_agreement_<table>.json.

Agreement uses the statistics and level rules of the pass compare (zrh.reliability.reliability_summary; R52) on
the blind units (R27 set units for facts dimensions 1, 3, 8, 10); `element_not_supported` disagrees with both
passes (R25). The author's entries are author-attested and tool-entered with access to the AI values, so the
agreement is reported as author-attested, blinding not verifiable (R60), never as independent blinded validation.

Checks on the adjudicated tables (v0.1.1), written to the JSON under `flags`:
- facts `governing_source` (final review I3): rows whose source does not govern the row's side (manual 2.1, 2.2);
- facts `ocr_unconfirmed` (I5): OCR-only quotes (`ok_ocr`) the author has not confirmed on the workbook's
  `ocr_confirm` sheet (manual 12.6, R11);
- ratings `rationale_vs_facts` (I7): ratings whose rationale does not state the adjudicated facts (manual 13.2).
Re-check (R69, 6 Dec 2026): with `--recheck`, the ratings table takes the author's returned re-check
(data_local/author/recheck_author_check.xlsx, read only via zrh.workbook.read_recheck_workbook). Each re-checked
rating is kept, its rationale becomes the author's `author_note`, and `adjudication` = `author_recheck`
(zrh.adjudication.apply_recheck; a re-check that changes a rating is refused). The workbook's own `decision_entry`
cells are blank, because the author states that they entered the values themselves on 6 Dec 2026, so the entry
provenance is passed in from here (RECHECK_PROVENANCE), is not read from the file, and goes to the ratings JSON
under `recheck`. Approved format-only restatements (RECHECK_FORMAT_EDITS) replace the rationale of re-checked ratings
after that, and are listed under `recheck.format_edits`. The re-check does not touch the agreement statistics (blind units only). Without `--recheck` the
ratings are rebuilt from the passes and the disagreement workbook alone, so re-run with it to keep the re-check.
A full run stops on any of them; on the released pilot they are reported for author re-adjudication, and no pilot
row is changed (ruling R65).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.adjudication import (ENTRY_PROVENANCE, adjudicate, apply_facts_recheck, apply_recheck,  # noqa: E402
                              author_agreement, full_entry_provenance, ocr_unconfirmed, rating_fact_mismatches,
                              recheck_changes)
from zrh.governing import governing_issues  # noqa: E402
from zrh.passcheck import load_pass_pair, read_register  # noqa: E402
from zrh.quotes import verify_facts  # noqa: E402
from zrh.runs import (PENDING, add_run_argument, blinding_documented, log_release, logged_file,  # noqa: E402
                      release_events, resolve_run, run_paths)
from zrh.schema import validate_table  # noqa: E402
from zrh.sources import sha256_file  # noqa: E402
from zrh.workbook import (FACT_KEY, read_author_workbook, read_blind_workbook,  # noqa: E402
                          read_disagreement_workbook, read_ocr_confirmations, read_recheck_facts,
                          read_recheck_workbook)

TABLES = ("facts", "ratings", "universe")
# The re-check workbook's decision_entry cells are blank; the author stated on 2026-12-06 that they entered the
# values themselves, so the provenance is supplied here, never read from or written to the author's file (R69).
RECHECK_PROVENANCE = "author_direct"
RECHECK_ENTERED = "2026-12-06"
RECHECK_BOOK = Path("data_local") / "author" / "recheck_author_check.xlsx"
# Format-only restatements of re-checked rationales (R71, R72; manual 13.2 form), applied after the author's note.
RECHECK_FORMAT_EDITS = Path("data") / "extraction" / "pilot" / "recheck_format_edits.csv"


def recheck_paths(paths) -> tuple[Path, Path]:
    """(re-check workbook, format edits) of a run; pilot: RECHECK_BOOK and RECHECK_FORMAT_EDITS under the root."""
    return paths.author_dir / RECHECK_BOOK.name, paths.run_dir / RECHECK_FORMAT_EDITS.name


def apply_recheck_file(adj: pd.DataFrame, book: Path, provenance: str | None = RECHECK_PROVENANCE,
                       entered: str | None = RECHECK_ENTERED, edits: Path | None = None) -> tuple[pd.DataFrame, dict]:
    """The ratings with the re-check applied, and the metadata recorded in the JSON (book opened read only).

    With provenance None (a full run) every author cell must be filled and the provenance is the workbook's own
    `decision_entry` values; `entered` None is left out of the metadata."""
    # pilot: decision_entry is blank by design, the provenance is supplied (R69)
    full = provenance is None
    recheck = read_recheck_workbook(book, require_complete=full)
    if full:
        provenance = "; ".join(sorted(set(recheck["decision_entry"])))
    out = apply_recheck(adj, recheck, allow_change=full)  # P2-R7: a full-run re-check may change a rating
    kept = out.set_index(["disease_id", "dimension"])["rating"]
    changed = sum(kept[(r.disease_id, r.dimension)] != adj.set_index(["disease_id", "dimension"])["rating"][
        (r.disease_id, r.dimension)] for r in recheck.itertuples())
    meta = {"workbook": Path(book).name, "n_ratings": len(recheck), "ratings_changed": int(changed),
            "entry_provenance": provenance, "entered": entered,
            "rows": [{"disease_id": r.disease_id, "dimension": r.dimension} for r in recheck.itertuples()]}
    if entered is None:
        del meta["entered"]
    if edits is not None and Path(edits).exists():
        fe = pd.read_csv(edits, dtype=str, keep_default_na=False)
        rechecked = {(r.disease_id, r.dimension) for r in recheck.itertuples()}
        bad = [(r.disease_id, r.dimension) for r in fe.itertuples() if (r.disease_id, r.dimension) not in rechecked]
        if bad:
            raise ValueError(f"format edit(s) for {bad}, which is not a re-checked rating")
        for r in fe.itertuples():
            i = out.index[(out["disease_id"] == r.disease_id) & (out["dimension"].astype(str) == r.dimension)][0]
            out.loc[i, "rationale"] = r.rationale
        meta["format_edits"] = [{"disease_id": r.disease_id, "dimension": r.dimension, "basis": r.basis}
                                for r in fe.itertuples()]
    return out, meta


def _flags(root: Path, table: str, adj: pd.DataFrame, book: Path, out_dir: Path,
           extra_confirmations: pd.DataFrame | None = None) -> dict:
    """The v0.1.1 checks of one adjudicated table (see the module docstring). Ratings are checked against the final
    adjudicated facts, or, in a full run whose facts are still pending (P2-R6), against the pending facts.
    `extra_confirmations`: OCR quotes the author kept on the re-check workbook (full run)."""
    if table == "facts":
        facts = adj.drop(columns="adjudication")
        checks = verify_facts(facts, root / "data_local" / "text")["quote_check"]
        conf = read_ocr_confirmations(book)
        if extra_confirmations is not None and len(extra_confirmations):
            conf = pd.concat([conf, extra_confirmations], ignore_index=True).fillna("")
        return {"governing_source": governing_issues(facts, read_register(root)),
                "ocr_unconfirmed": ocr_unconfirmed(facts, checks, conf)}
    if table == "ratings":
        path = out_dir / "facts.csv"
        if not path.exists() and (out_dir / PENDING / "facts.csv").exists():
            path = out_dir / PENDING / "facts.csv"
        if not path.exists():
            return {"rationale_vs_facts": [{"kind": "not_checked", "detail": f"{path} not found"}]}
        facts = pd.read_csv(path, dtype=str, keep_default_na=False)
        return {"rationale_vs_facts": rating_fact_mismatches(facts, adj)}
    return {}


def _apply_full_recheck(adj: pd.DataFrame, table: str, paths):
    """Full run, `--recheck` (P2-R6): the run's re-check workbook applied to one table. Returns (table, metadata or
    None, OCR confirmations kept on the workbook or None). Ratings: zrh.adjudication.apply_recheck through
    apply_recheck_file (provenance = the workbook's decision_entry); facts: apply_facts_recheck."""
    rbook, redits = recheck_paths(paths)
    if table == "ratings":
        out, meta = apply_recheck_file(adj, rbook, provenance=None, entered=None, edits=redits)
        changes = recheck_changes(adj, out, ["disease_id", "dimension"], "rating",
                                  read_recheck_workbook(rbook, require_complete=True))
        return out, {**meta, "changes": changes}, None
    if table == "facts":
        rf = read_recheck_facts(rbook)
        out, conf, counts = apply_facts_recheck(adj, rf)
        counts["changes"] = recheck_changes(adj, out, FACT_KEY, "value", rf)
        meta = {"workbook": rbook.name, **counts,
                "entry_provenance": "; ".join(sorted(set(rf["decision_entry"]))),
                "rows": [{c: str(r[c]) for c in FACT_KEY} for _, r in rf.iterrows()]}
        return out, meta, conf
    return adj, None, None  # the universe has no I3/I5/I7 checks, so nothing of it is re-checked


def _hold_pending(paths, table: str, adj: pd.DataFrame, raised: dict) -> None:
    """Full run with flags raised: the provisional table and its flags go to adjudicated/pending/ (P2-R6). A final
    table (and its JSON) left by an earlier run is removed, so no stale final table stands beside a held one (and the
    I7 check of the ratings reads the held facts)."""
    (paths.adjudicated_dir / f"{table}.csv").unlink(missing_ok=True)
    (paths.outputs_dir / f"author_agreement_{table}.json").unlink(missing_ok=True)
    pending = paths.pending_dir
    pending.mkdir(parents=True, exist_ok=True)
    adj.to_csv(pending / f"{table}.csv", index=False)
    (pending / f"{table}_flags.json").write_text(json.dumps({"table": table, "flags": raised}, indent=2),
                                                 encoding="utf-8")


def _clear_pending(paths, table: str) -> None:
    for name in (f"{table}.csv", f"{table}_flags.json"):
        (paths.pending_dir / name).unlink(missing_ok=True)


def _released_disagreements(paths, table: str) -> Path:
    """The full run's disagreement workbook, refused unless 02c released it (a disagreements_written line)."""
    book = paths.author_dir / f"{table}_disagreements.xlsx"
    released = [e for e in release_events(paths.release_log, table) if e["event"] == "disagreements_written"]
    if not book.exists() or not any(logged_file(paths.release_log, e) == book.resolve() for e in released):
        raise SystemExit(f"{table}: {book.name} was not released by 02c_release_disagreements.py (no "
                         "disagreements_written line in the release log); return the blind workbook and run it")
    return book


def _log_returned(paths, table: str, book: Path) -> None:
    """Log disagreements_returned once per returned version (sha256) of the disagreement workbook."""
    sha = sha256_file(book)
    if not any(e["event"] == "disagreements_returned" and e["sha256"] == sha
               for e in release_events(paths.release_log, table)):
        log_release(paths.release_log, table, "disagreements_returned", book)


def main(root: Path = REPO_ROOT, tables=TABLES, run: str | None = None, pilot: bool = False,
         recheck: bool = False) -> int:
    run = resolve_run(run, pilot)
    root, paths = Path(root), run_paths(root, run)
    strict = run == "full"
    synonyms = pd.read_csv(root / "data" / "disease_synonyms.csv", dtype=str, keep_default_na=False)
    out_dir = paths.adjudicated_dir
    held = {}
    for table in sorted(tables, key=TABLES.index):  # facts before ratings: I7 reads the adjudicated facts
        p1, p2 = load_pass_pair(root, table, run)
        try:
            if strict:
                book = _released_disagreements(paths, table)  # also holds the OCR confirmations
                blind = read_blind_workbook(paths.author_dir / f"{table}_blind.xlsx", table)
                dis, _ = read_disagreement_workbook(book, table)
            else:
                book = paths.author_dir / f"{table}_author_check.xlsx"
                blind, dis = read_author_workbook(book, table)
            agreement = author_agreement(blind, p1, p2, table)
            adj, decisions = adjudicate(p1, p2, dis, table)
            recheck_meta = kept = None
            if recheck and strict:  # the provenance is the workbook's own decision_entry, never the pilot's statement
                adj, recheck_meta, kept = _apply_full_recheck(adj, table, paths)
            elif recheck and table == "ratings":
                rbook, redits = recheck_paths(paths)
                adj, recheck_meta = apply_recheck_file(adj, rbook, edits=redits)
            flags = _flags(root, table, adj, book, out_dir, kept)
        except ValueError as e:
            raise SystemExit(f"{table}: {e}")
        problems = validate_table(adj.drop(columns="adjudication"), table, synonyms)
        if problems:
            raise SystemExit(f"adjudicated {table} fails validation:\n" + "\n".join(problems))
        raised = {k: v for k, v in flags.items() if v}
        if raised and strict:  # P2-R6: provisional table and flags to pending/, no final table, stop at the end
            _hold_pending(paths, table, adj, raised)
            held[table] = {k: len(v) for k, v in raised.items()}
            _log_returned(paths, table, book)
            continue
        out_dir.mkdir(parents=True, exist_ok=True)
        adj.to_csv(out_dir / f"{table}.csv", index=False)
        if strict:
            _clear_pending(paths, table)
        entries = pd.concat([blind["decision_entry"], dis["decision_entry"]]).value_counts()
        result = {"table": table, "entry_provenance": ENTRY_PROVENANCE,
                  "decision_entry_counts": {k: int(v) for k, v in entries.items()},
                  "blind_sample": agreement, "disagreements": decisions}
        if strict:
            _log_returned(paths, table, book)
            documented = blinding_documented(paths.release_log, table)
            result["entry_provenance"] = full_entry_provenance(documented)
            result["blinding_documented"] = documented
        if strict:  # plan section 6 "Reported": cells the author's re-check changed (P2-R7)
            changes = (recheck_meta or {}).pop("changes", [])
            result["changes"] = changes
            result["cells_changed_by_author"] = len(changes)
        if recheck_meta:
            result["recheck"] = recheck_meta
        if flags:
            result["flags"] = flags
        paths.outputs_dir.mkdir(parents=True, exist_ok=True)
        (paths.outputs_dir / f"author_agreement_{table}.json").write_text(json.dumps(result, indent=2),
                                                                          encoding="utf-8")
        s1, s2 = agreement["author_vs_pass1"], agreement["author_vs_pass2"]
        print(f"{table}: {agreement['n_units']} blind units, author vs pass1 PA {s1['percent_agreement']}, "
              f"vs pass2 PA {s2['percent_agreement']}; {decisions['n']} disagreements adjudicated {decisions}")
        for name, items in raised.items():
            print(f"FLAGGED for author re-adjudication ({table} {name}): {len(items)} item(s)")
    if held:
        pending = paths.pending_dir.relative_to(root).as_posix()
        raise SystemExit(f"flags raised, final tables not written for {sorted(held)}: {held}. Provisional tables and "
                         f"flags are in {pending}/. Next: python -I src/03b_recheck_workbook.py --run full (writes "
                         "the re-check workbook), return it filled, then python -I src/03_author_agreement.py "
                         "--run full --recheck")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    add_run_argument(ap)
    ap.add_argument("--table", choices=TABLES)
    ap.add_argument("--recheck", action="store_true", help="apply the author's re-check to the ratings (R69)")
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args()
    sys.exit(main(tables=(a.table,) if a.table else TABLES, run=a.run, recheck=a.recheck))
