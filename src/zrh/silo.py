"""A2 structural silo analysis (analysis plan section 5, A2; R42, R43, R45, R47, R49, R54, R56).

Method of study 04 `silo` (commit 4019250, src/10_network_analyses.py): instrument nodes, edge weight = Jaccard
index of the instruments' in-scope disease sets, weighted modularity Q of the sector partition, permutation null
over the sector labels. Study 04 used networkx `modularity(G, partition, weight="weight")` with resolution 1:

    Q = sum over communities c of [ L_c / m  -  (K_c / (2 m))^2 ]

with m = total edge weight, L_c = total weight of edges inside c (each edge once), K_c = sum of weighted degrees
of the nodes in c. Zero-weight pairs carry no edge (study 04 added edges only for j > 0), which is equivalent.

The null (R49) is an exact enumeration of all distinct label vectors from permuting the observed sector labels over
the nodes, each counted once, the observed included; share = k/n, k = number with Q >= Q_obs. With 1,000 or more
distinct labellings: 10,000 random permutations (default_rng(20261206)), null mean, 2.5-97.5% range, share
(k+1)/(n+1). The US has two nodes and reports the NNDSS-NLRAD Jaccard index, not Q (R49: Q is the constant -0.5).
Every share is a "structural permutation share, not a sampling inference" (R42). No p-values or intervals.

Implementation choice: Q is NaN when the network has no edge (m = 0); NaN never counts as >= Q_obs.
Implementation choice: Q ties are compared with a 1e-12 tolerance so floating-point noise does not split ties.
"""
from __future__ import annotations

import itertools
import math

import numpy as np
import pandas as pd

from zrh.benchmarks import _in_scope, _members, LISTS

SEED = 20261206
LABEL = "structural permutation share, not a sampling inference"
ADV_LABEL = "advanced (pre-specified)"
PLAN_SECTION = "5 A2"
TOL = 1e-12
EXACT_LIMIT = 1000

# system -> ordered (node name, LISTS key, sector)
SYSTEMS = {
    "india": [("idsp_p", ("cols", ("on_idsp_p",)), "human"), ("idsp_l", ("cols", ("on_idsp_l",)), "human"),
              ("animal_schedule", ("cols", ("on_animal_schedule",)), "animal")],
    "eu": [("eu_human", "eu_human", "human"), ("eu_zoonoses_directive", "eu_zoonoses_directive", "animal"),
           ("eu_animal", "eu_animal", "animal")],
}
NEAR_UNINFORMATIVE = ("With {n} nodes ({k} distinct labellings) the result is near-uninformative [R49, R56]; "
                      "it is a statement about structure, not sampling.")


def jaccard(a: set, b: set) -> float:
    u = len(a | b)
    return len(a & b) / u if u else float("nan")


def modularity(weights: dict, partition: list[set]) -> float:
    """Weighted modularity of `partition` on an undirected graph given as {(u, v): weight}; see module docstring."""
    m = sum(weights.values())
    if m <= 0:
        return float("nan")
    deg: dict = {}
    for (u, v), w in weights.items():
        deg[u] = deg.get(u, 0.0) + w
        deg[v] = deg.get(v, 0.0) + w
    q = 0.0
    for c in partition:
        l_c = sum(w for (u, v), w in weights.items() if u in c and v in c)
        k_c = sum(deg.get(n, 0.0) for n in c)
        q += l_c / m - (k_c / (2 * m)) ** 2
    return q


def _partition(nodes, labels) -> list[set]:
    return [{n for n, l in zip(nodes, labels) if l == k} for k in dict.fromkeys(labels)]


def distinct_labellings(labels) -> list[tuple]:
    return sorted(set(itertools.permutations(labels)))


def null_enumeration(weights, nodes, sectors, threshold: int = EXACT_LIMIT, n_perm: int = 10000) -> dict:
    nodes, sectors = list(nodes), list(sectors)
    q_obs = modularity(weights, _partition(nodes, sectors))
    n_lab = _count_distinct(sectors)
    out = {"q_obs": q_obs, "n_labellings": n_lab}
    if n_lab < threshold:
        vals = [modularity(weights, _partition(nodes, lab)) for lab in distinct_labellings(sectors)]
        k = sum(1 for v in vals if v >= q_obs - TOL)
        out.update(method="exact_enumeration", null_values=vals, k=k, share=k / len(vals))
    else:
        rng = np.random.default_rng(SEED)
        arr = np.array(sectors)
        vals = np.array([modularity(weights, _partition(nodes, list(rng.permutation(arr)))) for _ in range(n_perm)])
        k = int(np.sum(vals >= q_obs - TOL))
        out.update(method="random_permutation", n_perm=n_perm, k=k, share=(k + 1) / (n_perm + 1),
                   null_mean=float(np.nanmean(vals)),
                   **{"null_range_2.5_97.5": [float(np.nanquantile(vals, .025)), float(np.nanquantile(vals, .975))]})
    return out


def _count_distinct(labels) -> int:
    n = math.factorial(len(labels))
    for c in pd.Series(labels).value_counts():
        n //= math.factorial(c)
    return n


def _sets(universe: pd.DataFrame, system: str) -> tuple[list, list, dict]:
    ins = _in_scope(universe)
    nodes, sectors, sets = [], [], {}
    for name, spec, sector in SYSTEMS[system]:
        if isinstance(spec, tuple):
            LISTS["_tmp"] = spec
            try:
                sets[name] = _members(ins, "_tmp")
            finally:
                del LISTS["_tmp"]
        else:
            sets[name] = _members(ins, spec)
        nodes.append(name)
        sectors.append(sector)
    return nodes, sectors, sets


def silo_system(universe: pd.DataFrame, system: str) -> dict:
    nodes, sectors, sets = _sets(universe, system)
    edges = [{"a": a, "b": b, "jaccard": jaccard(sets[a], sets[b])} for a, b in itertools.combinations(nodes, 2)]
    weights = {(e["a"], e["b"]): e["jaccard"] for e in edges if e["jaccard"] > 0}
    res = null_enumeration(weights, nodes, sectors)
    n_lab = res["n_labellings"]
    return {"nodes": nodes, "sectors": sectors, "n_in_scope_diseases": {n: len(sets[n]) for n in nodes},
            "edges": edges, **res, "label": LABEL, "plan_section": PLAN_SECTION,
            "notes": NEAR_UNINFORMATIVE.format(n=len(nodes), k=n_lab)}


def silo_all(universe: pd.DataFrame) -> dict:
    systems = {s: silo_system(universe, s) for s in SYSTEMS}
    ins = _in_scope(universe)
    nndss, nlrad = _members(ins, "us_human"), _members(ins, "us_animal")
    systems["us"] = {"nodes": ["us_nndss", "us_nlrad"], "n_in_scope_diseases": {"us_nndss": len(nndss),
                     "us_nlrad": len(nlrad)}, "nndss_nlrad_jaccard": jaccard(nndss, nlrad),
                     "edges": [{"a": "us_nndss", "b": "us_nlrad", "jaccard": jaccard(nndss, nlrad)}],
                     "label": "Jaccard index of two lists; Q is the constant -0.5 with two nodes and is not reported [R49]",
                     "plan_section": PLAN_SECTION, "notes": "No Q and no null for the US (R49)."}
    return {"label": ADV_LABEL, "plan_section": "5 A2 (R42, R43, R47, R49, R54, R56)",
            "null_label": LABEL, "systems": systems}
