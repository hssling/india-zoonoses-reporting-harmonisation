"""A1 benchmark concordance at list level (analysis plan section 5, A1; R45, R48).

Every list is restricted to the in-scope universe (R45, R48), so India, the EU and the US share one denominator.
List membership comes from the adjudicated universe: India human = IDSP P or L list, India animal = the animal
Schedule; the benchmark lists are the manual 9.1 `benchmark_flags` tokens. Directive 2003/99/EC Annex I (`eu_zoo`) is
reported as its own comparator. Jaccard = |A and B| / |A or B|, Sorensen = 2|A and B| / (|A| + |B|); both lists empty =
undefined (NaN), never 0. No p-value or interval is computed (plan R42).
"""
from __future__ import annotations

import pandas as pd

from zrh.primary import _check_universe

# list name -> (kind, column or flag); "col" = a universe yes/no column, "cols" = any of several, "flag" = a token
LISTS = {
    "india_human": ("cols", ("on_idsp_p", "on_idsp_l")),
    "india_animal": ("cols", ("on_animal_schedule",)),
    "woah": ("flag", "woah"),
    "ihr": ("flag", "ihr"),
    "eu_human": ("flag", "eu_hum"),
    "eu_animal": ("flag", "eu_ah"),
    "eu_zoonoses_directive": ("flag", "eu_zoo"),
    "us_human": ("flag", "us_nndss"),
    "us_animal": ("flag", "us_nlrad"),
}
BENCHMARKS = ("woah", "ihr", "eu_human", "eu_animal", "eu_zoonoses_directive", "us_human", "us_animal")
INDIA_SIDES = ("india_human", "india_animal")
HUMAN_ANIMAL = (("india_human", "india_animal"), ("eu_human", "eu_animal"), ("us_human", "us_animal"))
OVERLAP_COLUMNS = ["comparison", "list_a", "list_b", "n_a", "n_b", "n_both", "n_union", "jaccard", "sorensen"]
CONFORMITY_COLUMNS = ["disease_id", "india_side", "benchmark", "class"]
CLASSES = ("both", "india_only", "benchmark_only", "neither")


def _in_scope(universe: pd.DataFrame) -> pd.DataFrame:
    _check_universe(universe, "exempt")  # the full run's universe checks (DEV-16 host stratum rule)
    return universe[universe["in_scope"] == "yes"]


def _members(ins: pd.DataFrame, name: str) -> set[str]:
    kind, what = LISTS[name]
    if kind == "cols":
        mask = pd.Series(False, index=ins.index)
        for c in what:
            mask |= ins[c] == "yes"
        return set(ins.loc[mask, "disease_id"])
    return {d for d, f in zip(ins["disease_id"], ins["benchmark_flags"]) if what in f.split(";")}


def list_sets(universe: pd.DataFrame) -> dict[str, set[str]]:
    ins = _in_scope(universe)
    return {name: _members(ins, name) for name in LISTS}


def _row(comparison: str, a: str, b: str, sa: set, sb: set) -> dict:
    both, union = len(sa & sb), len(sa | sb)
    return {"comparison": comparison, "list_a": a, "list_b": b, "n_a": len(sa), "n_b": len(sb), "n_both": both,
            "n_union": union, "jaccard": both / union if union else float("nan"),
            "sorensen": 2 * both / (len(sa) + len(sb)) if (len(sa) + len(sb)) else float("nan")}


def overlaps(universe: pd.DataFrame) -> pd.DataFrame:
    s = list_sets(universe)
    rows = [_row("human_vs_animal", a, b, s[a], s[b]) for a, b in HUMAN_ANIMAL]
    rows += [_row("india_vs_benchmark", a, b, s[a], s[b]) for a in INDIA_SIDES for b in BENCHMARKS]
    return pd.DataFrame(rows, columns=OVERLAP_COLUMNS)


def conformity(universe: pd.DataFrame) -> pd.DataFrame:
    """R48 list-level conformity: per in-scope disease x Indian side x benchmark list, `both`, `india_only`,
    `benchmark_only` or `neither`."""
    s = list_sets(universe)
    ids = sorted(_in_scope(universe)["disease_id"])
    rows = []
    for d in ids:
        for side in INDIA_SIDES:
            for b in BENCHMARKS:
                i, k = d in s[side], d in s[b]
                cls = "both" if i and k else "india_only" if i else "benchmark_only" if k else "neither"
                rows.append({"disease_id": d, "india_side": side, "benchmark": b, "class": cls})
    return pd.DataFrame(rows, columns=CONFORMITY_COLUMNS)


def conformity_summary(conf: pd.DataFrame) -> dict:
    """{india_side: {benchmark: {class: n}}} with every class present (0 when absent)."""
    out = {}
    for (side, b), g in conf.groupby(["india_side", "benchmark"], sort=False):
        counts = g["class"].value_counts()
        out.setdefault(side, {})[b] = {c: int(counts.get(c, 0)) for c in CLASSES}
    return out
