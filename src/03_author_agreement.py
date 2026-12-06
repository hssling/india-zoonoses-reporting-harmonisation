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
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.adjudication import ENTRY_PROVENANCE, adjudicate, author_agreement  # noqa: E402
from zrh.passcheck import load_checked_pass  # noqa: E402
from zrh.schema import validate_table  # noqa: E402
from zrh.workbook import read_author_workbook  # noqa: E402

TABLES = ("facts", "ratings", "universe")


def main(root: Path = REPO_ROOT, tables=TABLES, pilot: bool = False) -> int:
    if not pilot:
        raise SystemExit("only --pilot is implemented")
    root = Path(root)
    synonyms = pd.read_csv(root / "data" / "disease_synonyms.csv", dtype=str, keep_default_na=False)
    for table in tables:
        p1 = load_checked_pass(root, table, "pass1")
        p2 = load_checked_pass(root, table, "pass2")
        try:
            blind, dis = read_author_workbook(root / "data_local" / "author" / f"{table}_author_check.xlsx", table)
            agreement = author_agreement(blind, p1, p2, table)
            adj, decisions = adjudicate(p1, p2, dis, table)
        except ValueError as e:
            raise SystemExit(f"{table}: {e}")
        problems = validate_table(adj.drop(columns="adjudication"), table, synonyms)
        if problems:
            raise SystemExit(f"adjudicated {table} fails validation:\n" + "\n".join(problems))
        out_dir = root / "data" / "extraction" / "pilot" / "adjudicated"
        out_dir.mkdir(parents=True, exist_ok=True)
        adj.to_csv(out_dir / f"{table}.csv", index=False)
        entries = pd.concat([blind["decision_entry"], dis["decision_entry"]]).value_counts()
        result = {"table": table, "entry_provenance": ENTRY_PROVENANCE,
                  "decision_entry_counts": {k: int(v) for k, v in entries.items()},
                  "blind_sample": agreement, "disagreements": decisions}
        (root / "outputs").mkdir(parents=True, exist_ok=True)
        (root / "outputs" / f"author_agreement_{table}.json").write_text(json.dumps(result, indent=2),
                                                                          encoding="utf-8")
        s1, s2 = agreement["author_vs_pass1"], agreement["author_vs_pass2"]
        print(f"{table}: {agreement['n_units']} blind units, author vs pass1 PA {s1['percent_agreement']}, "
              f"vs pass2 PA {s2['percent_agreement']}; {decisions['n']} disagreements adjudicated {decisions}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--table", choices=TABLES)
    a = ap.parse_args()
    sys.exit(main(tables=(a.table,) if a.table else TABLES, pilot=a.pilot))
