"""Self-check of one extraction pass folder (controller ruling R31 (iii)).

Every table is validated first; quotes are then checked only on the rows that passed validation on their own,
so a malformed row (for example a non-integer pdf_page) is reported and cannot crash or hide the other messages.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from zrh.quotes import verify_facts
from zrh.schema import TABLES, validate_table


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def load_checked_pass(root: Path, table: str, name: str) -> pd.DataFrame:
    """Read data/extraction/pilot/<name>/<table>.csv; stop (SystemExit) on any validation or quote problem.

    Used by the pass comparison and the author-agreement step, so both read a pass under the same checks.
    """
    root = Path(root)
    path = root / "data" / "extraction" / "pilot" / name / f"{table}.csv"
    if not path.exists():
        raise SystemExit(f"missing {path}")
    df = _read(path)
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    problems = [f"{name}: {p}" for p in validate_table(df, table, synonyms)]
    if problems:
        raise SystemExit("validation failed:\n" + "\n".join(problems))
    if table in ("facts", "state_matrix"):
        rows = df if table == "facts" else df[df["status"] != "not_located"]
        checked = verify_facts(rows, root / "data_local" / "text")
        bad = checked[~checked["quote_check"].isin(["ok", "ok_ocr"])]
        if len(bad):
            lines = [f"{name}: row {i} {r['disease_id']} {r['source_id']} p{r['pdf_page']}: {r['quote_check']}"
                     for i, r in bad.iterrows()]
            raise SystemExit("quote check failed (return these rows to the extracting pass):\n" + "\n".join(lines))
    return df


def check_pass(out_dir: Path, root: Path) -> list[str]:
    out_dir, root = Path(out_dir), Path(root)
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    problems: list[str] = []
    for table in TABLES:
        path = out_dir / f"{table}.csv"
        if not path.exists():
            problems.append(f"{table}: missing file {path.name}")
            continue
        df = _read(path)
        table_problems = validate_table(df, table, synonyms)
        problems.extend(f"{table}: {p}" for p in table_problems)
        if table not in ("facts", "state_matrix") or any(p.startswith("columns mismatch") for p in table_problems):
            continue
        rows = df if table == "facts" else df[df["status"] != "not_located"]
        good = [i for i in rows.index if not validate_table(rows.loc[[i]], table, synonyms)]
        if good:
            checked = verify_facts(rows.loc[good], root / "data_local" / "text")
            problems.extend(f"{table} row {i}: quote {q}" for i, q in checked["quote_check"].items()
                            if q not in ("ok", "ok_ocr"))
    return problems
