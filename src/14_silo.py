"""A2 structural silo analysis (analysis plan section 5, A2).

Run: python -I src/14_silo.py --run {pilot,full} [--root <repo root>]

Writes a2_silo.json (per system: nodes, sectors, edge weights, Q_obs, null values, share, n_labellings, label,
plan_section, notes) and a2_edges.csv under the run's outputs folder. Share = "structural permutation share, not a
sampling inference".
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402
from zrh.silo import silo_all  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    add_run_argument(ap)
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    args = ap.parse_args(argv)
    paths = run_paths(args.root, args.run)
    src = paths.adjudicated_dir / "universe.csv"
    if not src.exists():
        raise SystemExit(f"missing {src}")
    universe = pd.read_csv(src, dtype=str, keep_default_na=False)
    try:
        res = silo_all(universe)
    except ValueError as e:
        raise SystemExit(f"14_silo --run {args.run}: {e}")
    out = paths.outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    (out / "a2_silo.json").write_text(json.dumps(res, indent=2, allow_nan=True) + "\n", encoding="utf-8")
    rows = [{"system": s, **e} for s, d in res["systems"].items() for e in d["edges"]]
    pd.DataFrame(rows).to_csv(out / "a2_edges.csv", index=False, float_format="%.4f")
    print(f"wrote A2 to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
