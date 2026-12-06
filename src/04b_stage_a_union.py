"""Union of the two stage A candidate listings (Phase 2 Task 4a).

Run: python -I src/04b_stage_a_union.py --run full
Reads data/extraction/full/stageA_pass1/ and stageA_pass2/ (refused unless both pass zrh.stage_a.check_stage_a) and
writes data/extraction/full/stageA_compare.csv: one row per (source_id, normalised printed_name) with each pass's list
part, page, disease_id and proposed_id, `in_pass1`/`in_pass2`, `mapping_agree`, and `ok_ocr_pass1`/`ok_ocr_pass2`
(`yes` when that pass's row was accepted in the checker's ok_ocr tier, to be confirmed against the page image; Task 4c,
ruling P2-R34). It prints the row counts per source per pass, the rows in one pass only, the mapping disagreements and the distinct mapped ids and proposals. The candidate
set is NOT written here: the controller writes the synonym rows first (a commit of its own, manual 8.1).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.runs import run_paths  # noqa: E402
from zrh.stage_a import (STAGE_A_SOURCES, add_ok_ocr_flags, check_stage_a_detail, read_candidates,  # noqa: E402
                          union_counts, union_passes, union_warnings)
from zrh.xlsafe import safe_frame  # noqa: E402

PASSES = ("stageA_pass1", "stageA_pass2")


def main(root: Path = REPO_ROOT, run: str | None = None) -> int:
    if run != "full":
        raise SystemExit(f"stage A is a full-run step: use --run full (got {run!r})")
    root, paths = Path(root), run_paths(root, "full")
    checked = {name: check_stage_a_detail(paths.pass_dir(name), root) for name in PASSES}
    problems = [f"{name}: {p}" for name in PASSES for p in checked[name][0]]
    if problems:
        raise SystemExit("a stage A pass fails its check (return the folder to the pass, never repair it by hand):\n"
                         + "\n".join(problems))
    p1, p2 = (read_candidates(paths.pass_dir(n)) for n in PASSES)
    union = add_ok_ocr_flags(union_passes(p1, p2), checked[PASSES[0]][1], checked[PASSES[1]][1])
    paths.compare_dir.mkdir(parents=True, exist_ok=True)
    safe_frame(union).to_csv(paths.compare_dir / "stageA_compare.csv", index=False)
    c = union_counts(p1, p2, union)
    print("rows per source (pass1 / pass2):")
    for s in STAGE_A_SOURCES:
        print(f"  {s}: {c['rows_per_source_pass1'][s]} / {c['rows_per_source_pass2'][s]}")
    print(f"rows in one pass only: {c['in_one_pass_only']}")
    print(f"mapping disagreements: {c['mapping_disagreements']}")
    print(f"distinct mapped ids: {c['distinct_mapped_ids']}")
    print(f"distinct proposals: {c['distinct_proposals']}")
    warnings = union_warnings(union)
    print(f"WARNING list ({len(warnings)}; not failures, for the controller to look at):")
    for w in warnings:
        print(f"  {w}")
    print(f"{len(union)} union rows written to {(paths.compare_dir / 'stageA_compare.csv').name}")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, choices=("full",))
    return ap.parse_args(argv)


if __name__ == "__main__":
    sys.exit(main(run=parse_args().run))
