"""Table 1 (analysis plan section 7): listing table + the frozen rule behind zrh.rulecheck."""
import pandas as pd
import pytest

from zrh.table1 import HOST_UNCLASSIFIED_READINGS, build_listing, table1

U_COLS = ["disease_id", "in_scope", "endemicity", "host_stratum", "on_priority", "benchmark_flags", "on_idsp_p",
          "on_idsp_l", "on_animal_schedule"]


def _u(did, end="endemic", host="domestic", prio="no", flags="woah", p="no", l="no", a="no", scope="yes"):
    return dict(zip(U_COLS, [did, scope, end, host, prio, flags, p, l, a]))


def _f(did, side, value):
    return {"disease_id": did, "side": side, "dimension": "4", "element": "", "value": value, "adjudication": "agreed"}


UNIVERSE = pd.DataFrame([
    _u("anthrax", host="both", prio="yes", p="yes", a="yes"),          # R1; human weekly, animal immediate
    _u("kfd", host="wildlife_vector_only", flags="none", prio="yes"),  # R2
    _u("exo", end="exotic", flags="woah;us_nndss", a="yes"),           # R3 with human immediate
    _u("measles", host="", flags="eu_hum;us_nndss", l="yes"),          # host not classified
    _u("out", scope="no", host="", flags="none"),                      # out of scope: dropped
])
FACTS = pd.DataFrame([_f("anthrax", "human", "weekly"), _f("anthrax", "animal", "immediate"),
                      _f("measles", "human", "weekly")])


def test_listing_reads_lists_and_dimension4_timeframes():
    lst = build_listing(UNIVERSE, FACTS).set_index("disease_id")
    assert list(lst.index) == ["anthrax", "kfd", "exo", "measles"]  # in-scope rows only, universe order
    assert lst.loc["anthrax", ["human_listed", "animal_listed"]].tolist() == ["yes", "yes"]
    assert lst.loc["anthrax", ["human_timeframe", "animal_timeframe"]].tolist() == ["weekly", "immediate"]
    assert lst.loc["kfd", ["human_listed", "animal_listed", "human_timeframe"]].tolist() == ["no", "no", ""]
    assert lst.loc["measles", "human_listed"] == "yes"  # L list counts as human listed


def test_withdrawn_fact_is_no_timeframe():
    f = pd.DataFrame([_f("anthrax", "human", "element_not_supported")])
    assert build_listing(UNIVERSE, f).set_index("disease_id").loc["anthrax", "human_timeframe"] == ""


def test_table1_literal_reading():
    t = table1(UNIVERSE, FACTS, host_unclassified="literal").set_index("disease_id")
    assert t.loc["anthrax", ["rule", "recommendation", "timeframe_recommendation"]].tolist() == [
        "R1", "notifiable_both", "immediate"]  # stricter of weekly / immediate (R4)
    assert t.loc["kfd", "rule"] == "R2"
    assert t.loc["exo", "recommendation"] == "keep_animal_border_listing_plus_human_immediate"
    assert t.loc["measles", ["rule", "recommendation"]].tolist() == ["host_not_classified", "no_change"]
    assert "out" not in t.index
    assert t.loc["anthrax", "gap"] == "none"  # listed on both sides now


def test_table1_wildlife_reading_gives_r2_for_unclassified():
    t = table1(UNIVERSE, FACTS, host_unclassified="as_wildlife_vector_only").set_index("disease_id")
    assert t.loc["measles", ["rule", "recommendation"]].tolist() == ["R2", "notifiable_human_plus_wildlife_instrument"]
    assert t.loc["measles", "host_reading"] == "as_wildlife_vector_only"


def test_unknown_reading_stops():
    assert HOST_UNCLASSIFIED_READINGS == ("literal", "as_wildlife_vector_only")
    with pytest.raises(ValueError):
        table1(UNIVERSE, FACTS, host_unclassified="guess")


def test_gap_column():
    t = table1(UNIVERSE, FACTS, host_unclassified="literal").set_index("disease_id")
    assert t.loc["kfd", "gap"] == "human_side_unlisted"  # R2 recommends the human side; not listed now
    assert t.loc["exo", "gap"] == "human_side_unlisted"  # R3 with human immediate; human side not listed
