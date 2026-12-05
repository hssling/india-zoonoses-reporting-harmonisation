"""Self-check for an extraction pass: python -I src/02b_check_pass.py <output folder>

Prints every validation and quote problem (quotes are checked only on rows that validate), or OK.
Exit code 0 when clean, 1 otherwise. Run from the repository root.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.passcheck import check_pass  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: python -I src/02b_check_pass.py <output folder>")
    problems = check_pass(Path(sys.argv[1]), REPO_ROOT)
    print("\n".join(problems) or "OK")
    sys.exit(1 if problems else 0)
