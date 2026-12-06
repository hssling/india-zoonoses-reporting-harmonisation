"""Self-check of one stage A pass folder (Phase 2 Task 4a; instruction docs/UNIVERSE_STAGE_A_PROMPT.md).

Run from the repository root: python -I src/04a_check_stage_a.py <folder>
Prints each problem and a count, or `OK`; exit status 1 on any problem. Reads the folder, data/disease_synonyms.csv and
data_local/text/ only; writes nothing.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.stage_a import check_stage_a  # noqa: E402


def main(argv=None, root: Path = REPO_ROOT) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("usage: python -I src/04a_check_stage_a.py <stageA_pass1|stageA_pass2 folder>")
        return 2
    problems = check_stage_a(Path(argv[0]), Path(root))
    if not problems:
        print("OK")
        return 0
    for p in problems:
        print(p)
    print(f"{len(problems)} problem(s)")
    return 1


if __name__ == "__main__":
    sys.exit(main())
