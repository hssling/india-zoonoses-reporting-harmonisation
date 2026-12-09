"""A5 and sensitivity analyses S1, S2, S3, S6: repeats of P2, A1, A4 and Table 1 (analysis plan section 5, table
R50), each reported as the difference from the primary. S4 and S5 are in src/13_index.py (they change ratings
only; Table 1 reads the universe and dimension-4 facts, not ratings, so S5 leaves Table 1 unchanged).

Run: python -I src/17_sensitivity.py [--root <repo root>]
Writes outputs/full/sensitivity_summary.json and per-variant CSVs (sens_<variant>_a1_overlap.csv,
sens_<variant>_a4_diff.csv, sens_<variant>_table1.csv).

A4 under a variant (DEVIATIONS DEV-18): diseases entering the scope have no ratings (they were outside the primary
universe) and are listed, not ranked; under S3 dimension 1 of a disease that gains an animal listing is re-rated by
the manual 6.1 D1 rule (a species- or agent-restricted entry makes that side restricted, so a listed human side gives
`partly_aligned`), other dimensions as adjudicated; under S6 the merged disease is listed, not ranked (its
dimensions 2-10 would need re-extraction).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.benchmarks import conformity, conformity_summary, overlaps  # noqa: E402
from zrh.index import a4_tables, diff_tables, prepare_ratings  # noqa: E402
from zrh.primary import _block  # noqa: E402
from zrh.sensitivity import S3_MAP, VARIANTS, variant_universe  # noqa: E402
from zrh.table1 import table1  # noqa: E402

REPEATS = {"A5": ("P2", "A1"), "S1a": ("P2", "A1", "A4", "Table 1"), "S1b": ("P2", "A1", "A4", "Table 1"),
           "S2": ("P2", "A1", "A4", "Table 1"), "S3": ("P2", "A1", "A4", "Table 1"),
           "S6": ("P2", "A1", "A4", "Table 1")}


def _read(p: Path) -> pd.DataFrame:
    if not p.exists():
        raise SystemExit(f"missing {p}")
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def p2(u: pd.DataFrame) -> dict:
    ins = u[u["in_scope"] == "yes"]
    return {"all": _block(ins), "priority": _block(ins[ins["on_priority"] == "yes"])}


def _p2_diff(a: dict, b: dict) -> dict:
    return {blk: {k: (b[blk][k]["n"] - a[blk][k]["n"]) for k in ("both", "human_only", "animal_only", "neither")}
            | {"n_in_scope": b[blk]["n_in_scope"] - a[blk]["n_in_scope"]} for blk in ("all", "priority")}


def a4_variant(name, u, ratings, primary_tab):
    rated_ids = set(ratings["disease_id"])
    entering = sorted(set(u.loc[u["in_scope"] == "yes", "disease_id"]) - rated_ids)
    v = u.copy()
    v.loc[v["disease_id"].isin(entering), "in_scope"] = "no"  # no ratings: listed, not ranked (DEV-18)
    rated, _ = prepare_ratings(v, ratings[ratings["disease_id"].isin(set(v["disease_id"]))])
    rerated = []
    if name == "S3":
        idx = v.set_index("disease_id")
        for broad in sorted(set(S3_MAP.values())):
            if broad not in idx.index or idx.at[broad, "in_scope"] != "yes":
                continue
            human = idx.at[broad, "on_idsp_p"] == "yes" or idx.at[broad, "on_idsp_l"] == "yes"
            m = (rated["disease_id"] == broad) & (rated["dimension"].astype(str) == "1")
            if human and idx.at[broad, "on_animal_schedule"] == "yes" and rated.loc[m, "rating"].iloc[0] != "aligned":
                old = rated.loc[m, "rating"].iloc[0]
                rated.loc[m, "rating"] = "partly_aligned"
                rerated.append({"disease_id": broad, "dimension": 1, "primary": old, "S3": "partly_aligned"})
    tab = a4_tables(v, rated)["index"]
    return tab, diff_tables(primary_tab, tab), entering, rerated


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    a = ap.parse_args(argv)
    adj = a.root / "data" / "extraction" / "full" / "adjudicated"
    out = a.root / "outputs" / "full"
    universe, ratings, facts = (_read(adj / f"{t}.csv") for t in ("universe", "ratings", "facts"))
    base_p2, base_a1 = p2(universe), overlaps(universe).set_index(["list_a", "list_b"])
    base_t1 = table1(universe, facts, "literal")
    rated0, _ = prepare_ratings(universe, ratings)
    base_a4 = a4_tables(universe, rated0)["index"]
    summary = {"plan_section": "5 (A5, S1-S3, S6; table R50)", "status": "provisional (pre-cut-off)",
               "note": "differences from the primary; no p-values or intervals (plan section 9)", "variants": {}}
    for name in VARIANTS:
        u = variant_universe(universe, name)
        ins0 = set(universe.loc[universe["in_scope"] == "yes", "disease_id"])
        ins1 = set(u.loc[u["in_scope"] == "yes", "disease_id"])
        rec = {"repeats": list(REPEATS[name]), "n_in_scope": len(ins1), "entered": sorted(ins1 - ins0),
               "left": sorted(ins0 - ins1), "undecidable_rows": u.attrs.get("unknown", []),
               "not_applied": u.attrs.get("not_applied", [])}
        rec["P2_diff"] = _p2_diff(base_p2, p2(u))
        ov = overlaps(u)
        ov.to_csv(out / f"sens_{name}_a1_overlap.csv", index=False)
        j = ov.set_index(["list_a", "list_b"])["jaccard"]
        rec["A1_jaccard_diff"] = {f"{x}|{y}": round(float(j[(x, y)] - base_a1.at[(x, y), "jaccard"]), 4)
                                  for (x, y) in j.index if abs(j[(x, y)] - base_a1.at[(x, y), "jaccard"]) > 1e-9}
        rec["A1_india_human_vs_animal_jaccard"] = round(float(j[("india_human", "india_animal")]), 4)
        if "A4" in REPEATS[name]:
            tab, dif, entering, rerated = a4_variant(name, u, ratings, base_a4)
            dif.to_csv(out / f"sens_{name}_a4_diff.csv", index=False)
            both = dif.dropna(subset=["index_equal_primary", "index_equal_alt"])
            moved = both[(both["index_equal_change"].abs() > 1e-9) | (both["index_roc_change"].abs() > 1e-9)]
            rank_moved = both[(both["rank_equal_change"] != 0) | (both["rank_roc_change"] != 0)]
            rec["A4"] = {"n_ranked": len(tab), "entered_not_rated": entering, "d1_rerated": rerated,
                         "index_changed": sorted(moved["disease_id"]), "n_rank_changed": len(rank_moved),
                         "max_abs_rank_change_equal": int(both["rank_equal_change"].abs().max()) if len(both) else 0,
                         "ranked_in_primary_only": sorted(dif.loc[dif["index_equal_alt"].isna(), "disease_id"]),
                         "ranked_in_variant_only": sorted(dif.loc[dif["index_equal_primary"].isna(), "disease_id"])}
        if "Table 1" in REPEATS[name]:
            ok = u.copy()
            blank_end = ok["in_scope"].eq("yes") & ~ok["endemicity"].isin(["endemic", "sporadic", "exotic"])
            rec["table1_not_run_blank_endemicity"] = sorted(ok.loc[blank_end, "disease_id"])
            ok.loc[blank_end, "in_scope"] = "no"
            t = table1(ok, facts, "literal")
            t.to_csv(out / f"sens_{name}_table1.csv", index=False)
            m = base_t1.set_index("disease_id")[["rule", "recommendation"]].join(
                t.set_index("disease_id")[["rule", "recommendation"]], how="outer", lsuffix="_primary",
                rsuffix=f"_{name}")
            changed = m[(m["rule_primary"] != m[f"rule_{name}"]) |
                        (m["recommendation_primary"] != m[f"recommendation_{name}"])]
            rec["table1_by_rule"] = t["rule"].value_counts().to_dict()
            rec["table1_changed"] = {d: f"{r.iloc[0]} -> {r.iloc[2]}" for d, r in
                                     changed.fillna("(absent)").iterrows()}
        summary["variants"][name] = rec
    a5c = conformity_summary(conformity(variant_universe(universe, "A5")))
    summary["variants"]["A5"]["A1_conformity"] = a5c
    (out / "sensitivity_summary.json").write_text(json.dumps(summary, indent=2, default=str) + "\n", encoding="utf-8")
    for k, v in summary["variants"].items():
        print(k, "in_scope", v["n_in_scope"], "entered", len(v["entered"]), "left", len(v["left"]),
              "P2 all", v["P2_diff"]["all"], "IND h-a J", v["A1_india_human_vs_animal_jaccard"],
              "A4", {x: (y if not isinstance(y, list) or len(y) < 6 else len(y)) for x, y in v.get("A4", {}).items()},
              "T1 changed", len(v.get("table1_changed", {})))
    return 0


if __name__ == "__main__":
    sys.exit(main())
