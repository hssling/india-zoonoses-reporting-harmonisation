"""Compare the two independent AI extraction passes, compute reliability, build the author workbook.

Run: python -I src/02_compare_passes.py --table {facts,ratings,state_matrix,universe} --pilot

Reads data/extraction/pilot/pass1|pass2/<table>.csv. Both passes are validated (and, for facts and
state_matrix, every quote is checked against the cited PDF page) BEFORE comparing; any problem stops
the run with the offending rows. Failed rows go back to the extracting pass, never hand-fixed.
Writes data/extraction/compare_<table>.csv, outputs/reliability_<table>.json and
data_local/author/<table>_author_check.xlsx (never overwritten once the author has filled it).

The universe table is compared in long format, one cell per disease_id x classification column (ruling R51).
Krippendorff's alpha is nominal everywhere, plus ordinal for ratings, dimension-4 timeframe facts and universe
endemicity (ruling R52). A universe cell blank in BOTH passes (not yet classified) is left out of the cells,
agreement, alpha and blind sample and counted as n_both_blank; blank in one pass only is a disagreement (R58).
"""
import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.quotes import verify_facts  # noqa: E402
from zrh.reliability import blind_sample, krippendorff_alpha, percent_agreement  # noqa: E402
from zrh.schema import validate_table  # noqa: E402
from zrh.workbook import blind_units, compare, norm_value, write_author_workbook  # noqa: E402
from zrh.xlsafe import safe_frame  # noqa: E402

KEYS = {"facts": (["disease_id", "side", "dimension", "element"], "value"),
        "ratings": (["disease_id", "dimension"], "rating"),
        "state_matrix": (["state", "disease_id"], "status"),
        "universe": (["disease_id", "column"], "value")}
STRATA = {"facts": ["dimension", "side"], "ratings": ["dimension"], "state_matrix": ["disease_id"],
          "universe": ["column"]}
DETAIL = {"facts": ["quote", "source_id", "pdf_page"], "ratings": ["rationale"],
          "state_matrix": ["instrument", "instrument_date", "quote", "source_id", "pdf_page"],
          "universe": []}
ORDER = ["not_aligned", "partly_aligned", "aligned"]
# Ordinal scales (R52): D4 timeframe facts in the R4 order; universe endemicity (R51). Every other code is nominal.
TIMEFRAME_ORDER = ["immediate", "24h", "weekly", "longer_than_weekly", "none"]
ENDEMICITY_ORDER = ["exotic", "sporadic", "endemic"]
# Universe columns both passes code and the compare covers (R51).
UNIVERSE_COMPARED = ["on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "zoonotic_ref",
                     "benchmark_flags", "endemicity", "host_stratum", "in_scope"]


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def _load_checked(root: Path, table: str, name: str, synonyms: pd.DataFrame) -> pd.DataFrame:
    path = root / "data" / "extraction" / "pilot" / name / f"{table}.csv"
    if not path.exists():
        raise SystemExit(f"missing {path}")
    df = _read(path)
    problems = [f"{name}: {p}" for p in validate_table(df, table, synonyms)]
    if problems:
        raise SystemExit("validation failed:\n" + "\n".join(problems))
    if table in ("facts", "state_matrix"):
        if table == "state_matrix":
            located = df["status"] != "not_located"
            checked = verify_facts(df[located], root / "data_local" / "text")
        else:
            checked = verify_facts(df, root / "data_local" / "text")
        bad = checked[~checked["quote_check"].isin(["ok", "ok_ocr"])]
        if len(bad):
            lines = [f"{name}: row {i} {r['disease_id']} {r['source_id']} p{r['pdf_page']}: {r['quote_check']}"
                     for i, r in bad.iterrows()]
            raise SystemExit("quote check failed (return these rows to the extracting pass):\n" + "\n".join(lines))
    return df


def _num(x: float):
    return None if isinstance(x, float) and math.isnan(x) else x


def _long_universe(df: pd.DataFrame) -> pd.DataFrame:
    """One row per disease_id x compared classification column (R51)."""
    out = df.melt(id_vars=["disease_id"], value_vars=UNIVERSE_COMPARED, var_name="column", value_name="value")
    return out.sort_values(["disease_id", "column"], kind="stable").reset_index(drop=True)


def _ordinal(rel: dict, units: list, mask: list, order: list, name: str) -> None:
    both = [u for u, m in zip(units, mask) if m and u[0] in order and u[1] in order]
    rel[f"n_cells_ordinal_{name}"] = len(both)
    rel[f"alpha_ordinal_{name}"] = _num(krippendorff_alpha(both, "ordinal", order)) if both else None


def main(root: Path = REPO_ROOT, table: str = "facts", pilot: bool = False) -> int:
    if not pilot:
        raise SystemExit("only --pilot is implemented")
    root = Path(root)
    key, field = KEYS[table]
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    p1 = _load_checked(root, table, "pass1", synonyms)
    p2 = _load_checked(root, table, "pass2", synonyms)
    if table == "universe":
        p1, p2 = _long_universe(p1), _long_universe(p2)

    cmp_ = compare(p1, p2, key, field)
    n_both_blank = None
    if table == "universe":  # R58: both blank = nothing to compare; one blank = disagreement (kept)
        both_blank = (cmp_["pass1"] == "") & (cmp_["pass2"] == "")
        n_both_blank = int(both_blank.sum())
        cmp_ = cmp_[~both_blank].reset_index(drop=True)
    (root / "data" / "extraction").mkdir(parents=True, exist_ok=True)
    safe_frame(cmp_).to_csv(root / "data" / "extraction" / f"compare_{table}.csv", index=False)

    # reliability
    n1, n2 = list(cmp_["pass1"].map(norm_value)), list(cmp_["pass2"].map(norm_value))
    units = [[a or None, b or None] for a, b in zip(n1, n2)]
    rel = {"n_cells": len(cmp_),
           "percent_agreement": percent_agreement(n1, n2) if len(cmp_) else None,
           "alpha_nominal": _num(krippendorff_alpha(units, "nominal")) if len(cmp_) else None}
    if n_both_blank is not None:
        rel["n_both_blank"] = n_both_blank
    if table == "ratings":
        both = [u for u in units if u[0] in ORDER and u[1] in ORDER]
        rel["n_cells_ordinal"] = len(both)
        rel["alpha_ordinal"] = _num(krippendorff_alpha(both, "ordinal", ORDER)) if both else None
    elif table == "facts":
        _ordinal(rel, units, list(pd.to_numeric(cmp_["dimension"], errors="coerce") == 4), TIMEFRAME_ORDER, "timeframe")
    elif table == "universe":
        _ordinal(rel, units, list(cmp_["column"] == "endemicity"), ENDEMICITY_ORDER, "endemicity")
    (root / "outputs").mkdir(parents=True, exist_ok=True)
    (root / "outputs" / f"reliability_{table}.json").write_text(json.dumps(rel, indent=2), encoding="utf-8")

    # author workbook: disagreements with both passes' detail; blind sample from agreed cells only
    detail = DETAIL[table]
    d1 = p1[key + detail].rename(columns={c: f"{c}_pass1" for c in detail})
    d2 = p2[key + detail].rename(columns={c: f"{c}_pass2" for c in detail})
    full = cmp_.merge(d1, on=key, how="left").merge(d2, on=key, how="left").fillna("")
    dis = full[~full["agree"]].drop(columns="agree").reset_index(drop=True)
    agreed = full[full["agree"]].reset_index(drop=True)
    if table == "facts":
        cells = blind_units(full)  # R27: set units for dims 1, 3, 8, 10; cited = pass1 only (R18)
    elif "source_id_pass1" in agreed.columns:
        agreed["cited"] = agreed["source_id_pass1"] + " p" + agreed["pdf_page_pass1"]
        cells = agreed[key + ["cited"]]
    else:
        agreed["cited"] = ""
        cells = agreed[key + ["cited"]]
    sample = blind_sample(cells, STRATA[table]) if len(cells) else cells
    write_author_workbook(dis, sample, root / "data_local" / "author" / f"{table}_author_check.xlsx")
    print(f"{table}: {len(cmp_)} cells, {len(dis)} disagreements, {len(sample)} blind-check cells; {rel}")
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, choices=sorted(KEYS))
    ap.add_argument("--pilot", action="store_true")
    a = ap.parse_args()
    sys.exit(main(table=a.table, pilot=a.pilot))
