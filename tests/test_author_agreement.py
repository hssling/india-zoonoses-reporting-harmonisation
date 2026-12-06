"""Author adjudication reader, author-vs-AI agreement and the adjudicated pilot tables (Task 8 step 6).

Synthetic fixtures only: the real author workbooks in data_local/author/ are never read by the tests.
"""
import importlib.util
import json
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.adjudication import ENTRY_PROVENANCE, adjudicate, author_agreement
from zrh.reliability import krippendorff_alpha, reliability_summary
from zrh.schema import ELEMENT_NOT_SUPPORTED, validate_table
from zrh.workbook import read_author_workbook

SRC = Path(__file__).resolve().parents[1] / "src"


def _load(name, file):
    spec = importlib.util.spec_from_file_location(name, SRC / file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


COMPARE = _load("compare_runner_aa", "02_compare_passes.py")
AGREE = _load("author_agreement_runner", "03_author_agreement.py")

QUOTE = "the quick brown fox jumps over the lazy dog today"
ENS = ELEMENT_NOT_SUPPORTED
SYN = pd.DataFrame({"disease_id": ["d1", "d2"]})


# ---------------------------------------------------------------- workbook reader

def _write(path, blind, dis):
    with pd.ExcelWriter(path, engine="openpyxl") as xw:
        if blind is not None:
            pd.DataFrame(blind).to_excel(xw, sheet_name="blind_sample", index=False)
        if dis is not None:
            pd.DataFrame(dis).to_excel(xw, sheet_name="disagreements", index=False)
    return path


def _blind_row(**kw):
    row = {"disease_id": "d1", "side": "human", "dimension": "4", "element": "", "cited": "S1 p1",
           "author_value": "weekly", "author_note": "n", "decision_entry": "tool_entered"}
    row.update(kw)
    return row


def _dis_row(**kw):
    row = {"disease_id": "d2", "side": "human", "dimension": "5", "element": "tier", "pass1": "confirmed",
           "pass2": "confirmed+probable", "author_decision": "confirmed+probable", "author_note": "n",
           "decision_entry": "tool_entered"}
    row.update(kw)
    return row


def test_reader_returns_both_sheets_normalised(tmp_path):
    p = _write(tmp_path / "f.xlsx",
               [_blind_row(), _blind_row(dimension="3", author_value="practitioner=local_body|laboratory=local_body")],
               [_dis_row()])
    blind, dis = read_author_workbook(p, "facts")
    assert list(blind["author_value"]) == ["weekly", "laboratory=local_body | practitioner=local_body"]
    assert list(dis["author_decision"]) == ["confirmed+probable"]
    assert list(blind["dimension"]) == ["4", "3"] and list(blind["element"]) == ["", ""]


def test_reader_missing_file_sheet_or_column_fails_closed(tmp_path):
    with pytest.raises(ValueError, match="not found"):
        read_author_workbook(tmp_path / "absent.xlsx", "facts")
    p = _write(tmp_path / "a.xlsx", [_blind_row()], None)
    with pytest.raises(ValueError, match="disagreements"):
        read_author_workbook(p, "facts")
    row = _blind_row()
    del row["author_value"]
    p = _write(tmp_path / "b.xlsx", [row], [_dis_row()])
    with pytest.raises(ValueError, match="author_value"):
        read_author_workbook(p, "facts")
    row = _dis_row()
    del row["element"]
    p = _write(tmp_path / "c.xlsx", [_blind_row()], [row])
    with pytest.raises(ValueError, match="element"):
        read_author_workbook(p, "facts")


def test_reader_lists_every_invalid_row(tmp_path):
    p = _write(tmp_path / "f.xlsx",
               [_blind_row(author_value="soonish"), _blind_row(), _blind_row(dimension="3", author_value="plumber=x")],
               [_dis_row(author_decision="probable+confirmed")])
    with pytest.raises(ValueError) as e:
        read_author_workbook(p, "facts")
    msg = str(e.value)
    assert "blind_sample row 2" in msg and "blind_sample row 4" in msg and "disagreements row 2" in msg
    assert "blind_sample row 3" not in msg


def test_reader_blank_author_cell_is_an_error(tmp_path):
    p = _write(tmp_path / "f.xlsx", [_blind_row(author_value="")], [_dis_row(decision_entry="")])
    with pytest.raises(ValueError) as e:
        read_author_workbook(p, "facts")
    assert "blind_sample row 2" in str(e.value) and "disagreements row 2" in str(e.value)


def test_reader_accepts_element_not_supported_and_checks_ratings_and_universe(tmp_path):
    p = _write(tmp_path / "f.xlsx", [_blind_row(author_value=ENS)], [_dis_row(author_decision=ENS)])
    blind, dis = read_author_workbook(p, "facts")
    assert blind.loc[0, "author_value"] == ENS and dis.loc[0, "author_decision"] == ENS
    rb = [{"disease_id": "d1", "dimension": "2", "cited": "", "author_value": "partly_aligned",
           "author_note": "n", "decision_entry": "tool_entered"}]
    rd = [{"disease_id": "d1", "dimension": "3", "pass1": "aligned", "pass2": "not_aligned",
           "author_decision": "kind_of", "author_note": "n", "decision_entry": "tool_entered"}]
    with pytest.raises(ValueError, match="kind_of"):
        read_author_workbook(_write(tmp_path / "r.xlsx", rb, rd), "ratings")
    ub = [{"disease_id": "d1", "column": "on_idsp_p", "cited": "", "author_value": "Yes", "author_note": "n",
           "decision_entry": "tool_entered"},
          {"disease_id": "d1", "column": "endemicity", "cited": "", "author_value": "rare", "author_note": "n",
           "decision_entry": "tool_entered"}]
    no_dis = pd.DataFrame(columns=["disease_id", "column", "pass1", "pass2", "author_decision", "author_note",
                                   "decision_entry"])
    with pytest.raises(ValueError) as e:
        read_author_workbook(_write(tmp_path / "u.xlsx", ub, no_dis), "universe")
    msg = str(e.value)
    assert "blind_sample row 3" in msg and "rare" in msg
    assert "blind_sample row 2" not in msg  # "Yes" normalises to the valid "yes"


# ---------------------------------------------------------------- agreement

def _fact(d, dim, el, value, ex, side="human"):
    return {"disease_id": d, "side": side, "dimension": dim, "element": el, "value": value, "quote": QUOTE,
            "source_id": "S1", "pdf_page": "1", "extractor": ex}


def _passes():
    def rows(ex, tier):
        return pd.DataFrame([_fact("d1", "4", "", "weekly", ex),
                             _fact("d1", "3", "practitioner", "own_sector_authority", ex),
                             _fact("d1", "3", "laboratory", "own_sector_authority", ex),
                             _fact("d2", "4", "", "24h", ex),
                             _fact("d2", "5", "tier", tier, ex)])
    p1, p2 = rows("pass1", "confirmed"), rows("pass2", "confirmed+probable")
    p2 = pd.concat([p2, pd.DataFrame([_fact("d1", "8", "platform", "ihip", "pass2")])], ignore_index=True)
    return p1, p2


def _blind():
    return pd.DataFrame([
        {"disease_id": "d1", "side": "human", "dimension": "4", "element": "", "author_value": "weekly"},
        {"disease_id": "d1", "side": "human", "dimension": "3", "element": "",  # set unit, R27: order/spacing ignored
         "author_value": "practitioner=own_sector_authority|laboratory=own_sector_authority "},
        {"disease_id": "d2", "side": "human", "dimension": "4", "element": "", "author_value": ENS}])


def test_author_agreement_set_equality_and_element_not_supported_disagrees_with_both():
    p1, p2 = _passes()
    out = author_agreement(_blind(), p1, p2, "facts")
    assert out["n_units"] == 3 and out["n_element_not_supported"] == 1
    for name in ("author_vs_pass1", "author_vs_pass2"):
        s = out[name]
        assert s["n_cells"] == 3
        assert s["percent_agreement"] == pytest.approx(2 / 3)
        # hand computation: values weekly x2, set x2, ENS, 24h; Do = 2, De = 36 - 10 = 26; 1 - 5 * 2 / 26
        assert s["alpha_nominal"] == pytest.approx(16 / 26)
        # ordinal timeframe uses the 02 rule: only units with both values on the R4 scale (ENS is not)
        assert s["n_cells_ordinal_timeframe"] == 1 and s["alpha_ordinal_timeframe"] is None
    assert [u["author"] for u in out["disagreeing_units"]] == [ENS]


def test_author_agreement_ratings_use_ordinal_and_nominal():
    def rt(vals, ex):
        return pd.DataFrame({"disease_id": ["d1", "d1", "d2"], "dimension": ["1", "2", "1"], "rating": vals,
                             "rationale": "r", "extractor": ex})
    p = rt(["aligned", "partly_aligned", "not_aligned"], "pass1")
    blind = pd.DataFrame({"disease_id": ["d1", "d1", "d2"], "dimension": ["1", "2", "1"],
                          "author_value": ["aligned", "partly_aligned", "partly_aligned"]})
    out = author_agreement(blind, p, p.assign(extractor="pass2"), "ratings")
    s = out["author_vs_pass1"]
    assert s["percent_agreement"] == pytest.approx(2 / 3) and s["n_cells_ordinal"] == 3
    units = [["aligned", "aligned"], ["partly_aligned", "partly_aligned"], ["partly_aligned", "not_aligned"]]
    assert s["alpha_ordinal"] == pytest.approx(
        krippendorff_alpha(units, "ordinal", ["not_aligned", "partly_aligned", "aligned"]))
    assert s["alpha_nominal"] == pytest.approx(krippendorff_alpha(units, "nominal"))


def test_author_agreement_refuses_a_blind_unit_missing_from_a_pass():
    p1, p2 = _passes()
    blind = pd.DataFrame([{"disease_id": "d2", "side": "animal", "dimension": "4", "element": "",
                           "author_value": "weekly"}])
    with pytest.raises(ValueError, match="stale"):
        author_agreement(blind, p1, p2, "facts")


def test_reliability_summary_matches_the_pass_compare_fields():
    frame = pd.DataFrame({"column": ["endemicity", "endemicity", "on_idsp_p"]})
    s = reliability_summary("universe", ["endemic", "sporadic", "yes"], ["endemic", "exotic", "yes"], frame,
                            n_both_blank=4)
    assert list(s) == ["n_cells", "percent_agreement", "alpha_nominal", "n_pairable", "n_one_side_absent",
                       "n_both_blank", "n_cells_ordinal_endemicity", "alpha_ordinal_endemicity"]
    assert s["n_cells"] == 3 and s["n_both_blank"] == 4 and s["n_cells_ordinal_endemicity"] == 2


# ---------------------------------------------------------------- adjudicated tables

def _dis():
    return pd.DataFrame([
        {"disease_id": "d2", "side": "human", "dimension": "5", "element": "tier",
         "author_decision": "confirmed+probable", "author_note": "n"},
        {"disease_id": "d1", "side": "human", "dimension": "8", "element": "platform", "author_decision": ENS,
         "author_note": "n"}])


def test_adjudicate_takes_agreed_rows_from_pass1_and_author_decisions_elsewhere():
    p1, p2 = _passes()
    adj, counts = adjudicate(p1, p2, _dis(), "facts")
    assert counts == {"n": 2, "author_chose_pass1": 0, "author_chose_pass2": 1, "element_not_supported": 1,
                      "author_other": 0}
    adj = adj.set_index(["disease_id", "dimension", "element"])
    assert len(adj) == 6
    agreed = adj[adj["adjudication"] == "agreed"]
    assert len(agreed) == 4 and set(agreed["extractor"]) == {"pass1"}
    tier = adj.loc[("d2", "5", "tier")]
    assert tier["value"] == "confirmed+probable" and tier["adjudication"] == "author" and tier["extractor"] == "author"
    plat = adj.loc[("d1", "8", "platform")]
    assert plat["value"] == ENS and plat["extractor"] == "author" and plat["source_id"] == "S1"
    assert validate_table(adj.reset_index()[list(p1.columns)], "facts", SYN) == []


def test_adjudicate_refuses_unadjudicated_or_stale_decisions():
    p1, p2 = _passes()
    with pytest.raises(ValueError, match="no author decision"):
        adjudicate(p1, p2, _dis().iloc[:1], "facts")
    extra = pd.concat([_dis(), pd.DataFrame([{"disease_id": "d1", "side": "human", "dimension": "4", "element": "",
                                              "author_decision": "weekly", "author_note": "n"}])])
    with pytest.raises(ValueError, match="not a disagreement"):
        adjudicate(p1, p2, extra, "facts")
    other = _dis().assign(author_decision=["suspected", ENS])
    with pytest.raises(ValueError, match="matches neither pass"):
        adjudicate(p1, p2, other, "facts")


def test_adjudicate_universe_returns_the_wide_table():
    row = {"disease_id": "d1", "zoonotic_ref": "", "on_priority": "", "on_idsp_p": "yes", "on_idsp_l": "no",
           "on_animal_schedule": "yes", "schedule_group": "a", "benchmark_flags": "", "endemicity": "",
           "host_stratum": "", "in_scope": "", "exclusion_reason": "", "extractor": "pass1"}
    u = pd.DataFrame([row, {**row, "disease_id": "d2"}])
    u2 = u.assign(extractor="pass2")
    u2.loc[u2["disease_id"] == "d1", "on_idsp_l"] = "yes"
    dis = pd.DataFrame([{"disease_id": "d1", "column": "on_idsp_l", "author_decision": "yes", "author_note": "n"}])
    adj, counts = adjudicate(u, u2, dis, "universe")
    assert counts["author_chose_pass2"] == 1
    assert list(adj.columns) == list(u.columns) + ["adjudication"]
    assert adj.loc[0, "on_idsp_l"] == "yes" and adj.loc[0, "adjudication"] == "author"
    assert adj.loc[0, "schedule_group"] == "a" and adj.loc[0, "on_priority"] == ""
    # provenance as in facts and ratings: an author-decided disease row is `author`, an agreed one keeps pass 1
    assert list(adj["extractor"]) == ["author", "pass1"] and list(adj["adjudication"]) == ["author", "agreed"]
    assert validate_table(adj.drop(columns="adjudication"), "universe", SYN) == []


# ---------------------------------------------------------------- runner

def _root(tmp_path):
    (tmp_path / "data").mkdir()
    # a stand-in register (I3): S1 is not a governing source, so pilot runs report it as FLAGGED only
    pd.DataFrame([{"source_id": "S1", "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv", index=False)
    SYN.to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / "S1"
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    p1, p2 = _passes()
    for n, df in (("pass1", p1), ("pass2", p2)):
        d = tmp_path / "data" / "extraction" / "pilot" / n
        d.mkdir(parents=True)
        df.to_csv(d / "facts.csv", index=False)
    return tmp_path


def _fill(path, sheet, column, values):
    wb = openpyxl.load_workbook(path)
    ws = wb[sheet]
    head = [c.value for c in ws[1]]
    for name, vals in (("author_note", ["note"] * len(values)), ("decision_entry", ["tool_entered"] * len(values)),
                       (column, values)):
        col = head.index(name) + 1
        for i, v in enumerate(vals, start=2):
            ws.cell(row=i, column=col, value=v)
    wb.save(path)


def test_runner_writes_adjudicated_table_and_agreement_json(tmp_path):
    root = _root(tmp_path)
    COMPARE.main(root, "facts", pilot=True)  # builds the (unfilled) author workbook
    book = root / "data_local" / "author" / "facts_author_check.xlsx"
    blind = pd.read_excel(book, sheet_name="blind_sample", dtype=str).fillna("")
    dis = pd.read_excel(book, sheet_name="disagreements", dtype=str).fillna("")
    truth = {("d1", "4", ""): "weekly", ("d2", "4", ""): ENS,
             ("d1", "3", ""): "practitioner=own_sector_authority | laboratory=own_sector_authority"}
    _fill(book, "blind_sample", "author_value",
          [truth[(r.disease_id, r.dimension, r.element)] for r in blind.itertuples()])
    _fill(book, "disagreements", "author_decision",
          ["confirmed+probable" if r.dimension == "5" else ENS for r in dis.itertuples()])
    assert AGREE.main(root, tables=("facts",), pilot=True) == 0
    adj = pd.read_csv(root / "data" / "extraction" / "pilot" / "adjudicated" / "facts.csv", dtype=str,
                      keep_default_na=False)
    assert set(adj["adjudication"]) == {"agreed", "author"} and len(adj) == 6
    out = json.loads((root / "outputs" / "author_agreement_facts.json").read_text(encoding="utf-8"))
    assert out["entry_provenance"] == ENTRY_PROVENANCE
    assert ENTRY_PROVENANCE == ("author-attested judgements, tool-entered; entry session had access to AI pass "
                                "values; blinding not verifiable (R60)")
    assert out["disagreements"] == {"n": 2, "author_chose_pass1": 0, "author_chose_pass2": 1,
                                    "element_not_supported": 1, "author_other": 0}
    assert out["decision_entry_counts"] == {"tool_entered": len(blind) + len(dis)}
    assert out["blind_sample"]["n_units"] == len(blind)
    # v0.1.1 checks are reported on a pilot run, never applied to the rows (R65): S1 governs no side (I3); the
    # element_not_supported row is not a fact; no quote is OCR-only (I5)
    assert len(out["flags"]["governing_source"]) == 5 and out["flags"]["ocr_unconfirmed"] == []


def test_runner_refuses_without_pilot(tmp_path):
    with pytest.raises(SystemExit):
        AGREE.main(tmp_path, tables=("facts",), pilot=False)


# ---------------------------------------------------------------- final review I2: universe missing keys

def _urow(d, ex="pass1", **kw):
    row = {"disease_id": d, "zoonotic_ref": "", "on_priority": "", "on_idsp_p": "yes", "on_idsp_l": "no",
           "on_animal_schedule": "yes", "schedule_group": "a", "benchmark_flags": "", "endemicity": "",
           "host_stratum": "", "in_scope": "", "exclusion_reason": "", "extractor": ex}
    row.update(kw)
    return row


NO_UDIS = pd.DataFrame(columns=["disease_id", "column", "author_decision", "author_note"])


def test_adjudicate_universe_disease_in_one_pass_only_with_blank_cells_needs_no_decision():
    blank = {c: "" for c in ("on_idsp_p", "on_idsp_l", "on_animal_schedule")}
    u1 = pd.DataFrame([_urow("d1", **blank), _urow("d2")])
    u2 = pd.DataFrame([_urow("d2", "pass2")])
    adj, counts = adjudicate(u1, u2, NO_UDIS, "universe")
    assert counts["n"] == 0
    d1 = adj.set_index("disease_id").loc["d1"]
    assert d1["on_idsp_p"] == "" and d1["extractor"] == "pass1" and d1["adjudication"] == "agreed"


def test_adjudicate_universe_missing_key_with_a_filled_cell_needs_a_decision():
    u1 = pd.DataFrame([_urow("d1", on_idsp_l="", on_animal_schedule=""), _urow("d2")])
    u2 = pd.DataFrame([_urow("d2", "pass2")])
    with pytest.raises(ValueError, match="no author decision") as e:
        adjudicate(u1, u2, NO_UDIS, "universe")
    assert "on_idsp_p" in str(e.value) and "on_idsp_l" not in str(e.value)
    dis = pd.DataFrame([{"disease_id": "d1", "column": "on_idsp_p", "author_decision": "yes", "author_note": "n"}])
    adj, counts = adjudicate(u1, u2, dis, "universe")
    assert counts["author_chose_pass1"] == 1 and len(adj) == 2


def test_compare_and_adjudicate_share_the_blank_cell_filter():
    from zrh.workbook import blank_universe_cells, compare, long_universe
    u1 = long_universe(pd.DataFrame([_urow("d1", on_idsp_p=""), _urow("d2", on_idsp_p="")]))
    u2 = long_universe(pd.DataFrame([_urow("d2", "pass2")]))
    cmp_ = compare(u1, u2, ["disease_id", "column"], "value")
    both, missing = blank_universe_cells(cmp_, u1, u2)
    assert int(both.sum()) == 6  # d2: the six cells blank in both passes (on_idsp_p is filled in pass 2)
    assert int(missing.sum()) == 7  # d1 (pass 1 only): its seven blank cells


# ---------------------------------------------------------------- final review I7: ratings vs adjudicated facts

def _rating(d, dim, rationale):
    return {"disease_id": d, "dimension": dim, "rating": "partly_aligned", "rationale": rationale,
            "extractor": "pass1", "adjudication": "agreed"}


def test_rationale_codes_must_be_adjudicated_fact_values():
    from zrh.adjudication import rating_fact_mismatches
    facts = pd.DataFrame([_fact("d1", "6", "clinical", "other_sign", "author"),
                          _fact("d1", "6", "clinical", "fever", "pass1", side="animal"),
                          _fact("d1", "8", "unit", "aggregate_count+individual_case", "pass1"),
                          _fact("d1", "8", "data_link", "planned_link", "pass1"),
                          _fact("d1", "5", "tier", ENS, "author")])
    ratings = pd.DataFrame([
        _rating("d1", "6", "H=clinical:respiratory; A=clinical:fever; rule=D6"),   # contradicts the facts
        _rating("d1", "8", "H=unit:individual_case; A=absent; rule=G4; link=planned_link"),  # incomplete
        _rating("d1", "5", "H=unlocated; A=absent; rule=G3"),                      # ENS rows are not facts
        _rating("d1", "2", "free text from an author note")])
    found = {(m["dimension"], m["side"], m["kind"]) for m in rating_fact_mismatches(facts, ratings)}
    assert ("6", "human", "rationale_code_not_in_facts") in found
    assert ("6", "human", "fact_not_in_rationale") in found
    assert ("8", "human", "fact_not_in_rationale") in found
    assert ("2", "", "rationale_not_parseable") in found
    assert not any(d in ("5",) for d, _, _ in found)
    assert not any(s == "animal" for _, s, _ in found)


def test_data_link_is_checked_against_the_link_item():
    from zrh.adjudication import rating_fact_mismatches
    facts = pd.DataFrame([_fact("d1", "8", "data_link", "planned_link", "pass1")])
    ratings = pd.DataFrame([_rating("d1", "8", "H=absent; A=absent; rule=G5; link=none_located")])
    (m,) = rating_fact_mismatches(facts, ratings)
    assert m["kind"] == "link_not_data_link"


# ---------------------------------------------------------------- final review I5: OCR quotes need confirmation

def test_ocr_quotes_go_to_the_author_and_unconfirmed_ones_are_reported(tmp_path):
    from zrh.adjudication import ocr_unconfirmed
    from zrh.workbook import OCR_AUTHOR_COLS, ocr_rows, read_ocr_confirmations
    facts = pd.DataFrame([_fact("d1", "4", "", "weekly", "pass1"), _fact("d2", "4", "", "24h", "pass1")])
    checks = pd.Series(["ok_ocr", "ok"], index=facts.index)
    ocr = ocr_rows(facts, checks)
    assert list(ocr["disease_id"]) == ["d1"]
    p = tmp_path / "f.xlsx"
    from zrh.workbook import write_author_workbook
    write_author_workbook(pd.DataFrame({"disease_id": []}), pd.DataFrame({"disease_id": []}), p, ocr=ocr)
    conf = read_ocr_confirmations(p)
    assert list(conf.columns)[-len(OCR_AUTHOR_COLS):] == OCR_AUTHOR_COLS and len(conf) == 1
    pending = ocr_unconfirmed(facts, checks, conf)
    assert [(u["disease_id"], u["status"]) for u in pending] == [("d1", "unconfirmed")]
    conf.loc[0, "author_confirmed"] = "yes"
    assert ocr_unconfirmed(facts, checks, conf) == []
    conf.loc[0, "author_confirmed"] = "no"
    assert ocr_unconfirmed(facts, checks, conf)[0]["status"] == "rejected"
    assert ocr_unconfirmed(facts, checks, read_ocr_confirmations(tmp_path / "absent.xlsx"))[0]["status"] == \
        "unconfirmed"


def test_ocr_sheet_is_guarded_once_filled(tmp_path):
    from zrh.workbook import ocr_rows, write_author_workbook
    facts = pd.DataFrame([_fact("d1", "4", "", "weekly", "pass1")])
    ocr = ocr_rows(facts, pd.Series(["ok_ocr"], index=facts.index))
    p = tmp_path / "f.xlsx"
    empty = pd.DataFrame({"disease_id": []})
    write_author_workbook(empty, empty, p, ocr=ocr)
    _fill(p, "ocr_confirm", "author_confirmed", ["yes"])
    with pytest.raises(SystemExit):
        write_author_workbook(empty, empty, p, ocr=ocr)


# ---------------------------------------------------------------- I1/I2: the not_classified marker

def test_not_classified_is_compared_as_blank_and_the_author_may_choose_it():
    u1 = pd.DataFrame([_urow("d1", endemicity="not_classified", on_idsp_l="yes")])
    u2 = pd.DataFrame([_urow("d1", "pass2", endemicity="not_classified", on_idsp_l="no")])
    dis = pd.DataFrame([{"disease_id": "d1", "column": "on_idsp_l", "author_decision": "not_classified",
                         "author_note": "the list text was not available"}])
    adj, counts = adjudicate(u1, u2, dis, "universe")  # endemicity: both not classified = R58, no decision
    assert counts["n"] == 1 and counts["not_classified"] == 1
    row = adj.iloc[0]
    assert row["on_idsp_l"] == "" and row["endemicity"] == "" and row["extractor"] == "author"
    assert validate_table(adj.drop(columns="adjudication"), "universe", SYN) == []


def test_universe_cells_must_be_coded_or_marked_in_a_full_run():
    from zrh.passcheck import universe_problems
    full = {c: "not_classified" for c in ("zoonotic_ref", "on_priority", "benchmark_flags", "endemicity",
                                          "host_stratum", "in_scope", "exclusion_reason")}
    ok = pd.DataFrame([_urow("d1", **full, schedule_group="")])
    assert universe_problems(ok) == []
    p = universe_problems(pd.DataFrame([_urow("d1")]))  # the pilot style: blank = not coded
    assert len(p) == 1 and "endemicity" in p[0] and "not_classified" in p[0]


def test_ratings_need_ten_rows_per_disease_in_a_full_run():
    from zrh.passcheck import ratings_problems
    rows = pd.DataFrame({"disease_id": ["d1"] * 10 + ["d2"] * 9, "dimension": [str(i) for i in range(1, 11)]
                         + [str(i) for i in range(1, 10)]})
    (p,) = ratings_problems(rows)
    assert "d2" in p and "10" in p


# ---------------------------------------------------------------- R69: apply the author's re-check to the ratings

def _recheck(rows):
    return pd.DataFrame([{"disease_id": d, "dimension": dim, "author_value": v, "author_note": n,
                          "decision_entry": ""} for d, dim, v, n in rows])


def test_apply_recheck_keeps_the_rating_and_takes_the_authors_rationale():
    from zrh.adjudication import apply_recheck
    ratings = pd.DataFrame([_rating("d1", "6", "old one"), _rating("d1", "7", "untouched")])
    out = apply_recheck(ratings, _recheck([("d1", "6", "partly_aligned", "H=x; A=y; rule=D6")]))
    assert list(out["rating"]) == ["partly_aligned"] * 2
    assert list(out["rationale"]) == ["H=x; A=y; rule=D6", "untouched"]
    assert list(out["adjudication"]) == ["author_recheck", "agreed"] and list(out["extractor"]) == ["pass1"] * 2
    assert ratings.loc[0, "rationale"] == "old one"  # the input is not changed


def test_apply_recheck_refuses_a_changed_rating_or_an_unknown_row():
    from zrh.adjudication import apply_recheck
    ratings = pd.DataFrame([_rating("d1", "6", "old")])
    with pytest.raises(ValueError, match="changes the rating"):
        apply_recheck(ratings, _recheck([("d1", "6", "aligned", "n")]))
    with pytest.raises(ValueError, match="no adjudicated rating"):
        apply_recheck(ratings, _recheck([("d9", "6", "partly_aligned", "n")]))
    with pytest.raises(ValueError, match="blank"):
        apply_recheck(ratings, _recheck([("d1", "6", "partly_aligned", " ")]))


def test_runner_applies_a_recheck_workbook_and_records_its_provenance(tmp_path):
    from zrh.workbook import RECHECK_COLS, RECHECK_AUTHOR_COLS, RECHECK_SHEET
    root = _root(tmp_path)
    book = root / "data_local" / "author" / "recheck_author_check.xlsx"
    book.parent.mkdir(parents=True, exist_ok=True)
    row = {c: "" for c in RECHECK_COLS + RECHECK_AUTHOR_COLS}
    row.update(disease_id="d1", dimension="3", author_value="partly_aligned", author_note="H=a; A=b; rule=D3")
    with pd.ExcelWriter(book, engine="openpyxl") as xw:
        pd.DataFrame([row]).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
    adj = pd.DataFrame([_rating("d1", "3", "old")])
    out, meta = AGREE.apply_recheck_file(adj, book, "author_direct")
    assert out.loc[0, "rationale"] == "H=a; A=b; rule=D3" and out.loc[0, "adjudication"] == "author_recheck"
    assert meta == {"workbook": book.name, "n_ratings": 1, "ratings_changed": 0, "entry_provenance": "author_direct",
                    "entered": "2026-12-06", "rows": [{"disease_id": "d1", "dimension": "3"}]}
    assert AGREE.RECHECK_PROVENANCE == "author_direct"


def test_format_edits_replace_a_rationale_after_the_recheck_and_keep_rating_and_label(tmp_path):
    """R71/R72: approved format-only restatements of re-checked rationales (data/.../recheck_format_edits.csv)."""
    from zrh.workbook import RECHECK_AUTHOR_COLS, RECHECK_COLS, RECHECK_SHEET
    book = tmp_path / "re.xlsx"
    row = {c: "" for c in RECHECK_COLS + RECHECK_AUTHOR_COLS}
    row.update(disease_id="d1", dimension="3", author_value="partly_aligned", author_note="H=a, data_link:x; A=b")
    with pd.ExcelWriter(book, engine="openpyxl") as xw:
        pd.DataFrame([row]).to_excel(xw, sheet_name=RECHECK_SHEET, index=False)
    edits = tmp_path / "edits.csv"
    pd.DataFrame([{"disease_id": "d1", "dimension": "3", "rationale": "H=a; A=b; link=x",
                   "basis": "format only"}]).to_csv(edits, index=False)
    out, meta = AGREE.apply_recheck_file(pd.DataFrame([_rating("d1", "3", "old")]), book, edits=edits)
    assert out.loc[0, "rationale"] == "H=a; A=b; link=x" and out.loc[0, "adjudication"] == "author_recheck"
    assert out.loc[0, "rating"] == "partly_aligned"
    assert meta["format_edits"] == [{"disease_id": "d1", "dimension": "3", "basis": "format only"}]
    pd.DataFrame([{"disease_id": "d1", "dimension": "9", "rationale": "x", "basis": "b"}]).to_csv(edits, index=False)
    with pytest.raises(ValueError, match="not a re-checked rating"):
        AGREE.apply_recheck_file(pd.DataFrame([_rating("d1", "3", "old")]), book, edits=edits)
