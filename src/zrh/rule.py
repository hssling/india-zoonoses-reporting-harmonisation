"""Harmonised-list rule (spec 6a), frozen before any full rating.

Precedence R3 > R2 > R1 > no_change. The recommendation depends only on the
universe row; current listing is used solely for the R1 timeframe (R4).
"""
import numpy as np
import pandas as pd

from zrh.schema import ENDEMICITY, HOST_STRATA

FLAGS = ("woah", "ihr", "eu_ah", "eu_zoo", "eu_hum", "us_nndss", "us_nlrad")
HUMAN_BENCHMARKS = ("ihr", "eu_hum", "us_nndss")
TIMEFRAME_ORDER = ("immediate", "24h", "weekly", "longer_than_weekly", "none")
OUT_COLS = ["disease_id", "recommendation", "rule", "timeframe_recommendation"]


def _bool(v, column, did):
    if _blank(v) or v is pd.NA:
        raise ValueError(f"missing boolean in {column} for {did}")
    if isinstance(v, (bool, np.bool_)):
        return bool(v)
    s = str(v).strip().lower()
    if s in ("true", "1", "yes"):  # yes/no: manual 9.1 (R55)
        return True
    if s in ("false", "0", "no"):
        return False
    raise ValueError(f"cannot parse boolean in {column} for {did}: {v!r}")


def _flags(v, did):
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return set()
    out = {f.strip() for f in str(v).split(";") if f.strip()}
    bad = out - set(FLAGS)
    if bad:
        raise ValueError(f"unknown benchmark flag(s) {sorted(bad)} for {did}")
    return out


def _tf(listed, tf):
    if not _blank(tf):
        tf = str(tf).strip()
        if tf not in TIMEFRAME_ORDER:
            raise ValueError(f"unknown timeframe {tf!r}")
    return tf if listed and not _blank(tf) else "none"


def _stricter(a, b):
    return min(a, b, key=TIMEFRAME_ORDER.index)


def _blank(v):
    return v is None or v is pd.NA or (isinstance(v, float) and pd.isna(v)) or str(v).strip() == ""


def apply_rule(universe: pd.DataFrame, listing: pd.DataFrame) -> pd.DataFrame:
    for name, df in (("universe", universe), ("listing", listing)):
        dups = sorted(df.loc[df["disease_id"].duplicated(), "disease_id"].unique())
        if dups:
            raise ValueError(f"duplicate disease_id in {name}: {dups}")
    lst = listing.set_index("disease_id")
    rows = []
    for _, u in universe.iterrows():
        did = u["disease_id"]
        if not _bool(u["in_scope"], "in_scope", did):
            continue
        end, host = u["endemicity"], u["host_stratum"]
        if _blank(end) or _blank(host):
            raise ValueError(f"in-scope disease {did} has blank endemicity or host_stratum")
        if end not in ENDEMICITY or host not in HOST_STRATA:
            raise ValueError(
                f"unknown endemicity or host_stratum for {did}: {end!r}/{host!r}")
        flags = _flags(u["benchmark_flags"], did)
        crit_i = end in ("endemic", "sporadic")
        crit_iii = _bool(u["on_priority"], "on_priority", did) or bool(flags)
        rule, rec, tfr = "no_change", "no_change", ""
        if end == "exotic" and "woah" in flags:
            rule = "R3"
            rec = ("keep_animal_border_listing_plus_human_immediate"
                   if flags & set(HUMAN_BENCHMARKS) else "keep_animal_border_listing")
        elif host == "wildlife_vector_only" and crit_i and crit_iii:
            rule, rec = "R2", "notifiable_human_plus_wildlife_instrument"
        elif host in ("domestic", "both") and crit_i and crit_iii:
            rule, rec = "R1", "notifiable_both"
            if did in lst.index:
                l = lst.loc[did]
                h = _tf(_bool(l["human_listed"], "human_listed", did), l["human_timeframe"])
                a = _tf(_bool(l["animal_listed"], "animal_listed", did), l["animal_timeframe"])
            else:
                h = a = "none"
            tfr = _stricter(h, a)
        rows.append((did, rec, rule, tfr))
    return pd.DataFrame(rows, columns=OUT_COLS)
