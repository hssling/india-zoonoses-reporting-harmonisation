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


def test_runner_refuses_without_pilot(tmp_path):
    with pytest.raises(SystemExit):
        AGREE.main(tmp_path, tables=("facts",), pilot=False)
