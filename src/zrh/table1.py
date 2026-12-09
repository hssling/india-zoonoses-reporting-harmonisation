"""Table 1: the proposed harmonised list (analysis plan section 7), from the frozen rule.

The rule itself is `zrh.rule.apply_rule`, called only through `zrh.rulecheck.apply_rule_checked` (hash check and
benchmark_flags guard); nothing here changes what the rule recommends.

Listing table (plan section 7, R4): one row per in-scope disease, built from the universe `on_*` columns
(human listed = `on_idsp_p` or `on_idsp_l`; animal listed = `on_animal_schedule`), with each side's timeframe taken
from the adjudicated dimension-4 fact of that side (a fact adjudicated `element_not_supported` counts as no fact,
manual 13.4; the rule reads a missing timeframe as `none`).

In-scope rows whose host stratum is blank (`not_classified`, DEV-16): the frozen rule stops on them (plan section 7).
Two readings are computed, both through the frozen rule, and the choice is the author's (DEV-17):
- `literal`: R1 needs a domestic host and R2 a wildlife/vector-only host, so neither applies; R3 does not depend on
  the host stratum and is kept. The row is run through the rule as `wildlife_vector_only` (which can only change
  the R1/R2 branch) and any R2 result is replaced by `no_change` with rule `host_not_classified`.
- `as_wildlife_vector_only`: by analogy with DEV-16 (G2 treats these rows as `wildlife_vector_only`), the row is
  run through the rule as `wildlife_vector_only` and its result kept.

`gap` says which recommended side is not listed now: `none`, `human_side_unlisted`, `animal_side_unlisted`,
`both_sides_unlisted`.
"""
from __future__ import annotations

import pandas as pd

from zrh.rulecheck import apply_rule_checked
from zrh.schema import ELEMENT_NOT_SUPPORTED

HOST_UNCLASSIFIED_READINGS = ("literal", "as_wildlife_vector_only")
UNCLASSIFIED_RULE = "host_not_classified"
LISTING_COLS = ["disease_id", "human_listed", "animal_listed", "human_timeframe", "animal_timeframe"]


def _yes(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().str.lower().eq("yes")


def _blank_host(s: pd.Series) -> pd.Series:
    return s.astype(str).str.strip().isin(["", "not_classified", "nan"])


def build_listing(universe: pd.DataFrame, facts: pd.DataFrame) -> pd.DataFrame:
    ins = universe[_yes(universe["in_scope"])]
    d4 = facts[(facts["dimension"].astype(str) == "4") & (facts["value"] != ELEMENT_NOT_SUPPORTED)]
    tf = {(r.disease_id, r.side): r.value for r in d4.itertuples()}
    dup = d4[d4.duplicated(["disease_id", "side"], keep=False)]
    if len(dup):
        raise ValueError(f"more than one dimension-4 fact for {sorted(set(zip(dup.disease_id, dup.side)))}")
    human = _yes(ins["on_idsp_p"]) | _yes(ins["on_idsp_l"])
    animal = _yes(ins["on_animal_schedule"])
    return pd.DataFrame({
        "disease_id": ins["disease_id"].values,
        "human_listed": human.map({True: "yes", False: "no"}).values,
        "animal_listed": animal.map({True: "yes", False: "no"}).values,
        "human_timeframe": [tf.get((d, "human"), "") for d in ins["disease_id"]],
        "animal_timeframe": [tf.get((d, "animal"), "") for d in ins["disease_id"]],
    }, columns=LISTING_COLS)


def _gap(rule: str, rec: str, human: bool, animal: bool) -> str:
    need_h = need_a = False
    if rule == "R1":
        need_h = need_a = True
    elif rule == "R2":
        need_h = True
    elif rule == "R3":
        need_a = True
        need_h = rec.endswith("plus_human_immediate")
    miss_h, miss_a = need_h and not human, need_a and not animal
    return {(False, False): "none", (True, False): "human_side_unlisted", (False, True): "animal_side_unlisted",
            (True, True): "both_sides_unlisted"}[(miss_h, miss_a)]


def table1(universe: pd.DataFrame, facts: pd.DataFrame, host_unclassified: str = "literal") -> pd.DataFrame:
    if host_unclassified not in HOST_UNCLASSIFIED_READINGS:
        raise ValueError(f"host_unclassified must be one of {HOST_UNCLASSIFIED_READINGS}, not {host_unclassified!r}")
    listing = build_listing(universe, facts)
    u = universe.copy()
    unclassified = _yes(u["in_scope"]) & _blank_host(u["host_stratum"])
    u.loc[unclassified, "host_stratum"] = "wildlife_vector_only"
    out = apply_rule_checked(u, listing)
    flagged = set(universe.loc[unclassified, "disease_id"])
    out["host_reading"] = [host_unclassified if d in flagged else "" for d in out["disease_id"]]
    if host_unclassified == "literal":
        reset = out["disease_id"].isin(flagged) & out["rule"].eq("R2")
        out.loc[reset, ["rule", "recommendation", "timeframe_recommendation"]] = [UNCLASSIFIED_RULE, "no_change", ""]
    lst = listing.set_index("disease_id")
    out = out.join(lst, on="disease_id")
    out["gap"] = [_gap(r.rule, r.recommendation, r.human_listed == "yes", r.animal_listed == "yes")
                  for r in out.itertuples()]
    return out
