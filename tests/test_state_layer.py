"""Phase 3 Task 5: P4 State tracer layer (analysis plan sections 5 P4 and 8; manual 11)."""
import pandas as pd
import pytest

from zrh.state_layer import (PENDING, STATES, TRACERS, provisional_matrix, status_counts, wide_matrix)

COLS = ["state", "disease_id", "status", "instrument", "instrument_date", "source_id", "pdf_page", "quote",
        "search_log_ref"]


def _ref(s, d):
    return f"SL-{s.lower().replace(' ', '_')}-{d}"


def _pass(status_of):
    rows = []
    for s in STATES:
        for d in TRACERS:
            st = status_of(s, d)
            loc = st == "not_located"
            rows.append([s, d, st, "" if loc else "Act", "" if loc else "2020-01-01", "" if loc else "src",
                         "" if loc else "1", "" if loc else "q", _ref(s, d)])
    return pd.DataFrame(rows, columns=COLS)


def test_states_and_tracers_fixed():
    assert len(STATES) == 36 and STATES[0] == "Andhra Pradesh" and STATES[-1] == "Puducherry"
    assert "Delhi" in STATES and "Ladakh" in STATES
    assert TRACERS == ("rabies", "brucellosis", "scrub_typhus")


def test_provisional_marks_disagreements_pending():
    p1 = _pass(lambda s, d: "notified" if s == "Kerala" else "not_located")
    p2 = _pass(lambda s, d: "notified" if s in ("Kerala", "Goa") and d == "rabies" else
               "notified" if s == "Kerala" else "not_located")
    m = provisional_matrix(p1, p2).set_index(["state", "disease_id"])["status"]
    assert m[("Kerala", "brucellosis")] == "notified"
    assert m[("Goa", "rabies")] == PENDING
    assert m[("Goa", "brucellosis")] == "not_located"
    assert len(m) == 108


def test_provisional_refuses_incomplete_pass():
    p1 = _pass(lambda s, d: "not_located")
    with pytest.raises(ValueError, match="108"):
        provisional_matrix(p1.iloc[:-1], p1)


def test_wide_and_counts_keep_not_located_separate():
    m = _pass(lambda s, d: "notified" if d == "rabies" and s < "K" else "not_located")[["state", "disease_id",
                                                                                         "status"]]
    w = wide_matrix(m)
    assert list(w.columns) == list(TRACERS) and len(w) == 36 and w.index[0] == "Andhra Pradesh"
    c = status_counts(m)
    assert c.loc["rabies", "notified"] + c.loc["rabies", "not_located"] == 36
    assert c.loc["rabies", "not_notified"] == 0  # not_located is never counted as not_notified
    assert list(c.columns) == ["notified", "not_notified", "not_located", PENDING]


def test_wide_refuses_unknown_state_or_status():
    m = _pass(lambda s, d: "not_located")[["state", "disease_id", "status"]]
    bad = m.copy()
    bad.loc[0, "state"] = "Orissa"
    with pytest.raises(ValueError, match="Orissa"):
        wide_matrix(bad)
    bad = m.copy()
    bad.loc[0, "status"] = "absent"
    with pytest.raises(ValueError, match="absent"):
        wide_matrix(bad)
