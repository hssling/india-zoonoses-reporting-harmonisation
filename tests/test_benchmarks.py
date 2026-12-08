"""Phase 3 Task 1: A1 benchmark concordance, list level (analysis plan section 5, R45, R48)."""
import json
import subprocess
import sys

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.benchmarks import CONFORMITY_COLUMNS, LISTS, OVERLAP_COLUMNS, conformity, list_sets, overlaps

BASE = {"zoonotic_ref": "woah=yes;taylor=yes", "on_priority": "no", "on_idsp_p": "no", "on_idsp_l": "no",
        "on_animal_schedule": "no", "schedule_group": "", "benchmark_flags": "none", "endemicity": "endemic",
        "host_stratum": "domestic", "in_scope": "yes", "exclusion_reason": "", "extractor": "pass1",
        "adjudication": "agreed"}


def _u(rows):
    return pd.DataFrame([{**BASE, **r} for r in rows]).astype(str)


@pytest.fixture
def uni():
    return _u([
        {"disease_id": "a", "on_idsp_p": "yes", "on_animal_schedule": "yes", "benchmark_flags": "woah;eu_ah;eu_hum;us_nndss"},
        {"disease_id": "b", "on_idsp_l": "yes", "benchmark_flags": "eu_hum;us_nndss"},
        {"disease_id": "c", "on_animal_schedule": "yes", "benchmark_flags": "woah;eu_ah;us_nlrad"},
        {"disease_id": "d", "benchmark_flags": "ihr;eu_ah;eu_hum;us_nndss;us_nlrad"},
        {"disease_id": "x", "in_scope": "no", "exclusion_reason": "not_zoonotic", "on_idsp_p": "yes",
         "benchmark_flags": "eu_hum"},
    ])


def test_list_sets_restrict_to_in_scope(uni):
    s = list_sets(uni)
    assert s["india_human"] == {"a", "b"} and s["india_animal"] == {"a", "c"}
    assert s["eu_human"] == {"a", "b", "d"} and s["eu_animal"] == {"a", "c", "d"}
    assert s["us_human"] == {"a", "b", "d"} and s["us_animal"] == {"c", "d"}
    assert s["woah"] == {"a", "c"} and s["ihr"] == {"d"} and s["eu_zoonoses_directive"] == set()
    assert set(s) == set(LISTS)


def test_overlap_values(uni):
    raw = overlaps(uni)
    assert list(raw.columns) == OVERLAP_COLUMNS
    o = raw.set_index(["list_a", "list_b"])
    r = o.loc[("india_human", "india_animal")]
    assert (r.n_a, r.n_b, r.n_both, r.n_union) == (2, 2, 1, 3)
    assert r.jaccard == pytest.approx(1 / 3) and r.sorensen == pytest.approx(0.5)
    r = o.loc[("eu_human", "eu_animal")]
    assert (r.n_both, r.n_union) == (2, 4) and r.jaccard == pytest.approx(0.5)
    r = o.loc[("us_human", "us_animal")]
    assert (r.n_both, r.n_union) == (1, 4) and r.sorensen == pytest.approx(2 * 1 / 5)
    assert o.loc[("india_human", "eu_human"), "jaccard"] == pytest.approx(2 / 3)
    # the three human-animal comparisons and each Indian side against each of the 7 benchmark lists
    assert len(o) == 3 + 2 * 7
    assert o.loc[("india_human", "india_animal"), "comparison"] == "human_vs_animal"
    assert o.loc[("india_animal", "woah"), "comparison"] == "india_vs_benchmark"


def test_empty_sets_give_blank_not_zero(uni):
    o = overlaps(uni).set_index(["list_a", "list_b"])
    r = o.loc[("india_human", "eu_zoonoses_directive")]
    assert (r.n_b, r.n_both) == (0, 0) and r.jaccard == pytest.approx(0.0)  # one side empty: defined, 0
    u = uni.assign(on_idsp_p="no", on_idsp_l="no")
    u.loc[:, "benchmark_flags"] = "none"
    r = overlaps(u).set_index(["list_a", "list_b"]).loc[("india_human", "eu_zoonoses_directive")]
    assert pd.isna(r.jaccard) and pd.isna(r.sorensen)  # both empty: undefined


def test_conformity_classes(uni):
    c = conformity(uni)
    assert list(c.columns) == CONFORMITY_COLUMNS
    assert len(c) == 4 * 2 * 7  # in-scope diseases x Indian sides x benchmark lists
    k = c.set_index(["disease_id", "india_side", "benchmark"])["class"]
    assert k[("a", "india_human", "eu_human")] == "both"
    assert k[("b", "india_human", "ihr")] == "india_only"
    assert k[("d", "india_human", "ihr")] == "benchmark_only"
    assert k[("c", "india_human", "eu_human")] == "neither"
    assert "x" not in set(c["disease_id"])


def test_refuses_unclassified_universe(uni):
    u = uni.copy()
    u.loc[u["disease_id"] == "a", "in_scope"] = ""
    with pytest.raises(ValueError, match="not_classified"):
        overlaps(u)


def test_runner_writes_outputs(tmp_path, uni):
    adj = tmp_path / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    uni.to_csv(adj / "universe.csv", index=False)
    res = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "11_benchmarks.py"), "--run", "full",
                          "--root", str(tmp_path)], capture_output=True, text=True)
    assert res.returncode == 0, res.stderr
    out = tmp_path / "outputs" / "full"
    assert list(pd.read_csv(out / "a1_overlap.csv").columns) == OVERLAP_COLUMNS
    assert len(pd.read_csv(out / "a1_conformity.csv")) == 56
    summ = json.loads((out / "a1_conformity_summary.json").read_text())
    assert summ["india_human"]["eu_human"] == {"both": 2, "india_only": 0, "benchmark_only": 1, "neither": 1}
