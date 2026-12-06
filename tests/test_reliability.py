import pandas as pd
import pytest

from zrh.reliability import blind_sample, krippendorff_alpha, percent_agreement

HAND = [["1", "1"], ["1", "2"], ["2", "2"], ["2", "2"]]


def test_alpha_hand_example():
    assert krippendorff_alpha(HAND) == pytest.approx(8 / 15)


def test_alpha_perfect():
    assert krippendorff_alpha([["a", "a"], ["b", "b"], ["c", "c"]]) == 1.0


def test_alpha_ignores_single_coded_units():
    assert krippendorff_alpha(HAND + [["1", None]]) == pytest.approx(8 / 15)


def test_alpha_ordinal_requires_order():
    with pytest.raises(ValueError):
        krippendorff_alpha(HAND, level="ordinal", order=None)


def test_alpha_ordinal_penalises_distance():
    order = ["a", "b", "c"]
    near = [["a", "b"], ["a", "a"], ["c", "c"], ["b", "b"]]
    far = [["a", "c"], ["a", "a"], ["c", "c"], ["b", "b"]]
    a1 = krippendorff_alpha(near, level="ordinal", order=order)
    a2 = krippendorff_alpha(far, level="ordinal", order=order)
    assert a1 > a2
    assert a1 == pytest.approx(0.79)
    assert a2 == pytest.approx(0.41667, abs=1e-5)


def test_percent_agreement():
    assert percent_agreement(["a", "b", "c", "d"], ["a", "b", "x", "d"]) == 0.75
    with pytest.raises(ValueError):
        percent_agreement(["a"], ["a", "b"])


def _cells():
    return pd.DataFrame({"id": range(100), "stratum": [f"s{i % 5}" for i in range(100)]})


def test_blind_sample_deterministic_and_covers_strata():
    cells = _cells()
    s1 = blind_sample(cells, ["stratum"], frac=0.2, seed=20261206)
    s2 = blind_sample(cells, ["stratum"], frac=0.2, seed=20261206)
    assert len(s1) == 20
    assert set(s1["stratum"]) == {f"s{i}" for i in range(5)}
    assert list(s1["id"]) == list(s2["id"])


def test_blind_sample_at_least_one_per_stratum():
    cells = pd.DataFrame({"id": range(12), "stratum": ["a"] * 10 + ["b", "c"]})
    s = blind_sample(cells, ["stratum"], frac=0.1)
    assert set(s["stratum"]) == {"a", "b", "c"}


# ---- final review C1: a cell coded in one pass only is a disagreement in alpha too (plan s6, R58) ----

def _facts_frame(n):
    return pd.DataFrame({"dimension": ["2"] * n})


def test_one_pass_only_cell_lowers_alpha_instead_of_being_dropped():
    from zrh.reliability import reliability_summary
    a = ["x", "y", "x", "y", "x"]
    b = ["x", "y", "x", "y", "y"]
    base = reliability_summary("facts", a, b, _facts_frame(5))
    with_gap = reliability_summary("facts", a + ["x"], b + [""], _facts_frame(6))
    assert with_gap["n_cells"] == 6
    assert with_gap["alpha_nominal"] < base["alpha_nominal"]
    assert with_gap["n_pairable"] == 5 and with_gap["n_one_side_absent"] == 1
    # alpha is never above what the same cells give with absence coded as a category
    units = [[x or "<absent>", y or "<absent>"] for x, y in zip(a + ["x"], b + [""])]
    assert with_gap["alpha_nominal"] == pytest.approx(krippendorff_alpha(units, "nominal"))


def test_one_filled_and_one_agreed_cell_gives_an_alpha_not_none():
    from zrh.reliability import reliability_summary
    s = reliability_summary("universe", ["yes", "no"], ["", "no"], pd.DataFrame({"column": ["on_idsp_p"] * 2}))
    assert s["percent_agreement"] == 0.5 and s["alpha_nominal"] is not None


def test_absent_is_off_the_ordinal_scale():
    from zrh.reliability import reliability_summary
    s = reliability_summary("ratings", ["aligned", "aligned", "not_aligned"], ["aligned", "", "not_aligned"],
                            pd.DataFrame({"dimension": ["1", "2", "3"]}))
    assert s["n_cells_ordinal"] == 2 and s["n_one_side_absent"] == 1


def test_both_blank_cells_must_be_filtered_before_the_summary():
    from zrh.reliability import reliability_summary
    with pytest.raises(ValueError, match="blank in both"):
        reliability_summary("universe", ["", "no"], ["", "no"], pd.DataFrame({"column": ["on_idsp_p"] * 2}))
