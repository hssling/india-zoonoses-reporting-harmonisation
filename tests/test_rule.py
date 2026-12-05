import pandas as pd
import pytest

from zrh.rule import apply_rule


def _u(disease_id="d1", endemicity="endemic", host="domestic", on_priority=False,
       flags="", in_scope=True):
    return {
        "disease_id": disease_id, "zoonotic_ref": "", "on_priority": on_priority,
        "on_idsp_p": False, "on_idsp_l": False, "on_animal_schedule": False,
        "schedule_group": "", "benchmark_flags": flags, "endemicity": endemicity,
        "host_stratum": host, "in_scope": in_scope, "exclusion_reason": "",
    }


def _l(disease_id="d1", hl=True, al=True, ht="weekly", at="weekly"):
    return {"disease_id": disease_id, "human_listed": hl, "animal_listed": al,
            "human_timeframe": ht, "animal_timeframe": at}


def run(u, l=None):
    u = pd.DataFrame([u] if isinstance(u, dict) else u)
    l = pd.DataFrame([l or _l()] if not isinstance(l, list) else l)
    return apply_rule(u, l)


def one(u, l=None):
    return run(u, l).iloc[0]


def test_R1_domestic_endemic_benchmarked():
    r = one(_u(flags="eu_zoo"))
    assert (r.recommendation, r.rule) == ("notifiable_both", "R1")


def test_R1_priority_without_benchmark():
    r = one(_u(endemicity="sporadic", host="both", on_priority=True))
    assert (r.recommendation, r.rule) == ("notifiable_both", "R1")


def test_R2_wildlife_vector():
    r = one(_u(host="wildlife_vector_only", on_priority=True))
    assert (r.recommendation, r.rule) == ("notifiable_human_plus_wildlife_instrument", "R2")
    assert r.timeframe_recommendation == ""


def test_R3_exotic_no_human_benchmark():
    r = one(_u(endemicity="exotic", flags="woah"))
    assert (r.recommendation, r.rule) == ("keep_animal_border_listing", "R3")


def test_R3_exotic_with_ihr():
    r = one(_u(endemicity="exotic", flags="woah;ihr"))
    assert r.recommendation == "keep_animal_border_listing_plus_human_immediate"
    assert r.rule == "R3"


def test_R4_stricter_timeframe():
    r = one(_u(flags="woah"), _l(ht="weekly", at="immediate"))
    assert r.timeframe_recommendation == "immediate"


def test_no_change_when_criteria_unmet():
    r = one(_u())
    assert (r.recommendation, r.rule) == ("no_change", "no_change")


def test_R3_exotic_without_woah_is_no_change():
    r = one(_u(endemicity="exotic", flags="ihr;eu_hum", on_priority=True))
    assert r.recommendation == "no_change"


def test_R3_eu_hum_triggers_plus_human_immediate():
    r = one(_u(endemicity="exotic", flags="woah;eu_hum"))
    assert r.recommendation == "keep_animal_border_listing_plus_human_immediate"


def test_R3_us_nndss_triggers_plus_human_immediate():
    r = one(_u(endemicity="exotic", flags="woah;us_nndss"))
    assert r.recommendation == "keep_animal_border_listing_plus_human_immediate"


def test_R3_eu_zoo_alone_does_not_trigger_human():
    r = one(_u(endemicity="exotic", flags="woah;eu_zoo"))
    assert r.recommendation == "keep_animal_border_listing"


def test_timeframe_order_includes_longer_than_weekly():
    r = one(_u(flags="woah"), _l(ht="longer_than_weekly", at="weekly"))
    assert r.timeframe_recommendation == "weekly"
    r = one(_u(flags="woah"), _l(ht="longer_than_weekly", at="none"))
    assert r.timeframe_recommendation == "longer_than_weekly"
    r = one(_u(flags="woah"), _l(ht="24h", at="weekly"))
    assert r.timeframe_recommendation == "24h"


def test_unlisted_side_counts_as_none():
    r = one(_u(flags="woah"), _l(hl=False, ht="immediate", al=True, at="weekly"))
    assert r.timeframe_recommendation == "weekly"
    r = one(_u(flags="woah"), _l(hl=False, ht="immediate", al=False, at="24h"))
    assert r.timeframe_recommendation == "none"


def test_blank_or_nan_timeframe_counts_as_none():
    r = one(_u(flags="woah"), _l(ht=float("nan"), at=""))
    assert r.timeframe_recommendation == "none"


def test_unknown_timeframe_raises():
    with pytest.raises(ValueError):
        one(_u(flags="woah"), _l(ht="monthly"))


def test_timeframe_blank_for_non_R1_rows():
    r = one(_u(endemicity="exotic", flags="woah"), _l(ht="immediate", at="immediate"))
    assert r.timeframe_recommendation == ""


def test_recommendation_independent_of_current_listing():
    a = one(_u(flags="woah"), _l(hl=False, al=False, ht="", at=""))
    assert a.recommendation == "notifiable_both"


def test_out_of_scope_rows_dropped():
    out = run([_u("a"), _u("b", in_scope=False, flags="woah")],
              [_l("a"), _l("b")])
    assert list(out.disease_id) == ["a"]


def test_missing_endemicity_raises_naming_disease():
    with pytest.raises(ValueError, match="zz9"):
        run(_u("zz9", endemicity=""))


def test_missing_host_stratum_raises():
    with pytest.raises(ValueError, match="zz8"):
        run(_u("zz8", host=""))


def test_blank_endemicity_on_out_of_scope_row_is_ignored():
    out = run([_u("a"), _u("b", endemicity="", in_scope=False)], [_l("a"), _l("b")])
    assert list(out.disease_id) == ["a"]


def test_csv_string_booleans_parsed():
    r = one(_u(on_priority="TRUE", in_scope="1"), _l(hl="false", al="True", ht="immediate", at="weekly"))
    assert r.recommendation == "notifiable_both"
    assert r.timeframe_recommendation == "weekly"


def test_yes_no_booleans_parsed_case_insensitive():
    # R55: the coding manual (9.1) writes the universe booleans as yes/no
    r = one(_u(on_priority="yes", in_scope="Yes"), _l(hl="No", al="YES", ht="immediate", at="weekly"))
    assert r.recommendation == "notifiable_both"
    assert r.timeframe_recommendation == "weekly"
    assert run(_u(in_scope="no")).empty


def test_bad_boolean_raises():
    with pytest.raises(ValueError, match="cannot parse boolean"):
        run(_u(on_priority="maybe"))


def test_unknown_benchmark_flag_raises():
    with pytest.raises(ValueError):
        run(_u(flags="woah;bogus"))


def test_output_columns():
    out = run(_u())
    assert list(out.columns) == ["disease_id", "recommendation", "rule", "timeframe_recommendation"]


def test_missing_listing_row_gives_none_for_R1():
    out = apply_rule(pd.DataFrame([_u(flags="woah")]),
                     pd.DataFrame(columns=["disease_id", "human_listed", "animal_listed",
                                           "human_timeframe", "animal_timeframe"]))
    assert out.iloc[0].recommendation == "notifiable_both"
    assert out.iloc[0].timeframe_recommendation == "none"


def test_unknown_endemicity_raises():
    with pytest.raises(ValueError, match="endemicity"):
        run(_u(endemicity="rare"))


def test_unknown_host_stratum_raises():
    with pytest.raises(ValueError, match="host_stratum"):
        run(_u(host="cattle"))


def test_unlisted_side_with_unknown_timeframe_raises():
    with pytest.raises(ValueError):
        one(_u(flags="woah"), _l(hl=False, ht="monthly"))


def test_duplicate_universe_id_raises():
    with pytest.raises(ValueError, match="dup1"):
        run([_u("dup1"), _u("dup1")], [_l("dup1")])


def test_duplicate_listing_id_raises():
    with pytest.raises(ValueError, match="dup2"):
        run([_u("dup2")], [_l("dup2"), _l("dup2")])


@pytest.mark.parametrize("missing", [pd.NA, None, float("nan")])
def test_missing_boolean_raises_clear_error(missing):
    with pytest.raises(ValueError, match=r"missing boolean in human_listed for d1"):
        one(_u(flags="woah"), _l(hl=missing))
