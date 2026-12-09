"""A6 version timeline (analysis plan section 5, A6; addendum ADD-11).

Which in-scope diseases each list version names, and which cross-side gaps each version opened or closed.

Listing per version (ADD-11 (2)): a version lists an in-scope disease when BOTH passes give a row of that version
mapped to it, by `disease_id` or, where the synonym table has none, by the same `proposed_id` equal to a universe id.
A row in a `list_part` printed as an example of a slot is not a listing (manual 6.1, ruling R12). A disease found by
one pass only is a disagreement: the controller checks the page and records the outcome in the resolutions file;
the timeline refuses to run while any disagreement is unresolved. The lists in force (2024 P and L, the 2026
Schedule) are taken from the adjudicated universe columns, the same listing P2 uses.

The disease set is the 90 in-scope diseases of the primary analysis throughout (a fixed denominator); a state pairs
the human list version and the animal list version in force on its date.
"""
from __future__ import annotations

import pandas as pd

CLASSES = ("both", "human_only", "animal_only", "neither")
CURRENT = "current"  # taken from the adjudicated universe
# (state id, date, label, human version(s), animal version, draft?)
STATES = (
    ("S1", "2009-03-20", "2009 Act Schedule; legacy P-form set (undated, c. 2006)", ("idsp_pform_casedef_legacy",),
     "pcicda_act_2009_gazette", False),
    ("S2", "2017-01", "2017 P- and L-form sets", ("idsp_pform_casedef_2017", "idsp_lform_casedef_2017"),
     "pcicda_act_2009_gazette", False),
    ("S3", "2020", "2020 IDSP ToT manual lists", ("idsp_tot_manual_2020",), "pcicda_act_2009_gazette", False),
    ("S4", "2024-07-24", "2024 IHIP P- and L-form sets", (CURRENT,), "pcicda_act_2009_gazette", False),
    ("S5", "2025-12-15", "Draft amendment bill Schedule (not in force)", (CURRENT,),
     "dahd_draft_amendment_bill_2025", True),
    ("S6", "2026-07-01", "Schedule substituted by Act 8 of 2026 (in force)", (CURRENT,), CURRENT, False),
)
RESOLUTION_COLUMNS = ["source_id", "disease_id", "listed", "rationale"]


def _mapped(rows: pd.DataFrame, ids: set[str]) -> pd.DataFrame:
    r = rows[~rows["list_part"].str.contains("example", case=False, na=False)].copy()
    did = r["disease_id"].where(r["disease_id"] != "", r["proposed_id"])
    r["id"] = did
    return r[r["id"].isin(ids)]


def version_listings(pass1: pd.DataFrame, pass2: pd.DataFrame, ids: set[str]):
    """(agreed {source_id: set of ids}, disagreements DataFrame source_id, disease_id, found_by, pages)."""
    a, b = _mapped(pass1, ids), _mapped(pass2, ids)
    agreed, dis = {}, []
    for sid in sorted(set(pass1["source_id"]) | set(pass2["source_id"])):
        s1 = set(a.loc[a["source_id"] == sid, "id"])
        s2 = set(b.loc[b["source_id"] == sid, "id"])
        agreed[sid] = s1 & s2
        for d in sorted(s1 ^ s2):
            src = a if d in s1 else b
            pages = ";".join(sorted(set(src.loc[(src["source_id"] == sid) & (src["id"] == d), "pdf_page"])))
            dis.append({"source_id": sid, "disease_id": d, "found_by": "pass1" if d in s1 else "pass2",
                        "pages": pages})
    return agreed, pd.DataFrame(dis, columns=["source_id", "disease_id", "found_by", "pages"])


def apply_resolutions(agreed: dict, dis: pd.DataFrame, res: pd.DataFrame) -> dict:
    keyed = {(r.source_id, r.disease_id): r for r in res.itertuples()}
    missing = [f"{r.source_id}/{r.disease_id}" for r in dis.itertuples() if (r.source_id, r.disease_id) not in keyed]
    if missing:
        raise ValueError(f"A6: {len(missing)} unresolved one-pass listing(s), e.g. {missing[:5]} "
                         "(add them to the resolutions file after checking the page)")
    out = {k: set(v) for k, v in agreed.items()}
    for r in res.itertuples():
        if r.listed not in ("yes", "no") or not str(r.rationale).strip():
            raise ValueError(f"A6 resolution {r.source_id}/{r.disease_id}: listed must be yes/no with a rationale")
        if r.listed == "yes":
            out.setdefault(r.source_id, set()).add(r.disease_id)
        else:
            out.setdefault(r.source_id, set()).discard(r.disease_id)
    return out


def _cls(h: bool, a: bool) -> str:
    return "both" if h and a else "human_only" if h else "animal_only" if a else "neither"


def timeline(universe: pd.DataFrame, listings: dict):
    """(states table, per-disease class table, changes table) over the in-scope diseases."""
    ins = universe[universe["in_scope"] == "yes"].set_index("disease_id")
    ids = list(ins.index)
    cur_h = {d for d in ids if ins.at[d, "on_idsp_p"] == "yes" or ins.at[d, "on_idsp_l"] == "yes"}
    cur_a = {d for d in ids if ins.at[d, "on_animal_schedule"] == "yes"}
    cls = pd.DataFrame(index=pd.Index(ids, name="disease_id"))
    rows = []
    for sid, date, label, hv, av, draft in STATES:
        h = set().union(*[cur_h if v == CURRENT else listings[v] for v in hv]) & set(ids)
        a = (cur_a if av == CURRENT else listings[av]) & set(ids)
        cls[sid] = [_cls(d in h, d in a) for d in ids]
        counts = cls[sid].value_counts()
        rows.append({"state": sid, "date": date, "label": label, "human_versions": ";".join(hv),
                     "animal_version": av, "draft": "yes" if draft else "no", "n_human_listed": len(h),
                     "n_animal_listed": len(a), **{c: int(counts.get(c, 0)) for c in CLASSES}})
    changes = []
    order = [s[0] for s in STATES]
    for prev, nxt in zip(order, order[1:]):
        for d in ids:
            f, t = cls.at[d, prev], cls.at[d, nxt]
            if f != t:
                effect = ("gap_closed" if t == "both" else "gap_opened" if f == "both" else
                          "listed_one_side" if f == "neither" else "unlisted" if t == "neither" else "side_switched")
                changes.append({"from_state": prev, "to_state": nxt, "disease_id": d, "from": f, "to": t,
                                "effect": effect})
    return pd.DataFrame(rows), cls.reset_index(), pd.DataFrame(
        changes, columns=["from_state", "to_state", "disease_id", "from", "to", "effect"])
