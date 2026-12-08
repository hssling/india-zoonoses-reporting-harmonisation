"""Self-check for an extraction pass: python -I src/02b_check_pass.py [--stage universe|state] <output folder>

--stage state: the State stage check of docs/STATE_STAGE_PROMPT.md (Phase 3; ADD-10; zrh.passcheck.check_state_stage).

Prints every validation and quote problem (quotes are checked only on rows that validate), or OK.
Exit code 0 when clean, 1 otherwise. Run from the repository root.

Without --stage: the six-file check of docs/EXTRACTION_PROMPT.md (zrh.passcheck.check_pass), unchanged.
--stage universe: the universe stage B check of docs/UNIVERSE_STAGE_B_PROMPT.md (Task 4d, ruling P2-R48; addendum
ADD-3; zrh.passcheck.check_universe_stage): universe.csv, universe_sources.csv and notes.md only, and in a full run
universe.csv holds exactly the ids of the folder's batch.txt (the universe's pass-level file; facts and ratings use batch_facts.txt, checked by 02_compare_passes and 05_batches); a facts, ratings or state_matrix file is a problem.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.passcheck import check_pass, check_state_stage, check_universe_stage  # noqa: E402

STAGES = {"universe": check_universe_stage, "state": check_state_stage}
USAGE = "usage: python -I src/02b_check_pass.py [--stage universe|state] <output folder>"


def main(argv=None, root: Path = REPO_ROOT) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    check = check_pass
    if len(argv) == 3 and argv[0] == "--stage" and argv[1] in STAGES:
        check, argv = STAGES[argv[1]], argv[2:]
    if len(argv) != 1 or argv[0].startswith("--"):
        raise SystemExit(USAGE)
    problems = check(Path(argv[0]), Path(root))
    print("\n".join(problems) or "OK")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
