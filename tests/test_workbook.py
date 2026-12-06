import importlib.util
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.workbook import (blind_units, compare, norm_set_value, validate_author_value,
                          write_author_workbook)

_spec = importlib.util.spec_from_file_location(
    "compare_runner", Path(__file__).resolve().parents[1] / "src" / "02_compare_passes.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)


def _dis():
    return pd.DataFrame({"disease_id": ["d1"], "dimension": ["1"], "pass1": ["ZZ-pass1-value"],
                         "pass2": ["ZZ-pass2-value"], "quote_pass1": ["=IF(case)"], "quote_pass2": ["q2"]})


def _sample():
    return pd.DataFrame({"disease_id": ["d2"], "dimension": ["2"], "cited": ["S1 p3"]})


def test_blind_sheet_hides_ai_values(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample().assign(pass1="ZZ-pass1-value", pass2="ZZ-pass2-value"), p)
    ws = openpyxl.load_workbook(p)["blind_sample"]
    heads = [c.value for c in ws[1]]
    assert "pass1" not in heads and "pass2" not in heads
    assert {"author_value", "author_note", "decision_entry"} <= set(heads)
    cells = {c.value for row in ws.iter_rows() for c in row}
    assert "ZZ-pass1-value" not in cells and "ZZ-pass2-value" not in cells
    dh = [c.value for c in openpyxl.load_workbook(p)["disagreements"][1]]
    assert {"pass1", "pass2", "author_decision", "author_note", "decision_entry"} <= set(dh)


def test_refuses_overwrite_when_filled(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample(), p)
    wb = openpyxl.load_workbook(p)
    ws = wb["disagreements"]
    col = [c.value for c in ws[1]].index("author_decision") + 1
    ws.cell(row=2, column=col, value="pass1")
    wb.save(p)
    with pytest.raises(SystemExit):
        write_author_workbook(_dis(), _sample(), p)
    write_author_workbook(_dis(), _sample(), tmp_path / "other.xlsx")  # an unfilled one is fine


def test_overwrite_allowed_when_unfilled(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample(), p)
    write_author_workbook(_dis(), _sample(), p)


def test_equals_sign_text_stays_text(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample(), p)
    ws = openpyxl.load_workbook(p)["disagreements"]
    hit = [c for row in ws.iter_rows() for c in row if isinstance(c.value, str) and "IF(case)" in c.value]
    assert hit and all(c.data_type == "s" for c in hit)


def test_compare_duplicate_keys_fail():
    a = pd.DataFrame({"k": ["x", "x"], "v": ["1", "2"]})
    b = pd.DataFrame({"k": ["x"], "v": ["1"]})
    with pytest.raises(ValueError, match="duplicate"):
        compare(a, b, ["k"], "v")
    with pytest.raises(ValueError, match="duplicate"):
        compare(b, a, ["k"], "v")


def test_facts_rows_differing_only_by_element_are_not_duplicates():
    key, field = R.KEYS["facts"]
    assert key == ["disease_id", "side", "dimension", "element"]
    rows = pd.DataFrame({"disease_id": ["d1", "d1"], "side": ["human", "human"], "dimension": ["6", "6"],
                         "element": ["clinical", "epi_link"], "value": ["a", "b"]})
    out = compare(rows, rows.copy(), key, field)
    assert len(out) == 2 and out["agree"].all()


def test_compare_one_pass_only_key_is_disagreement():
    a = pd.DataFrame({"k": ["x", "y"], "v": ["1", "2"]})
    b = pd.DataFrame({"k": ["x", "z"], "v": ["1", "3"]})
    out = compare(a, b, ["k"], "v").set_index("k")
    assert list(out.columns) == ["pass1", "pass2", "agree"]
    assert out.loc["x", "agree"]
    assert not out.loc["y", "agree"] and out.loc["y", "pass2"] == ""
    assert not out.loc["z", "agree"] and out.loc["z", "pass1"] == ""


# ---- runner -------------------------------------------------------------------------------

QUOTE = "the quick brown fox jumps over the lazy dog today"


def _root(tmp_path, quote_on_page=True):
    (tmp_path / "data").mkdir()
    # a stand-in register (I3): S1 is not a governing source, so pilot runs report it as FLAGGED only
    pd.DataFrame([{"source_id": "S1", "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv", index=False)
    pd.DataFrame({"disease_id": ["d1", "d2"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / "S1"
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE if quote_on_page else "nothing relevant here at all", encoding="utf-8")
    return tmp_path


def _facts(value, extractor, quote=QUOTE, diseases=("d1", "d2")):
    # dimension 4 (timeframe): a row-level blind unit with a closed single-code value list
    rows = [{"disease_id": d, "side": "human", "dimension": "4", "element": "",
             "value": value if d == diseases[0] else "24h",
             "quote": quote, "source_id": "S1", "pdf_page": "1", "extractor": extractor} for d in diseases]
    return pd.DataFrame(rows)


def _put(root, name, df1, df2):
    for n, df in (("pass1", df1), ("pass2", df2)):
        if name == "universe":  # universe rows carry their pass as extractor (freeze bundle item 4)
            df = df.assign(extractor=n)
        d = root / "data" / "extraction" / "pilot" / n
        d.mkdir(parents=True, exist_ok=True)
        df.to_csv(d / f"{name}.csv", index=False)


def test_runner_writes_outputs(tmp_path):
    root = _root(tmp_path)
    _put(root, "facts", _facts("weekly", "pass1"), _facts("immediate", "pass2"))
    R.main(root, "facts", pilot=True)
    cmp_ = pd.read_csv(root / "data" / "extraction" / "compare_facts.csv", dtype=str, keep_default_na=False)
    assert list(cmp_["agree"]) == ["False", "True"]
    import json
    rel = json.loads((root / "outputs" / "reliability_facts.json").read_text())
    assert rel["n_cells"] == 2 and rel["percent_agreement"] == 0.5
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "facts_author_check.xlsx")
    blind = [[c.value for c in r] for r in wb["blind_sample"].iter_rows()]
    assert len(blind) == 2  # header + the one agreed cell
    assert "24h" not in {v for r in blind for v in r}
    assert len(list(wb["disagreements"].iter_rows())) == 2


def test_runner_stops_on_failed_quote_check(tmp_path):
    root = _root(tmp_path, quote_on_page=False)
    _put(root, "facts", _facts("weekly", "pass1"), _facts("immediate", "pass2"))
    with pytest.raises(SystemExit) as e:
        R.main(root, "facts", pilot=True)
    assert "not_found" in str(e.value)
    assert not (root / "data" / "extraction" / "compare_facts.csv").exists()


def test_runner_stops_on_validation_problem(tmp_path):
    root = _root(tmp_path)
    bad = _facts("weekly", "pass1").assign(side="sideways")
    _put(root, "facts", bad, _facts("immediate", "pass2"))
    with pytest.raises(SystemExit) as e:
        R.main(root, "facts", pilot=True)
    assert "sideways" in str(e.value)


def test_runner_ratings_ordinal(tmp_path):
    root = _root(tmp_path)

    def rt(vals, ex):
        return pd.DataFrame({"disease_id": ["d1", "d1", "d2", "d2"], "dimension": ["1", "2", "1", "2"],
                             "rating": vals, "rationale": "r", "extractor": ex})
    _put(root, "ratings", rt(["aligned", "aligned", "not_aligned", "not_determinable"], "pass1"),
         rt(["aligned", "partly_aligned", "not_aligned", "aligned"], "pass2"))
    R.main(root, "ratings", pilot=True)
    import json
    rel = json.loads((root / "outputs" / "reliability_ratings.json").read_text())
    assert rel["n_cells"] == 4 and "alpha_ordinal" in rel


def test_compare_normalised_agreement_keeps_raw():
    a = pd.DataFrame({"k": ["x", "y"], "v": ["Weekly ", "weekly"]})
    b = pd.DataFrame({"k": ["x", "y"], "v": ["weekly.", "immediate"]})
    out = compare(a, b, ["k"], "v").set_index("k")
    assert out.loc["x", "agree"] and not out.loc["y", "agree"]
    assert out.loc["x", "pass1"] == "Weekly" and out.loc["x", "pass2"] == "weekly."


def test_compare_csv_is_formula_safe(tmp_path):
    root = _root(tmp_path)
    ids = ("=HYPERLINK(1)", "d2")  # values are closed lists now, so the formula text rides in a disease_id
    pd.DataFrame({"disease_id": list(ids)}).to_csv(root / "data" / "disease_synonyms.csv", index=False)
    _put(root, "facts", _facts("weekly", "pass1", diseases=ids), _facts("immediate", "pass2", diseases=ids))
    R.main(root, "facts", pilot=True)
    text = (root / "data" / "extraction" / "compare_facts.csv").read_text(encoding="utf-8")
    assert ",=HYPERLINK" not in text and "'=HYPERLINK" in text


def test_corrupt_existing_workbook_not_overwritten(tmp_path):
    p = tmp_path / "a.xlsx"
    p.write_bytes(b"not a workbook")
    with pytest.raises(SystemExit, match="a.xlsx"):
        write_author_workbook(_dis(), _sample(), p)
    assert p.read_bytes() == b"not a workbook"


def test_cited_shows_pass1_only(tmp_path):
    root = _root(tmp_path)
    f2 = _facts("24h", "pass2").assign(pdf_page="2")
    sd = root / "data_local" / "text" / "S1"
    (sd / "p002.txt").write_text(QUOTE, encoding="utf-8")
    f1 = _facts("24h", "pass1")
    _put(root, "facts", f1, f2)
    R.main(root, "facts", pilot=True)
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "facts_author_check.xlsx")
    vals = {c.value for r in wb["blind_sample"].iter_rows() for c in r}
    assert "S1 p1" in vals and not any(isinstance(v, str) and ";" in v for v in vals)


# ---- fix round 1: R27 set-level blind units, R25 author value -------------------------------------------------

def _full(rows):
    cols = ["disease_id", "side", "dimension", "element", "pass1", "pass2", "agree", "source_id_pass1",
            "pdf_page_pass1"]
    return pd.DataFrame(rows, columns=cols)


def test_set_dimension_rows_collapse_into_one_unit_that_hides_elements():
    full = _full([
        ["d1", "human", "3", "laboratory", "own_sector_authority", "own_sector_authority", True, "S1", "4"],
        ["d1", "human", "3", "practitioner", "not_stated", "not_stated", True, "S2", "9"],
        ["d1", "human", "4", "", "weekly", "weekly", True, "S1", "5"],
        ["d2", "human", "3", "laboratory", "local_body", "own_sector_authority", False, "S1", "4"],
        ["d2", "human", "3", "practitioner", "not_stated", "not_stated", True, "S1", "4"],
    ])
    units = blind_units(full)
    d1 = units[(units["disease_id"] == "d1") & (units["dimension"] == "3")]
    assert len(d1) == 1
    u = d1.iloc[0]
    assert u["element"] == "" and u["cited"] == "S1 p4; S2 p9"
    assert u["value"] == "laboratory=own_sector_authority | practitioner=not_stated"
    assert not ((units["disease_id"] == "d2") & (units["dimension"] == "3")).any()  # one row disagreed: no unit
    row = units[units["dimension"] == "4"].iloc[0]
    assert row["element"] == "" and row["cited"] == "S1 p5"


def test_blind_sheet_for_a_set_unit_shows_no_element_or_value(tmp_path):
    full = _full([["d1", "animal", "1", "schedule", "listed", "listed", True, "S1", "14"],
                  ["d1", "animal", "1", "s38_notification", "listed", "listed", True, "S3", "2"]])
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), blind_units(full), p)
    cells = {c.value for r in openpyxl.load_workbook(p)["blind_sample"].iter_rows() for c in r}
    assert not {"schedule", "s38_notification", "listed"} & cells
    assert "S1 p14; S3 p2" in cells


def test_set_value_agreement_is_set_equality():
    assert norm_set_value("b=x | a=y") == norm_set_value(" a=y|b=x ")
    assert norm_set_value("a=y") != norm_set_value("a=y | b=x")


def test_author_value_validation_accepts_element_not_supported_and_sets():
    assert validate_author_value(5, "tier", "element_not_supported") == []
    assert validate_author_value(3, "", "element_not_supported") == []
    assert validate_author_value(5, "tier", "confirmed+probable") == []
    assert validate_author_value(3, "", "laboratory=local_body | practitioner=not_stated") == []
    assert validate_author_value(3, "", "laboratory=somewhere")
    assert validate_author_value(3, "", "plumber=local_body")
    assert validate_author_value(4, "", "soonish")


def test_runner_blind_sample_uses_set_units_for_dimension_3(tmp_path):
    root = _root(tmp_path)

    def f(ex):
        return pd.DataFrame([{"disease_id": d, "side": "animal", "dimension": "3", "element": el,
                              "value": "local_body", "quote": QUOTE, "source_id": "S1", "pdf_page": "1",
                              "extractor": ex} for d in ("d1", "d2") for el in ("owner_or_public", "practitioner")])
    _put(root, "facts", f("pass1"), f("pass2"))
    R.main(root, "facts", pilot=True)
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "facts_author_check.xlsx")
    rows = [[c.value for c in r] for r in wb["blind_sample"].iter_rows()]
    flat = {v for r in rows for v in r}
    assert len(rows) == 2  # header + 1 of the 2 collapsed units (20%, min 1 per stratum)
    assert not {"owner_or_public", "practitioner", "local_body"} & flat


# ---- universe classification compare (controller ruling R51) and ordinal scope (R52) ----

UNIVERSE_COLS = ["on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "zoonotic_ref",
                 "benchmark_flags", "endemicity", "host_stratum", "in_scope"]


def _universe(end_d1="endemic", prio_d2="no"):
    base = {"zoonotic_ref": "woah=yes;taylor=not_checked", "on_idsp_p": "yes", "on_idsp_l": "no",
            "on_animal_schedule": "yes", "schedule_group": "a", "benchmark_flags": "woah", "host_stratum": "domestic",
            "in_scope": "yes", "exclusion_reason": ""}
    return pd.DataFrame([{**base, "disease_id": "d1", "on_priority": "yes", "endemicity": end_d1},
                         {**base, "disease_id": "d2", "on_priority": prio_d2, "endemicity": "sporadic"}])


def test_runner_universe_compares_long_format_with_endemicity_ordinal(tmp_path):
    import json
    root = _root(tmp_path)
    _put(root, "universe", _universe(), _universe(end_d1="sporadic", prio_d2="yes"))
    R.main(root, "universe", pilot=True)
    cmp_ = pd.read_csv(root / "data" / "extraction" / "compare_universe.csv", dtype=str, keep_default_na=False)
    assert list(cmp_.columns) == ["disease_id", "column", "pass1", "pass2", "agree"]
    assert len(cmp_) == 2 * len(UNIVERSE_COLS) and set(cmp_["column"]) == set(UNIVERSE_COLS)
    bad = cmp_[cmp_["agree"] == "False"]
    assert sorted(zip(bad["disease_id"], bad["column"])) == [("d1", "endemicity"), ("d2", "on_priority")]
    rel = json.loads((root / "outputs" / "reliability_universe.json").read_text())
    assert rel["n_cells"] == 18 and rel["alpha_nominal"] is not None
    assert rel["n_cells_ordinal_endemicity"] == 2 and "alpha_ordinal_endemicity" in rel
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "universe_author_check.xlsx")
    blind = [[c.value for c in r] for r in wb["blind_sample"].iter_rows()]
    assert "column" in blind[0]
    assert len(blind) - 1 == len(UNIVERSE_COLS)  # stratified by column, at least one per stratum
    values = {v for r in blind[1:] for v in r}
    assert not values & {"endemic", "sporadic", "yes", "no", "domestic", "woah"}
    assert len(list(wb["disagreements"].iter_rows())) == 3


def test_runner_universe_never_overwrites_filled_workbook(tmp_path):
    root = _root(tmp_path)
    _put(root, "universe", _universe(), _universe(end_d1="sporadic"))
    R.main(root, "universe", pilot=True)
    p = root / "data_local" / "author" / "universe_author_check.xlsx"
    wb = openpyxl.load_workbook(p)
    ws = wb["blind_sample"]
    ws.cell(row=2, column=[c.value for c in ws[1]].index("author_value") + 1, value="yes")
    wb.save(p)
    with pytest.raises(SystemExit):
        R.main(root, "universe", pilot=True)


def test_runner_universe_stops_on_validation_problem(tmp_path):
    root = _root(tmp_path)
    _put(root, "universe", _universe(end_d1="rare"), _universe())
    with pytest.raises(SystemExit) as e:
        R.main(root, "universe", pilot=True)
    assert "rare" in str(e.value)


def test_runner_facts_reports_ordinal_alpha_for_timeframe(tmp_path):
    import json
    root = _root(tmp_path)
    _put(root, "facts", _facts("weekly", "pass1"), _facts("immediate", "pass2"))
    R.main(root, "facts", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_facts.json").read_text())
    assert rel["n_cells_ordinal_timeframe"] == 2 and "alpha_ordinal_timeframe" in rel


# ---- fix round 3: both-blank universe cells (R58), numeric D4 mask, unfilled-workbook overwrite ----

def test_runner_universe_cells_blank_in_both_passes_are_excluded_and_counted(tmp_path):
    import json
    root = _root(tmp_path)
    u1, u2 = _universe(), _universe()
    for u in (u1, u2):
        u["endemicity"] = ""          # blank in both passes for both diseases
        u["host_stratum"] = ""
    _put(root, "universe", u1, u2)
    R.main(root, "universe", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_universe.json").read_text())
    assert rel["n_both_blank"] == 4
    assert rel["n_cells"] == 18 - 4 and rel["percent_agreement"] == 1.0
    assert rel["n_cells_ordinal_endemicity"] == 0
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "universe_author_check.xlsx")
    blind = [[c.value for c in r] for r in wb["blind_sample"].iter_rows()]
    col = blind[0].index("column")
    assert {r[col] for r in blind[1:]} == set(UNIVERSE_COLS) - {"endemicity", "host_stratum"}


def test_runner_universe_cell_blank_in_one_pass_is_a_disagreement(tmp_path):
    import json
    root = _root(tmp_path)
    u2 = _universe()
    u2.loc[u2["disease_id"] == "d1", "endemicity"] = ""
    _put(root, "universe", _universe(), u2)
    R.main(root, "universe", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_universe.json").read_text())
    assert rel["n_both_blank"] == 0 and rel["n_cells"] == 18
    ws = openpyxl.load_workbook(root / "data_local" / "author" / "universe_author_check.xlsx")["disagreements"]
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    head = rows[0]
    assert [(r[head.index("disease_id")], r[head.index("column")]) for r in rows[1:]] == [("d1", "endemicity")]


def test_runner_timeframe_mask_reads_dimension_as_a_number(tmp_path):
    import json
    root = _root(tmp_path)

    def f(tf, ex):
        return pd.DataFrame([
            {"disease_id": "d1", "side": "human", "dimension": "04", "element": "", "value": tf,
             "quote": QUOTE, "source_id": "S1", "pdf_page": "1", "extractor": ex},
            {"disease_id": "d2", "side": "human", "dimension": "2", "element": "", "value": "executive_instrument",
             "quote": QUOTE, "source_id": "S1", "pdf_page": "1", "extractor": ex}])
    _put(root, "facts", f("weekly", "pass1"), f("immediate", "pass2"))
    R.main(root, "facts", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_facts.json").read_text())
    assert rel["n_cells"] == 2 and rel["n_cells_ordinal_timeframe"] == 1


def test_runner_overwrites_an_unfilled_universe_workbook(tmp_path):
    root = _root(tmp_path)
    _put(root, "universe", _universe(), _universe(end_d1="sporadic"))
    R.main(root, "universe", pilot=True)
    _put(root, "universe", _universe(), _universe(end_d1="sporadic", prio_d2="yes"))
    R.main(root, "universe", pilot=True)  # unfilled: rebuilt without complaint
    ws = openpyxl.load_workbook(root / "data_local" / "author" / "universe_author_check.xlsx")["disagreements"]
    assert len(list(ws.iter_rows())) == 3  # header + the two disagreements of the second run


# ---- R59: an existing workbook missing an expected sheet or author column is never overwritten ----

def test_refuses_when_expected_sheet_missing(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample(), p)
    wb = openpyxl.load_workbook(p)
    wb["disagreements"].title = "my_disagreements"
    wb.save(p)
    before = p.read_bytes()
    with pytest.raises(SystemExit, match="a.xlsx.*disagreements"):
        write_author_workbook(_dis(), _sample(), p)
    assert p.read_bytes() == before


def test_refuses_when_author_column_missing(tmp_path):
    p = tmp_path / "a.xlsx"
    write_author_workbook(_dis(), _sample(), p)
    wb = openpyxl.load_workbook(p)
    ws = wb["blind_sample"]
    ws.delete_cols([c.value for c in ws[1]].index("author_note") + 1)
    wb.save(p)
    before = p.read_bytes()
    with pytest.raises(SystemExit, match="a.xlsx.*author_note"):
        write_author_workbook(_dis(), _sample(), p)
    assert p.read_bytes() == before


# ---- freeze bundle item 8: a disease in one pass only is a missing key, not a both-blank cell ----

def test_runner_universe_disease_in_one_pass_only_with_blank_cells_counts_as_missing_key(tmp_path):
    import json
    root = _root(tmp_path)
    u1 = _universe()
    for c in UNIVERSE_COLS:
        u1.loc[u1["disease_id"] == "d1", c] = ""     # d1: every compared cell blank, and absent from pass 2
    _put(root, "universe", u1, _universe()[lambda u: u["disease_id"] == "d2"])
    R.main(root, "universe", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_universe.json").read_text())
    assert rel["n_missing_key"] == len(UNIVERSE_COLS) and rel["n_both_blank"] == 0
    assert rel["n_cells"] == len(UNIVERSE_COLS) and rel["percent_agreement"] == 1.0
    assert list(rel)[:7] == ["n_cells", "percent_agreement", "alpha_nominal", "n_pairable", "n_one_side_absent",
                             "n_both_blank", "n_missing_key"]


def test_runner_universe_missing_key_with_a_filled_cell_stays_a_disagreement(tmp_path):
    import json
    root = _root(tmp_path)
    u1 = _universe()
    u1.loc[u1["disease_id"] == "d1", ["endemicity", "host_stratum"]] = ""
    _put(root, "universe", u1, _universe()[lambda u: u["disease_id"] == "d2"])
    R.main(root, "universe", pilot=True)
    rel = json.loads((root / "outputs" / "reliability_universe.json").read_text())
    assert rel["n_missing_key"] == 2 and rel["n_both_blank"] == 0
    assert rel["n_cells"] == 2 * len(UNIVERSE_COLS) - 2
    ws = openpyxl.load_workbook(root / "data_local" / "author" / "universe_author_check.xlsx")["disagreements"]
    rows = [[c.value for c in r] for r in ws.iter_rows()]
    head = rows[0]
    assert sorted(r[head.index("column")] for r in rows[1:]) == sorted(set(UNIVERSE_COLS) - {"endemicity",
                                                                                              "host_stratum"})
    assert {r[head.index("disease_id")] for r in rows[1:]} == {"d1"}
