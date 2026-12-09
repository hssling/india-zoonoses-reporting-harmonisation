"""A3 case-definition element coding for the priority zoonoses (analysis plan section 5 A3).

Run: python -I src/15_casedef.py --run full [--root <repo root>]

Reads the adjudicated universe, facts and ratings and data_local/text/. Writes, under the run's outputs folder:
a3_elements.csv (manual 7.1 element scores per priority disease), a3_ratings_d5_7.csv (adjudicated ratings of
dimensions 5-7, G2 applied as in 10_primary), a3_tfidf.csv (exploratory, secondary TF-IDF cosine, human vs animal)
and a3_summary.json.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.casedef import element_table, page_documents, ratings_table, tfidf_cosine_table  # noqa: E402
from zrh.primary import apply_g2  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402


def _read(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise SystemExit(f"missing {path}")
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_run_argument(ap)
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    paths = run_paths(args.root, args.run)
    universe = _read(paths.adjudicated_dir / "universe.csv")
    facts = _read(paths.adjudicated_dir / "facts.csv")
    ratings = _read(paths.adjudicated_dir / "ratings.csv")
    hu = "exempt" if args.run == "full" else "stop"  # DEV-16
    diseases = sorted(universe.loc[(universe.on_priority == "yes") & (universe.in_scope == "yes"), "disease_id"])
    in_scope = set(universe.loc[universe.in_scope == "yes", "disease_id"])
    try:
        g2 = apply_g2(ratings[ratings.disease_id.isin(in_scope)].reset_index(drop=True), universe, hu)
        elements = element_table(facts, diseases)
        rt = ratings_table(elements, ratings, g2)
        docs = page_documents(facts, diseases, args.root / "data_local" / "text")
        tf = tfidf_cosine_table(docs, diseases)
    except (ValueError, KeyError) as e:
        raise SystemExit(f"15_casedef --run {args.run}: {e}")
    out = paths.outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    elements.to_csv(out / "a3_elements.csv", index=False)
    rt.to_csv(out / "a3_ratings_d5_7.csv", index=False)
    tf.to_csv(out / "a3_tfidf.csv", index=False)
    comp = tf[tf.cosine != "not computable"]
    summary = {
        "label": "advanced (pre-specified)", "plan_section": "5 A3 (R44, R53, R57; manual 7.1)",
        "n_priority_diseases": len(diseases),
        "n_element_rows": len(elements),
        "element_score_counts": {k: int(v) for k, v in elements["score"].fillna(-1).map(
            {-1.0: "excluded_both_none", 0.0: "0", 0.5: "0.5", 1.0: "1"}).value_counts().items()},
        "n_ratings_inconsistent_with_elements": int((~rt.consistent_with_elements).sum()),
        "tfidf": {"n_computable": len(comp), "n_not_computable": len(tf) - len(comp),
                  "cosines": {r.disease_id: r.cosine for r in tf.itertuples()},
                  "note": "TF-IDF is exploratory and secondary (plan A3); no p-value or interval."},
    }
    (out / "a3_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(f"wrote A3 to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
