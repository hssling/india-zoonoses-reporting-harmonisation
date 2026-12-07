"""Compare the two independent AI extraction passes, compute reliability, build the author workbook.

Run: python -I src/02_compare_passes.py --table {facts,ratings,state_matrix,universe} --run {pilot,full}
(`--pilot` = `--run pilot`). Paths per run: zrh.runs.run_paths.

Pilot (released, v0.1.x): reads data/extraction/pilot/pass1|pass2/<table>.csv. Both passes are validated (and,
for facts and state_matrix, every quote is checked against the cited PDF page) BEFORE comparing; any problem stops
the run with the offending rows. Failed rows go back to the extracting pass, never hand-fixed.
Writes data/extraction/compare_<table>.csv, outputs/reliability_<table>.json and
data_local/author/<table>_author_check.xlsx (never overwritten once the author has filled it; after adjudication
the pilot run therefore stops at that step, its compare CSV and reliability JSON already written).

Full run (Phase 2): reads data/extraction/full/pass1|pass2/<table>.csv under every check (strict). For facts and
ratings each pass must hold exactly the diseases of its batch (`batch_facts.txt` in the pass folder, P2-R88; the universe uses `batch.txt`, one disease_id per
line, written by the controller): otherwise it stops and names each pass's missing and extra disease_ids, and never
compares the intersection. Writes data/extraction/full/compare_<table>.csv, outputs/full/reliability_<table>.json
and ONLY the blind workbook data_local/author/full/<table>_blind.xlsx (sheet `blind_sample`: key and pass 1's
citation), logged as `blind_written` in data/extraction/full/author_release_log.csv. The disagreements and OCR
quotes are released by 02c_release_disagreements.py once the blind workbook is returned (plan section 6, R60).

The universe table is compared in long format, one cell per disease_id x classification column (ruling R51).
Krippendorff's alpha is nominal everywhere, plus ordinal for ratings, dimension-4 timeframe facts and universe
endemicity (ruling R52). A universe cell blank in BOTH passes (not yet classified) is left out of the cells,
agreement, alpha and blind sample and counted as n_both_blank; blank in one pass only is a disagreement (R58).
A universe cell of a disease that only one pass has, left blank by that pass, is left out the same way but counted
as n_missing_key, never as n_both_blank; a filled cell of such a disease stays a disagreement (freeze bundle item 8).
That rule lives in zrh.workbook.blank_universe_cells, shared with the adjudication (final review I2); outside the
pilot the two universe passes must cover the same diseases (a pass that omitted one is returned to it).
A cell coded in one pass only counts as a disagreement in percent agreement AND in nominal alpha (final review C1).
The facts workbook carries an `ocr_confirm` sheet listing every quote matched only in OCR text (`ok_ocr`), for the
author to confirm against the page image (manual 12.6; final review I5). Extraction-rule checks added in v0.1.1
(a fact's source must govern its side, I3) stop a full run and are reported as FLAGGED on the released pilot
passes, which are never altered (R65).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.passcheck import load_pass_pair  # noqa: E402
from zrh.reliability import reliability_summary  # noqa: E402
from zrh.runs import add_run_argument, log_release, resolve_run, run_paths  # noqa: E402
from zrh.workbook import TABLE_KEYS as KEYS  # noqa: E402
from zrh.workbook import (compare_passes, norm_value, release_frames, write_author_workbook,  # noqa: E402
                          write_blind_workbook)
from zrh.xlsafe import safe_frame  # noqa: E402


def blind_path(paths, table: str) -> Path:
    return paths.author_dir / f"{table}_blind.xlsx"


def main(root: Path = REPO_ROOT, table: str = "facts", run: str | None = None, pilot: bool = False) -> int:
    run = resolve_run(run, pilot)
    root, paths = Path(root), run_paths(root, run)
    strict = run == "full"
    if strict and blind_path(paths, table).exists():
        raise SystemExit(f"{blind_path(paths, table).name} exists: the release sequence of {table} has started "
                         "(see the release log); not recomparing. Move it and its log lines first if a rebuild is "
                         "really intended.")
    (p1, qc1), (p2, qc2) = load_pass_pair(root, table, run, with_quote_check=True)
    cmp_, p1, p2, n_both_blank, n_missing_key = compare_passes(p1, p2, table, strict)
    paths.compare_dir.mkdir(parents=True, exist_ok=True)
    safe_frame(cmp_).to_csv(paths.compare_dir / f"compare_{table}.csv", index=False)

    # reliability
    rel = reliability_summary(table, list(cmp_["pass1"].map(norm_value)), list(cmp_["pass2"].map(norm_value)),
                              cmp_, n_both_blank, n_missing_key)
    paths.outputs_dir.mkdir(parents=True, exist_ok=True)
    (paths.outputs_dir / f"reliability_{table}.json").write_text(json.dumps(rel, indent=2), encoding="utf-8")

    # author workbook(s): disagreements with both passes' detail; blind sample from agreed cells only
    dis, sample, ocr = release_frames(cmp_, p1, p2, table, qc1, qc2)
    if strict:  # the blind workbook alone; disagreements wait until it is returned (02c)
        write_blind_workbook(sample, blind_path(paths, table))
        log_release(paths.release_log, table, "blind_written", blind_path(paths, table))
        print(f"{table}: {len(cmp_)} cells, {len(dis)} disagreements (not released), {len(sample)} blind-check "
              f"cells written to {blind_path(paths, table).name}; {rel}")
        return 0
    write_author_workbook(dis, sample, paths.author_dir / f"{table}_author_check.xlsx", ocr=ocr)
    print(f"{table}: {len(cmp_)} cells, {len(dis)} disagreements, {len(sample)} blind-check cells; {rel}")
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--table", required=True, choices=sorted(KEYS))
    add_run_argument(ap)
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args()
    sys.exit(main(table=a.table, run=a.run))
