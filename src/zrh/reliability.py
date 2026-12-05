"""Inter-coder reliability statistics and the author's blind-sample draw.

Krippendorff's alpha follows Krippendorff (2011), "Computing Krippendorff's
alpha-reliability", via the coincidence matrix.
"""
from __future__ import annotations

from collections import defaultdict
from itertools import permutations

import pandas as pd

from zrh import SEED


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
