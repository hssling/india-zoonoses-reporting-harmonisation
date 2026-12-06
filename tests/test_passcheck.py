"""R31 (iii): the pass self-check validates every table, then quote-checks only the rows that passed."""
import pandas as pd

from zrh.passcheck import check_pass
from zrh.schema import TABLES

QUOTE = "the quick brown fox jumps over the lazy dog today"
SRC = "idsp_tot_manual_2020"  # a human-side governing source (manual 2.2), so the I3 check passes


def _setup(tmp_path):
    (tmp_path / "data").mkdir()
    pd.DataFrame({"disease_id": ["d1"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    pd.DataFrame([{"source_id": SRC, "side": "human"}]).to_csv(tmp_path / "data" / "source_register.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / SRC
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    out = tmp_path / "out"
    out.mkdir()
    for t, cols in TABLES.items():
        pd.DataFrame(columns=cols).to_csv(out / f"{t}.csv", index=False)
    return out


def _row(**kw):
    r = {"disease_id": "d1", "side": "human", "dimension": "4", "element": "", "value": "weekly", "quote": QUOTE,
         "source_id": SRC, "pdf_page": "1", "extractor": "pass1"}
    r.update(kw)
    return r


def test_bad_page_does_not_hide_validation_messages(tmp_path):
    out = _setup(tmp_path)
    rows = [_row(pdf_page="x"), _row(dimension="2", value="executive_instrument", quote="words that are not on the page at all")]
    pd.DataFrame(rows, columns=TABLES["facts"]).to_csv(out / "facts.csv", index=False)
    probs = check_pass(out, tmp_path)
    assert any("pdf_page" in p for p in probs)
    assert any(p.startswith("facts row 1") and "not_found" in p for p in probs)
    assert not any(p.startswith("facts row 0") and "quote" in p for p in probs)


def test_clean_pass_and_missing_file(tmp_path):
    out = _setup(tmp_path)
    pd.DataFrame([_row()], columns=TABLES["facts"]).to_csv(out / "facts.csv", index=False)
    assert check_pass(out, tmp_path) == []
    (out / "universe.csv").unlink()
    assert any("universe" in p and "missing" in p for p in check_pass(out, tmp_path))


def test_universe_sources_cover_every_coded_reference_cell(tmp_path):
    out = _setup(tmp_path)
    row = {c: "not_classified" for c in TABLES["universe"]}
    row.update(disease_id="d1", schedule_group="", extractor="pass1", endemicity="endemic")
    pd.DataFrame([row], columns=TABLES["universe"]).to_csv(out / "universe.csv", index=False)
    assert any("universe_sources.csv" in p for p in check_pass(out, tmp_path))
    pd.DataFrame([{"disease_id": "d1", "field": "endemicity", "value": "endemic", "basis": "human leg",
                   "reference": "PMID 1", "note": ""}]).to_csv(out / "universe_sources.csv", index=False)
    assert check_pass(out, tmp_path) == []


def test_malformed_ratings_dimension_is_reported_not_raised(tmp_path):
    """Final re-review (R67 a): a ratings row with dimension 'x' gives a validation message; it must not crash the
    self-check (R31 iii) nor hide the other tables' messages."""
    out = _setup(tmp_path)
    rows = [{"disease_id": "d1", "dimension": str(d), "rating": "aligned", "rationale": "H=x; A=x; rule=D",
             "extractor": "pass1"} for d in range(1, 10)]
    rows.append({"disease_id": "d1", "dimension": "x", "rating": "aligned", "rationale": "H=x; A=x; rule=D",
                 "extractor": "pass1"})
    pd.DataFrame(rows, columns=TABLES["ratings"]).to_csv(out / "ratings.csv", index=False)
    pd.DataFrame([_row(pdf_page="x")], columns=TABLES["facts"]).to_csv(out / "facts.csv", index=False)
    probs = check_pass(out, tmp_path)
    assert any(p.startswith("ratings:") and "dimension" in p and "'x'" in p for p in probs), probs
    assert any(p.startswith("ratings:") and "d1" in p and "manual 13.2" in p for p in probs), probs
    assert any(p.startswith("facts:") and "pdf_page" in p for p in probs), probs
