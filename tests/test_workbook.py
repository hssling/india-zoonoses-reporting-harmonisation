import importlib.util
from pathlib import Path

import openpyxl
import pandas as pd
import pytest

from zrh.workbook import compare, write_author_workbook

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
    pd.DataFrame({"disease_id": ["d1", "d2"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / "S1"
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE if quote_on_page else "nothing relevant here at all", encoding="utf-8")
    return tmp_path


def _facts(value, extractor, quote=QUOTE):
    rows = [{"disease_id": d, "side": "human", "dimension": "1", "element": "idsp_p",
             "value": value if d == "d1" else "same",
             "quote": quote, "source_id": "S1", "pdf_page": "1", "extractor": extractor} for d in ("d1", "d2")]
    return pd.DataFrame(rows)


def _put(root, name, df1, df2):
    for n, df in (("pass1", df1), ("pass2", df2)):
        d = root / "data" / "extraction" / "pilot" / n
        d.mkdir(parents=True, exist_ok=True)
        df.to_csv(d / f"{name}.csv", index=False)


def test_runner_writes_outputs(tmp_path):
    root = _root(tmp_path)
    _put(root, "facts", _facts("A", "pass1"), _facts("B", "pass2"))
    R.main(root, "facts", pilot=True)
    cmp_ = pd.read_csv(root / "data" / "extraction" / "compare_facts.csv", dtype=str, keep_default_na=False)
    assert list(cmp_["agree"]) == ["False", "True"]
    import json
    rel = json.loads((root / "outputs" / "reliability_facts.json").read_text())
    assert rel["n_cells"] == 2 and rel["percent_agreement"] == 0.5
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "facts_author_check.xlsx")
    blind = [[c.value for c in r] for r in wb["blind_sample"].iter_rows()]
    assert len(blind) == 2  # header + the one agreed cell
    assert "same" not in {v for r in blind for v in r}
    assert len(list(wb["disagreements"].iter_rows())) == 2


def test_runner_stops_on_failed_quote_check(tmp_path):
    root = _root(tmp_path, quote_on_page=False)
    _put(root, "facts", _facts("A", "pass1"), _facts("B", "pass2"))
    with pytest.raises(SystemExit) as e:
        R.main(root, "facts", pilot=True)
    assert "not_found" in str(e.value)
    assert not (root / "data" / "extraction" / "compare_facts.csv").exists()


def test_runner_stops_on_validation_problem(tmp_path):
    root = _root(tmp_path)
    bad = _facts("A", "pass1").assign(side="sideways")
    _put(root, "facts", bad, _facts("B", "pass2"))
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
    _put(root, "facts", _facts("=HYPERLINK(1)", "pass1"), _facts("B", "pass2"))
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
    f2 = _facts("same", "pass2").assign(pdf_page="2")
    sd = root / "data_local" / "text" / "S1"
    (sd / "p002.txt").write_text(QUOTE, encoding="utf-8")
    f1 = _facts("same", "pass1")
    _put(root, "facts", f1, f2)
    R.main(root, "facts", pilot=True)
    wb = openpyxl.load_workbook(root / "data_local" / "author" / "facts_author_check.xlsx")
    vals = {c.value for r in wb["blind_sample"].iter_rows() for c in r}
    assert "S1 p1" in vals and not any(isinstance(v, str) and ";" in v for v in vals)
