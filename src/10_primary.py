"""Primary analyses P1-P3 from the adjudicated tables.

Run: python -I src/10_primary.py --run {pilot,full} [--root <repo root>]

Reads <run>/adjudicated/universe.csv and ratings.csv (zrh.runs.run_paths) and writes, under the run's outputs
folder (pilot: outputs/, full: outputs/full/): p1_flow.json, p1_crosswalk.csv, p2_coverage.json, p3_heatmap.csv,
p3_counts.csv, p3_g2_diseases.csv (G2 applied for P3). Everything is computed before anything is written: a universe that is not fully
classified (the released pilot's is partly blank) stops the run with the `not_classified` message and no file is
written. DEVIATIONS DEV-16: the full run treats an in-scope disease whose host stratum the author left
`not_classified` (blank) as G2 treats `wildlife_vector_only` (zrh.primary host_unclassified="exempt"); the pilot
keeps the stop.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.primary import (_check_columns, apply_g2, check_g1, coverage, crosswalk, flow_counts, g2_table, heatmap)  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402


def _read(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"missing {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def compute(universe: pd.DataFrame, ratings: pd.DataFrame, host_unclassified: str = "stop") -> dict:
    for df, kind in ((universe, "universe"), (ratings, "ratings")):
        _check_columns(df, kind)  # a named error before any column is read
    hu = host_unclassified
    flow = flow_counts(universe, hu)  # raises on an unclassified universe, before anything else
    cw, cov = crosswalk(universe, hu), coverage(universe, hu)
    # Plan: "Out-of-scope rows are dropped" (P2-R17): ratings of out-of-scope diseases are dropped and counted
    # (p1_flow.json `n_ratings_dropped_out_of_scope`); a ratings disease absent from the universe, or an in-scope
    # disease without ratings, fails closed.
    in_scope = set(universe.loc[universe["in_scope"] == "yes", "disease_id"])
    known = set(universe["disease_id"])
    have = set(ratings["disease_id"])
    if have - known:
        raise ValueError(f"ratings for disease(s) not in the universe: {sorted(have - known)}")
    if in_scope - have:
        raise ValueError(f"in-scope disease(s) with no ratings rows: {sorted(in_scope - have)}")
    keep = ratings["disease_id"].isin(in_scope)
    flow["n_ratings_dropped_out_of_scope"] = int((~keep).sum())
    ratings = ratings[keep].reset_index(drop=True)
    check_g1(ratings, universe)
    g2 = apply_g2(ratings, universe, hu)
    mat, counts = heatmap(g2)
    return {"g2": g2_table(g2), "flow": flow, "crosswalk": cw, "coverage": cov, "heatmap": mat, "counts": counts}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_run_argument(ap)
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    paths = run_paths(args.root, args.run)
    universe = _read(paths.adjudicated_dir / "universe.csv")
    ratings = _read(paths.adjudicated_dir / "ratings.csv")
    try:
        res = compute(universe, ratings, "exempt" if args.run == "full" else "stop")  # DEV-16
    except ValueError as e:
        raise SystemExit(f"10_primary --run {args.run}: {e}")
    out = paths.outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    (out / "p1_flow.json").write_text(json.dumps(res["flow"], indent=2) + "\n", encoding="utf-8")
    res["crosswalk"].to_csv(out / "p1_crosswalk.csv", index=False)
    (out / "p2_coverage.json").write_text(json.dumps(res["coverage"], indent=2) + "\n", encoding="utf-8")
    res["heatmap"].to_csv(out / "p3_heatmap.csv")
    res["counts"].to_csv(out / "p3_counts.csv")
    res["g2"].to_csv(out / "p3_g2_diseases.csv", index=False)
    print(f"wrote P1-P3 to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
