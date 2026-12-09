"""A4 harmonisation index and sensitivities S4/S5 (analysis plan section 5)."""
import numpy as np
import pandas as pd
import pytest

from zrh.index import (ROC_ORDER, a4_tables, dirichlet_weights, index_from_scores, roc_weights, score_matrix,
                       s4_counts, bottom_quintile_share, diff_tables, prepare_ratings)

UBASE = {"zoonotic_ref": "woah=yes", "on_priority": "no", "on_idsp_p": "no", "on_idsp_l": "no",
         "on_animal_schedule": "no", "schedule_group": "", "benchmark_flags": "none", "endemicity": "endemic",
         "host_stratum": "domestic", "in_scope": "yes", "exclusion_reason": "", "extractor": "pass1",
         "adjudication": "agreed"}


def _u(rows):
    return pd.DataFrame([{**UBASE, **r} for r in rows]).astype(str)


def _r(d, vals, rationale="H=x"):
    """vals: list of 10 ratings."""
    return [{"disease_id": d, "dimension": str(i + 1), "rating": v, "rationale": rationale, "extractor": "pass1",
             "adjudication": "agreed"} for i, v in enumerate(vals)]


A, P, N, ND, NA = "aligned", "partly_aligned", "not_aligned", "not_determinable", "not_applicable"


def test_roc_weights_sum_and_table():
    w = roc_weights()
    assert abs(sum(w.values()) - 1.0) < 1e-12
    assert ROC_ORDER == (1, 9, 4, 7, 6, 5, 3, 8, 2, 10)
    printed = {1: .2929, 9: .1929, 4: .1429, 7: .1096, 6: .0846, 5: .0646, 3: .0479, 8: .0336, 2: .0211, 10: .0100}
    for d, v in printed.items():
        assert round(w[d], 4) == v
    assert w[1] == pytest.approx(sum(1 / j for j in range(1, 11)) / 10)


def test_score_matrix_primary_and_s4():
    rated = pd.DataFrame(_r("a", [A, P, N, ND, NA, A, A, A, A, A]))
    s = score_matrix(rated)
    assert s.loc["a", 1] == 1 and s.loc["a", 2] == .5 and s.loc["a", 3] == 0
    assert np.isnan(s.loc["a", 4]) and np.isnan(s.loc["a", 5])
    s4 = score_matrix(rated, nd_as_zero=True)
    assert s4.loc["a", 4] == 0 and np.isnan(s4.loc["a", 5])


def test_index_equal_and_weighted_by_hand():
    # a: D1=1, D2=0.5, D3=0 (others NA)  equal mean = 0.5
    # weights: w1=.2929.., w2=.0211.., w3=.0479..; weighted = (w1*1 + w2*.5) / (w1+w2+w3)
    nan = np.nan
    s = pd.DataFrame([[1, .5, 0] + [nan] * 7], index=["a"], columns=list(range(1, 11)))
    assert index_from_scores(s)["a"] == pytest.approx(0.5)
    w = roc_weights()
    exp = (w[1] * 1 + w[2] * .5) / (w[1] + w[2] + w[3])
    wv = np.array([[w[d] for d in range(1, 11)]])
    assert index_from_scores(s, wv)["a"] == pytest.approx(exp)


def test_bottom_quintile_inclusive_ties():
    # 5 diseases, one draw (equal weights): indices 0, 0.5, 0.5, 1, 1.  20th pct (linear) = 0.4 -> only d0.
    # second draw is identical -> share 1.0 for d0, 0 for others.
    s = pd.DataFrame({1: [0, .5, .5, 1, 1.]}, index=list("vwxyz"))
    s = s.reindex(columns=range(1, 11))
    W = np.ones((2, 10)) / 10
    sh = bottom_quintile_share(s, W)
    assert sh["v"] == 1 and sh["w"] == 0 and sh["z"] == 0
    # ties at the boundary count: indices 0, 0.2, 0.2, 1, 1 -> p20 = 0.16? use 5 values 0,0,1,1,1 -> p20=0 -> both zeros
    s2 = pd.DataFrame({1: [0, 0, 1, 1, 1.]}, index=list("vwxyz")).reindex(columns=range(1, 11))
    sh2 = bottom_quintile_share(s2, W)
    assert sh2["v"] == 1 and sh2["w"] == 1 and sh2["x"] == 0


def test_dirichlet_reproducible_and_normalised():
    w1, w2 = dirichlet_weights(50), dirichlet_weights(50)
    assert w1.shape == (50, 10) and np.allclose(w1.sum(1), 1) and np.array_equal(w1, w2)
    assert dirichlet_weights(10000).shape == (10000, 10)


@pytest.fixture
def world():
    uni = _u([
        {"disease_id": "both", "on_idsp_p": "yes", "on_animal_schedule": "yes"},
        {"disease_id": "hum", "on_idsp_l": "yes"},
        {"disease_id": "nd_only", "on_animal_schedule": "yes"},           # only not_determinable -> no scored dim
        {"disease_id": "wv", "on_idsp_p": "yes", "host_stratum": "wildlife_vector_only"},
        {"disease_id": "woah_only", "benchmark_flags": "woah"},
        {"disease_id": "ihr_only", "benchmark_flags": "ihr"},
        {"disease_id": "ihr_woah", "benchmark_flags": "woah;ihr"},
        {"disease_id": "nothing"},
        {"disease_id": "out", "in_scope": "no", "exclusion_reason": "not_zoonotic"},
    ])
    na9 = [NA] * 9
    rows = []
    rows += _r("both", [A, A, P, N, A, A, A, A, A, A])
    rows += _r("hum", [N, N, N, N, N, N, N, N, N, NA])
    rows += _r("nd_only", [ND] * 10)
    rows += _r("wv", [N] * 8 + [N, N], "H=x; H_conf=does_not")  # extractor ratings; G2 will alter
    rows += _r("woah_only", na9 + [N])
    rows += _r("ihr_only", na9 + [N])
    rows += _r("ihr_woah", na9 + [P])
    rows += _r("nothing", na9 + [NA])
    return uni, pd.DataFrame(rows)


def test_a4_tables(world):
    uni, ratings = world
    prim, raw = prepare_ratings(uni, ratings, "exempt")
    t = a4_tables(uni, prim)
    idx = t["index"].set_index("disease_id")
    # wv under G2: D1-8 NA, D9 does_not->0, D10 from H_conf does_not -> 0 => index 0, n_scored 2
    assert set(idx.index) == {"both", "hum", "wv"}
    assert idx.loc["both", "n_scored"] == 10 and idx.loc["both", "index_equal"] == pytest.approx(0.85)
    assert idx.loc["wv", "n_scored"] == 2 and idx.loc["wv", "index_equal"] == 0
    assert idx.loc["both", "rank_equal"] == 1
    assert idx.loc["both", "bottom_quintile_share"] <= 1
    ex = t["excluded"]
    assert ex["no_scored_dimension"] == ["nothing", "nd_only"] or sorted(ex["no_scored_dimension"]) == ["nd_only", "nothing"]
    assert ex["d10_only_woah"] == ["ihr_woah", "woah_only"]
    assert ex["d10_only_ihr"] == ["ihr_only", "ihr_woah"]


def test_s4_nd_scored_zero(world):
    uni, ratings = world
    prim, raw = prepare_ratings(uni, ratings, "exempt")
    t = a4_tables(uni, prim, nd_as_zero=True)
    idx = t["index"].set_index("disease_id")
    assert "nd_only" in idx.index and idx.loc["nd_only", "index_equal"] == 0 and idx.loc["nd_only", "n_scored"] == 10
    d = diff_tables(a4_tables(uni, prim)["index"], t["index"])
    assert d.set_index("disease_id").loc["both", "index_equal_change"] == 0
    c = s4_counts(pd.DataFrame({A: [1], P: [0], N: [2], ND: [3], NA: [0]}, index=[1]))
    assert c.loc[1, N] == 5 and c.loc[1, ND] == 0


def test_s5_uses_raw_ratings(world):
    uni, ratings = world
    prim, raw = prepare_ratings(uni, ratings, "exempt")
    wv = raw[raw["disease_id"] == "wv"].set_index("dimension")["rating"]
    assert (wv == N).all()  # extractors' own ratings, no G2
    t = a4_tables(uni, raw)
    assert t["index"].set_index("disease_id").loc["wv", "n_scored"] == 10


def test_out_of_scope_ratings_dropped_and_unknown_fails(world):
    uni, ratings = world
    extra = pd.concat([ratings, pd.DataFrame(_r("out", [A] * 10))], ignore_index=True)
    prim, raw = prepare_ratings(uni, extra, "exempt")
    assert "out" not in set(prim["disease_id"])
    with pytest.raises(ValueError):
        prepare_ratings(uni, pd.concat([ratings, pd.DataFrame(_r("zzz", [A] * 10))]), "exempt")
