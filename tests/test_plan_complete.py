"""The analysis plan must name every pre-specified analysis and the fixed values it depends on.

The rule hash is taken from the COMMITTED blob (`git show HEAD:src/zrh/rule.py`), not from the working
file, because core.autocrlf can change the working-copy bytes on Windows. Outside a git checkout (for
example the Zenodo archive) the working file is hashed with CRLF normalised to LF, which gives the same
bytes as the committed blob (controller ruling R54). If rule.py is changed and committed, this test fails
until the plan carries the new hash. Logging the change in docs/DEVIATIONS.md is required by the plan but
is not checked here.
"""
import hashlib
import re
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
PLAN = REPO / "docs" / "ANALYSIS_PLAN.md"

ANALYSES = ([f"P{i}" for i in range(1, 5)] + [f"A{i}" for i in range(1, 7)]
            + [f"S{i}" for i in range(1, 7)] + [f"R{i}" for i in range(1, 5)])
# The coding-manual commit the frozen plan cites: manual v1 (pilot-revised, with the freeze edits), the last commit
# to touch the manual.
MANUAL_COMMIT = "9881406"
FIXED = ("2026-12-31", "20261206", MANUAL_COMMIT)
# Rulings R41, R43, R44 settled the former open items O1-O5 (R41-R46).
SETTLED = ("rank-order-centroid", "Jaccard", "TfidfVectorizer")
APPENDIX = "## Rulings appendix"
# Committed-blob sha256 of src/zrh/rule.py after ruling R55; the plan must carry exactly this value.
RULE_SHA256 = "af6e9b7e727a22b64f2a707fbc8f0a0d6e6fc63f9d25f9eabd10405bfdc2b1e0"


def _git(*args, cwd=REPO):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True).stdout


def _in_git_checkout(repo: Path) -> bool:
    try:
        return _git("rev-parse", "--is-inside-work-tree", cwd=repo).strip() == b"true"
    except (OSError, subprocess.CalledProcessError):
        return False


def rule_sha256(repo: Path = REPO) -> str:
    if _in_git_checkout(repo):
        blob = _git("show", "HEAD:src/zrh/rule.py", cwd=repo)
    else:
        blob = (repo / "src" / "zrh" / "rule.py").read_bytes().replace(b"\r\n", b"\n")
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
    sha = rule_sha256()
    assert sha == RULE_SHA256, f"src/zrh/rule.py changed: sha256 {sha}, test binds {RULE_SHA256}"
    assert RULE_SHA256 in text, f"plan does not carry the sha256 of the committed src/zrh/rule.py ({RULE_SHA256})"


def test_rule_hash_outside_git_normalises_crlf(tmp_path):
    src = tmp_path / "src" / "zrh"
    src.mkdir(parents=True)
    (src / "rule.py").write_bytes(b"a = 1\r\nb = 2\r\n")
    assert rule_sha256(tmp_path) == hashlib.sha256(b"a = 1\nb = 2\n").hexdigest()


def test_cited_manual_commit_is_the_last_to_touch_the_manual():
    if not _in_git_checkout(REPO):
        pytest.skip("not a git checkout")
    last = _git("log", "-1", "--format=%H", "--", "docs/CODING_MANUAL.md").decode().strip()
    assert last.startswith(MANUAL_COMMIT), (
        f"docs/CODING_MANUAL.md was changed after {MANUAL_COMMIT} (last commit {last[:7]}); "
        "update the commit the plan cites")


def test_every_cited_ruling_is_in_the_rulings_appendix():
    text = PLAN.read_text(encoding="utf-8")
    assert APPENDIX in text, "plan has no rulings appendix"
    body, appendix = text.split(APPENDIX, 1)
    # Rulings are cited as [Rn] / [Rn, Rm] or "ruling Rn"; any two-digit R-number is a ruling too (R1-R4 without
    # brackets are the harmonised-list rules).
    bracketed = {n for grp in re.findall(r"\[([^\]]*)\]", body) for n in re.findall(r"\bR(\d+)\b", grp)}
    cited = (bracketed | set(re.findall(r"(?<![A-Za-z0-9_])R(\d{2})(?![0-9])", body))
             | set(re.findall(r"ruling R(\d+)(?![0-9])", body)))
    listed = set(re.findall(r"^\|\s*R(\d+)\s*\|", appendix, flags=re.M))
    assert not cited - listed, f"rulings cited but not in the appendix: {sorted('R' + c for c in cited - listed)}"
