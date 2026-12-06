import pandas as pd

from zrh.schema import DIMENSIONS, RATINGS, TABLES, validate_table

SYN = pd.DataFrame({"disease_id": ["rabies", "anthrax"], "name_variant": ["Rabies", "Anthrax"],
                    "source_id": ["x", "x"]})


def _ratings(**kw):
    row = {"disease_id": "rabies", "dimension": 1, "rating": "aligned",
           "rationale": "r", "extractor": "pass1"}
    row.update(kw)
    return pd.DataFrame([row], columns=TABLES["ratings"])


def _state(**kw):
    row = {"state": "Kerala", "disease_id": "rabies", "status": "notified", "instrument": "G.O. 1",
           "instrument_date": "2020", "source_id": "s", "pdf_page": 1, "quote": "q",
           "search_log_ref": ""}
    row.update(kw)
    return pd.DataFrame([row], columns=TABLES["state_matrix"])


def test_constants():
    assert DIMENSIONS[10] == "international_obligation" and len(DIMENSIONS) == 10
    assert RATINGS == ("aligned", "partly_aligned", "not_aligned", "not_determinable", "not_applicable")


def test_validate_ok():
    assert validate_table(_ratings(), "ratings", SYN) == []
    assert validate_table(_state(), "state_matrix", SYN) == []


def test_validate_rejects_bad_rating():
    problems = validate_table(_ratings(rating="partly"), "ratings", SYN)
    assert len(problems) == 1 and "partly" in problems[0]


def test_not_located_cannot_have_instrument():
    p = validate_table(_state(status="not_located", instrument="G.O. 12", search_log_ref="L1"),
                       "state_matrix", SYN)
    assert any("instrument" in x for x in p)
    p = validate_table(_state(status="not_located", instrument="", search_log_ref=""),
                       "state_matrix", SYN)
    assert any("search_log_ref" in x for x in p)
    assert validate_table(_state(status="not_located", instrument="", search_log_ref="L1"),
                          "state_matrix", SYN) == []


def test_validate_dimension_disease_columns():
    assert any("dimension" in x for x in validate_table(_ratings(dimension=11), "ratings", SYN))
    assert any("dimension" in x for x in validate_table(_ratings(dimension="x"), "ratings", SYN))
    assert any("nosuch" in x for x in validate_table(_ratings(disease_id="nosuch"), "ratings", SYN))
    bad = _ratings().drop(columns=["rationale"])
    assert any("columns" in x for x in validate_table(bad, "ratings", SYN))
    assert any("kind" in x for x in validate_table(_ratings(), "bogus", SYN))


def test_validate_facts_vocab():
    row = {"disease_id": "rabies", "side": "cat", "dimension": 3, "element": "laboratory", "value": "v", "quote": "q",
           "source_id": "s", "pdf_page": 0, "extractor": "bot"}
    p = validate_table(pd.DataFrame([row], columns=TABLES["facts"]), "facts", SYN)
    assert any("cat" in x for x in p) and any("bot" in x for x in p) and any("pdf_page" in x for x in p)


def test_validate_universe_vocab():
    row = {c: "" for c in TABLES["universe"]}
    row.update(disease_id="rabies", endemicity="rare", host_stratum="domestic")
    p = validate_table(pd.DataFrame([row]), "universe", SYN)
    assert any("rare" in x for x in p)


def _fact(**kw):
    row = {"disease_id": "rabies", "side": "human", "dimension": 5, "element": "tier", "value": "confirmed",
           "quote": "q", "source_id": "s", "pdf_page": 1, "extractor": "pass1"}
    row.update(kw)
    return pd.DataFrame([row], columns=TABLES["facts"])


def test_facts_element_vocabulary():
    from zrh.schema import CASE_DEF_ELEMENTS, FACT_ELEMENTS
    assert TABLES["facts"][3] == "element"
    assert set(CASE_DEF_ELEMENTS) == {e for d in (5, 6, 7) for e in FACT_ELEMENTS[d]}
    assert validate_table(_fact(), "facts", SYN) == []
    assert validate_table(_fact(dimension=2, element="", value="executive_instrument"), "facts", SYN) == []


def test_case_definition_dimension_rejects_unknown_or_missing_element():
    p = validate_table(_fact(element="symptoms"), "facts", SYN)
    assert len(p) == 1 and "symptoms" in p[0] and "dimension 5" in p[0]
    assert validate_table(_fact(element=""), "facts", SYN)
    assert validate_table(_fact(dimension=7, element="clinical"), "facts", SYN)  # element of another dimension


# ---- fix round 1: R31 (i) whitespace, R31 (ii) closed value lists, R25 author value, data_link -------------

def test_key_columns_with_surrounding_whitespace_are_rejected():
    p = validate_table(_fact(element=" tier"), "facts", SYN)
    assert any("whitespace" in x and "element" in x for x in p)
    p = validate_table(_ratings(disease_id="rabies "), "ratings", SYN)
    assert any("whitespace" in x and "disease_id" in x for x in p)
    p = validate_table(_state(state=" Kerala"), "state_matrix", SYN)
    assert any("whitespace" in x and "state" in x for x in p)


def test_values_must_come_from_the_closed_lists_in_canonical_form():
    ok = [(1, "idsp_p", "listed"), (2, "", "executive_instrument"), (3, "laboratory", "local_body+own_sector_authority"),
          (3, "owner_or_public", "not_stated"), (4, "", "24h"), (5, "tier", "confirmed+probable"),
          (5, "tier", "single_untiered"), (6, "epi_link", "human_case+vector"), (7, "test", "nucleic_acid"),
          (8, "platform", "paper_or_email"), (8, "data_link", "documented_link"), (9, "", "mandatory"),
          (10, "route", "national_route"), (10, "obligation", "applies")]
    for dim, el, val in ok:
        assert validate_table(_fact(dimension=dim, element=el, value=val), "facts", SYN) == [], (dim, el, val)
    bad = [(4, "", "soon"), (5, "tier", "probable+confirmed"), (5, "tier", "confirmed+confirmed"),
           (5, "tier", "confirmed+single_untiered"), (3, "laboratory", "local_body+not_stated"),
           (6, "clinical", "fever + rash"), (6, "epi_link", "animal_contact+case_or_outbreak"),
           (8, "platform", "unspecified"), (1, "idsp_p", "listed+listed_restricted"), (5, "tier", "")]
    for dim, el, val in bad:
        p = validate_table(_fact(dimension=dim, element=el, value=val), "facts", SYN)
        assert len(p) == 1 and "value" in p[0], (dim, el, val, p)
    p = validate_table(_fact(value="probable+confirmed"), "facts", SYN)
    assert "confirmed+probable" in p[0]  # the message gives the canonical form


def test_element_not_supported_only_for_the_author():
    from zrh.schema import ELEMENT_NOT_SUPPORTED
    assert ELEMENT_NOT_SUPPORTED == "element_not_supported"
    assert validate_table(_fact(value=ELEMENT_NOT_SUPPORTED, extractor="author"), "facts", SYN) == []
    assert validate_table(_fact(value=ELEMENT_NOT_SUPPORTED, extractor="pass1"), "facts", SYN)


def test_data_link_is_one_row_per_disease():
    two = pd.concat([_fact(dimension=8, element="data_link", value="planned_link", side=s) for s in ("human", "animal")],
                    ignore_index=True)
    p = validate_table(two, "facts", SYN)
    assert len(p) == 1 and "data_link" in p[0] and "rabies" in p[0]


def test_universe_boolean_columns_are_yes_no_or_blank():
    cols = ("on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "in_scope")
    row = {c: "" for c in TABLES["universe"]}
    row.update(disease_id="rabies", on_priority="yes", on_idsp_p="no", on_idsp_l="",
               on_animal_schedule="true", in_scope="1", extractor="pass1")
    p = validate_table(pd.DataFrame([row]), "universe", SYN)
    assert len(p) == 2 and any("on_animal_schedule" in x for x in p) and any("in_scope" in x for x in p)
    ok = {**row, **{c: "no" for c in cols}}
    assert validate_table(pd.DataFrame([ok]), "universe", SYN) == []


def test_universe_table_has_an_extractor_column():
    # pass1/pass2 provenance, as in the facts and ratings tables (freeze bundle item 4)
    assert TABLES["universe"][-1] == "extractor"
    row = {c: "" for c in TABLES["universe"]}
    row.update(disease_id="rabies", extractor="pass2")
    assert validate_table(pd.DataFrame([row]), "universe", SYN) == []
    for bad in ("bot", ""):
        p = validate_table(pd.DataFrame([{**row, "extractor": bad}]), "universe", SYN)
        assert len(p) == 1 and "extractor" in p[0]


# ---- final review C2, I1, I2 (v0.1.1): benchmark_flags, the not_classified marker, D1 element side ----

def _urow(**kw):
    row = {c: "" for c in TABLES["universe"]}
    row.update(disease_id="rabies", extractor="pass1")
    row.update(kw)
    return pd.DataFrame([row])


def test_benchmark_flags_tokens_order_and_sentinels():
    from zrh.schema import BENCHMARK_FLAGS, NO_BENCHMARK, NOT_CLASSIFIED
    assert (NO_BENCHMARK, NOT_CLASSIFIED) == ("none", "not_classified")
    for ok in ("", "none", "not_classified", "woah", "woah;ihr;us_nlrad", ";".join(BENCHMARK_FLAGS)):
        assert validate_table(_urow(benchmark_flags=ok), "universe", SYN) == [], ok
    for bad in ("ihr;woah", "woah; ihr", "woah;woah", "none;woah", "who", "woah,ihr", "woah;"):
        p = validate_table(_urow(benchmark_flags=bad), "universe", SYN)
        assert len(p) == 1 and "benchmark_flags" in p[0], (bad, p)


def test_not_classified_marker_in_every_classification_column():
    from zrh.schema import NOT_CLASSIFIED
    cols = [c for c in TABLES["universe"] if c not in ("disease_id", "extractor")]
    assert validate_table(_urow(**{c: NOT_CLASSIFIED for c in cols}), "universe", SYN) == []
    assert validate_table(_urow(extractor=NOT_CLASSIFIED), "universe", SYN)


def test_universe_author_values_accept_the_marker_and_check_flags():
    from zrh.schema import check_universe_value
    assert check_universe_value("endemicity", "not_classified") == []
    assert check_universe_value("benchmark_flags", "none") == []
    assert check_universe_value("benchmark_flags", "ihr;woah")


def test_dimension_1_element_matches_the_side():
    assert validate_table(_fact(dimension=1, element="idsp_p", value="listed"), "facts", SYN) == []
    assert validate_table(_fact(dimension=1, element="schedule", value="listed", side="animal"), "facts", SYN) == []
    for side, el in (("human", "schedule"), ("human", "s38_notification"), ("animal", "idsp_p"),
                     ("animal", "idsp_l")):
        p = validate_table(_fact(dimension=1, element=el, value="listed", side=side), "facts", SYN)
        assert len(p) == 1 and "side" in p[0], (side, el, p)
