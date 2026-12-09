"""Self-check of one stage A pass folder (Phase 2 Task 4a; instruction docs/UNIVERSE_STAGE_A_PROMPT.md).

Run from the repository root: python -I src/04a_check_stage_a.py <folder>
First lists the rows accepted in the ok_ocr tier (an OCR page, or OCR/layout tolerance; Task 4c, ruling P2-R34)
under "ok_ocr (confirm against the page image)", one line each with csv line, source, page and name; these are not
problems. Then prints each problem and a count, or `OK`; exit status 1 on any problem. Reads the folder, data/disease_synonyms.csv and
data_local/text/ only; writes nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.stage_a import A6_EXTRACTORS, A6_SOURCES, check_stage_a_detail  # noqa: E402


def main(argv=None, root: Path = REPO_ROOT) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python -I src/04a_check_stage_a.py <stageA_pass1|stageA_pass2|a6_pass1|a6_pass2 folder>")
        return 2
    folder = Path(argv[0])
    # A6 version-timeline passes (ADD-11) are checked against the A6 source set; every other folder as stage A.
    sets = (A6_SOURCES, A6_EXTRACTORS) if folder.name in A6_EXTRACTORS else ()
    problems, ok_ocr = check_stage_a_detail(folder, Path(root), *sets)
    if ok_ocr:
        print(f"ok_ocr (confirm against the page image): {len(ok_ocr)} row(s)")
        for r in ok_ocr:
            print(f"  candidates.csv csv_line {r['csv_line']}: {r['source_id']} p{r['pdf_page']} "
                  f"{r['printed_name']!r} ({r['reason']})")
    if not problems:
        print("OK")
        return 0
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
