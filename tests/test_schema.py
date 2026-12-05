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
    assert validate_table(_fact(dimension=2, element=""), "facts", SYN) == []


def test_case_definition_dimension_rejects_unknown_or_missing_element():
    p = validate_table(_fact(element="symptoms"), "facts", SYN)
    assert len(p) == 1 and "symptoms" in p[0] and "dimension 5" in p[0]
    assert validate_table(_fact(element=""), "facts", SYN)
    assert validate_table(_fact(dimension=7, element="clinical"), "facts", SYN)  # element of another dimension
