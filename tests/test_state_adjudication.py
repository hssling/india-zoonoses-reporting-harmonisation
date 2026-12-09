import pandas as pd
import pytest

from zrh.state_layer import adjudicate_state, blind_agreement

COLS = ["state", "disease_id", "status", "instrument", "instrument_date", "source_id", "pdf_page", "quote",
        "search_log_ref"]


def _p(rows):
    return pd.DataFrame([dict(zip(COLS, r + [""] * (len(COLS) - len(r)))) for r in rows])


P1 = _p([["Goa", "rabies", "notified", "G1"], ["Nagaland", "rabies", "not_located"], ["Goa", "brucellosis", "not_located"]])
P2 = _p([["Goa", "rabies", "notified", "G2"], ["Nagaland", "rabies", "notified", "N2"], ["Goa", "brucellosis", "not_located"]])


def test_resolution_takes_the_matching_pass_row():
    res = pd.DataFrame([{"state": "Nagaland", "disease_id": "rabies", "status": "notified", "decided_by": "controller",
                         "rationale": "quote verified"}])
    out = adjudicate_state(P1, P2, resolutions=res).set_index(["state", "disease_id"])
    assert out.loc[("Nagaland", "rabies"), "status"] == "notified"
    assert out.loc[("Nagaland", "rabies"), "instrument"] == "N2"
    assert out.loc[("Nagaland", "rabies"), "adjudication"] == "controller: quote verified"
    assert out.loc[("Goa", "rabies"), "adjudication"] == "pass_agreed"


def test_unresolved_disagreement_fails():
    with pytest.raises(ValueError, match="Nagaland"):
        adjudicate_state(P1, P2, resolutions=pd.DataFrame(columns=["state", "disease_id", "status", "decided_by",
                                                                   "rationale"]))


def test_author_value_overrides_an_agreed_cell():
    res = pd.DataFrame([{"state": "Nagaland", "disease_id": "rabies", "status": "notified", "decided_by": "controller",
                         "rationale": "q"}])
    blind = pd.DataFrame([{"state": "Goa", "disease_id": "brucellosis", "author_value": "notified"}])
    out = adjudicate_state(P1, P2, resolutions=res, blind=blind).set_index(["state", "disease_id"])
    assert out.loc[("Goa", "brucellosis"), "status"] == "notified"
    assert out.loc[("Goa", "brucellosis"), "adjudication"] == "author_blind_sample"


def test_blind_agreement_counts():
    blind = pd.DataFrame([{"state": "Goa", "disease_id": "rabies", "author_value": "notified"},
                          {"state": "Goa", "disease_id": "brucellosis", "author_value": "notified"}])
    r = blind_agreement(P1, P2, blind)
    assert r["n_units"] == 2 and r["percent_agreement"] == 0.5
