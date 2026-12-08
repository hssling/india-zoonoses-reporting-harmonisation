"""A1 benchmark concordance (list level) from the adjudicated universe.

Run: python -I src/11_benchmarks.py --run {pilot,full} [--root <repo root>]

Writes, under the run's outputs folder: a1_overlap.csv (Jaccard and Sorensen with the counts, the three human-animal
overlaps and each Indian side against each benchmark list), a1_conformity.csv (R48 class per in-scope disease x
Indian side x benchmark) and a1_conformity_summary.json. Every list is restricted to the in-scope universe (R45,
R48). Nothing is written if the universe fails the primary-analysis checks.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.benchmarks import conformity, conformity_summary, overlaps  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402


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
        ov, conf = overlaps(universe), conformity(universe)
    except ValueError as e:
        raise SystemExit(f"11_benchmarks --run {args.run}: {e}")
    out = paths.outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    ov.to_csv(out / "a1_overlap.csv", index=False, float_format="%.4f")
    conf.to_csv(out / "a1_conformity.csv", index=False)
    (out / "a1_conformity_summary.json").write_text(json.dumps(conformity_summary(conf), indent=2) + "\n",
                                                   encoding="utf-8")
    print(f"wrote A1 to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
