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
