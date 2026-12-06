"""Final review I3: a fact's source must govern the row's side (manual 2.1, 2.2, 6.8, 6.10)."""
import re
from pathlib import Path

import pandas as pd
import pytest

from zrh.governing import GOVERNING, OBLIGATION_SOURCES, governing_issues, governing_problems
from zrh.passcheck import check_pass, load_checked_pass
from zrh.schema import ELEMENT_NOT_SUPPORTED, TABLES

REPO = Path(__file__).resolve().parents[1]
REGISTER = pd.read_csv(REPO / "data" / "source_register.csv", dtype=str, keep_default_na=False)
MANUAL = (REPO / "docs" / "CODING_MANUAL.md").read_text(encoding="utf-8")
QUOTE = "the quick brown fox jumps over the lazy dog today"


def _fact(source_id, side="human", dimension="4", element="", value="weekly"):
    return {"disease_id": "d1", "side": side, "dimension": dimension, "element": element, "value": value,
            "quote": QUOTE, "source_id": source_id, "pdf_page": "1", "extractor": "pass1"}


def _issues(*rows):
    return governing_issues(pd.DataFrame(list(rows)), REGISTER)


def test_governing_source_of_the_side_passes():
    assert _issues(_fact("idsp_tot_manual_2020"), _fact("pcicda_act_2009", side="animal")) == []


def test_human_only_source_on_the_animal_side_is_flagged_as_unsettled():
    (g,) = _issues(_fact("napre_2021", side="animal", dimension="5", element="tier", value="confirmed"))
    assert "governs the human side only" in g["issue"] and "I3 (a)" in g["issue"]


def test_non_governing_sources_are_flagged():
    for sid in ("idsp_pform_casedef_2017", "idsp_pform_casedef_legacy", "dahd_draft_amendment_bill_2025",
                "tiwari_2025_priority_zoonoses", "rs_uq3470_2025_rabies", "us_ohzdp_2019", "eu_dir_2003_99"):
        (g,) = _issues(_fact(sid))
        assert "not a governing source" in g["issue"], sid


def test_unregistered_source_is_flagged():
    (g,) = _issues(_fact("not_a_source"))
    assert "not in the register" in g["issue"]


def test_obligation_rows_quote_the_side_benchmark():
    ok = [_fact("woah_tahc_ch1_3", side="animal", dimension="10", element="obligation", value="applies"),
          _fact("who_ihr_2005_consolidated", dimension="10", element="obligation", value="applies")]
    assert _issues(*ok) == []
    (g,) = _issues(_fact("who_ihr_2005_consolidated", side="animal", dimension="10", element="obligation",
                         value="applies"))
    assert "manual 6.10" in g["issue"]


def test_data_link_takes_the_register_side_of_its_source():
    assert _issues(_fact("napre_2021", dimension="8", element="data_link", value="planned_link")) == []
    (g,) = _issues(_fact("napre_2021", side="animal", dimension="8", element="data_link", value="planned_link"))
    assert "manual 6.8" in g["issue"]


def test_element_not_supported_rows_are_not_facts():
    assert _issues(_fact("napre_2021", side="animal", dimension="5", element="tier",
                         value=ELEMENT_NOT_SUPPORTED)) == []


def test_tables_equal_manual_2_2_and_the_register():
    m = re.search(r"^### 2\.2 .*$", MANUAL, flags=re.M)
    section = MANUAL[m.end():]
    section = section[:re.search(r"^#+ ", section, flags=re.M).start()]
    parsed = {"human": {}, "animal": {}}
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0].isdigit():
            for side, cell in (("human", cells[2]), ("animal", cells[3])):
                parsed[side].update({sid: int(cells[0]) for sid in re.findall(r"`([a-z0-9_]+)`", cell)})
    assert parsed == GOVERNING
    side = dict(zip(REGISTER["source_id"], REGISTER["side"]))
    for s, g in GOVERNING.items():
        assert all(side.get(sid) == s for sid in g), s
    assert all(side.get(sid) == "benchmark" for ids in OBLIGATION_SOURCES.values() for sid in ids)


def _root(tmp_path, source_id="napre_2021", side="animal"):
    (tmp_path / "data").mkdir()
    pd.DataFrame({"disease_id": ["d1"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    REGISTER.to_csv(tmp_path / "data" / "source_register.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / source_id
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    out = tmp_path / "data" / "extraction" / "pilot" / "pass1"
    out.mkdir(parents=True)
    for t, cols in TABLES.items():
        pd.DataFrame(columns=cols).to_csv(out / f"{t}.csv", index=False)
    pd.DataFrame([_fact(source_id, side=side)], columns=TABLES["facts"]).to_csv(out / "facts.csv", index=False)
    return out


def test_pass_self_check_reports_a_wrong_side_source(tmp_path):
    out = _root(tmp_path)
    assert any("governs the human side only" in p for p in check_pass(out, tmp_path))


def test_load_checked_pass_fails_closed_unless_pilot(tmp_path, capsys):
    _root(tmp_path)
    with pytest.raises(SystemExit, match="governs the human side only"):
        load_checked_pass(tmp_path, "facts", "pass1")
    df = load_checked_pass(tmp_path, "facts", "pass1", strict=False)  # pilot: released files are flagged only
    assert len(df) == 1 and "FLAGGED" in capsys.readouterr().out


def test_governing_problems_are_messages():
    (msg,) = governing_problems(pd.DataFrame([_fact("idsp_pform_casedef_2017")]), REGISTER)
    assert msg.startswith("facts row 0 (d1 human dimension 4 -, idsp_pform_casedef_2017 p1)")
