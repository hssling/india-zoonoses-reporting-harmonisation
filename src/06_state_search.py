"""Consolidate the State tracer searches (docs/SEARCH_PROTOCOL.md; DEVIATIONS ADD-8, ADD-9).

Run: python -I src/06_state_search.py [--write] [--root <repo root>]

Reads data_local/state_search/<stem>/{search_log,candidates}.csv for the 36 States/UTs and checks the log against
the protocol (zrh.state_search.log_problems). Without --write it only reports. With --write (refused while any
State is missing or any check fails) it writes data/state_search_log.csv (released with the data),
data/state_candidates.csv, and appends to data/source_seed.csv one `state` row per new located or doubtful document
URL; archive them with python -I src/01_register_sources.py --only <ids>.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.state_search import collect, log_problems, seed_rows  # noqa: E402


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    ap.add_argument("--write", action="store_true")
    args = ap.parse_args(argv)
    root = Path(args.root)
    log, cands, missing = collect(root)
    probs = log_problems(log)
    print(f"{log['state'].nunique() if len(log) else 0} States, {len(log)} log rows, {len(cands)} candidates; "
          f"missing: {', '.join(missing) or 'none'}")
    for p in probs:
        print("  PROBLEM", p)
    if not args.write:
        return 1 if probs else 0
    if missing or probs:
        raise SystemExit("06_state_search: not written (States missing or log problems)")
    data = root / "data"
    log.to_csv(data / "state_search_log.csv", index=False)
    cands.to_csv(data / "state_candidates.csv", index=False)
    seed_path = data / "source_seed.csv"
    seed = pd.read_csv(seed_path, dtype=str, keep_default_na=False)
    new = seed_rows(cands)
    new = new[~new["url"].isin(seed["url"]) & ~new["source_id"].isin(seed["source_id"])]
    if len(new):
        pd.concat([seed, new[seed.columns]], ignore_index=True).to_csv(seed_path, index=False)
    print(f"wrote state_search_log.csv, state_candidates.csv; {len(new)} new seed row(s): "
          + ",".join(new["source_id"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
