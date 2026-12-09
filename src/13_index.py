"""A4 harmonisation index and sensitivities S4, S5 (analysis plan section 5; label advanced (pre-specified)).

Run: python -I src/13_index.py --run {pilot,full} [--root <repo root>]

Writes under the run's outputs folder: a4_index.csv, a4_excluded.json, a4_summary.json; s4_a4_diff.csv,
s4_p3_counts.csv, s4_p3_counts_diff.csv, s4_summary.json; s5_a4_diff.csv, s5_p3_counts.csv, s5_p3_counts_diff.csv,
s5_ratings.csv (the S5-rated table for Table 1), s5_summary.json. Nothing is written if a check fails.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.index import (LABEL, N_DRAWS, ROC_ORDER, SEED, a4_tables, counts_diff, diff_tables,  # noqa: E402
                       dirichlet_weights, prepare_ratings, roc_weights, s4_counts)
from zrh.primary import heatmap  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402


def _read(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"missing {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def _sens_summary(section: str, name: str, prim: pd.DataFrame, alt: pd.DataFrame, diff: pd.DataFrame,
                  extra: dict) -> dict:
    both = diff.dropna(subset=["index_equal_change"])
    return {"label": LABEL, "plan_section": section, "sensitivity": name, "n_ranked_primary": len(prim),
            "n_ranked_alt": len(alt),
            "diseases_entering_ranking": sorted(set(alt["disease_id"]) - set(prim["disease_id"])),
            "diseases_leaving_ranking": sorted(set(prim["disease_id"]) - set(alt["disease_id"])),
            "n_index_equal_changed": int((both["index_equal_change"].abs() > 1e-12).sum()),
            "n_rank_equal_changed": int((both["rank_equal_change"] != 0).sum()),
            "max_abs_index_equal_change": round(float(both["index_equal_change"].abs().max()), 4)
            if len(both) else None, **extra}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_run_argument(ap)
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    paths = run_paths(args.root, args.run)
    universe = _read(paths.adjudicated_dir / "universe.csv")
    ratings = _read(paths.adjudicated_dir / "ratings.csv")
    hu = "exempt" if args.run == "full" else "stop"  # DEV-16, as 10_primary
    try:
        prim_r, raw_r = prepare_ratings(universe, ratings, hu)
        draws = dirichlet_weights()
        p = a4_tables(universe, prim_r, draws=draws)
        s4 = a4_tables(universe, prim_r, nd_as_zero=True, draws=draws)
        s5 = a4_tables(universe, raw_r, draws=draws)
        c0 = heatmap(prim_r)[1]
        c4, c5 = s4_counts(c0), heatmap(raw_r)[1]
    except ValueError as e:
        raise SystemExit(f"13_index --run {args.run}: {e}")
    out = paths.outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    f = "%.4f"
    p["index"].to_csv(out / "a4_index.csv", index=False, float_format=f)
    (out / "a4_excluded.json").write_text(json.dumps(
        {"label": LABEL, "plan_section": "section 5, A4 [R46, R54]", **p["excluded"]}, indent=2) + "\n", encoding="utf-8")
    (out / "a4_summary.json").write_text(json.dumps({
        "label": LABEL, "plan_section": "section 5, A4", "n_ranked": len(p["index"]),
        "n_no_scored_dimension": len(p["excluded"]["no_scored_dimension"]),
        "n_d10_only_woah": len(p["excluded"]["d10_only_woah"]), "n_d10_only_ihr": len(p["excluded"]["d10_only_ihr"]),
        "weights": {"equal": 0.1, "roc_order": list(ROC_ORDER), "roc": {str(k): v for k, v in roc_weights().items()},
                    "dirichlet": {"draws": N_DRAWS, "seed": SEED, "concentration": 1}},
        "bottom_quintile": "index <= 20th percentile (linear) of the draw's indices over all ranked diseases, inclusive",
        "median_index_equal": round(float(np.median(p["index"]["index_equal"])), 4),
        "median_index_roc": round(float(np.median(p["index"]["index_roc"])), 4)}, indent=2) + "\n", encoding="utf-8")
    for tag, sec, alt, cnt, name, extra in (
            ("s4", "section 5, S4 (P3, A4)", s4, c4, "not_determinable scored not_aligned (0)", {}),
            ("s5", "section 5, S5 (P3, A4, Table 1)", s5, c5, "wildlife/vector-only scored not_aligned (no G2)",
             {"s5_ratings_file": "s5_ratings.csv"})):
        d = diff_tables(p["index"], alt["index"])
        d.to_csv(out / f"{tag}_a4_diff.csv", index=False, float_format=f)
        alt["index"].to_csv(out / f"{tag}_a4_index.csv", index=False, float_format=f)
        cnt.to_csv(out / f"{tag}_p3_counts.csv")
        counts_diff(c0, cnt).to_csv(out / f"{tag}_p3_counts_diff.csv")
        (out / f"{tag}_summary.json").write_text(json.dumps(
            {**_sens_summary(sec, name, p["index"], alt["index"], d, extra),
             "excluded_alt": alt["excluded"]}, indent=2) + "\n", encoding="utf-8")
    raw_r.to_csv(out / "s5_ratings.csv", index=False)
    print(f"wrote A4, S4, S5 to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
