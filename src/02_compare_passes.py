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
A universe cell of a disease that only one pass has, left blank by that pass, is left out the same way but counted
as n_missing_key, never as n_both_blank; a filled cell of such a disease stays a disagreement (freeze bundle item 8).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.passcheck import load_checked_pass  # noqa: E402
from zrh.reliability import blind_sample, reliability_summary  # noqa: E402
from zrh.workbook import TABLE_KEYS as KEYS  # noqa: E402
from zrh.workbook import blind_units, compare, long_universe, norm_value, write_author_workbook  # noqa: E402
from zrh.xlsafe import safe_frame  # noqa: E402

STRATA = {"facts": ["dimension", "side"], "ratings": ["dimension"], "state_matrix": ["disease_id"],
          "universe": ["column"]}
DETAIL = {"facts": ["quote", "source_id", "pdf_page"], "ratings": ["rationale"],
          "state_matrix": ["instrument", "instrument_date", "quote", "source_id", "pdf_page"],
          "universe": []}


def main(root: Path = REPO_ROOT, table: str = "facts", pilot: bool = False) -> int:
    if not pilot:
        raise SystemExit("only --pilot is implemented")
    root = Path(root)
    key, field = KEYS[table]
    p1 = load_checked_pass(root, table, "pass1")
    p2 = load_checked_pass(root, table, "pass2")
    if table == "universe":
        p1, p2 = long_universe(p1), long_universe(p2)

    cmp_ = compare(p1, p2, key, field)
    n_both_blank = n_missing_key = None
    if table == "universe":  # R58: both blank = nothing to compare; one blank = disagreement (kept)
        blank = (cmp_["pass1"] == "") & (cmp_["pass2"] == "")
        in_both = cmp_["disease_id"].isin(set(p1["disease_id"]) & set(p2["disease_id"]))
        n_both_blank = int((blank & in_both).sum())
        n_missing_key = int((blank & ~in_both).sum())
        missing = sorted(set(cmp_.loc[~in_both, "disease_id"]))
        if missing:
            print(f"universe: disease(s) in one pass only: {missing}")
        cmp_ = cmp_[~blank].reset_index(drop=True)
    (root / "data" / "extraction").mkdir(parents=True, exist_ok=True)
    safe_frame(cmp_).to_csv(root / "data" / "extraction" / f"compare_{table}.csv", index=False)

    # reliability
    rel = reliability_summary(table, list(cmp_["pass1"].map(norm_value)), list(cmp_["pass2"].map(norm_value)),
                              cmp_, n_both_blank, n_missing_key)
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
