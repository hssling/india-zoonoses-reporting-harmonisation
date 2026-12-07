"""Split the blind passes into batches and concatenate their outputs (Task 4g; rulings P2-R64, P2-R51; ADD-5;
design: zrh.batches).

  split   --table universe|facts --ids FILE [--pass-dirs PASS1 PASS2] [--max-ids N] [--max-records N]
          Plan the batches of the ids in FILE (one disease_id per line) by the P2-R64 rule (alphabetical, greedy, at
          most N ids (10) and N captured literature records (1,500) a batch; an id over the record cap alone) and
          write, identically for pass1 and pass2, <pass>/stageB_batches/bNN/batch.txt (universe; stage B) or
          <pass>/batches/bNN/batch.txt (facts; Task 5), <pass>/batch.txt (universe) or
          <pass>/batch_facts.txt (facts) (all ids; P2-R88), and the plan
          <run dir>/batches_<table>.csv (batch,disease_id,literature_records). The pass folders default to the full
          run's data/extraction/full/pass1 and pass2. Refuses, writing nothing, if a batch folder already holds pass
          output or a different batch.txt, or the pass batch file or the plan file differs.

  concat  --table universe|facts --pass-dir PASS
          Concatenate ONE pass's batches into its folder: universe -> universe.csv, universe_sources.csv and notes.md
          (joined under "## Batch bNN" headers); facts -> facts.csv and ratings.csv only (P2-R51). Each batch must
          pass 02b's check (--stage universe for universe) and its batch rule first; any refusal writes nothing.
          Reads only PASS (never the other pass's folder).

Exit 0 when done, 1 when refused (the reasons are printed). Run from the repository root:
  python -I src/05_batches.py split --table universe --ids <ids file>
  python -I src/05_batches.py concat --table universe --pass-dir data/extraction/full/pass1
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh import batches as B  # noqa: E402
from zrh.runs import run_paths  # noqa: E402


def _parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="05_batches.py", description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="command", required=True)
    s = sub.add_parser("split")
    s.add_argument("--table", choices=tuple(B.BATCH_ROOTS), required=True)
    s.add_argument("--ids", type=Path, required=True)
    s.add_argument("--pass-dirs", nargs=2, type=Path, metavar=("PASS1", "PASS2"))
    s.add_argument("--max-ids", type=int, default=B.MAX_IDS)
    s.add_argument("--max-records", type=int, default=B.MAX_RECORDS)
    c = sub.add_parser("concat")
    c.add_argument("--table", choices=tuple(B.BATCH_ROOTS), required=True)
    c.add_argument("--pass-dir", type=Path, required=True)
    return ap


def main(argv=None, root: Path = REPO_ROOT) -> int:
    args = _parser().parse_args(sys.argv[1:] if argv is None else list(argv))
    root = Path(root)
    try:
        if args.command == "split":
            paths = run_paths(root, "full")
            pass_dirs = args.pass_dirs or (paths.pass_dir("pass1"), paths.pass_dir("pass2"))
            ids = args.ids.read_text(encoding="utf-8").splitlines()
            plan = B.split(root, args.table, ids, pass_dirs, args.max_ids, args.max_records)
            print(f"split {args.table}: {sum(len(b) for b in plan)} ids in {len(plan)} batches, written to "
                  f"{pass_dirs[0]} and {pass_dirs[1]}")
        else:
            written = B.concat(root, args.table, args.pass_dir)
            print(f"concat {args.table} {args.pass_dir.name}: "
                  + (", ".join(p.name for p in written) if written else "targets already identical, nothing written"))
    except SystemExit as exc:
        if isinstance(exc.code, int) or exc.code is None:
            raise
        print(f"REFUSED: {exc.code}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
