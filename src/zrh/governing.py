"""Which registered source may supply a fact for which side (coding manual 2.1, 2.2, 6.8, 6.10; final review I3).

The tables below restate manual 2.2 and 6.10; tests/test_manual_sync.py keeps them equal to the manual. Only the
source's side is checked here, never its rank or the passage: rank and passage choice (manual 2.4) stay with the
coder and the author.
"""
from __future__ import annotations

import pandas as pd

from zrh.schema import ELEMENT_NOT_SUPPORTED

# Manual 2.2: governing sources per side, with their rank (1 = strongest).
GOVERNING: dict[str, dict[str, int]] = {
    "human": {"epidemic_diseases_act_1897": 1, "epidemic_diseases_amendment_act_2020": 1,
              "idsp_pform_casedef_2024": 2, "idsp_lform_casedef_2024": 2, "ihip_casedef_manual": 2,
              "ncdc_zdphi_manual_2025": 3, "napre_2021": 3, "idsp_tot_manual_2020": 4},
    "animal": {"pcicda_act_2009": 1, "pcicda_act_2009_gazette": 1, "dahd_glanders_action_plan_2025": 3},
}
# Manual 2.1 exception and 6.10: an `obligation` row quotes the benchmark text that creates the obligation.
OBLIGATION_SOURCES: dict[str, tuple[str, ...]] = {
    "animal": ("woah_tahc_ch1_3", "woah_aahc_ch1_3"),   # WOAH Terrestrial / Aquatic Code chapter 1.3
    "human": ("who_ihr_2005_consolidated",),            # IHR (2005) Annex 2
}
_OTHER = {"human": "animal", "animal": "human"}


def governing_issues(facts: pd.DataFrame, register: pd.DataFrame) -> list[dict]:
    """Facts rows whose source may not supply a fact for the row's side; [] when every row is allowed.

    Allowed: a governing source of the row's side (manual 2.2); for `obligation` rows, the benchmark that creates
    that side's obligation (2.1, 6.10); for the pair-level `data_link` row, a governing source of either side whose
    register side is the row's side (6.8). A governing source of the OTHER side is flagged: manual 2.1 lets a
    jointly issued instrument supply other-side facts, but manual 2.2 gives no source an other-side rank, so rule
    2.4 A cannot be applied and the case is unsettled until the author rules (final review I3 (a)). Rows the author
    adjudicated `element_not_supported` are not facts (manual 13.4) and are skipped.
    """
    reg_side = dict(zip(register["source_id"], register["side"]))
    out = []
    for i, r in facts.iterrows():
        sid, side, el = str(r["source_id"]), str(r["side"]), str(r["element"])
        if str(r.get("value", "")) == ELEMENT_NOT_SUPPORTED:
            continue
        issue = None
        if sid not in reg_side:
            issue = f"source_id {sid!r} is not in the register"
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
                issue = (f"source {sid!r} governs the {other} side only (manual 2.2); manual 2.1 lets a jointly "
                         f"issued instrument supply {side}-side facts, but 2.2 gives it no {side}-side rank, so "
                         "rule 2.4 A cannot be applied: unsettled, author ruling needed (final review I3 (a))")
            else:
                issue = (f"source {sid!r} (register side {reg_side[sid]!r}) is not a governing source of the "
                         f"{side} side (manual 2.2: superseded, draft, priority, State, benchmark or context "
                         "sources never supply facts)")
        if issue:
            out.append({"row": int(i) if str(i).isdigit() else str(i), "disease_id": str(r["disease_id"]),
                        "side": side, "dimension": str(r["dimension"]), "element": el, "source_id": sid,
                        "pdf_page": str(r["pdf_page"]), "issue": issue})
    return out


def governing_problems(facts: pd.DataFrame, register: pd.DataFrame) -> list[str]:
    """governing_issues as messages, one per row."""
    return [f"facts row {g['row']} ({g['disease_id']} {g['side']} dimension {g['dimension']} "
            f"{g['element'] or '-'}, {g['source_id']} p{g['pdf_page']}): {g['issue']}"
            for g in governing_issues(facts, register)]
