"""Universe variants for A5 and the sensitivity analyses S1, S2, S3, S6 (analysis plan section 5; manual 8.3, 9.2,
9.3, 14). Each variant is a copy of the adjudicated universe; the repeated outputs (plan table R50) are computed
from it by the same functions as the primary (zrh.primary, zrh.benchmarks, zrh.table1, zrh.index).

- `A5`: endemic diseases only (in-scope rows not `endemic` set out of scope, reason `not_endemic_A5`).
- `S1a` WOAH-only / `S1b` broad zoonosis reference (manual 9.3): `zoonotic` is recomputed and the scope re-derived
  with the manual 9.2 entry rule. A row that 9.2 needs but cannot decide (Taylor `not_checked` where S1 needs it, a
  blank reference, or a benchmark-only row with no endemicity) stays out and is listed in `attrs["unknown"]`, never
  guessed. Syndromes and slots never enter.
- `S2`: the IDSP "State-specific" slot examples (brucellosis, Chandipura; manual 8.2) count as listed on the human
  side (`on_idsp_p` = yes); a slot-excluded example that is zoonotic under the primary rule enters the scope.
- `S3`: the species- or agent-restricted animal entries of manual 8.3 count as animal listings of the broader disease;
  the narrow ids leave the universe (reason `merged_S3`).
- `S6`: the keep-apart pair `leishmaniosis` + `kala_azar` is merged into `leishmaniasis_merged_S6` (lists and
  benchmark flags united; host `both` if either side has a domestic host). The tuberculosis pair applies only "if a
  national human tuberculosis notification instrument is in the register at the cut-off" (plan S6); none is
  registered, so it is not applied and the output says so.
Newly entering rows carry no ratings (they were outside the primary universe); repeats that need ratings list them.
"""
from __future__ import annotations

import pandas as pd

VARIANTS = ("A5", "S1a", "S1b", "S2", "S3", "S6")
S2_EXAMPLES = ("brucellosis", "chandipura_virus_disease")
S3_MAP = {"avian_influenza": "influenza", "equine_influenza": "influenza",
          "salmonellosis_abortusovis": "non_typhoidal_salmonellosis", "ovine_epididymitis": "brucellosis"}
S6_PAIR = ("kala_azar", "leishmaniosis")
S6_ID = "leishmaniasis_merged_S6"
FLAG_ORDER = ("woah", "ihr", "eu_ah", "eu_zoo", "eu_hum", "us_nndss", "us_nlrad")
LIST_COLS = ("on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule")


def _parse(ref: str) -> dict:
    return dict(p.split("=", 1) for p in str(ref).split(";") if "=" in p)


def zoonotic(ref: str, rule: str) -> str:
    """'yes' / 'no' / 'unknown' under manual 9.3: primary, woah_only (S1a) or broad (S1b)."""
    r = _parse(ref)
    woah, taylor = r.get("woah", ""), r.get("taylor", "")
    if woah not in ("yes", "no", "no_page"):
        return "unknown"
    if rule == "woah_only":
        return "yes" if woah == "yes" else "no"
    if woah == "yes":
        return "yes"
    if rule == "primary" and woah == "no":
        return "no"
    if taylor == "yes":
        return "yes"
    return "no" if taylor == "no" else "unknown"


def _yes(s: pd.Series) -> pd.Series:
    return s.astype(str).eq("yes")


def _flags(values) -> str:
    got = {f for v in values for f in str(v).split(";") if f and f != "none"}
    return ";".join(f for f in FLAG_ORDER if f in got) or "none"


def _rescope(u: pd.DataFrame, rule: str) -> pd.DataFrame:
    listed = pd.concat([_yes(u[c]) for c in LIST_COLS], axis=1).any(axis=1)
    bench = ~listed & ~u["benchmark_flags"].isin(["none", ""])
    slot = u["exclusion_reason"].eq("syndrome_or_slot")
    unknown = []
    for i, r in u.iterrows():
        if slot[i]:
            continue
        z = zoonotic(r["zoonotic_ref"], rule)
        end_ok = r["endemicity"] in ("endemic", "sporadic")
        if bench[i] and r["endemicity"] not in ("endemic", "sporadic", "exotic"):
            unknown.append(r["disease_id"])
            new, reason = "no", r["exclusion_reason"] or "not_classified"
        elif z == "unknown":
            unknown.append(r["disease_id"])
            new, reason = "no", r["exclusion_reason"] or "not_classified"
        elif z == "no":
            new, reason = "no", "not_zoonotic"
        elif bench[i] and not end_ok:
            new, reason = "no", "benchmark_only_exotic"
        else:
            new, reason = "yes", ""
        if new != r["in_scope"]:
            u.loc[i, ["in_scope", "exclusion_reason"]] = [new, reason]
    u.attrs["unknown"] = sorted(unknown)
    return u


def variant_universe(universe: pd.DataFrame, name: str) -> pd.DataFrame:
    if name not in VARIANTS:
        raise ValueError(f"unknown variant {name!r} (one of {VARIANTS})")
    u = universe.copy().reset_index(drop=True)
    u.attrs = {"variant": name, "unknown": [], "not_applied": []}
    if name == "A5":
        m = u["in_scope"].eq("yes") & ~u["endemicity"].eq("endemic")
        u.loc[m, ["in_scope", "exclusion_reason"]] = ["no", "not_endemic_A5"]
    elif name in ("S1a", "S1b"):
        u = _rescope(u, "woah_only" if name == "S1a" else "broad")
        u.attrs["variant"] = name
    elif name == "S2":
        for d in S2_EXAMPLES:
            m = u["disease_id"].eq(d)
            if not m.any():
                continue
            u.loc[m, "on_idsp_p"] = "yes"
            r = u[m].iloc[0]
            if r["in_scope"] != "yes" and zoonotic(r["zoonotic_ref"], "primary") == "yes":
                u.loc[m, ["in_scope", "exclusion_reason"]] = ["yes", ""]
    elif name == "S3":
        for narrow, broad in S3_MAP.items():
            n, b = u["disease_id"].eq(narrow), u["disease_id"].eq(broad)
            if not (n.any() and b.any()):
                continue
            if (u.loc[n, "on_animal_schedule"] == "yes").any():
                u.loc[b, "on_animal_schedule"] = "yes"
            u.loc[n, ["in_scope", "exclusion_reason"]] = ["no", "merged_S3"]
    elif name == "S6":
        pair = u[u["disease_id"].isin(S6_PAIR)]
        if len(pair) == 2:
            new = pair.iloc[0].copy()
            new["disease_id"] = S6_ID
            for c in LIST_COLS:
                new[c] = "yes" if (pair[c] == "yes").any() else "no"
            new["benchmark_flags"] = _flags(pair["benchmark_flags"])
            new["host_stratum"] = "both" if pair["host_stratum"].isin(["domestic", "both"]).any() else \
                pair["host_stratum"].iloc[0]
            new["endemicity"] = "endemic" if (pair["endemicity"] == "endemic").any() else pair["endemicity"].iloc[0]
            new["in_scope"], new["exclusion_reason"] = "yes", ""
            u.loc[u["disease_id"].isin(S6_PAIR), ["in_scope", "exclusion_reason"]] = ["no", "merged_S6"]
            u = pd.concat([u, new.to_frame().T], ignore_index=True)
            u.attrs = {"variant": name, "unknown": [], "not_applied": []}
        u.attrs["not_applied"] = ["bovine_tuberculosis + human tuberculosis: no national human tuberculosis "
                                  "notification instrument is registered (plan S6 condition)"]
    return u
