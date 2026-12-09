"""A6 version timeline (plan section 5 A6; ADD-11)."""
import pandas as pd
import pytest

from zrh.timeline import STATES, apply_resolutions, timeline, version_listings

COLS = ["source_id", "list_part", "printed_name", "pdf_page", "disease_id", "proposed_id", "extractor"]


def _p(rows):
    return pd.DataFrame([dict(zip(COLS, r)) for r in rows], columns=COLS)


IDS = {"rabies", "dengue", "glanders"}


def test_listing_needs_both_passes_and_skips_slot_examples():
    p1 = _p([("v", "P form", "Rabies", "1", "rabies", "", "a6_pass1"),
             ("v", "P form", "Dengue / DHF", "1", "", "dengue", "a6_pass1"),
             ("v", "P form (example in State specific slot)", "Glanders", "2", "glanders", "", "a6_pass1")])
    p2 = _p([("v", "P form", "Rabies", "1", "rabies", "", "a6_pass2"),
             ("v", "P form", "Dengue/DHF", "1", "", "dengue", "a6_pass2"),
             ("v", "P form", "Glanders", "2", "glanders", "", "a6_pass2")])
    agreed, dis = version_listings(p1, p2, IDS)
    assert agreed["v"] == {"rabies", "dengue"}
    assert dis.to_dict("records") == [{"source_id": "v", "disease_id": "glanders", "found_by": "pass2",
                                       "pages": "2"}]


def test_unresolved_disagreement_stops_and_resolution_applies():
    agreed = {"v": {"rabies"}}
    dis = pd.DataFrame([{"source_id": "v", "disease_id": "glanders", "found_by": "pass2", "pages": "2"}])
    with pytest.raises(ValueError, match="unresolved"):
        apply_resolutions(agreed, dis, pd.DataFrame(columns=["source_id", "disease_id", "listed", "rationale"]))
    res = pd.DataFrame([{"source_id": "v", "disease_id": "glanders", "listed": "yes", "rationale": "p2 item 7"}])
    assert apply_resolutions(agreed, dis, res)["v"] == {"rabies", "glanders"}


def test_timeline_last_state_equals_current_listing():
    u = pd.DataFrame([
        {"disease_id": "rabies", "in_scope": "yes", "on_idsp_p": "yes", "on_idsp_l": "no", "on_animal_schedule": "yes"},
        {"disease_id": "dengue", "in_scope": "yes", "on_idsp_p": "no", "on_idsp_l": "yes", "on_animal_schedule": "no"},
        {"disease_id": "glanders", "in_scope": "yes", "on_idsp_p": "no", "on_idsp_l": "no",
         "on_animal_schedule": "yes"},
        {"disease_id": "x", "in_scope": "no", "on_idsp_p": "yes", "on_idsp_l": "no", "on_animal_schedule": "no"}])
    listings = {"idsp_pform_casedef_legacy": {"rabies"}, "idsp_pform_casedef_2017": {"rabies", "dengue"},
                "idsp_lform_casedef_2017": set(), "idsp_tot_manual_2020": {"rabies", "dengue"},
                "pcicda_act_2009_gazette": {"glanders"}, "dahd_draft_amendment_bill_2025": {"glanders", "rabies"}}
    states, cls, changes = timeline(u, listings)
    assert list(states["state"]) == [s[0] for s in STATES]
    last = states.iloc[-1]
    assert (last["both"], last["human_only"], last["animal_only"], last["neither"]) == (1, 1, 1, 0)
    first = states.iloc[0]
    assert (first["both"], first["human_only"], first["animal_only"], first["neither"]) == (0, 1, 1, 1)
    r = changes[(changes["disease_id"] == "rabies") & (changes["to_state"] == "S5")]
    assert r["effect"].tolist() == ["gap_closed"]
    assert "x" not in set(cls["disease_id"])
