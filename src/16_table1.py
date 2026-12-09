"""Table 1: the proposed harmonised list (analysis plan section 7), under both readings of DEV-17.

Run: python -I src/16_table1.py [--root <repo root>]
Reads data/extraction/full/adjudicated/universe.csv and facts.csv; writes outputs/full/table1_literal.csv,
table1_as_wildlife_vector_only.csv and table1_summary.json (counts by rule, recommendation and gap per reading, and
the diseases whose result differs between the readings). Author overrides (plan section 7), if any, are applied
from data/extraction/full/adjudicated/table1_overrides.csv (disease_id, action add|remove, rationale) and labelled.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.table1 import HOST_UNCLASSIFIED_READINGS, table1  # noqa: E402


def _read(p: Path) -> pd.DataFrame:
    if not p.exists():
        raise SystemExit(f"missing {p}")
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def _overrides(t: pd.DataFrame, ov: pd.DataFrame | None) -> pd.DataFrame:
    t = t.assign(override="", override_rationale="")
    if ov is None:
        return t
    for r in ov.itertuples():
        if r.action not in ("add", "remove") or not str(r.rationale).strip():
            raise SystemExit(f"override for {r.disease_id}: action must be add/remove with a written rationale")
        m = t["disease_id"] == r.disease_id
        if not m.any():
            raise SystemExit(f"override for {r.disease_id}: not an in-scope disease")
        t.loc[m, ["override", "override_rationale"]] = [r.action, r.rationale]
    return t


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    a = ap.parse_args(argv)
    adj = a.root / "data" / "extraction" / "full" / "adjudicated"
    universe, facts = _read(adj / "universe.csv"), _read(adj / "facts.csv")
    ov = _read(adj / "table1_overrides.csv") if (adj / "table1_overrides.csv").exists() else None
    out = a.root / "outputs" / "full"
    out.mkdir(parents=True, exist_ok=True)
    tables = {k: _overrides(table1(universe, facts, k), ov) for k in HOST_UNCLASSIFIED_READINGS}
    summary = {"plan_section": "7", "status": "provisional (pre-cut-off)", "n_overrides": 0 if ov is None else len(ov)}
    for k, t in tables.items():
        t.to_csv(out / f"table1_{k}.csv", index=False)
        summary[k] = {"n": len(t), "by_rule": t["rule"].value_counts().to_dict(),
                      "by_recommendation": t["recommendation"].value_counts().to_dict(),
                      "by_gap": t["gap"].value_counts().to_dict()}
    a_, b_ = (tables[k].set_index("disease_id") for k in HOST_UNCLASSIFIED_READINGS)
    diff = a_.index[(a_["rule"] != b_["rule"]) | (a_["recommendation"] != b_["recommendation"])]
    summary["differ_between_readings"] = sorted(diff)
    (out / "table1_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
