"""Union of the two stage A candidate listings (Phase 2 Task 4a).

Run: python -I src/04b_stage_a_union.py --run full
Reads data/extraction/full/stageA_pass1/ and stageA_pass2/ and the controller's page-image confirmations,
data/extraction/full/stageA_image_confirmations.csv (Task 4c fix round 2, ruling P2-R40), and refuses, naming each
row, when: a pass has any problem other than a printed name not found on its page (a NAME problem); a NAME problem,
or a row accepted under the OCR or layout tolerance, has no confirmation row of the same pass, csv_line, source_id,
pdf_page and printed_name with result `confirmed` (a matching row with another result refuses too; `checker_status`
in the file is informational and not matched); or the confirmations file is missing or malformed. A row exact on an
OCR page needs no confirmation.

Writes data/extraction/full/stageA_compare.csv: one row per (source_id, union key of printed_name) with each pass's
list part, page, disease_id and proposed_id, `in_pass1`/`in_pass2`, `mapping_agree`, and `ok_ocr_pass1`/`ok_ocr_pass2`:
the reason of that pass's row, empty (exact on a text layer), `exact_ocr`, `ocr_tolerance`, `layout` or
`image_confirmed` (a NAME problem cleared by the confirmations file), one value per pass row joined by ' | '. It prints
the row counts per source per pass, the rows in one pass only, the mapping disagreements and the distinct mapped ids
and proposals. The candidate set is NOT written here: the controller writes the synonym rows first (a commit of its
own, manual 8.1).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.runs import run_paths  # noqa: E402
from zrh.stage_a import (CONFIRMATIONS, STAGE_A_SOURCES, add_reason_columns, check_stage_a_full,  # noqa: E402
                          gate_stage_a, read_candidates, read_confirmations, union_counts, union_passes,
                          union_warnings)
from zrh.xlsafe import safe_frame  # noqa: E402

PASSES = ("stageA_pass1", "stageA_pass2")


def main(root: Path = REPO_ROOT, run: str | None = None) -> int:
    if run != "full":
        raise SystemExit(f"stage A is a full-run step: use --run full (got {run!r})")
    root, paths = Path(root), run_paths(root, "full")
    checked = {name: check_stage_a_full(paths.pass_dir(name), root) for name in PASSES}
    try:
        confirmations = read_confirmations(paths.run_dir / CONFIRMATIONS)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(f"the page-image confirmations cannot be used: {exc}") from exc
    refusals, rows = gate_stage_a(checked, confirmations)
    if refusals:
        raise SystemExit("a stage A pass fails its check or lacks a page-image confirmation (return the folder to the "
                         "pass, never repair it by hand):\n" + "\n".join(refusals))
    p1, p2 = (read_candidates(paths.pass_dir(n)) for n in PASSES)
    union = add_reason_columns(union_passes(p1, p2), rows[PASSES[0]], rows[PASSES[1]])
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
