"""The analysis plan must name every pre-specified analysis and the fixed values it depends on.

The rule hash is taken from the COMMITTED blob (`git show HEAD:src/zrh/rule.py`) and, separately, from the WORKING
file that Python imports, with CRLF normalised to LF (core.autocrlf can change the working-copy bytes on Windows;
controller ruling R54). Both must equal the plan's value, so an uncommitted edit to rule.py also fails (final review
I6). Outside a git checkout (for example the Zenodo archive) only the working file is hashed. The constants rule.py
imports or defines are pinned too, because a token added to them changes which rows raise.

After the freeze the coding manual, the extraction prompt and the schema may change only with a docs/DEVIATIONS.md
entry (ruling R63): the cited manual commit must be an ancestor of HEAD with its text retrievable, and every later
commit touching docs/CODING_MANUAL.md, docs/EXTRACTION_PROMPT.md or src/zrh/schema.py must be named by short hash in
docs/DEVIATIONS.md.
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
# The coding-manual commit the frozen plan cites: manual v1 (pilot-revised, with the freeze edits). Later changes are
# deviations (R63).
MANUAL_COMMIT = "9881406"
DEVIATIONS = REPO / "docs" / "DEVIATIONS.md"
WATCHED = ("docs/CODING_MANUAL.md", "docs/EXTRACTION_PROMPT.md", "src/zrh/schema.py")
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


def working_rule_sha256(repo: Path = REPO) -> str:
    """sha256 of the working rule.py (the file Python imports), CRLF normalised to LF."""
    return hashlib.sha256((repo / "src" / "zrh" / "rule.py").read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def rule_sha256(repo: Path = REPO) -> str:
    if _in_git_checkout(repo):
        return hashlib.sha256(_git("show", "HEAD:src/zrh/rule.py", cwd=repo)).hexdigest()
    return working_rule_sha256(repo)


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


def test_working_rule_file_matches_the_pinned_hash():
    """I6: the imported file, not only the committed blob, carries the plan's hash (an uncommitted edit fails)."""
    sha = working_rule_sha256()
    assert sha == RULE_SHA256, f"working src/zrh/rule.py differs from the frozen rule: sha256 {sha}"


def test_rule_dependencies_are_pinned():
    """I6: the constants rule.py imports from schema.py or defines; changing any is a rule change (deviation)."""
    from zrh import rule
    from zrh.reliability import TIMEFRAME_ORDER as REL_TIMEFRAME
    from zrh.schema import ENDEMICITY, HOST_STRATA, VALUE_LISTS
    assert ENDEMICITY == ("endemic", "sporadic", "exotic")
    assert HOST_STRATA == ("domestic", "wildlife_vector_only", "both")
    assert rule.ENDEMICITY is ENDEMICITY and rule.HOST_STRATA is HOST_STRATA
    assert rule.FLAGS == ("woah", "ihr", "eu_ah", "eu_zoo", "eu_hum", "us_nndss", "us_nlrad")
    assert rule.HUMAN_BENCHMARKS == ("ihr", "eu_hum", "us_nndss")
    assert rule.TIMEFRAME_ORDER == ("immediate", "24h", "weekly", "longer_than_weekly", "none")
    # minor 9: the duplicated timeframe scales must stay equal (rule.py cannot be edited)
    assert tuple(REL_TIMEFRAME) == rule.TIMEFRAME_ORDER == VALUE_LISTS["timeframe"]
    assert rule.OUT_COLS == ["disease_id", "recommendation", "rule", "timeframe_recommendation"]


def test_rule_hash_outside_git_normalises_crlf(tmp_path):
    src = tmp_path / "src" / "zrh"
    src.mkdir(parents=True)
    (src / "rule.py").write_bytes(b"a = 1\r\nb = 2\r\n")
    assert rule_sha256(tmp_path) == hashlib.sha256(b"a = 1\nb = 2\n").hexdigest()


def test_cited_manual_commit_is_an_ancestor_and_retrievable():
    if not _in_git_checkout(REPO):
        pytest.skip("not a git checkout")
    ok = subprocess.run(["git", "merge-base", "--is-ancestor", MANUAL_COMMIT, "HEAD"], cwd=REPO,
                        capture_output=True).returncode == 0
    assert ok, f"the cited manual commit {MANUAL_COMMIT} is not an ancestor of HEAD"
    text = _git("show", f"{MANUAL_COMMIT}:docs/CODING_MANUAL.md").decode("utf-8")
    assert "v1 (pilot-revised, 2026-12-06)" in text, f"manual v1 text not retrievable at {MANUAL_COMMIT}"


def test_r63_watches_the_manual_the_prompt_and_the_schema():
    """Ruling R63 names manual, prompt AND schema; the schema was not watched (final re-review; R67 d)."""
    assert set(WATCHED) == {"docs/CODING_MANUAL.md", "docs/EXTRACTION_PROMPT.md", "src/zrh/schema.py"}


def test_every_later_manual_or_prompt_commit_is_logged_in_deviations():
    if not _in_git_checkout(REPO):
        pytest.skip("not a git checkout")
    later = _git("log", "--format=%H", f"{MANUAL_COMMIT}..HEAD", "--", *WATCHED).decode().split()
    named = set(re.findall(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])", DEVIATIONS.read_text(encoding="utf-8")))
    missing = [h[:7] for h in later if not any(h.startswith(n) for n in named)]
    assert not missing, (f"commit(s) {missing} change the coding manual, extraction prompt or schema after the freeze "
                         "but are not named in docs/DEVIATIONS.md (ruling R63)")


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
