"""Universe variants for A5 and S1, S2, S3, S6 (analysis plan section 5; manual 9.2, 9.3, 8.3, 14)."""
import pandas as pd
import pytest

from zrh.sensitivity import VARIANTS, variant_universe, zoonotic

COLS = ["disease_id", "zoonotic_ref", "on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule",
        "schedule_group", "benchmark_flags", "endemicity", "host_stratum", "in_scope", "exclusion_reason"]


def _r(did, ref="woah=yes;taylor=not_checked", prio="no", p="no", l="no", a="no", flags="none", end="endemic",
       host="domestic", scope="yes", reason=""):
    return dict(zip(COLS, [did, ref, prio, p, l, a, "", flags, end, host, scope, reason]))


U = pd.DataFrame([
    _r("rabies", p="yes", a="yes", flags="woah"),
    _r("taylor_only", ref="woah=no_page;taylor=yes", a="yes"),                       # in only via Taylor fallback
    _r("woah_no_taylor_yes", ref="woah=no;taylor=yes", a="yes", scope="no", reason="not_zoonotic"),
    _r("bench_exotic", ref="woah=no;taylor=yes", flags="eu_hum", end="exotic", scope="no", reason="not_zoonotic"),
    _r("not_checked", ref="woah=no;taylor=not_checked", a="yes", scope="no", reason="not_zoonotic"),
    _r("slot", ref="", scope="no", reason="syndrome_or_slot", end="", host=""),
    _r("chandipura_virus_disease", ref="woah=no_page;taylor=yes", host="wildlife_vector_only", scope="no",
       reason="syndrome_or_slot"),
    _r("influenza", l="yes", flags="woah"),
    _r("avian_influenza", a="yes", flags="woah", host="both"),
    _r("equine_influenza", a="yes", flags="woah"),
    _r("kala_azar", p="yes", host="wildlife_vector_only", flags="none", prio="yes"),
    _r("leishmaniosis", a="yes", host="both", flags="woah"),
    _r("sporadic_one", a="yes", end="sporadic"),
])


def _scope(u):
    return set(u.loc[u["in_scope"] == "yes", "disease_id"])


def test_zoonotic_rules():
    assert zoonotic("woah=no_page;taylor=yes", "primary") == "yes"
    assert zoonotic("woah=no_page;taylor=yes", "woah_only") == "no"
    assert zoonotic("woah=no;taylor=yes", "broad") == "yes"
    assert zoonotic("woah=no;taylor=not_checked", "broad") == "unknown"
    assert zoonotic("woah=yes;taylor=not_checked", "woah_only") == "yes"


def test_s1a_woah_only_drops_taylor_only():
    v = variant_universe(U, "S1a")
    assert "taylor_only" not in _scope(v) and "rabies" in _scope(v)
    assert v.set_index("disease_id").loc["taylor_only", "exclusion_reason"] == "not_zoonotic"


def test_s1b_broad_adds_listed_and_records_unknown():
    v = variant_universe(U, "S1b")
    assert "woah_no_taylor_yes" in _scope(v)       # on the Schedule, zoonotic by Taylor
    assert "bench_exotic" not in _scope(v)          # benchmark-only and exotic: still out (9.2)
    assert "not_checked" not in _scope(v)
    assert v.attrs["unknown"] == ["not_checked"]   # Taylor not consulted: reported, not guessed
    assert "slot" not in _scope(v)                  # syndromes and slots never enter


def test_s2_slot_examples_listed():
    v = variant_universe(U, "S2").set_index("disease_id")
    assert v.loc["chandipura_virus_disease", ["in_scope", "on_idsp_p"]].tolist() == ["yes", "yes"]


def test_s3_restricted_entries_fold_into_broader():
    v = variant_universe(U, "S3").set_index("disease_id")
    assert v.loc["influenza", "on_animal_schedule"] == "yes"
    assert v.loc["avian_influenza", ["in_scope", "exclusion_reason"]].tolist() == ["no", "merged_S3"]


def test_s6_keep_apart_pair_merged():
    v = variant_universe(U, "S6").set_index("disease_id")
    m = v.loc["leishmaniasis_merged_S6"]
    assert m[["in_scope", "on_idsp_p", "on_animal_schedule", "on_priority", "host_stratum"]].tolist() == [
        "yes", "yes", "yes", "yes", "both"]
    assert m["benchmark_flags"] == "woah"
    assert v.loc["kala_azar", "in_scope"] == "no" and v.loc["leishmaniosis", "exclusion_reason"] == "merged_S6"


def test_a5_endemic_only():
    v = variant_universe(U, "A5")
    assert "sporadic_one" not in _scope(v) and "rabies" in _scope(v)


def test_unknown_variant():
    assert set(VARIANTS) == {"A5", "S1a", "S1b", "S2", "S3", "S6"}
    with pytest.raises(ValueError):
        variant_universe(U, "S9")


def test_variant_reasons_accepted_only_on_a_variant_universe():
    from zrh.primary import _check_universe
    from zrh.schema import TABLES
    full = U.assign(**{c: "" for c in TABLES["universe"] if c not in U.columns})
    v = variant_universe(full, "A5")
    _check_universe(v, "exempt")  # not_endemic_A5 is a variant reason
    plain = v.copy()
    plain.attrs = {}
    with pytest.raises(ValueError, match="exclusion_reason"):
        _check_universe(plain, "exempt")
