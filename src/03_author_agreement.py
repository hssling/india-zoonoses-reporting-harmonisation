"""Author adjudication of the pilot: author-vs-AI agreement on the blind sample and the adjudicated tables.

Run: python -I src/03_author_agreement.py --pilot [--table facts|ratings|universe]   (default: all three)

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
from zrh.adjudication import (ENTRY_PROVENANCE, adjudicate, author_agreement, ocr_unconfirmed,  # noqa: E402
                              rating_fact_mismatches)
from zrh.governing import governing_issues  # noqa: E402
from zrh.passcheck import load_checked_pass, read_register  # noqa: E402
from zrh.quotes import verify_facts  # noqa: E402
from zrh.schema import validate_table  # noqa: E402
from zrh.workbook import read_author_workbook, read_ocr_confirmations  # noqa: E402

TABLES = ("facts", "ratings", "universe")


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


def main(root: Path = REPO_ROOT, tables=TABLES, pilot: bool = False) -> int:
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
    a = ap.parse_args()
    sys.exit(main(tables=(a.table,) if a.table else TABLES, pilot=a.pilot))
