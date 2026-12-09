"""Full run: release the disagreements of one table, only after the author has returned its blind workbook.

Run: python -I src/02c_release_disagreements.py --run full --table {facts,ratings,universe}

The documented blind-release sequence (plan section 6, R60; Review Focus 2), logged with the sha256 of each file in
data/extraction/full/author_release_log.csv (zrh.runs.log_release):
1. 02_compare_passes.py --run full writes data_local/author/full/<table>_blind.xlsx  -> blind_written
2. the author fills it, typing each value directly (decision_entry = author_direct)
3. this script checks it is complete and valid                                       -> blind_returned
   and only then writes data_local/author/full/<table>_disagreements.xlsx           -> disagreements_written
   (sheets `disagreements` with both passes' values and detail, and for facts `ocr_confirm`, the OCR-only quotes)
4. 03_author_agreement.py --run full reads both files                                -> disagreements_returned

Refuses (nothing written, nothing logged) while any blind author cell is blank or invalid, when the blind workbook
was not written by step 1 (no blind_written line for it), when its units are not the ones drawn from the passes,
when the passes no longer give the compare CSV of step 1, or when the disagreement workbook already exists (it is
written once). The pilot has no release sequence: its single workbook was released whole (R60).
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.passcheck import load_pass_pair  # noqa: E402
from zrh.runs import add_run_argument, log_release, logged_file, release_events, resolve_run, run_paths  # noqa: E402
from zrh.workbook import (TABLE_KEYS, blind_blank_cells, compare_passes, read_blind_workbook,  # noqa: E402
                          release_frames, write_disagreement_workbook)
from zrh.xlsafe import safe_frame  # noqa: E402

TABLES = ("facts", "ratings", "universe", "state_matrix")  # state_matrix: Phase 3 (ADD-10)


def _keys(df: pd.DataFrame, key: list[str]) -> list[tuple[str, ...]]:
    return sorted(tuple(str(r[c]) for c in key) for _, r in df.iterrows())


def main(root: Path = REPO_ROOT, run: str | None = None, table: str = "facts") -> int:
    run = resolve_run(run)
    if run != "full":
        raise SystemExit("02c_release_disagreements is for a full run only; the pilot workbook was released whole "
                         "(blinding not verifiable, R60)")
    root, paths = Path(root), run_paths(root, run)
    blind = paths.author_dir / f"{table}_blind.xlsx"
    out = paths.author_dir / f"{table}_disagreements.xlsx"
    if out.exists():
        raise SystemExit(f"{out.name} already exists; the disagreement workbook is written once, not overwriting")
    written = [e for e in release_events(paths.release_log, table) if e["event"] == "blind_written"]
    if not written or logged_file(paths.release_log, written[-1]) != blind.resolve():
        raise SystemExit(f"no blind_written line for {blind.name} in the release log; run "
                         f"02_compare_passes.py --run full --table {table} first")
    blank = blind_blank_cells(blind)
    if blank is None:
        raise SystemExit(f"{blind.name} not returned: the file, its sheet blind_sample or an author column is "
                         "missing")
    if blank:
        raise SystemExit(f"{blind.name} not returned: every blind unit needs author_value, author_note and "
                         "decision_entry before any disagreement is released; blank cells:\n" + "\n".join(blank))
    try:
        returned = read_blind_workbook(blind, table)
    except ValueError as e:
        raise SystemExit(f"{blind.name} not returned (invalid entries): {e}")

    # rebuild the disagreements from the passes, and check they still give step 1's compare and blind units
    (p1, qc1), (p2, qc2) = load_pass_pair(root, table, run, with_quote_check=True)
    cmp_, p1, p2, _, _ = compare_passes(p1, p2, table, strict=True)
    on_disk = pd.read_csv(paths.compare_dir / f"compare_{table}.csv", dtype=str, keep_default_na=False)
    now = safe_frame(cmp_).astype(str)
    if list(on_disk.columns) != list(now.columns) or not on_disk.equals(now.reset_index(drop=True)):
        raise SystemExit(f"the passes no longer give compare_{table}.csv of the blind release; the passes or the "
                         "compare changed after the blind workbook was written")
    dis, sample, ocr = release_frames(cmp_, p1, p2, table, qc1, qc2)
    key = TABLE_KEYS[table][0]
    if _keys(returned, key) != _keys(sample, key):
        raise SystemExit(f"{blind.name}: its units are not the blind sample drawn from the passes; not releasing")

    log_release(paths.release_log, table, "blind_returned", blind)
    write_disagreement_workbook(dis, out, ocr=ocr)
    log_release(paths.release_log, table, "disagreements_written", out)
    n_ocr = 0 if ocr is None else len(ocr)
    print(f"{table}: blind workbook returned ({len(returned)} units); released {out.name}: {len(dis)} "
          f"disagreements, {n_ocr} OCR quotes to confirm")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, choices=TABLES)
    add_run_argument(ap)
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args()
    sys.exit(main(run=a.run, table=a.table))
