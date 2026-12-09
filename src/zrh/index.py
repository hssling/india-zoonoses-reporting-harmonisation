"""A4 harmonisation index per disease and sensitivities S4 and S5 (analysis plan section 5: A4, S4, S5, R41, R46,
R50, R54). Pure functions on the adjudicated universe and ratings tables. No p-value or interval is computed
(plan section 9): the Dirichlet draws describe sensitivity to weights, not sampling error.

Scores: aligned 1, partly_aligned 0.5, not_aligned 0. Primary: G2 applied (zrh.primary.apply_g2), `not_determinable`
excluded, `not_applicable` carries no score. The index is the weighted mean over the disease's scored dimensions
(weights renormalised over the scored dimensions). S4 scores `not_determinable` 0. S5 uses the extractors' own
ratings, without G2.

Implementation choice: ranks are 1 = most harmonised (highest index), ties share the lowest rank (method "min").
Implementation choice: the D10-only WOAH and IHR lists are derived from the universe `benchmark_flags` (`woah`,
`ihr`), which manual 6.10 defines as the animal-side and human-side obligation applicability, among diseases listed
on no Indian side (on_idsp_p, on_idsp_l, on_animal_schedule all `no`) that have a scored dimension (only D10 can
be). A disease flagged both appears in both lists.
Implementation choice: "bottom quintile" compares index <= 20th percentile + 1e-12 so that floating-point noise
cannot split mathematically equal indices at the boundary (the plan: inclusive).
Implementation choice: the P3 counts under S4 merge the `not_determinable` column into `not_aligned` (the cell is
scored 0); under S5 the counts are those of the ratings without G2.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from zrh.primary import DIMS, apply_g2, check_g1, heatmap, _check_columns

LABEL = "advanced (pre-specified)"
SCORE = {"aligned": 1.0, "partly_aligned": 0.5, "not_aligned": 0.0}
ROC_ORDER = (1, 9, 4, 7, 6, 5, 3, 8, 2, 10)
N_DRAWS = 10000
SEED = 20261206
TOL = 1e-12


def roc_weights() -> dict[int, float]:
    """Exact rank-order-centroid weights w_k = (1/10) sum_{j=k..10} 1/j, k = position in ROC_ORDER."""
    n = len(ROC_ORDER)
    return {dim: sum(1.0 / j for j in range(k, n + 1)) / n for k, dim in enumerate(ROC_ORDER, start=1)}


def roc_vector() -> np.ndarray:
    w = roc_weights()
    return np.array([[w[d] for d in DIMS]])


def dirichlet_weights(n: int = N_DRAWS, seed: int = SEED) -> np.ndarray:
    return np.random.default_rng(seed).dirichlet(np.ones(len(DIMS)), size=n)


def prepare_ratings(universe: pd.DataFrame, ratings: pd.DataFrame, host_unclassified: str = "exempt"):
    """(primary ratings with G2, extractors' own ratings without G2), both limited to in-scope diseases as in
    10_primary.compute (out-of-scope ratings dropped; unknown or missing diseases fail closed)."""
    _check_columns(universe, "universe")
    _check_columns(ratings, "ratings")
    in_scope = set(universe.loc[universe["in_scope"] == "yes", "disease_id"])
    have = set(ratings["disease_id"])
    if have - set(universe["disease_id"]):
        raise ValueError(f"ratings for disease(s) not in the universe: {sorted(have - set(universe['disease_id']))}")
    if in_scope - have:
        raise ValueError(f"in-scope disease(s) with no ratings rows: {sorted(in_scope - have)}")
    raw = ratings[ratings["disease_id"].isin(in_scope)].reset_index(drop=True)
    check_g1(raw, universe)
    return apply_g2(raw, universe, host_unclassified), raw


def score_matrix(rated: pd.DataFrame, nd_as_zero: bool = False) -> pd.DataFrame:
    """Disease x dimension matrix of scores; NaN = no score (not_applicable, and not_determinable unless S4)."""
    m = {**SCORE, **({"not_determinable": 0.0} if nd_as_zero else {})}
    mat, _ = heatmap(rated)
    return mat.apply(lambda col: col.map(m)).astype(float)


def index_from_scores(scores: pd.DataFrame, weights: np.ndarray | None = None) -> pd.Series:
    """Weighted mean over scored dimensions. weights: None = equal; shape (1,10) one scheme -> Series;
    shape (n,10) -> DataFrame is not returned here (see bottom_quintile_share)."""
    s = scores.reindex(columns=list(DIMS)).to_numpy(float)
    ok = ~np.isnan(s)
    w = np.ones((1, len(DIMS))) if weights is None else np.asarray(weights, float)
    num = (np.where(ok, s, 0.0) * w[0]).sum(1)
    den = (ok * w[0]).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        out = np.where(den > 0, num / den, np.nan)
    return pd.Series(out, index=scores.index)


def bottom_quintile_share(scores: pd.DataFrame, draws: np.ndarray) -> pd.Series:
    """Share of weight draws in which each disease's index is <= that draw's 20th percentile (numpy linear
    interpolation, inclusive) over all the diseases in `scores` (the ranked set)."""
    s = scores.reindex(columns=list(DIMS)).to_numpy(float)
    ok = ~np.isnan(s)
    s0 = np.where(ok, s, 0.0)
    num = draws @ s0.T            # (draws, diseases)
    den = draws @ ok.T.astype(float)
    idx = num / den
    thr = np.percentile(idx, 20, axis=1, method="linear")[:, None]
    return pd.Series((idx <= thr + TOL).mean(0), index=scores.index)


def _listed_india(u: pd.DataFrame) -> pd.Series:
    return (u["on_idsp_p"] == "yes") | (u["on_idsp_l"] == "yes") | (u["on_animal_schedule"] == "yes")


def _has_flag(flags: str, f: str) -> bool:
    return f in str(flags).split(";")


def a4_tables(universe: pd.DataFrame, rated: pd.DataFrame, nd_as_zero: bool = False,
              draws: np.ndarray | None = None) -> dict:
    """The A4 index table and the excluded lists for one set of ratings."""
    ins = universe[universe["in_scope"] == "yes"].set_index("disease_id")
    sc = score_matrix(rated, nd_as_zero)
    sc = sc.loc[sc.index.isin(ins.index)]
    n_sc = sc.notna().sum(1)
    listed = _listed_india(ins).reindex(sc.index)
    ranked = sc[listed & (n_sc > 0)]
    d = dirichlet_weights() if draws is None else draws
    tab = pd.DataFrame({
        "disease_id": ranked.index,
        "n_scored": n_sc[ranked.index].to_numpy(),
        "index_equal": index_from_scores(ranked).to_numpy(),
        "index_roc": index_from_scores(ranked, roc_vector()).to_numpy(),
    })
    tab["rank_equal"] = tab["index_equal"].rank(ascending=False, method="min").astype(int)
    tab["rank_roc"] = tab["index_roc"].rank(ascending=False, method="min").astype(int)
    tab["bottom_quintile_share"] = bottom_quintile_share(ranked, d).to_numpy()
    tab = tab.sort_values(["rank_equal", "disease_id"]).reset_index(drop=True)
    none = sorted(sc.index[n_sc == 0])
    nowhere = sc[(~listed) & (n_sc > 0)].index
    flags = ins["benchmark_flags"]
    return {
        "index": tab,
        "excluded": {
            "no_scored_dimension": none,
            "d10_only_woah": sorted(d_ for d_ in nowhere if _has_flag(flags[d_], "woah")),
            "d10_only_ihr": sorted(d_ for d_ in nowhere if _has_flag(flags[d_], "ihr")),
            "d10_only_other": sorted(d_ for d_ in nowhere
                                     if not (_has_flag(flags[d_], "woah") or _has_flag(flags[d_], "ihr"))),
        },
    }


def s4_counts(counts: pd.DataFrame) -> pd.DataFrame:
    """P3 counts with `not_determinable` scored not_aligned (S4): the column is merged into `not_aligned`."""
    out = counts.copy()
    out["not_aligned"] = out["not_aligned"] + out["not_determinable"]
    out["not_determinable"] = 0
    return out


def diff_tables(primary: pd.DataFrame, alt: pd.DataFrame) -> pd.DataFrame:
    """Per-disease change (alternative minus primary) in the A4 index and ranks, over the union of diseases;
    NaN where a disease is ranked in only one analysis."""
    p = primary.set_index("disease_id")
    a = alt.set_index("disease_id")
    ids = sorted(set(p.index) | set(a.index))
    out = pd.DataFrame(index=pd.Index(ids, name="disease_id"))
    for c in ("n_scored", "index_equal", "index_roc", "rank_equal", "rank_roc", "bottom_quintile_share"):
        out[f"{c}_primary"] = p[c].reindex(ids)
        out[f"{c}_alt"] = a[c].reindex(ids)
        out[f"{c}_change"] = out[f"{c}_alt"] - out[f"{c}_primary"]
    return out.reset_index()


def counts_diff(primary: pd.DataFrame, alt: pd.DataFrame) -> pd.DataFrame:
    """P3 count table, alternative minus primary."""
    return (alt - primary).astype(int)


def s5_rated(universe: pd.DataFrame, ratings: pd.DataFrame, host_unclassified: str = "exempt") -> pd.DataFrame:
    """The S5-rated table (extractors' own ratings, no G2; in-scope diseases) for the controller's Table 1."""
    return prepare_ratings(universe, ratings, host_unclassified)[1]
