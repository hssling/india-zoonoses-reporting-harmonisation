"""Primary analyses P1-P3 (analysis plan section 6): flow and crosswalk, list coverage, dimension heat map.

Pure functions on the adjudicated universe and ratings tables (strings, blank = not yet classified; manual 9.1).
Nothing here computes a p-value or an interval (plan R42).

G1 (manual 5) is applied by the extractors at coding time: "If neither side lists the disease (dimension 1 status
absent on both sides), dimensions 1-9 are `not_applicable`", with rule=G1 in the rationale. So this module does
not recompute it: `check_g1` validates that every disease listed on neither side carries `not_applicable` on
dimensions 1-9 (dimension 10 exempt, R30) and fails closed naming the cell. G2 is "applied in code, not by the
extractors": `apply_g2` does it.
"""
from __future__ import annotations

import pandas as pd

from zrh.schema import (DIMENSIONS, ENDEMICITY, HOST_STRATA, NO_BENCHMARK, NOT_CLASSIFIED, RATINGS, TABLES,
                        check_benchmark_flags)

LIST_COLUMNS = ("on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule")
EXCLUSION_REASONS = ("not_zoonotic", "syndrome_or_slot", "benchmark_only_exotic")
# Reasons a sensitivity variant (zrh.sensitivity.variant_universe, plan section 5) writes; accepted only on a universe
# that carries attrs["variant"], so the adjudicated universe can never hold them.
VARIANT_EXCLUSION_REASONS = ("not_endemic_A5", "merged_S3", "merged_S6", "not_classified")
# DEVIATIONS DEV-16 (author decision, 8 Dec 2026): in the full run an in-scope disease whose host_stratum the
# author reviewed and left `not_classified` (stored blank, manual 9.1) is treated as G2 treats
# `wildlife_vector_only`. "stop" (default; the pilot, plan section 7) refuses it; "exempt" (10_primary --run full)
# accepts it. A non-blank value outside HOST_STRATA is refused in both modes.
HOST_UNCLASSIFIED_MODES = ("stop", "exempt")
CROSSWALK_COLUMNS = ["disease_id", *LIST_COLUMNS, "benchmark_flags", "in_scope", "exclusion_reason"]
CATEGORIES = ("both", "human_only", "animal_only", "neither")
DIMS = tuple(DIMENSIONS)  # 1..10
HEATMAP_CODES = RATINGS   # the five codes, each its own column; not_determinable is never merged


def _blank(v: str) -> bool:
    return str(v).strip() in ("", NOT_CLASSIFIED)


def _unclassified(universe: pd.DataFrame, rows: pd.Series, column: str, allowed: tuple[str, ...]) -> list[str]:
    return [f"{r.disease_id}.{column}={getattr(r, column)!r}" for r in universe[rows].itertuples()
            if getattr(r, column) not in allowed]


def _check_columns(df: pd.DataFrame, kind: str) -> None:
    # `extractor` is required: the adjudicated universe and ratings tables always carry it (manual 13.1, 13.3).
    missing = [c for c in TABLES[kind] if c not in df.columns]
    if missing:
        raise ValueError(f"{kind} table: missing column(s) {missing}")


def _host_mode(mode: str) -> bool:
    if mode not in HOST_UNCLASSIFIED_MODES:
        raise ValueError(f"host_unclassified={mode!r}: one of {', '.join(HOST_UNCLASSIFIED_MODES)}")
    return mode == "exempt"


def _bad_host(rows: pd.DataFrame, exempt: bool) -> list[str]:
    """In-scope rows whose host_stratum is not usable: outside HOST_STRATA, unless `exempt` and blank or
    `not_classified` (DEV-16)."""
    return [f"{r.disease_id}.host_stratum={r.host_stratum!r}" for r in rows.itertuples()
            if r.host_stratum not in HOST_STRATA and not (exempt and _blank(r.host_stratum))]


def _check_universe(universe: pd.DataFrame, host_unclassified: str = "stop") -> None:
    """Refuse a universe that is not fully classified (blank or `not_classified`) or has a bad value. Checked:
    in_scope and the four list columns on every row; exclusion_reason; benchmark_flags on every row (DEV-2: blank
    means not yet classified; schema.check_benchmark_flags); host_stratum on every in-scope row (plan section 7:
    "an in-scope row with a blank or unknown endemicity or host stratum stops the run"; DEV-16: with
    host_unclassified="exempt" a blank or `not_classified` host stratum is accepted)."""
    exempt = _host_mode(host_unclassified)
    _check_columns(universe, "universe")
    allrows = universe.index.to_series().notna()
    bad = _unclassified(universe, allrows, "in_scope", ("yes", "no"))
    if bad:
        raise ValueError(f"not_classified: {len(bad)} row(s) have no in_scope classification, e.g. {bad[:5]}; "
                         "the primary analyses run only on a fully classified universe")
    for col in LIST_COLUMNS:
        bad = _unclassified(universe, allrows, col, ("yes", "no"))
        if bad:
            raise ValueError(f"not_classified: {col} is not yes/no for {bad[:5]}")
    out = universe["in_scope"] == "no"
    reasons = EXCLUSION_REASONS + (VARIANT_EXCLUSION_REASONS if universe.attrs.get("variant") else ())
    bad = [f"{r.disease_id}.exclusion_reason={r.exclusion_reason!r}" for r in universe[out].itertuples()
           if r.exclusion_reason not in reasons]
    bad += [f"{r.disease_id}.exclusion_reason={r.exclusion_reason!r} (in scope: must be empty)"
            for r in universe[~out].itertuples() if r.exclusion_reason != ""]
    if bad:
        raise ValueError(f"exclusion_reason invalid (one of {', '.join(EXCLUSION_REASONS)} when out of scope, "
                         f"empty when in scope): {bad[:5]}")
    for r in universe.itertuples():
        if _blank(r.benchmark_flags):
            raise ValueError(f"not_classified: {r.disease_id}.benchmark_flags={r.benchmark_flags!r}")
        probs = check_benchmark_flags(r.benchmark_flags)
        if probs:
            raise ValueError(f"{r.disease_id}.benchmark_flags: {probs[0]}")
    bad = _unclassified(universe, ~out, "endemicity", ENDEMICITY)  # plan section 7; DEV-16 does not relax it
    if bad:
        raise ValueError(f"endemicity is blank, not_classified or invalid for in-scope {bad[:5]} "
                         f"(one of {', '.join(ENDEMICITY)}); the run stops, never a guess")
    bad = _bad_host(universe[~out], exempt)
    if bad:
        raise ValueError(f"host_stratum is blank, not_classified or invalid for in-scope {bad[:5]} "
                         f"(one of {', '.join(HOST_STRATA)}); the run stops, never a guess")
    if universe["disease_id"].duplicated().any():
        raise ValueError(f"duplicate disease_id: {sorted(universe['disease_id'][universe['disease_id'].duplicated()])}")


def _yes(universe: pd.DataFrame, col: str) -> pd.Series:
    return universe[col] == "yes"


def _human(universe: pd.DataFrame) -> pd.Series:
    return _yes(universe, "on_idsp_p") | _yes(universe, "on_idsp_l")


def _no_indian_list(universe: pd.DataFrame) -> pd.Series:
    return ~(_yes(universe, "on_priority") | _human(universe) | _yes(universe, "on_animal_schedule"))


def flow_counts(universe: pd.DataFrame, host_unclassified: str = "stop") -> dict:
    """P1 flow counts. `benchmark_only` = candidates on no Indian list (priority, IDSP, Schedule) that a benchmark
    lists (benchmark_flags other than `none`); `candidates_other_route` = on no list column and no benchmark."""
    _check_universe(universe, host_unclassified)
    no_ind = _no_indian_list(universe)
    bench = no_ind & (universe["benchmark_flags"] != NO_BENCHMARK)
    # A candidate on no list column and on no benchmark entered by a route with no universe column (e.g. the IDSP
    # ToT zoonotic group, manual 9.2 entry route ii): counted here so the flow reconciles to n_candidates.
    other = no_ind & ~bench
    return {
        "candidates_by_list": {**{c: int(_yes(universe, c).sum()) for c in
                                   ("on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule")},
                               "benchmark_only": int(bench.sum())},
        "candidates_other_route": int(other.sum()),
        "n_candidates": int(universe["disease_id"].nunique()),
        "excluded": {k: int(((universe["in_scope"] == "no") & (universe["exclusion_reason"] == k)).sum())
                     for k in EXCLUSION_REASONS},
        "n_in_scope": int((universe["in_scope"] == "yes").sum()),
    }


def crosswalk(universe: pd.DataFrame, host_unclassified: str = "stop") -> pd.DataFrame:
    """P1 crosswalk: one row per candidate with the list columns, benchmark_flags, in_scope, exclusion_reason."""
    _check_universe(universe, host_unclassified)
    return universe[CROSSWALK_COLUMNS].reset_index(drop=True)


def _block(u: pd.DataFrame) -> dict:
    h, a = _human(u), _yes(u, "on_animal_schedule")
    n = len(u)
    cats = {"both": h & a, "human_only": h & ~a, "animal_only": ~h & a, "neither": ~h & ~a}
    return {"n_in_scope": n, **{k: {"n": int(m.sum()), "share": round(float(m.sum()) / n, 4) if n else None}
                                 for k, m in cats.items()}}


def coverage(universe: pd.DataFrame, host_unclassified: str = "stop") -> dict:
    """P2 over in_scope == yes only. Human side = on_idsp_p or on_idsp_l; animal side = on_animal_schedule. The
    `priority` block is the same split over in-scope diseases with on_priority == yes, its shares taken over that
    subset's own size (`n_in_scope` there is the subset size); an empty subset gives `share: null` (never 0).
    No intervals."""
    _check_universe(universe, host_unclassified)
    ins = universe[universe["in_scope"] == "yes"]
    return {"all": _block(ins), "priority": _block(ins[ins["on_priority"] == "yes"])}


# ---------------------------------------------------------------- ratings

def _is_g1(u: pd.Series) -> bool:
    """Dimension 1 status absent on both sides: listed on neither the IDSP lists nor the Schedule."""
    return u["on_idsp_p"] == "no" and u["on_idsp_l"] == "no" and u["on_animal_schedule"] == "no"


def _dim(r) -> int:
    try:
        d = int(str(r.dimension).strip())
    except ValueError:
        d = None
    if d not in DIMS or str(r.dimension) != str(d):
        raise ValueError(f"ratings: {r.disease_id} has dimension {r.dimension!r}, not an integer 1-10")
    return d


def _rating_of(ratings: pd.DataFrame) -> dict[tuple[str, int], str]:
    _check_columns(ratings, "ratings")
    got, dup = {}, []
    for r in ratings.itertuples():
        key = (r.disease_id, _dim(r))
        if key in got:
            dup.append(key)
        got[key] = r.rating
    if dup:
        raise ValueError(f"ratings: duplicate (disease, dimension) rows {sorted(set(dup))}")
    return got


def check_g1(ratings: pd.DataFrame, universe: pd.DataFrame) -> None:
    """Fail closed if a disease listed on neither side lacks `not_applicable` on dimensions 1-9 (manual 5, G1:
    "dimensions 1-9 are `not_applicable`"; dimension 10 exempt, R30). Names the cell. Never recomputes. Checks in-scope diseases only: out-of-scope rows
    (e.g. benchmark_only_exotic, "counted in the flow diagram ... not audited", manual 9.2) have no ratings."""
    got = _rating_of(ratings)
    for _, u in universe.iterrows():
        if u["in_scope"] not in ("yes", "no"):  # never rely on the caller having validated it (Task 3 N3)
            raise ValueError(f"G1: {u['disease_id']}: in_scope {u['in_scope']!r} is neither yes nor no")
        if u["in_scope"] != "yes" or not _is_g1(u):
            continue
        for dim in range(1, 10):
            r = got.get((u["disease_id"], dim))
            if r is None:
                raise ValueError(f"G1: {u['disease_id']} dimension {dim}: no rating row (must be not_applicable)")
            if r != "not_applicable":
                raise ValueError(f"G1 violated: {u['disease_id']} is listed on neither side, so dimension {dim} "
                                 f"must be not_applicable (manual 5, G1) but is {r!r}")


_D9_MAP = {"conforms": "aligned", "partly": "partly_aligned", "does_not": "not_aligned",
           "undetermined": "not_determinable"}


def _h_conf(rationale: str, disease: str, dim: int, allowed: tuple[str, ...]) -> str:
    """The `H_conf=` token of a rationale ("Rationale items are separated by a semicolon followed by a space",
    manual 13.2). Fail closed, naming the disease and dimension, if it is missing, repeated or not allowed."""
    toks = [i[len("H_conf="):] for i in str(rationale).split("; ") if i.startswith("H_conf=")]
    if len(toks) != 1 or toks[0] not in allowed:
        raise ValueError(f"G2: {disease} dimension {dim}: rationale needs exactly one H_conf= token, one of "
                         f"{', '.join(allowed)}; found {toks or 'none'}")
    return toks[0]


def apply_g2(ratings: pd.DataFrame, universe: pd.DataFrame, host_unclassified: str = "stop") -> pd.DataFrame:
    """Manual G2: "If the universe table classifies the disease `wildlife_vector_only` and the animal side does
    not list it, dimensions 1-8 are set to `not_applicable` in the primary analysis ..., and dimensions 9-10 are
    recomputed from the human side alone with rules D9/D10."

    D9 (6.9, human side alone): conforms = aligned, partly = partly_aligned, does_not = not_aligned (undetermined
    = not_determinable, "any side undetermined"). A disease listed on neither side keeps its G1 dimension 9
    ("G1 still applies first"). D10 (6.10) from the human side alone: skipped = not_applicable ("both sides
    skipped"); undetermined = not_determinable; conforms = aligned; does_not = not_aligned; partly = partly_aligned.
    Reads `H_conf=` exactly as written in the rationale. Returns a copy with `g2_applied` and `g2_reason`; the
    input is unchanged. DEV-16: with host_unclassified="exempt" an in-scope disease with a blank or
    `not_classified` host stratum that the animal side does not list is treated the same way."""
    exempt = _host_mode(host_unclassified)
    _check_columns(universe, "universe")
    got = _rating_of(ratings)  # validates columns, dimensions and duplicates
    ins = universe[universe["in_scope"] == "yes"]
    bad = _bad_host(ins, exempt)
    bad += _unclassified(ins, ins.index.to_series().notna(), "on_animal_schedule", ("yes", "no"))
    if bad:
        raise ValueError(f"G2: host_stratum / on_animal_schedule blank, not_classified or invalid for in-scope "
                         f"{bad[:5]}; G2 is never guessed")
    out = ratings.copy(deep=True)
    out["g2_applied"] = False
    out["g2_reason"] = ""
    d10_map = {**_D9_MAP, "skipped": "not_applicable"}
    for _, u in universe.iterrows():
        if u["on_animal_schedule"] != "no":
            continue
        if u["host_stratum"] == "wildlife_vector_only":
            reason = G2_REASON
        elif exempt and u["in_scope"] == "yes" and _blank(u["host_stratum"]):
            reason = G2_DEV15_REASON
        else:
            continue
        d = u["disease_id"]
        rows = out["disease_id"] == d
        if not rows.any():
            if u["in_scope"] == "yes":
                raise ValueError(f"G2: {d} is an in-scope wildlife_vector_only disease with no ratings rows")
            continue
        dim = out["dimension"].astype(int)
        out.loc[rows, "g2_applied"] = True
        out.loc[rows, "g2_reason"] = reason
        out.loc[rows & dim.between(1, 8), "rating"] = "not_applicable"
        if not _is_g1(u):
            for i in out.index[rows & (dim == 9)]:
                tok = _h_conf(out.at[i, "rationale"], d, 9, tuple(_D9_MAP))
                out.at[i, "rating"] = _D9_MAP[tok]
        for i in out.index[rows & (dim == 10)]:
            tok = _h_conf(out.at[i, "rationale"], d, 10, tuple(d10_map))
            out.at[i, "rating"] = d10_map[tok]
    return out


def heatmap(ratings: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """P3: (disease x dimension 1-10 matrix of rating codes, per-dimension counts of the five codes). Refuses a
    disease without exactly one valid rating on each dimension. `not_determinable` and `not_applicable` are
    their own columns, never merged."""
    got = _rating_of(ratings)
    diseases = sorted(ratings["disease_id"].unique())
    rows = {}
    for d in diseases:
        row = {}
        for dim in DIMS:
            r = got.get((d, dim))
            if r not in HEATMAP_CODES:
                raise ValueError(f"heat map: {d} dimension {dim} has no valid rating (got {r!r})")
            row[dim] = r
        rows[d] = row
    if len(ratings) != len(diseases) * len(DIMS):
        raise ValueError("heat map: duplicate or extra rating rows")
    mat = pd.DataFrame.from_dict(rows, orient="index", columns=list(DIMS))
    mat.index.name = "disease_id"
    counts = pd.DataFrame({c: (mat == c).sum() for c in HEATMAP_CODES})
    counts.index.name = "dimension"
    return mat, counts


G2_REASON = ("host_stratum wildlife_vector_only and not on the animal Schedule (manual 5, G2): dimensions 1-8 "
             "not_applicable, 9-10 from the human side alone")
G2_DEV15_REASON = ("host_stratum not_classified (author: no domestic host established) and not on the animal "
                   "Schedule (DEVIATIONS DEV-16, rule of G2): dimensions 1-8 not_applicable, 9-10 from the human "
                   "side alone")


def g2_table(rated: pd.DataFrame) -> pd.DataFrame:
    """The diseases of an `apply_g2` result with whether G2 was applied (the finding "no sector owns the reservoir",
    manual 10), columns disease_id, g2_applied, reason."""
    flag = rated.groupby("disease_id")["g2_applied"].any()
    why = rated.groupby("disease_id")["g2_reason"].first() if "g2_reason" in rated else None
    return pd.DataFrame({"disease_id": flag.index, "g2_applied": flag.values,
                         "reason": [(why[d] if why is not None else G2_REASON) if v else ""
                                    for d, v in flag.items()]})
