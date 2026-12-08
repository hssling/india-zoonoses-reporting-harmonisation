"""Phase 3 Task 3: State search log consolidation and checks (SEARCH_PROTOCOL sections 3, 4, 6; ADD-8, ADD-9)."""
import pandas as pd
import pytest

from zrh.state_search import (CANDIDATE_COLUMNS, LOG_COLUMNS, collect, log_problems, seed_rows)


def _log(state, disease, outcomes):
    stem = state.lower().replace(" ", "_")
    return [[f"SL-{stem}-{disease}", state, disease, str(i + 1), "2026-12-09", f"WebSearch: q{i}", "3", o]
            for i, o in enumerate(outcomes)]


def _df(rows):
    return pd.DataFrame(rows, columns=LOG_COLUMNS)


def test_valid_logs_pass():
    rows = (_log("Kerala", "rabies", ["nothing_relevant", "instrument_located"])
            + _log("Kerala", "brucellosis", ["nothing_relevant"] * 4 + ["nothing_relevant"])
            + _log("Kerala", "scrub_typhus", ["site_unavailable", "cross_check_only", "nothing_relevant",
                                               "cross_check_only", "nothing_relevant"]))
    assert log_problems(_df(rows)) == []


@pytest.mark.parametrize("rows,msg", [
    (_log("Kerala", "rabies", ["nothing_relevant", "nothing_relevant"]), "step 5"),          # stopped early
    (_log("Kerala", "rabies", ["instrument_located", "nothing_relevant"]), "after"),        # ran past the stop
    ([r for i, r in enumerate(_log("Kerala", "rabies", ["nothing_relevant"] * 5)) if i != 2], "gap"),
    (_log("Kerala", "rabies", ["nothing_relevant"] * 4 + ["found"]), "outcome"),
    (_log("Orissa", "rabies", ["instrument_located"]), "Orissa"),
    (_log("Kerala", "anthrax", ["instrument_located"]), "anthrax"),
])
def test_log_problems_named(rows, msg):
    probs = log_problems(_df(rows))
    assert probs and any(msg in p for p in probs), probs


def test_bad_ref_and_count():
    rows = _log("Kerala", "rabies", ["instrument_located"])
    rows[0][0] = "SL-kerala-brucellosis"
    rows[0][6] = "about 10"
    probs = " ".join(log_problems(_df(rows)))
    assert "search_log_ref" in probs and "results_examined" in probs


def _write_state(root, stem, log_rows, cand_rows):
    d = root / "data_local" / "state_search" / stem
    d.mkdir(parents=True)
    _df(log_rows).to_csv(d / "search_log.csv", index=False)
    pd.DataFrame(cand_rows, columns=CANDIDATE_COLUMNS).to_csv(d / "candidates.csv", index=False)


def test_collect_merges_and_reports_missing_states(tmp_path):
    _write_state(tmp_path, "kerala", _log("Kerala", "rabies", ["instrument_located"])
                 + _log("Kerala", "brucellosis", ["nothing_relevant"] * 5)
                 + _log("Kerala", "scrub_typhus", ["nothing_relevant"] * 5),
                 [["rabies", "1", "https://x/k.pdf", "Order", "Health Dept", "G.O. 1", "2024-01-01", "yes",
                   "rabies is notifiable", "2", ""]])
    log, cands, missing = collect(tmp_path)
    assert len(log) == 11 and list(log.columns) == LOG_COLUMNS
    assert list(cands.columns) == ["state"] + CANDIDATE_COLUMNS and cands.loc[0, "state"] == "Kerala"
    assert len(missing) == 35 and "Kerala" not in missing


def test_seed_rows_dedupe_by_url_and_skip_cross_checks(tmp_path):
    cands = pd.DataFrame([
        ["Kerala", "rabies", "1", "https://x/k.pdf", "Order", "Health Dept", "G.O. 1", "2024-01-01", "yes", "w", "2", ""],
        ["Kerala", "brucellosis", "1", "https://x/k.pdf", "Order", "Health Dept", "G.O. 1", "2024-01-01", "yes", "w",
         "2", ""],
        ["Kerala", "scrub_typhus", "4", "https://pib/x", "PIB", "PIB", "", "", "no", "w", "", "cross_check: PIB"],
        ["Goa", "rabies", "2", "https://g/page", "List", "DHS", "", "", "no", "w", "", "doubtful: undated page"],
    ], columns=["state"] + CANDIDATE_COLUMNS)
    seeds = seed_rows(cands)
    assert seeds["source_id"].tolist() == ["state_kerala_01", "state_goa_01"]
    assert seeds["side"].eq("state").all() and seeds["expect"].tolist() == ["pdf", "html"]
    assert seeds.loc[0, "jurisdiction"] == "Kerala"
