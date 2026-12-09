"""P4 State tracer layer (analysis plan sections 5 P4 and 8; manual 11; docs/SEARCH_PROTOCOL.md).

3 tracers x 36 States/UTs. Status vocabulary: notified, not_notified, not_located (manual 11.1). `not_located` is its
own column and map class and is never counted as `not_notified`. Before the author's adjudication, a provisional
matrix takes the pass-agreed status and marks a pass disagreement `pending_adjudication` (its own class too).
"""
from __future__ import annotations

import pandas as pd

# docs/SEARCH_PROTOCOL.md section 2, in its order (names exactly as in the "Name" column)
STATES = (
    "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana",
    "Himachal Pradesh", "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal", "Andaman and Nicobar Islands", "Chandigarh",
    "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir", "Ladakh", "Lakshadweep", "Puducherry",
)
TRACERS = ("rabies", "brucellosis", "scrub_typhus")
STATUSES = ("notified", "not_notified", "not_located")
PENDING = "pending_adjudication"
CLASSES = STATUSES + (PENDING,)


def search_log_ref(state: str, disease_id: str) -> str:
    return f"SL-{state.lower().replace(' ', '_')}-{disease_id}"


def _check_cells(m: pd.DataFrame, allowed: tuple[str, ...], what: str) -> None:
    bad_state = sorted(set(m["state"]) - set(STATES))
    bad_dis = sorted(set(m["disease_id"]) - set(TRACERS))
    bad_status = sorted(set(m["status"]) - set(allowed))
    if bad_state or bad_dis or bad_status:
        raise ValueError(f"{what}: unknown state {bad_state}, disease {bad_dis} or status {bad_status}")
    if m.duplicated(["state", "disease_id"]).any() or len(m) != len(STATES) * len(TRACERS):
        raise ValueError(f"{what}: needs exactly one row per State x tracer (108), has {len(m)} rows "
                         f"({int(m.duplicated(['state', 'disease_id']).sum())} repeated)")


def provisional_matrix(pass1: pd.DataFrame, pass2: pd.DataFrame) -> pd.DataFrame:
    """state, disease_id, status: the agreed status, or PENDING where the passes differ."""
    for p, name in ((pass1, "pass 1"), (pass2, "pass 2")):
        _check_cells(p, STATUSES, name)
    key = ["state", "disease_id"]
    m = pass1[key + ["status"]].merge(pass2[key + ["status"]], on=key, suffixes=("_1", "_2"), validate="one_to_one")
    m["status"] = m["status_1"].where(m["status_1"] == m["status_2"], PENDING)
    return m[key + ["status"]]


def wide_matrix(m: pd.DataFrame) -> pd.DataFrame:
    """States (protocol order) x tracers, status codes."""
    _check_cells(m, CLASSES, "state matrix")
    w = m.pivot(index="state", columns="disease_id", values="status").reindex(index=list(STATES),
                                                                            columns=list(TRACERS))
    w.index.name = "state"
    return w


def status_counts(m: pd.DataFrame) -> pd.DataFrame:
    """Tracer x class counts, every class a column (0 when absent)."""
    _check_cells(m, CLASSES, "state matrix")
    c = pd.crosstab(m["disease_id"], m["status"]).reindex(index=list(TRACERS), columns=list(CLASSES), fill_value=0)
    c.index.name, c.columns.name = "disease_id", None
    return c


KEY = ["state", "disease_id"]


def _agreed(pass1: pd.DataFrame, pass2: pd.DataFrame) -> pd.DataFrame:
    m = pass1[KEY + ["status"]].merge(pass2[KEY + ["status"]], on=KEY, suffixes=("_1", "_2"), validate="one_to_one")
    m["agreed"] = m["status_1"] == m["status_2"]
    return m


def blind_agreement(pass1: pd.DataFrame, pass2: pd.DataFrame, blind: pd.DataFrame) -> dict:
    """The author's blind-sample values against the pass-agreed status of the same cells (percent, nominal alpha)."""
    from .reliability import krippendorff_alpha, percent_agreement
    m = _agreed(pass1, pass2).merge(blind[KEY + ["author_value"]], on=KEY, validate="one_to_one")
    if not m["agreed"].all():
        raise ValueError("blind sample holds a cell on which the passes disagree")
    a, p = m["author_value"].tolist(), m["status_1"].tolist()
    diff = m.loc[m["author_value"] != m["status_1"], KEY + ["author_value", "status_1"]]
    return {"n_units": len(m), "percent_agreement": percent_agreement(a, p),
            "alpha_nominal": krippendorff_alpha([[x, y] for x, y in zip(a, p)]),
            "disagreeing_units": diff.rename(columns={"status_1": "passes"}).to_dict("records")}


def adjudicate_state(pass1: pd.DataFrame, pass2: pd.DataFrame, resolutions: pd.DataFrame,
                     blind: pd.DataFrame | None = None) -> pd.DataFrame:
    """Adjudicated State matrix: the pass-agreed row; where the passes differ, the row of the pass whose status the
    resolution (state, disease_id, status, decided_by, rationale) names; a blind-sample author value that differs from
    an agreed cell replaces its status. Column `adjudication` records which applied. An unresolved disagreement, or a
    resolution naming a status neither pass gave, raises ValueError."""
    m = _agreed(pass1, pass2)
    res = resolutions.set_index(KEY) if len(resolutions) else None
    rows = []
    p1, p2 = pass1.set_index(KEY), pass2.set_index(KEY)
    for r in m.itertuples(index=False):
        k = (r.state, r.disease_id)
        if r.agreed:
            row, how = p1.loc[k].copy(), "pass_agreed"
        else:
            if res is None or k not in res.index:
                raise ValueError(f"unresolved pass disagreement: {k}")
            want = res.loc[k, "status"]
            src = p1 if r.status_1 == want else p2 if r.status_2 == want else None
            if src is None:
                raise ValueError(f"resolution for {k} names {want!r}, which neither pass gave")
            row, how = src.loc[k].copy(), f"{res.loc[k, 'decided_by']}: {res.loc[k, 'rationale']}"
        row["adjudication"] = how
        rows.append(pd.concat([pd.Series({"state": k[0], "disease_id": k[1]}), row]))
    out = pd.DataFrame(rows).reset_index(drop=True)
    if blind is not None and len(blind):
        b = blind.set_index(KEY)["author_value"]
        for i, r in out.iterrows():
            k = (r["state"], r["disease_id"])
            if k in b.index and r["adjudication"] == "pass_agreed" and b[k] != r["status"]:
                out.loc[i, "status"], out.loc[i, "adjudication"] = b[k], "author_blind_sample"
    return out
