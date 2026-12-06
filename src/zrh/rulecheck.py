"""Guarded entry to the frozen harmonised-list rule (final review C2, I6). zrh/rule.py itself is never edited.

The Phase 3 script that writes Table 1 calls apply_rule_checked, never zrh.rule.apply_rule directly:
1. the imported rule file must still carry the plan's sha256 (CRLF normalised to LF; analysis plan section 7, R54);
2. every in-scope row must have a classified `benchmark_flags`: blank (not yet classified) or `not_classified` stops
   the run, because the frozen rule reads blank as "listed by no benchmark" and would silently give `no_change`;
3. `none` (all seven benchmark texts read, none lists the disease; manual 9.1) is mapped to the blank the frozen rule
   reads as "no benchmark", and every flag value is checked (tokens, order, separator).
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from zrh import rule
from zrh.schema import NO_BENCHMARK, NOT_CLASSIFIED, check_benchmark_flags

# Committed-blob sha256 of src/zrh/rule.py, as in docs/ANALYSIS_PLAN.md section 7 (tests bind the two).
RULE_SHA256 = "af6e9b7e727a22b64f2a707fbc8f0a0d6e6fc63f9d25f9eabd10405bfdc2b1e0"
UNIVERSE_NEEDS = ("disease_id", "in_scope", "endemicity", "host_stratum", "on_priority", "benchmark_flags")
LISTING_NEEDS = ("disease_id", "human_listed", "animal_listed", "human_timeframe", "animal_timeframe")
_NO = ("no", "false", "0")


def rule_file_sha256(path: Path | str | None = None) -> str:
    """sha256 of the rule file Python imported (or `path`), CRLF normalised to LF."""
    data = Path(path or rule.__file__).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def verify_rule_file() -> None:
    sha = rule_file_sha256()
    if sha != RULE_SHA256:
        raise RuntimeError(f"{rule.__file__} has sha256 {sha}, not the frozen {RULE_SHA256} (analysis plan "
                           "section 7); log a deviation and update the plan before applying a changed rule")


def prepare_universe(universe: pd.DataFrame) -> pd.DataFrame:
    """A copy of the universe the frozen rule can read safely (see the module docstring); raises ValueError."""
    missing = [c for c in UNIVERSE_NEEDS if c not in universe.columns]
    if missing:
        raise ValueError(f"universe lacks column(s) {missing}")
    out = universe.copy()
    problems = []
    for i, r in out.iterrows():
        flags = "" if pd.isna(r["benchmark_flags"]) else str(r["benchmark_flags"]).strip()
        in_scope = "" if pd.isna(r["in_scope"]) else str(r["in_scope"]).strip().lower()
        if in_scope in _NO:
            continue  # dropped by the rule; its flags are not read
        if flags in ("", NOT_CLASSIFIED):
            problems.append(f"{r['disease_id']}: benchmark_flags is {flags or 'blank'!r} (not classified) on a row "
                            "that is not out of scope; classify it (manual 9.1) or the rule would read 'no benchmark'")
            continue
        problems.extend(f"{r['disease_id']}: {m}" for m in check_benchmark_flags(flags))
        out.at[i, "benchmark_flags"] = "" if flags == NO_BENCHMARK else flags
    if problems:
        raise ValueError("universe not ready for the rule:\n" + "\n".join(problems))
    return out


def apply_rule_checked(universe: pd.DataFrame, listing: pd.DataFrame) -> pd.DataFrame:
    """zrh.rule.apply_rule behind the hash check and the benchmark_flags guard."""
    verify_rule_file()
    missing = [c for c in LISTING_NEEDS if c not in listing.columns]
    if missing:
        raise ValueError(f"listing lacks column(s) {missing}")
    return rule.apply_rule(prepare_universe(universe), listing)
