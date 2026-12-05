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
