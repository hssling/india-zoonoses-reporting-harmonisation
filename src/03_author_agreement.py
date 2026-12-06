"""Author adjudication of the pilot: author-vs-AI agreement on the blind sample and the adjudicated tables.

Run: python -I src/03_author_agreement.py --pilot [--table facts|ratings|universe] [--recheck]
(default: all three tables; --recheck applies the author's re-check to the ratings, see below)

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
from zrh.adjudication import (ENTRY_PROVENANCE, adjudicate, apply_recheck, author_agreement,  # noqa: E402
                              ocr_unconfirmed, rating_fact_mismatches)
from zrh.governing import governing_issues  # noqa: E402
from zrh.passcheck import load_checked_pass, read_register  # noqa: E402
from zrh.quotes import verify_facts  # noqa: E402
from zrh.schema import validate_table  # noqa: E402
from zrh.workbook import read_author_workbook, read_ocr_confirmations, read_recheck_workbook  # noqa: E402

TABLES = ("facts", "ratings", "universe")
# The re-check workbook's decision_entry cells are blank; the author stated on 2026-12-06 that they entered the
# values themselves, so the provenance is supplied here, never read from or written to the author's file (R69).
RECHECK_PROVENANCE = "author_direct"
RECHECK_ENTERED = "2026-12-06"
RECHECK_BOOK = Path("data_local") / "author" / "recheck_author_check.xlsx"
# Format-only restatements of re-checked rationales (R71, R72; manual 13.2 form), applied after the author's note.
RECHECK_FORMAT_EDITS = Path("data") / "extraction" / "pilot" / "recheck_format_edits.csv"


def apply_recheck_file(adj: pd.DataFrame, book: Path, provenance: str = RECHECK_PROVENANCE,
                       entered: str = RECHECK_ENTERED, edits: Path | None = None) -> tuple[pd.DataFrame, dict]:
    """The ratings with the re-check applied, and the metadata recorded in the JSON (book opened read only)."""
    recheck = read_recheck_workbook(book, require_complete=False)  # decision_entry is blank by design (R69)
    out = apply_recheck(adj, recheck)
    kept = out.set_index(["disease_id", "dimension"])["rating"]
    changed = sum(kept[(r.disease_id, r.dimension)] != adj.set_index(["disease_id", "dimension"])["rating"][
        (r.disease_id, r.dimension)] for r in recheck.itertuples())
    meta = {"workbook": Path(book).name, "n_ratings": len(recheck), "ratings_changed": int(changed),
            "entry_provenance": provenance, "entered": entered,
            "rows": [{"disease_id": r.disease_id, "dimension": r.dimension} for r in recheck.itertuples()]}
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


def _flags(root: Path, table: str, adj: pd.DataFrame, book: Path, out_dir: Path) -> dict:
    """The v0.1.1 checks of one adjudicated table (see the module docstring)."""
    if table == "facts":
        facts = adj.drop(columns="adjudication")
        checks = verify_facts(facts, root / "data_local" / "text")["quote_check"]
        return {"governing_source": governing_issues(facts, read_register(root)),
                "ocr_unconfirmed": ocr_unconfirmed(facts, checks, read_ocr_confirmations(book))}
    if table == "ratings":
        path = out_dir / "facts.csv"
        if not path.exists():
            return {"rationale_vs_facts": [{"kind": "not_checked", "detail": f"{path} not found"}]}
        facts = pd.read_csv(path, dtype=str, keep_default_na=False)
        return {"rationale_vs_facts": rating_fact_mismatches(facts, adj)}
    return {}


def main(root: Path = REPO_ROOT, tables=TABLES, pilot: bool = False, recheck: bool = False) -> int:
    if not pilot:
        raise SystemExit("only --pilot is implemented")
    root = Path(root)
    strict = not pilot
    synonyms = pd.read_csv(root / "data" / "disease_synonyms.csv", dtype=str, keep_default_na=False)
    out_dir = root / "data" / "extraction" / "pilot" / "adjudicated"
    for table in sorted(tables, key=TABLES.index):  # facts before ratings: I7 reads the adjudicated facts
        p1 = load_checked_pass(root, table, "pass1", strict=strict)
        p2 = load_checked_pass(root, table, "pass2", strict=strict)
        book = root / "data_local" / "author" / f"{table}_author_check.xlsx"
        try:
            blind, dis = read_author_workbook(book, table)
            agreement = author_agreement(blind, p1, p2, table)
            adj, decisions = adjudicate(p1, p2, dis, table)
            recheck_meta = None
            if recheck and table == "ratings":
                adj, recheck_meta = apply_recheck_file(adj, root / RECHECK_BOOK, edits=root / RECHECK_FORMAT_EDITS)
            flags = _flags(root, table, adj, book, out_dir)
        except ValueError as e:
            raise SystemExit(f"{table}: {e}")
        problems = validate_table(adj.drop(columns="adjudication"), table, synonyms)
        if problems:
            raise SystemExit(f"adjudicated {table} fails validation:\n" + "\n".join(problems))
        raised = {k: v for k, v in flags.items() if v}
        if raised and strict:
            raise SystemExit(f"adjudicated {table}: return to the author: {json.dumps(raised, indent=1)}")
        out_dir.mkdir(parents=True, exist_ok=True)
        adj.to_csv(out_dir / f"{table}.csv", index=False)
        entries = pd.concat([blind["decision_entry"], dis["decision_entry"]]).value_counts()
        result = {"table": table, "entry_provenance": ENTRY_PROVENANCE,
                  "decision_entry_counts": {k: int(v) for k, v in entries.items()},
                  "blind_sample": agreement, "disagreements": decisions}
        if recheck_meta:
            result["recheck"] = recheck_meta
        if flags:
            result["flags"] = flags
        (root / "outputs").mkdir(parents=True, exist_ok=True)
        (root / "outputs" / f"author_agreement_{table}.json").write_text(json.dumps(result, indent=2),
                                                                          encoding="utf-8")
        s1, s2 = agreement["author_vs_pass1"], agreement["author_vs_pass2"]
        print(f"{table}: {agreement['n_units']} blind units, author vs pass1 PA {s1['percent_agreement']}, "
              f"vs pass2 PA {s2['percent_agreement']}; {decisions['n']} disagreements adjudicated {decisions}")
        for name, items in raised.items():
            print(f"FLAGGED for author re-adjudication ({table} {name}): {len(items)} item(s)")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--table", choices=TABLES)
    ap.add_argument("--recheck", action="store_true", help="apply the author's re-check to the ratings (R69)")
    a = ap.parse_args()
    sys.exit(main(tables=(a.table,) if a.table else TABLES, pilot=a.pilot, recheck=a.recheck))
