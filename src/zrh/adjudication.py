"""Author-vs-AI agreement on the blind sample, and the adjudicated pilot tables.

Controller rulings: R25 (`element_not_supported` disagrees with both passes), R27 (dimensions 1, 3, 8 and 10 are
blind set units compared by set equality), R52 (ordinal alpha for ratings, D4 timeframe and endemicity), R58
(universe cells blank in both passes are not compared), R60 (entry provenance of the author's entries).
"""
from __future__ import annotations

import pandas as pd

from zrh.quotes import normalise
from zrh.reliability import reliability_summary
from zrh.schema import ELEMENT_NOT_SUPPORTED, NOT_CLASSIFIED, RATINGS, TABLES
from zrh.workbook import (NO_EXCLUSION_REASON, SET_UNIT_DIMENSIONS, TABLE_KEYS, UNIVERSE_COMPARED,
                          blank_universe_cells, compare, long_universe, norm_set_value, set_unit_value,
                          universe_author_value_problems)

ENTRY_PROVENANCE = ("author-attested judgements, tool-entered; entry session had access to AI pass values; "
                    "blinding not verifiable (R60)")
# Full run (plan section 6, R60): blinded only if the release log documents it (zrh.runs.blinding_documented).
FULL_PROVENANCE_BLINDED = ("author entries typed directly into the released workbooks (decision_entry = "
                           "author_direct); the release log shows the blind workbook returned, unchanged since, "
                           "before the disagreements were released: blinded (plan section 6, R60)")
FULL_PROVENANCE_NOT_DOCUMENTED = ("blinding not documented by the release log (plan section 6, R60): reported as "
                                  "author-attested, not as blinded")


def full_entry_provenance(documented: bool) -> str:
    return FULL_PROVENANCE_BLINDED if documented else FULL_PROVENANCE_NOT_DOCUMENTED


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
    if table == "universe" and decision == "":  # `not_classified` (I2): the cell stays blank, no citation needed
        return (row1 if row1 is not None else row2), "not_classified"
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
    if table == "universe":  # R58 cells (blank in both, or in the one pass that has the disease) are not disputed
        both, missing = blank_universe_cells(cmp_, k1, k2)
        cmp_.loc[both | missing, "agree"] = True
    rows1 = {_key(r, key): r for _, r in k1.iterrows()}
    rows2 = {_key(r, key): r for _, r in k2.iterrows()}
    decisions = {_key(r, key): (norm_set_value(r["author_decision"]), str(r["author_note"])) for _, r in dis.iterrows()}
    if table == "universe":  # the author's `not_classified` is a blank cell, as in the passes (long_universe)
        decisions = {k: ("" if d == NOT_CLASSIFIED else d, n) for k, (d, n) in decisions.items()}
    disagree = {_key(r, key) for _, r in cmp_[~cmp_["agree"]].iterrows()}
    if set(decisions) - disagree:
        raise ValueError(f"author decision(s) for {sorted(set(decisions) - disagree)}, which is not a disagreement "
                         "between the passes; the workbook is stale")
    if disagree - set(decisions):
        raise ValueError(f"no author decision for disagreement(s) {sorted(disagree - set(decisions))}")
    counts = {"n": len(disagree), "author_chose_pass1": 0, "author_chose_pass2": 0, "element_not_supported": 0,
              "author_other": 0}
    if table == "universe":
        counts["not_classified"] = 0
    out = []
    for _, c in cmp_.iterrows():
        k = _key(c, key)
        if c["agree"]:
            row = (rows1[k] if k in rows1 else rows2[k]).copy()  # a disease only pass 2 has: its blank cells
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
    for c in rest:  # manual 9.1: the adjudicated universe holds `not_classified` as an empty cell
        if c != "extractor":
            out[c] = out[c].where(out[c].astype(str).str.strip() != NOT_CLASSIFIED, "")
    out.loc[out["adjudication"] == "author", "extractor"] = "author"
    return out[TABLES["universe"] + ["adjudication"]].astype(str)


# ---------------------------------------------------------------- checks on the adjudicated tables (v0.1.1)

def _side_codes(text: str) -> tuple[str | None, dict[str, set[str]]]:
    """One rationale side (manual 13.2): (status, {element: tokens}); status is absent/unlocated or None."""
    t = text.strip()
    if t in ("absent", "unlocated"):
        return t, {}
    codes = {}
    for part in (x.strip() for x in t.split(",") if x.strip()):
        el, _, val = part.rpartition(":")
        if val != "unlocated":  # an unlocated element (2.4 A (i)) has no code
            codes[el] = set(val.split("+"))
    return None, codes


def _fact_codes(facts: pd.DataFrame) -> dict[tuple[str, str, str], dict[str, set[str]]]:
    out: dict = {}
    for _, r in facts.iterrows():
        if r["value"] == ELEMENT_NOT_SUPPORTED or r["element"] == "data_link":
            continue  # not a fact (manual 13.4); the data link is the rationale's link= item (6.8)
        out.setdefault((r["disease_id"], r["side"], str(r["dimension"])), {})[r["element"]] = set(r["value"].split("+"))
    return out


def apply_recheck(ratings: pd.DataFrame, recheck: pd.DataFrame, allow_change: bool = False) -> pd.DataFrame:
    """Apply the author's re-check to adjudicated ratings (R69): the rating is kept, the rationale becomes the
    author's `author_note` and `adjudication` = `author_recheck`.

    Fails closed (ValueError) when a re-check row has no adjudicated rating, repeats a key, has a blank note, or
    states a rating outside the vocabulary. The pilot (default) also refuses a different rating: a changed rating is
    a different decision and is not applied there. A full run (`allow_change`, ruling P2-R7) applies the author's
    rating. Returns a copy.
    """
    out = ratings.copy()
    idx = {(str(r["disease_id"]), str(r["dimension"])): i for i, r in out.iterrows()}
    problems, seen = [], set()
    for _, r in recheck.astype(str).iterrows():
        k = (r["disease_id"], r["dimension"])
        if k in seen:
            problems.append(f"{k}: repeated re-check row")
        seen.add(k)
        if k not in idx:
            problems.append(f"{k}: no adjudicated rating")
        elif r["author_value"].strip() not in RATINGS:
            problems.append(f"{k}: bad rating {r['author_value']!r} (one of: {', '.join(RATINGS)})")
        elif r["author_value"].strip() != str(out.loc[idx[k], "rating"]) and not allow_change:
            problems.append(f"{k}: the re-check changes the rating {out.loc[idx[k], 'rating']!r} to "
                            f"{r['author_value']!r}; not applied")
        elif not r["author_note"].strip():
            problems.append(f"{k}: blank author_note")
    if problems:
        raise ValueError("re-check not applied: " + "; ".join(problems))
    for k in seen:
        row = recheck.astype(str)[(recheck["disease_id"].astype(str) == k[0])
                                  & (recheck["dimension"].astype(str) == k[1])].iloc[0]
        out.loc[idx[k], "rationale"] = row["author_note"].strip()
        out.loc[idx[k], "adjudication"] = "author_recheck"
        if allow_change:
            out.loc[idx[k], "rating"] = row["author_value"].strip()
    return out


def recheck_changes(before: pd.DataFrame, after: pd.DataFrame, key: list[str], field: str,
                    notes: pd.DataFrame) -> list[dict]:
    """Cells the author's re-check changed (plan section 6, "Reported"; ruling P2-R7): key, old_value, new_value
    and the author's note, in table order."""
    old = {tuple(str(r[c]) for c in key): str(r[field]) for _, r in before.iterrows()}
    note = {tuple(str(r[c]) for c in key): str(r["author_note"]).strip() for _, r in notes.iterrows()}
    out = []
    for _, r in after.iterrows():
        k = tuple(str(r[c]) for c in key)
        if k in old and str(r[field]) != old[k]:
            out.append({**dict(zip(key, k)), "old_value": old[k], "new_value": str(r[field]),
                        "author_note": note.get(k, "")})
    return out


def apply_facts_recheck(facts: pd.DataFrame, recheck: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    """Apply the author's re-check of flagged facts rows (full run, ruling P2-R6) to adjudicated facts.

    `element_not_supported`: the row is withdrawn (value element_not_supported, extractor `author`, adjudication
    `author_recheck`; manual 13.4). `keep`: the row stands, and its quote counts as confirmed against the page image
    (manual 12.6; it clears I5, never I3). Returns (facts, OCR confirmations as read_ocr_confirmations gives them,
    counts). ValueError when a re-check row is not an adjudicated facts row. The input is not changed.
    """
    out = facts.copy()
    key = ["disease_id", "side", "dimension", "element"]
    idx = {tuple(str(r[c]) for c in key): i for i, r in out.iterrows()}
    missing = [k for k in (tuple(str(r[c]) for c in key) for _, r in recheck.iterrows()) if k not in idx]
    if missing:
        raise ValueError(f"re-check fact(s) {missing} are not adjudicated facts rows; the workbook is stale")
    conf, withdrawn = [], 0
    for _, r in recheck.iterrows():
        i = idx[tuple(str(r[c]) for c in key)]
        if r["author_value"] == ELEMENT_NOT_SUPPORTED:
            out.loc[i, ["value", "extractor", "adjudication"]] = [ELEMENT_NOT_SUPPORTED, "author", "author_recheck"]
            withdrawn += 1
        else:
            row = out.loc[i]
            conf.append({"source_id": str(row["source_id"]), "pdf_page": str(row["pdf_page"]),
                         "quote": str(row["quote"]), "author_confirmed": "yes"})
    confirmations = pd.DataFrame(conf, columns=["source_id", "pdf_page", "quote", "author_confirmed"])
    return out, confirmations, {"n_facts": len(recheck), "withdrawn": withdrawn, "kept": len(recheck) - withdrawn}


def rating_fact_mismatches(facts: pd.DataFrame, ratings: pd.DataFrame) -> list[dict]:
    """Adjudicated ratings whose rationale does not state the adjudicated facts (final review I7; manual 13.2).

    The first two rationale items are `H=` and `A=`, each `absent`, `unlocated` or the side's facts as
    `element:value` pairs. Kinds: rationale_not_parseable; rationale_code_not_in_facts (a code the adjudicated facts
    do not have: the rating may rest on a rejected value); fact_not_in_rationale (an adjudicated fact the rationale
    omits); status_with_facts (absent or unlocated, yet facts exist); link_not_data_link (dimension 8 `link=`
    differs from the data_link fact, or none_located). Reported, never repaired.
    """
    facts = facts.astype(str)
    codes = _fact_codes(facts)
    link = {r["disease_id"]: r["value"] for _, r in facts[facts["element"] == "data_link"].iterrows()
            if r["value"] != ELEMENT_NOT_SUPPORTED}
    out = []

    def add(r, side, kind, detail):
        out.append({"disease_id": str(r["disease_id"]), "dimension": str(r["dimension"]), "side": side,
                    "kind": kind, "detail": detail, "adjudication": str(r.get("adjudication", ""))})

    for _, r in ratings.astype(str).iterrows():
        items = [x.strip() for x in r["rationale"].split("; ")]
        if len(items) < 2 or not items[0].startswith("H=") or not items[1].startswith("A="):
            add(r, "", "rationale_not_parseable", r["rationale"][:80])
            continue
        for side, text in (("human", items[0][2:]), ("animal", items[1][2:])):
            status, stated = _side_codes(text)
            have = codes.get((r["disease_id"], side, str(r["dimension"])), {})
            if status and have:
                add(r, side, "status_with_facts", f"{status} but facts {sorted(have)}")
                continue
            for el, toks in stated.items():
                extra = toks - have.get(el, set())
                if extra:
                    add(r, side, "rationale_code_not_in_facts", f"{el or '-'}: {sorted(extra)}")
            for el, toks in have.items():
                if status is None and toks - stated.get(el, set()):
                    add(r, side, "fact_not_in_rationale", f"{el or '-'}: {sorted(toks - stated.get(el, set()))}")
        if str(r["dimension"]) == "8":
            stated_link = next((x[5:] for x in items if x.startswith("link=")), None)
            if stated_link is not None and stated_link != link.get(r["disease_id"], "none_located"):
                add(r, "", "link_not_data_link", f"link={stated_link}, fact={link.get(r['disease_id'], 'none')}")
    return out


def _unsafe(q: str) -> str:
    """A quote as the author sheet stores it, without the formula-safety apostrophe (zrh.xlsafe.safe_cell)."""
    q = str(q)
    return q[1:] if q.startswith("'") and q[1:].lstrip(" ").startswith(("=", "+", "-", "@", "\t", "\r")) else q


def ocr_unconfirmed(facts: pd.DataFrame, quote_check: pd.Series, confirmations: pd.DataFrame) -> list[dict]:
    """Adjudicated facts rows quoted from OCR text only (`ok_ocr`) that the author has not confirmed against the page
    image (manual 12.6, R11; final review I5): status `unconfirmed` (no `yes`) or `rejected` (`no`)."""
    conf = {(str(c["source_id"]), str(c["pdf_page"]), normalise(_unsafe(c["quote"]))): c["author_confirmed"]
            for _, c in confirmations.iterrows()}
    out = []
    for i, r in facts.astype(str).iterrows():
        if quote_check.get(i) != "ok_ocr" or r["value"] == ELEMENT_NOT_SUPPORTED:
            continue
        answer = conf.get((r["source_id"], r["pdf_page"], normalise(r["quote"])), "")
        if answer != "yes":
            out.append({"disease_id": r["disease_id"], "side": r["side"], "dimension": r["dimension"],
                        "element": r["element"], "source_id": r["source_id"], "pdf_page": r["pdf_page"],
                        "status": "rejected" if answer == "no" else "unconfirmed"})
    return out


# ---------------------------------------------------------------- universe re-check (Hold C2, ruling P2-R80)

def _stored_universe_value(column: str, value: str) -> str:
    """The cell an author's universe re-check entry becomes: `not_classified` is a blank cell, as in the passes and
    in the author's disagreement entries (long_universe); `none` is a blank `exclusion_reason`."""
    value = value.strip()
    if value == NOT_CLASSIFIED or (column == "exclusion_reason" and value == NO_EXCLUSION_REASON):
        return ""
    return value


def apply_universe_recheck(universe: pd.DataFrame, recheck: pd.DataFrame) -> tuple[pd.DataFrame, list[dict]]:
    """Apply the author's universe re-check: each re-checked cell takes `author_value` (stored form) and its row's
    `adjudication` becomes `author_recheck`. Returns (a copy, the cells it changed as dicts of disease_id, column,
    old_value, new_value, author_note). ValueError if a re-check row names a disease not in the table, a column it
    lacks, an invalid value, or repeats a cell."""
    out = universe.copy().astype(str)
    idx = {d: i for i, d in out["disease_id"].items()}
    problems, seen, changes = [], set(), []
    for _, r in recheck.astype(str).iterrows():
        k = (r["disease_id"], r["column"])
        if k in seen:
            problems.append(f"{k}: repeated re-check row")
        seen.add(k)
        if k[0] not in idx or k[1] not in out.columns:
            problems.append(f"{k}: not a cell of the adjudicated universe")
            continue
        bad = universe_author_value_problems(k[1], r["author_value"].strip())
        if bad or not r["author_value"].strip():
            problems.append(f"{k}: {'; '.join(bad) or 'blank author_value'}")
            continue
        new, old = _stored_universe_value(k[1], r["author_value"]), out.loc[idx[k[0]], k[1]]
        if new != old:
            changes.append({"disease_id": k[0], "column": k[1], "old_value": old, "new_value": new,
                            "author_note": r["author_note"].strip()})
        out.loc[idx[k[0]], k[1]] = new
        out.loc[idx[k[0]], "adjudication"] = "author_recheck"
    if problems:
        raise ValueError("universe re-check not applied: " + "; ".join(problems))
    return out, changes


def universe_scope_problems(universe: pd.DataFrame) -> list[dict]:
    """The final-table gate of the universe after the re-check (P2-R6 pattern): rows whose `in_scope` is not yes or
    no, `no` with a blank or `not_classified` `exclusion_reason`, or `yes` with any `exclusion_reason`."""
    out = []
    for _, r in universe.astype(str).iterrows():
        scope, why = r["in_scope"].strip(), r["exclusion_reason"].strip()
        if scope not in ("yes", "no"):
            issue = f"in_scope {scope!r} is not yes or no"
        elif scope == "no" and why in ("", NOT_CLASSIFIED):
            issue = "in_scope no needs an exclusion_reason"
        elif scope == "yes" and why:
            issue = f"in_scope yes with exclusion_reason {why!r}"
        else:
            continue
        out.append({"disease_id": r["disease_id"], "in_scope": scope, "exclusion_reason": why, "issue": issue})
    return out
