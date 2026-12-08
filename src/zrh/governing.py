"""Which registered source may supply a fact for which side (coding manual 2.1, 2.2, 6.8, 6.10; final review I3).

The tables below restate manual 2.2 and 6.10; tests/test_manual_sync.py keeps them equal to the manual. Only the
source's side is checked here, never its rank or the passage: rank and passage choice (manual 2.4) stay with the
coder and the author.
"""
from __future__ import annotations

import pandas as pd

from zrh.capture import base_source_id, is_capture_id
from zrh.schema import ELEMENT_NOT_SUPPORTED

# Manual 2.2: governing sources per side, with their rank (1 = strongest). A jointly issued instrument (manual 2.1:
# owner names both ministries) governs both sides at its rank and is listed under both (DEV-8; author ruling 6 Dec
# 2026): napre_2021, NCDC with DAHD, rank 3 on each side. The animal-side statute is Act 27 of 2009 as amended by Act
# 8 of 2026, serial 65 (DEV-9; author decision 6 Dec 2026): jan_vishwas_act_2026 is rank 1 beside the 2009 Act, and
# the India Code consolidated text is listed at the Act's rank as the citation copy for amended provisions (controller
# rulings P2-R30, P2-R31: it governs only as the text of the amended Act; its authority is the two Gazettes).
# The 39 governing step-6 instruments (registered in b1ea9cc) are added after the 6 Dec 2026 ids (DEV-14; author
# decision "Approve proposal; CD Alerts rank 3", Hold H, 8 Dec 2026): ncdc_nipah_case_definitions rank 2; 34 human
# programme guidelines, plans and the 9 CD Alerts plus the 2026 leptospirosis advisory rank 3; three DAHD instruments
# rank 3 (animal); ncdc_frontline_workers_zoonoses_guideline rank 4. Four step-6 instruments do not govern
# (idsp_lform_casedef_2017 superseded; ncvbdc_dengue_chik_midterm_plan_2011_13, ntep_nsp_tb_2017_25 and
# ncvbdc_kalaazar_accelerated_plan_2017, plan period ended before the cut-off): they are in no table below.
_DEV14_HUMAN_3: tuple[str, ...] = (
    "ncdc_leptospirosis_national_guidelines_2015",
    "ncvbdc_nppcja_operational_guidelines_2014",
    "ncvbdc_aes_surveillance_guidelines_2006",
    "ncdc_national_guidelines_rabies_prophylaxis",
    "ncdc_rabies_general_aspects_lab_diagnosis_2022",
    "ncvbdc_malaria_nsp_2023_27",
    "ncvbdc_malaria_framework_2016_2030",
    "ncvbdc_malaria_operational_manual_2016",
    "ncvbdc_dengue_clinical_guidelines_2023",
    "ncvbdc_chikungunya_clinical_guidelines_2023",
    "ncvbdc_dengue_chik_containment_guidelines",
    "ncvbdc_kalaazar_operational_guidelines_2015",
    "ncvbdc_kalaazar_operational_definitions_2021",
    "ntep_revised_technical_operational_guidelines",
    "nlep_nsp_roadmap_2023_27",
    "nlep_pep_guidelines",
    "nvhcp_operational_guidelines_2018",
    "nvhcp_national_action_plan_2019",
    "mohfw_mpox_management_guidelines_2022",
    "idsp_zika_guidelines_2016",
    "mohfw_influenza_categorisation_guidelines_2019",
    "ncdc_sssz_operational_guidelines_2023",
    "ncdc_nohp_pcz_operational_guidelines",
    "ncdc_technical_guidance_zoonotic_disease",
    "ncdc_cd_alert_nipah",
    "ncdc_cd_alert_cchf_2025_10",
    "ncdc_cd_alert_avian_influenza_h5n1",
    "ncdc_cd_alert_scrub_typhus",
    "ncdc_cd_alert_kfd",
    "ncdc_cd_alert_mpox_2024",
    "ncdc_cd_alert_ebola_2022",
    "ncdc_cd_alert_marburg_2023",
    "ncdc_cd_alert_zika_2016",
    "ncdc_leptospirosis_advisory_do_2026_06",
)
GOVERNING: dict[str, dict[str, int]] = {
    "human": {"epidemic_diseases_act_1897": 1, "epidemic_diseases_amendment_act_2020": 1,
              "idsp_pform_casedef_2024": 2, "idsp_lform_casedef_2024": 2, "ihip_casedef_manual": 2,
              "ncdc_zdphi_manual_2025": 3, "napre_2021": 3, "idsp_tot_manual_2020": 4,
              "ncdc_nipah_case_definitions": 2, **{i: 3 for i in _DEV14_HUMAN_3},
              "ncdc_frontline_workers_zoonoses_guideline": 4},
    "animal": {"jan_vishwas_act_2026": 1, "pcicda_act_2009": 1, "pcicda_act_2009_gazette": 1,
               "indiacode_pcicda_2009_as_on_2026_07_01": 1,
               "dahd_glanders_action_plan_2025": 3, "napre_2021": 3,
               "dahd_avian_influenza_action_plan_2021": 3, "dahd_lhdcp_operational_guidelines_2025": 3,
               "dahd_brucellosis_vaccination_sop_2026": 3},
}
# Jointly issued instruments (manual 2.1, 2.2; DEV-8): listed on both sides, at the same rank.
JOINT: tuple[str, ...] = tuple(sorted(set(GOVERNING["human"]) & set(GOVERNING["animal"])))
# Manual 2.1 exception and 6.10: an `obligation` row quotes the benchmark text that creates the obligation.
OBLIGATION_SOURCES: dict[str, tuple[str, ...]] = {
    "animal": ("woah_tahc_ch1_3", "woah_aahc_ch1_3"),   # WOAH Terrestrial / Aquatic Code chapter 1.3
    "human": ("who_ihr_2005_consolidated",),            # IHR (2005) Annex 2
}
_OTHER = {"human": "animal", "animal": "human"}


def governing_issues(facts: pd.DataFrame, register: pd.DataFrame, captures: pd.DataFrame | None = None) -> list[dict]:
    """Facts rows whose source may not supply a fact for the row's side; [] when every row is allowed.

    Allowed: a governing source of the row's side (manual 2.2); for `obligation` rows, the benchmark that creates
    that side's obligation (2.1, 6.10); for the pair-level `data_link` row, a governing source of either side whose
    register side is the row's side (6.8). A governing source of the OTHER side is flagged: manual 2.1 lets a
    jointly issued instrument supply other-side facts, and manual 2.2 lists such instruments on both sides at their
    rank (DEV-8; author ruling of 6 Dec 2026 on final review I3 (a)), so they pass on either side; a source listed
    for one side only is not jointly issued and may not supply the other side's facts. Rows the author adjudicated
    `element_not_supported` are not facts (manual 13.4) and are skipped. Each issue names the row by `csv_line`, its
    line in the CSV file it was read from (1-based, header = line 1; a frame with a 0-based RangeIndex).
    """
    reg_side = dict(zip(register["source_id"], register["side"]))
    # A capture id (`<source_id>__<disease_id>`, zrh.capture) inherits its base source's side and rank: once its
    # capture row exists, every lookup below uses the base source id.
    cap_rows = ({r["capture_id"]: r for r in captures.to_dict("records")}
                if captures is not None and len(captures) else {})
    out = []
    for i, r in facts.iterrows():
        sid, side, el = str(r["source_id"]), str(r["side"]), str(r["element"])
        if str(r.get("value", "")) == ELEMENT_NOT_SUPPORTED:
            continue
        issue = None
        cited = sid
        cap = cap_rows.get(cited)
        if cap is not None:
            sid = base_source_id(sid)
        if cap is not None and cap["status"] != "captured":
            issue = f"capture {cited!r} has status {cap['status']!r}, not 'captured': no evidence file or text exists"
        elif cap is not None and cap["disease_id"] != str(r["disease_id"]):
            issue = (f"capture {cited!r} was captured for {cap['disease_id']!r} but the row is for "
                     f"{str(r['disease_id'])!r}")
        elif sid not in reg_side:
            issue = (f"capture id {cited!r} has no row in data/reference_captures.csv" if is_capture_id(cited)
                     else f"source_id {sid!r} is not in the register")
        elif el == "obligation":
            if sid not in OBLIGATION_SOURCES.get(side, ()):
                issue = (f"an obligation row quotes the benchmark that creates the {side}-side obligation "
                         f"(manual 6.10): one of {', '.join(OBLIGATION_SOURCES.get(side, ()))}")
        elif el == "data_link":
            if not any(sid in g for g in GOVERNING.values()):
                issue = f"source {sid!r} is not a governing source of either side (manual 2.2, 6.8)"
            elif reg_side[sid] != side:
                issue = f"a data_link row takes the register side of its source ({reg_side[sid]!r}; manual 6.8)"
        elif sid not in GOVERNING.get(side, {}):
            other = _OTHER.get(side)
            if other and sid in GOVERNING[other]:
                issue = (f"source {sid!r} governs the {other} side only (manual 2.2); only a jointly issued "
                         f"instrument (manual 2.1), listed on both sides in 2.2 (DEV-8), supplies {side}-side facts")
            else:
                issue = (f"source {sid!r} (register side {reg_side[sid]!r}) is not a governing source of the "
                         f"{side} side (manual 2.2: superseded, draft, priority, State, benchmark or context "
                         "sources never supply facts)")
        if issue:
            # csv_line: the row's line in its CSV file (1-based, header = line 1), not the 0-based frame index
            out.append({"csv_line": int(i) + 2 if str(i).isdigit() else str(i), "disease_id": str(r["disease_id"]),
                        "side": side, "dimension": str(r["dimension"]), "element": el, "source_id": cited,
                        "pdf_page": str(r["pdf_page"]), "issue": issue})
    return out


def governing_problems(facts: pd.DataFrame, register: pd.DataFrame, captures: pd.DataFrame | None = None) -> list[str]:
    """governing_issues as messages, one per row."""
    return [f"facts csv_line {g['csv_line']} ({g['disease_id']} {g['side']} dimension {g['dimension']} "
            f"{g['element'] or '-'}, {g['source_id']} p{g['pdf_page']}): {g['issue']}"
            for g in governing_issues(facts, register, captures)]
