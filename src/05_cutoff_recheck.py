"""Cut-off re-check of every archived source and reference capture (plan Task 6).

Run: python -I src/05_cutoff_recheck.py [--root <repo root>] [--dry-run]

Refuses to run before the cut-off 2026-12-09 (DEV-19; Asia/Kolkata) unless --dry-run. Writes data/cutoff_recheck_2026-12-09.csv
(zrh.cutoff.COLUMNS) and saves each changed file's new bytes beside the archived one as <id>.cutoff.<ext>; the
archived files are never replaced and an existing output file is never overwritten. --dry-run fetches and prints
the summary but writes nothing. Each `changed` row needs a DEVIATIONS entry and re-extraction of its affected rows
by both passes (Task 6 step 5); the literature captures are re-run separately with src/04d_capture_literature.py.
"""
import argparse
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.cutoff import CUTOFF, OUT_NAME, before_cutoff, run_recheck  # noqa: E402


def main(argv=None, now: datetime | None = None, fetcher=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    ap.add_argument("--dry-run", action="store_true", help="fetch and report; write nothing (allowed before the cut-off)")
    args = ap.parse_args(argv)
    now = now or datetime.now(timezone.utc)
    if before_cutoff(now) and not args.dry_run:
        raise SystemExit(f"05_cutoff_recheck: the cut-off is {CUTOFF.isoformat()} (Asia/Kolkata); it is "
                         f"{now.astimezone(timezone.utc).isoformat(timespec='minutes')} UTC. Use --dry-run to test.")
    out = Path(args.root) / "data" / OUT_NAME
    if out.exists() and not args.dry_run:
        raise SystemExit(f"05_cutoff_recheck: {out.name} exists; it is never overwritten")
    res = run_recheck(args.root, fetcher=fetcher, save=not args.dry_run)
    counts = res["status"].value_counts().to_dict()
    print(f"{len(res)} sources and captures re-checked: " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))
    for r in res[res["status"] == "changed"].itertuples():
        print(f"  changed {r.source_or_capture_id}: {r.affected_rows or 'no adjudicated row cites it'}")
    if args.dry_run:
        print("dry run: nothing written")
        return 0
    res.to_csv(out, index=False)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
