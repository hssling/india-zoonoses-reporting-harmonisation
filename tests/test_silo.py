"""A2 structural silo analysis (analysis plan section 5, A2; R42, R43, R47, R49, R54, R56)."""
import json
import math
import subprocess
import sys

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.silo import distinct_labellings, jaccard, modularity, null_enumeration, silo_system, silo_all

BASE = {"zoonotic_ref": "woah=yes;taylor=yes", "on_priority": "no", "on_idsp_p": "no", "on_idsp_l": "no",
        "on_animal_schedule": "no", "schedule_group": "", "benchmark_flags": "none", "endemicity": "endemic",
        "host_stratum": "domestic", "in_scope": "yes", "exclusion_reason": "", "extractor": "pass1",
        "adjudication": "agreed"}


def _u(rows):
    return pd.DataFrame([{**BASE, **r} for r in rows]).astype(str)


def test_modularity_hand_computed():
    # edges a-b 1, c-d 1, b-c 0.5; m = 2.5; degrees a1 b1.5 c1.5 d1
    # partition {a,b},{c,d}: each community L=1, K=2.5 -> Q = 2*(1/2.5 - (2.5/5)^2) = 2*(0.4-0.25) = 0.3
    w = {("a", "b"): 1.0, ("c", "d"): 1.0, ("b", "c"): 0.5}
    assert modularity(w, [{"a", "b"}, {"c", "d"}]) == pytest.approx(0.3)
    # one community: Q = 1 - 1 = 0
    assert modularity(w, [{"a", "b", "c", "d"}]) == pytest.approx(0.0)


def test_two_node_q_is_minus_half():
    assert modularity({("x", "y"): 0.4}, [{"x"}, {"y"}]) == pytest.approx(-0.5)


def test_jaccard():
    assert jaccard({1, 2}, {2, 3}) == pytest.approx(1 / 3)
    assert math.isnan(jaccard(set(), set()))


def test_distinct_labellings():
    assert len(distinct_labellings(["h", "h", "a"])) == 3
    assert len(distinct_labellings(["h", "h", "a", "a"])) == 6


def test_null_enumeration_exact():
    # nodes p,q,r; sectors h,h,a; edges p-q 0.5, q-r 0.1 (p-r 0)
    w = {("p", "q"): 0.5, ("q", "r"): 0.1}
    nodes, sectors = ["p", "q", "r"], ["h", "h", "a"]
    # m=0.6; deg p .5 q .6 r .1
    # {p,q},{r}: L=.5,0 ; K=1.1,.1 -> .5/.6 - (1.1/1.2)^2 + 0 - (.1/1.2)^2 = .83333-.84028-.00694=-.01389
    # {q,r},{p}: L=.1,0; K=.7,.5 -> .16667 - .34028 - .17361 = -.34722
    # {p,r},{q}: L=0,0; K=.6,.6 -> -.25-.25 = -.5
    res = null_enumeration(w, nodes, sectors)
    assert res["n_labellings"] == 3 and res["method"] == "exact_enumeration"
    assert res["q_obs"] == pytest.approx(-0.01388889, abs=1e-6)
    assert sorted(res["null_values"]) == pytest.approx([-0.5, -0.34722222, -0.01388889], abs=1e-6)
    assert res["k"] == 1 and res["share"] == pytest.approx(1 / 3)


def test_random_branch_for_many_labellings():
    nodes = [f"n{i}" for i in range(10)]
    sectors = ["h"] * 5 + ["a"] * 5  # 252 labellings -> exact; force with threshold
    w = {(nodes[i], nodes[j]): 0.1 * ((i + j) % 3) for i in range(10) for j in range(i + 1, 10) if (i + j) % 3}
    r1 = null_enumeration(w, nodes, sectors, threshold=100, n_perm=200)
    r2 = null_enumeration(w, nodes, sectors, threshold=100, n_perm=200)
    assert r1["method"] == "random_permutation" and r1["n_perm"] == 200
    assert r1["share"] == r2["share"] and r1["null_mean"] == r2["null_mean"]
    assert 0 < r1["share"] <= 1 and "null_range_2.5_97.5" in r1
    assert r1["share"] == pytest.approx((r1["k"] + 1) / 201)


@pytest.fixture
def uni():
    return _u([
        {"disease_id": "a", "on_idsp_p": "yes", "on_idsp_l": "yes", "on_animal_schedule": "yes",
         "benchmark_flags": "eu_ah;eu_zoo;eu_hum;us_nndss;us_nlrad"},
        {"disease_id": "b", "on_idsp_p": "yes", "benchmark_flags": "eu_zoo;eu_hum;us_nndss"},
        {"disease_id": "c", "on_animal_schedule": "yes", "benchmark_flags": "eu_ah;us_nlrad"},
        {"disease_id": "d", "on_idsp_l": "yes", "benchmark_flags": "eu_hum"},
        {"disease_id": "x", "in_scope": "no", "exclusion_reason": "not_zoonotic", "on_idsp_p": "yes",
         "on_animal_schedule": "yes", "benchmark_flags": "eu_ah;us_nlrad"},
    ])


def test_silo_all(uni):
    out = silo_all(uni)
    ind = out["systems"]["india"]
    # P={a,b} L={a,d} S={a,c} (x out of scope). J(P,L)=1/3, J(P,S)=1/3, J(L,S)=1/3
    assert ind["nodes"] == ["idsp_p", "idsp_l", "animal_schedule"]
    assert ind["sectors"] == ["human", "human", "animal"]
    assert all(e["jaccard"] == pytest.approx(1 / 3) for e in ind["edges"])
    assert ind["n_labellings"] == 3
    # equal weights: m=1, each degree 2/3. {P,L},{S}: L=1/3 -> 1/3 - (4/3/2)^2 - (2/3/2)^2 = 1/3-4/9-1/9 = -2/9
    assert ind["q_obs"] == pytest.approx(-2 / 9)
    assert ind["k"] == 3 and ind["share"] == 1.0  # all labellings identical by symmetry
    eu = out["systems"]["eu"]
    assert eu["nodes"] == ["eu_human", "eu_zoonoses_directive", "eu_animal"]
    assert eu["sectors"] == ["human", "animal", "animal"]
    us = out["systems"]["us"]
    # NNDSS={a,b}, NLRAD={a,c}: Jaccard 1/3; no Q
    assert us["nndss_nlrad_jaccard"] == pytest.approx(1 / 3) and "q_obs" not in us
    for s in (ind, eu, us):
        assert s["label"] == "structural permutation share, not a sampling inference" or s is us
    assert "near-uninformative" in ind["notes"] and "near-uninformative" in eu["notes"]
    assert out["label"] == "advanced (pre-specified)" and out["plan_section"].startswith("5 A2")


def test_script_runs_on_real_data():
    r = subprocess.run([sys.executable, "-I", str(REPO_ROOT / "src" / "14_silo.py"), "--run", "full"],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    d = json.loads((REPO_ROOT / "outputs" / "full" / "a2_silo.json").read_text(encoding="utf-8"))
    assert d["systems"]["india"]["n_labellings"] == 3
    assert (REPO_ROOT / "outputs" / "full" / "a2_edges.csv").exists()
