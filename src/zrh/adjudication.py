"""Author-vs-AI agreement on the blind sample, and the adjudicated pilot tables.

Controller rulings: R25 (`element_not_supported` disagrees with both passes), R27 (dimensions 1, 3, 8 and 10 are
blind set units compared by set equality), R52 (ordinal alpha for ratings, D4 timeframe and endemicity), R58
(universe cells blank in both passes are not compared), R60 (entry provenance of the author's entries).
"""
from __future__ import annotations

import pandas as pd

from zrh.reliability import reliability_summary
from zrh.schema import ELEMENT_NOT_SUPPORTED, TABLES
from zrh.workbook import (SET_UNIT_DIMENSIONS, TABLE_KEYS, UNIVERSE_COMPARED, compare, long_universe,
                          norm_set_value, set_unit_value)

ENTRY_PROVENANCE = ("author-attested judgements, tool-entered; entry session had access to AI pass values; "
                    "blinding not verifiable (R60)")


def _keyed(df: pd.DataFrame, table: str) -> pd.DataFrame:
    """A pass in the format it is compared in (universe: long, R51), every cell as a string."""
    df = long_universe(df) if table == "universe" else df
    return df.astype(str)


def _key(r, key: list[str]) -> tuple[str, ...]:
    return tuple(str(r[c]) for c in key)


def _pass_values(blind: pd.DataFrame, df: pd.DataFrame, table: str, name: str) -> list[str]:
    """The pass's normalised value for every blind unit (facts set units: the canonical set of its rows, R27)."""
    key, field = TABLE_KEYS[table]
    df = _keyed(df, table)
    by_key = {_key(r, key): r[field] for _, r in df.iterrows()}
    values, missing = [], []
    for _, r in blind.iterrows():
        if table == "facts" and r["element"] == "" and int(r["dimension"]) in SET_UNIT_DIMENSIONS:
            g = df[(df["disease_id"] == r["disease_id"]) & (df["side"] == r["side"])
                   & (df["dimension"] == str(r["dimension"]))]
            v = set_unit_value(zip(g["element"], g[field])) if len(g) else ""
        else:
            v = by_key.get(_key(r, key), "")
        if v == "":  # blind units are agreed, non-blank cells (R58): a miss means the workbook is stale
            missing.append(_key(r, key))
        values.append(norm_set_value(v))
    if missing:
        raise ValueError(f"blind unit(s) {missing} have no value in {name}; the workbook is stale")
    return values


def author_agreement(blind: pd.DataFrame, p1: pd.DataFrame, p2: pd.DataFrame, table: str) -> dict:
    """Author versus each pass on the blind sample, with the same statistics and level rules as the pass compare.

    Pass values can never be `element_not_supported` (validate_table allows it only with extractor `author`), so an
    author entry of `element_not_supported` disagrees with both passes (R25); on an ordinal scale it is not a
    scale value and, as in the pass compare, that unit is left out of the ordinal alpha only.
    """
    key = TABLE_KEYS[table][0]
    author = [norm_set_value(v) for v in blind["author_value"]]
    ai = {name: _pass_values(blind, df, table, name) for name, df in (("pass1", p1), ("pass2", p2))}
    out = {"n_units": len(blind), "n_element_not_supported": sum(a == ELEMENT_NOT_SUPPORTED for a in author)}
    for name, values in ai.items():
        out[f"author_vs_{name}"] = reliability_summary(table, author, values, blind)
    out["disagreeing_units"] = [
        {**{c: str(r[c]) for c in key}, "author": a, "pass1": v1, "pass2": v2}
        for (_, r), a, v1, v2 in zip(blind.iterrows(), author, ai["pass1"], ai["pass2"]) if a != v1 or a != v2]
    return out


def _resolve(decision: str, note: str, row1, row2, field: str, table: str):
    """(row the adjudicated row is built from, the decision count it adds to) for one disagreement."""
    if decision == ELEMENT_NOT_SUPPORTED:
        # keep the citation of the rejected value (pass 1's if it has one) so the withheld text stays traceable
        base = row1 if row1 is not None and row1[field] != "" else row2
        return base, "element_not_supported"
    for row, name in ((row1, "pass1"), (row2, "pass2")):
        if row is not None and norm_set_value(row[field]) == decision:
            return row, f"author_chose_{name}"
    if table == "ratings":  # a rating needs no citation; the author's note is its rationale
        base = (row1 if row1 is not None else row2).copy()
        base["rationale"] = note
        return base, "author_other"
    raise ValueError(f"author decision {decision!r} matches neither pass, so it has no verified citation; "
                     "return the row to the author")


def adjudicate(p1: pd.DataFrame, p2: pd.DataFrame, dis: pd.DataFrame, table: str) -> tuple[pd.DataFrame, dict]:
    """The adjudicated pilot table and counts of what the author chose.

    Agreed cells keep pass 1's row unchanged (`adjudication` = `agreed`); every disagreement takes the author's
    decision (`adjudication` = `author`, extractor `author` where the table has one), with the citation or
    rationale of the pass whose value the author chose. `element_not_supported` stays in the row as the value
    (manual 13.4). Fails closed if a disagreement has no decision or a decision is for a cell that is not a
    disagreement (stale workbook). Universe is adjudicated per cell and returned in its wide layout.
    """
    key, field = TABLE_KEYS[table]
    k1, k2 = _keyed(p1, table), _keyed(p2, table)
    cmp_ = compare(k1, k2, key, field)
    rows1 = {_key(r, key): r for _, r in k1.iterrows()}
    rows2 = {_key(r, key): r for _, r in k2.iterrows()}
    decisions = {_key(r, key): (norm_set_value(r["author_decision"]), str(r["author_note"])) for _, r in dis.iterrows()}
    disagree = {_key(r, key) for _, r in cmp_[~cmp_["agree"]].iterrows()}
    if set(decisions) - disagree:
        raise ValueError(f"author decision(s) for {sorted(set(decisions) - disagree)}, which is not a disagreement "
                         "between the passes; the workbook is stale")
    if disagree - set(decisions):
        raise ValueError(f"no author decision for disagreement(s) {sorted(disagree - set(decisions))}")
    counts = {"n": len(disagree), "author_chose_pass1": 0, "author_chose_pass2": 0, "element_not_supported": 0,
              "author_other": 0}
    out = []
    for _, c in cmp_.iterrows():
        k = _key(c, key)
        if c["agree"]:
            row = rows1[k].copy()
            row["adjudication"] = "agreed"
        else:
            decision, note = decisions[k]
            base, chose = _resolve(decision, note, rows1.get(k), rows2.get(k), field, table)
            counts[chose] += 1
            row = base.copy()
            row[field] = decision
            if "extractor" in row.index:
                row["extractor"] = "author"
            row["adjudication"] = "author"
        out.append(row)
    adj = pd.DataFrame(out).reset_index(drop=True)
    if table == "universe":
        adj = _wide_universe(adj, p1, p2)
    return adj, counts


def _wide_universe(adj: pd.DataFrame, p1: pd.DataFrame, p2: pd.DataFrame) -> pd.DataFrame:
    """Long adjudicated universe cells back to the universe layout; columns that are not compared (R51) are pass 1's
    (pass 2's for a disease only pass 2 has). `extractor` is `author` on a disease row with any author-decided cell,
    as on author-decided facts and ratings rows; otherwise it is the pass the row came from."""
    wide = adj.pivot(index="disease_id", columns="column", values="value")[UNIVERSE_COMPARED]
    flag = adj.groupby("disease_id")["adjudication"].agg(lambda s: "author" if (s == "author").any() else "agreed")
    rest = [c for c in TABLES["universe"] if c not in UNIVERSE_COMPARED and c != "disease_id"]
    other = pd.concat([p1, p2[~p2["disease_id"].isin(p1["disease_id"])]]).set_index("disease_id")[rest]
    out = wide.join(other).join(flag.rename("adjudication")).fillna("").reset_index()
    out.loc[out["adjudication"] == "author", "extractor"] = "author"
    return out[TABLES["universe"] + ["adjudication"]].astype(str)
