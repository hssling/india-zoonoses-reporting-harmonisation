"""The analysis plan must name every pre-specified analysis and the fixed values it depends on.

The rule hash is taken from the COMMITTED blob (`git show HEAD:src/zrh/rule.py`), not from the working
file, because core.autocrlf can change the working-copy bytes on Windows. If rule.py is changed and
committed, this test fails until the plan is updated (and the change logged in docs/DEVIATIONS.md).
"""
import hashlib
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLAN = REPO / "docs" / "ANALYSIS_PLAN.md"

ANALYSES = ([f"P{i}" for i in range(1, 5)] + [f"A{i}" for i in range(1, 7)]
            + [f"S{i}" for i in range(1, 7)] + [f"R{i}" for i in range(1, 5)])
FIXED = ("2026-12-31", "20261206", "cfbecbf")
# Rulings R41, R43, R44 settled the former open items O1-O5 (R41-R46).
SETTLED = ("rank-order-centroid", "Jaccard", "TfidfVectorizer")


def _committed_rule_sha256() -> str:
    blob = subprocess.run(["git", "show", "HEAD:src/zrh/rule.py"], cwd=REPO,
                          capture_output=True, check=True).stdout
    return hashlib.sha256(blob).hexdigest()


def _has_token(text: str, token: str) -> bool:
    return re.search(rf"(?<![A-Za-z0-9_]){re.escape(token)}(?![A-Za-z0-9_])", text) is not None


def test_plan_names_every_analysis():
    assert PLAN.exists(), "docs/ANALYSIS_PLAN.md is missing"
    text = PLAN.read_text(encoding="utf-8")
    missing = [t for t in ANALYSES if not _has_token(text, t)]
    assert not missing, f"plan does not name: {missing}"
    absent = [v for v in FIXED if v not in text]
    assert not absent, f"plan lacks fixed values: {absent}"
    unsettled = [v for v in SETTLED if v not in text]
    assert not unsettled, f"plan lacks settled methods: {unsettled}"
    assert "O1." not in text, "open item O1 is still listed; R41 settled it"
    sha = _committed_rule_sha256()
    assert sha in text, f"plan does not carry the committed sha256 of src/zrh/rule.py ({sha})"
