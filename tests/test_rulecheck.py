"""The Phase 3 wrapper around the frozen rule (final review C2, I6): rule.py itself is never edited."""
import hashlib
from pathlib import Path

import pandas as pd
import pytest

from zrh import rule, rulecheck

REPO = Path(__file__).resolve().parents[1]


def _u(flags, endemicity="exotic", host="domestic", in_scope="yes", on_priority="no", did="d1"):
    return {"disease_id": did, "zoonotic_ref": "woah=yes;taylor=not_checked", "on_priority": on_priority,
            "on_idsp_p": "no", "on_idsp_l": "no", "on_animal_schedule": "yes", "schedule_group": "a",
            "benchmark_flags": flags, "endemicity": endemicity, "host_stratum": host, "in_scope": in_scope,
            "exclusion_reason": "", "extractor": "adjudicated"}


LISTING = pd.DataFrame([{"disease_id": "d1", "human_listed": "no", "animal_listed": "yes",
                         "human_timeframe": "", "animal_timeframe": "immediate"}])


def test_blank_benchmark_flags_reach_the_frozen_rule_as_no_benchmark():
    """The bug the wrapper guards against: the frozen rule reads blank as 'no benchmark' (no R3)."""
    out = rule.apply_rule(pd.DataFrame([_u("")]), LISTING)
    assert out.iloc[0]["rule"] == "no_change"


def test_wrapper_refuses_blank_benchmark_flags_on_an_in_scope_row():
    with pytest.raises(ValueError, match="d1: benchmark_flags is 'blank'"):
        rulecheck.apply_rule_checked(pd.DataFrame([_u("")]), LISTING)
    with pytest.raises(ValueError, match="not_classified"):
        rulecheck.apply_rule_checked(pd.DataFrame([_u("not_classified")]), LISTING)


def test_wrapper_fires_R3_on_an_exotic_woah_listed_disease():
    out = rulecheck.apply_rule_checked(pd.DataFrame([_u("woah;ihr")]), LISTING).iloc[0]
    assert (out["rule"], out["recommendation"]) == ("R3", "keep_animal_border_listing_plus_human_immediate")


def test_wrapper_maps_none_to_no_benchmark():
    out = rulecheck.apply_rule_checked(pd.DataFrame([_u("none")]), LISTING).iloc[0]
    assert out["rule"] == "no_change"  # exotic and listed by no benchmark: R3 does not apply
    r1 = rulecheck.apply_rule_checked(pd.DataFrame([_u("none", endemicity="endemic", on_priority="yes")]),
                                      LISTING).iloc[0]
    assert r1["rule"] == "R1"  # priority alone meets criterion (iii)


def test_wrapper_allows_blank_flags_on_an_out_of_scope_row():
    out = rulecheck.apply_rule_checked(pd.DataFrame([_u("", in_scope="no")]), LISTING)
    assert out.empty


def test_wrapper_rejects_malformed_flags():
    for bad in ("ihr;woah", "woah; ihr", "woah;woah", "none;woah", "who"):
        with pytest.raises(ValueError):
            rulecheck.apply_rule_checked(pd.DataFrame([_u(bad)]), LISTING)


def test_wrapper_refuses_a_changed_rule_file(tmp_path, monkeypatch):
    fake = tmp_path / "rule.py"
    fake.write_bytes((REPO / "src" / "zrh" / "rule.py").read_bytes() + b"# edited\n")
    monkeypatch.setattr(rule, "__file__", str(fake))
    with pytest.raises(RuntimeError, match="sha256"):
        rulecheck.apply_rule_checked(pd.DataFrame([_u("woah")]), LISTING)


def test_runtime_hash_is_the_plan_hash_and_crlf_normalised(tmp_path):
    plan = (REPO / "docs" / "ANALYSIS_PLAN.md").read_text(encoding="utf-8")
    assert rulecheck.RULE_SHA256 in plan
    assert rulecheck.rule_file_sha256() == rulecheck.RULE_SHA256
    f = tmp_path / "r.py"
    f.write_bytes(b"a\r\nb\r\n")
    assert rulecheck.rule_file_sha256(f) == hashlib.sha256(b"a\nb\n").hexdigest()
