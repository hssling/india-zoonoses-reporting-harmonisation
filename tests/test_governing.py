"""Final review I3: a fact's source must govern the row's side (manual 2.1, 2.2, 6.8, 6.10)."""
import re
from pathlib import Path

import pandas as pd
import pytest

from zrh.governing import GOVERNING, JOINT, OBLIGATION_SOURCES, governing_issues, governing_problems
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


def test_one_side_source_on_the_other_side_is_flagged():
    (g,) = _issues(_fact("idsp_tot_manual_2020", side="animal", dimension="5", element="tier", value="confirmed"))
    assert "governs the human side only" in g["issue"] and "DEV-8" in g["issue"]
    (g,) = _issues(_fact("pcicda_act_2009", dimension="5", element="tier", value="confirmed"))
    assert "governs the animal side only" in g["issue"]


def test_jointly_issued_napre_governs_both_sides_at_rank_3():
    """Author ruling of 6 Dec 2026 on final review I3 (a) (DEV-8): napre_2021, issued by NCDC with DAHD, is a
    rank-3 governing source of both sides, so its animal-side rabies facts are no longer flagged."""
    assert JOINT == ("napre_2021",)
    assert GOVERNING["human"]["napre_2021"] == GOVERNING["animal"]["napre_2021"] == 3
    rows = [_fact("napre_2021", side="animal", dimension="5", element="tier", value="confirmed"),
            _fact("napre_2021", side="animal", dimension="9", value="mandatory"),
            _fact("napre_2021", side="human", dimension="5", element="tier", value="confirmed")]
    assert _issues(*rows) == []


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
    assert _issues(_fact("idsp_tot_manual_2020", side="animal", dimension="5", element="tier",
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
    owner = dict(zip(REGISTER["source_id"], REGISTER["owner"]))
    for s, g in GOVERNING.items():
        assert all(side.get(sid) == s or sid in JOINT for sid in g), s
    # a jointly issued instrument (manual 2.1: owner names both ministries) is listed on both sides at one rank (DEV-8)
    both = {sid for g in GOVERNING.values() for sid in g
            if re.search(r"MoHFW|Health and Family Welfare", owner[sid])
            and re.search(r"DAHD|Animal Husbandry", owner[sid])}
    assert set(JOINT) == both
    assert all(side[sid] in GOVERNING and GOVERNING["human"][sid] == GOVERNING["animal"][sid] for sid in JOINT)
    assert all(side.get(sid) == "benchmark" for ids in OBLIGATION_SOURCES.values() for sid in ids)


def _root(tmp_path, source_id="idsp_tot_manual_2020", side="animal"):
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
    # the line of the row in its CSV file (1-based, header = line 1; Phase 2 Task 1), not the 0-based frame index
    assert msg.startswith("facts csv_line 2 (d1 human dimension 4 -, idsp_pform_casedef_2017 p1)")


def test_dev9_the_amending_act_governs_the_animal_side_at_rank_1():
    """DEV-9 (author decision of 6 Dec 2026): Act 27 of 2009 as amended by Act 8 of 2026, serial 65, governs the
    animal side; the amending Act is a rank-1 animal source beside the 2009 Act, and the India Code consolidated text
    is listed at the Act's rank as its citation copy for amended provisions (fix round 1, I1). The commencement
    notice and the 2014 s.2 notification are registered but govern nothing."""
    assert GOVERNING["animal"]["jan_vishwas_act_2026"] == 1
    assert GOVERNING["animal"]["pcicda_act_2009_gazette"] == GOVERNING["animal"]["pcicda_act_2009"] == 1
    assert GOVERNING["animal"]["indiacode_pcicda_2009_as_on_2026_07_01"] == 1
    assert "jan_vishwas_act_2026" not in GOVERNING["human"]
    assert "indiacode_pcicda_2009_as_on_2026_07_01" not in GOVERNING["human"]
    for sid in ("so_2531e_2026", "so_995e_2014"):
        assert sid in set(REGISTER["source_id"]) and not any(sid in g for g in GOVERNING.values())
    assert _issues(_fact("jan_vishwas_act_2026", side="animal"),
                   _fact("indiacode_pcicda_2009_as_on_2026_07_01", side="animal")) == []
    (g,) = _issues(_fact("so_2531e_2026", side="animal"))
    assert "so_2531e_2026" in g["issue"]
    notes = dict(zip(REGISTER["source_id"], REGISTER["notes"]))["indiacode_pcicda_2009_as_on_2026_07_01"]
    # ruling P2-R31: the notes name the citation copy and its authority; "NOT governing" is gone
    assert notes.startswith("Consolidated text; citation copy for amended provisions under DEV-9 decision (3); its "
                            "authority comes from the 2009 Gazette and the Act 8 of 2026 Gazette")
    assert "not governing" not in notes.lower()


def test_dev14_step6_instruments_govern():
    """DEV-14 (author decision of 8 Dec 2026, Hold H, "Approve proposal; CD Alerts rank 3"): the 39 governing
    instruments registered in Task 4 step 6 rank as the author decided; the four others govern on no side."""
    h, a = GOVERNING["human"], GOVERNING["animal"]
    assert h["ncdc_nipah_case_definitions"] == 2
    assert h["ncdc_cd_alert_cchf_2025_10"] == 3
    assert h["ncdc_leptospirosis_advisory_do_2026_06"] == 3
    assert h["ncdc_frontline_workers_zoonoses_guideline"] == 4
    assert a["dahd_lhdcp_operational_guidelines_2025"] == 3
    assert a["dahd_avian_influenza_action_plan_2021"] == a["dahd_brucellosis_vaccination_sop_2026"] == 3
    assert sum(1 for i in h if i.startswith("ncdc_cd_alert_")) == 9
    step6 = {i for i in h if i not in ("epidemic_diseases_act_1897", "epidemic_diseases_amendment_act_2020",
                                       "idsp_pform_casedef_2024", "idsp_lform_casedef_2024", "ihip_casedef_manual",
                                       "ncdc_zdphi_manual_2025", "napre_2021", "idsp_tot_manual_2020")}
    assert len(step6) == 36 and len(a) - 6 == 3      # 1 + 34 + 1 human, 3 animal: 39 in all
    for sid in ("idsp_lform_casedef_2017", "ncvbdc_dengue_chik_midterm_plan_2011_13", "ntep_nsp_tb_2017_25",
                "ncvbdc_kalaazar_accelerated_plan_2017"):
        assert sid in set(REGISTER["source_id"]) and not any(sid in g for g in GOVERNING.values())
