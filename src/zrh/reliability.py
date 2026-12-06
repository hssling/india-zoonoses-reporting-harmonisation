"""Inter-coder reliability statistics and the author's blind-sample draw.

Krippendorff's alpha follows Krippendorff (2011), "Computing Krippendorff's
alpha-reliability", via the coincidence matrix.
"""
from __future__ import annotations

import math
from collections import defaultdict
from itertools import permutations

import pandas as pd

from zrh import SEED

# Ordinal scales (ruling R52): ratings; dimension-4 timeframe facts in the R4 order; universe endemicity (R51).
# Every other code is nominal.
RATING_ORDER = ["not_aligned", "partly_aligned", "aligned"]
TIMEFRAME_ORDER = ["immediate", "24h", "weekly", "longer_than_weekly", "none"]
ENDEMICITY_ORDER = ["exotic", "sporadic", "endemic"]


def krippendorff_alpha(
    units: list[list[str | None]],
    level: str = "nominal",
    order: list[str] | None = None,
) -> float:
    """Krippendorff's alpha for nominal or ordinal data.

    units[i] holds the values the coders gave unit i (None = missing). Units
    with fewer than two non-missing values are not pairable and are ignored.
    Returns NaN when expected disagreement is zero (all pairable values
    identical), where alpha is undefined.
    """
    if level not in ("nominal", "ordinal"):
        raise ValueError(f"unknown level: {level!r}")
    if level == "ordinal":
        if not order:
            raise ValueError("ordinal level requires an `order` rank list")
        if len(set(order)) != len(order):
            raise ValueError("`order` contains duplicates")

    o: dict[tuple[str, str], float] = defaultdict(float)
    for unit in units:
        vals = [v for v in unit if v is not None]
        m = len(vals)
        if m < 2:
            continue
        for i, j in permutations(range(m), 2):
            o[(vals[i], vals[j])] += 1.0 / (m - 1)

    cats = sorted({c for pair in o for c in pair})
    if level == "ordinal":
        missing = [c for c in cats if c not in order]
        if missing:
            raise ValueError(f"values not in `order`: {missing}")
        cats = [c for c in order if c in cats]

    n_c = {c: sum(o.get((c, k), 0.0) for k in cats) for c in cats}
    n = sum(n_c.values())
    if n <= 1:
        return float("nan")

    def d2(c: str, k: str) -> float:
        if c == k:
            return 0.0
        if level == "nominal":
            return 1.0
        i, j = sorted((cats.index(c), cats.index(k)))
        between = sum(n_c[cats[g]] for g in range(i, j + 1))
        return (between - (n_c[cats[i]] + n_c[cats[j]]) / 2.0) ** 2

    num = sum(v * d2(c, k) for (c, k), v in o.items())
    den = sum(n_c[c] * n_c[k] * d2(c, k) for c in cats for k in cats)
    if den == 0:
        return float("nan")
    return 1.0 - (n - 1.0) * num / den


def percent_agreement(a: list[str], b: list[str]) -> float:
    """Share of positions at which two equal-length label lists agree."""
    if len(a) != len(b):
        raise ValueError("lists must be the same length")
    if not a:
        raise ValueError("lists must not be empty")
    return sum(x == y for x, y in zip(a, b)) / len(a)


def blind_sample(
    cells: pd.DataFrame,
    strata: list[str],
    frac: float = 0.2,
    seed: int = SEED,
) -> pd.DataFrame:
    """Stratified random sample: round(frac * size) rows per stratum, min 1.

    Deterministic for a given seed and input order.
    """
    parts = []
    for i, (_, grp) in enumerate(cells.groupby(strata, sort=True)):
        k = min(len(grp), max(1, int(frac * len(grp) + 0.5)))
        parts.append(grp.sample(n=k, random_state=seed + i))
    return pd.concat(parts).sort_index()


def _num(x: float):
    return None if isinstance(x, float) and math.isnan(x) else x


def _ordinal(rel: dict, units: list, mask: list, order: list, suffix: str) -> None:
    both = [u for u, m in zip(units, mask) if m and u[0] in order and u[1] in order]
    rel[f"n_cells_ordinal{suffix}"] = len(both)
    rel[f"alpha_ordinal{suffix}"] = _num(krippendorff_alpha(both, "ordinal", order)) if both else None


def reliability_summary(table: str, a: list[str], b: list[str], frame: pd.DataFrame,
                        n_both_blank: int | None = None, n_missing_key: int | None = None) -> dict:
    """Agreement of two coders on the same cells: n_cells, percent agreement, nominal alpha, and the ordinal alpha
    ruling R52 assigns to the table.

    a and b are the two coders' normalised values, aligned with the rows of `frame` (which supplies `dimension`
    for facts, `column` for universe). A blank value is missing for alpha. Ordinal alpha uses only the cells where
    both values are on the scale: ratings (RATING_ORDER), dimension-4 facts (TIMEFRAME_ORDER), universe endemicity
    (ENDEMICITY_ORDER). Alpha that is undefined (no variation) is reported as None. `n_both_blank` and
    `n_missing_key` (universe cells left out of the comparison, R58 and freeze bundle item 8) are reported when given.
    """
    units = [[x or None, y or None] for x, y in zip(a, b)]
    rel = {"n_cells": len(units),
           "percent_agreement": percent_agreement(a, b) if units else None,
           "alpha_nominal": _num(krippendorff_alpha(units, "nominal")) if units else None}
    if n_both_blank is not None:
        rel["n_both_blank"] = n_both_blank
    if n_missing_key is not None:
        rel["n_missing_key"] = n_missing_key
    if table == "ratings":
        _ordinal(rel, units, [True] * len(units), RATING_ORDER, "")
    elif table == "facts":
        dim4 = list(pd.to_numeric(frame["dimension"], errors="coerce") == 4)
        _ordinal(rel, units, dim4, TIMEFRAME_ORDER, "_timeframe")
    elif table == "universe":
        _ordinal(rel, units, list(frame["column"] == "endemicity"), ENDEMICITY_ORDER, "_endemicity")
    return rel
