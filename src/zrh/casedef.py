"""A3: case-definition element coding for the priority zoonoses (analysis plan section 5 A3; R44, R53, R57).

Element level (manual 7.1): for each disease and each of the five case-definition elements of dimensions 5-7
(`tier`; `clinical`, `epi_link`; `specimen`, `test`) the human and animal token sets are compared and scored
1 (identical), 0.5 (share a token, not identical), 0 (no shared token, or exactly one side `none`); both `none` is
excluded from the dimension mean. A fact adjudicated `element_not_supported` counts as no fact (manual 13.4).
The scores here are the raw 7.1 comparison: G2/G4 (applied to the ratings) are NOT applied to the element table.

TF-IDF (exploratory, secondary): numpy equivalent of scikit-learn's TfidfVectorizer defaults except the token
pattern and the pre-normalisation (R44, R53): text = `zrh.quotes.normalise` (which lowercases), tokens
`[a-z0-9]{2,}`, unigrams, no stop words, no stemming, tf = raw count, idf = ln((1+n)/(1+df)) + 1, l2 norm.
No p-value or interval is computed (plan section 9).

Implementation choice: the page of a fact is read from pNNN.txt; pNNN.ocr.txt only where pNNN.txt is missing or
empty, or where no quote of the facts citing that page matches the native text but one matches the OCR text.
Implementation choice: within a dimension, pages are ordered by (source_id, pdf_page); a page already taken for an
earlier dimension is not repeated (R57). Implementation choice: a side whose cited pages have no text on disk has
an empty document (counted in `n_missing_pages`) and is "not computable".
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

from zrh.quotes import normalise
from zrh.schema import ELEMENT_NOT_SUPPORTED

ELEMENTS = ((5, "tier"), (6, "clinical"), (6, "epi_link"), (7, "specimen"), (7, "test"))
ELEMENT_COLUMNS = ["disease_id", "dimension", "element", "human_value", "animal_value", "score"]
NOT_COMPUTABLE = "not computable"
TFIDF_COLUMNS = ["disease_id", "n_pages_human", "n_pages_animal", "n_missing_pages_human", "n_missing_pages_animal",
                 "cosine"]
RATING_COLUMNS = ["disease_id", "dimension", "rating_adjudicated", "rating_after_g2", "g2_applied",
                  "rating_from_elements", "consistent_with_elements"]
NONE = "none"


def _toks(v: str) -> frozenset:
    v = str(v).strip()
    return frozenset() if v in ("", NONE) else frozenset(v.split("+"))


def score_element(h: str, a: str) -> float | None:
    """Manual 7.1 element score; None = excluded (both `none`)."""
    hs, as_ = _toks(h), _toks(a)
    if not hs and not as_:
        return None
    if not hs or not as_:
        return 0.0
    if hs == as_:
        return 1.0
    return 0.5 if hs & as_ else 0.0


def dimension_rating(scores) -> str:
    """Manual 7.1: mean of the included element scores; none included -> not_aligned."""
    inc = [s for s in scores if s is not None and not pd.isna(s)]
    if not inc:
        return "not_aligned"
    m = sum(inc) / len(inc)
    return "aligned" if m == 1 else "not_aligned" if m == 0 else "partly_aligned"


def _facts(facts: pd.DataFrame) -> pd.DataFrame:
    f = facts[facts["value"] != ELEMENT_NOT_SUPPORTED]
    return f[f["dimension"].isin(["5", "6", "7"])]


def element_table(facts: pd.DataFrame, diseases) -> pd.DataFrame:
    """One row per disease x element (5 per disease): human and animal values (`none` = no fact), and the score."""
    f = _facts(facts)
    val: dict = {}
    for r in f.itertuples():
        key = (r.disease_id, r.side, int(r.dimension), r.element)
        if key in val:
            raise ValueError(f"duplicate fact row {key}")
        val[key] = r.value
    rows = []
    for d in diseases:
        for dim, el in ELEMENTS:
            h, a = val.get((d, "human", dim, el), NONE), val.get((d, "animal", dim, el), NONE)
            s = score_element(h, a)
            rows.append({"disease_id": d, "dimension": dim, "element": el, "human_value": h, "animal_value": a,
                         "score": np.nan if s is None else s})
    return pd.DataFrame(rows, columns=ELEMENT_COLUMNS)


def ratings_table(elements: pd.DataFrame, ratings: pd.DataFrame, g2: pd.DataFrame) -> pd.DataFrame:
    """Adjudicated ratings of dimensions 5-7 (before and after G2) beside the rating recomputed from the elements."""
    raw = {(r.disease_id, int(r.dimension)): r.rating for r in ratings.itertuples()}
    post = {(r.disease_id, int(r.dimension)): (r.rating, bool(r.g2_applied)) for r in g2.itertuples()}
    rows = []
    for d in dict.fromkeys(elements["disease_id"]):
        for dim in (5, 6, 7):
            e = elements[(elements.disease_id == d) & (elements.dimension == dim)]
            calc = dimension_rating(list(e["score"]))
            adj = raw[(d, dim)]
            rows.append({"disease_id": d, "dimension": dim, "rating_adjudicated": adj,
                         "rating_after_g2": post[(d, dim)][0], "g2_applied": post[(d, dim)][1],
                         "rating_from_elements": calc, "consistent_with_elements": calc == adj})
    return pd.DataFrame(rows, columns=RATING_COLUMNS)


# ---------------------------------------------------------------- documents

def _read(path: Path) -> str:
    return normalise(path.read_text(encoding="utf-8")) if path.exists() else ""


def _has(quote: str, text: str) -> bool:
    q = normalise(quote)
    return bool(q) and re.search(r"(?<!\w)" + re.escape(q) + r"(?!\w)", text) is not None


def _page_text(text_dir: Path, source_id: str, page: int, quotes: list[str]) -> str:
    base = Path(text_dir) / source_id
    native, ocr = _read(base / f"p{page:03d}.txt"), _read(base / f"p{page:03d}.ocr.txt")
    if not native:
        return ocr
    if ocr and not any(_has(q, native) for q in quotes) and any(_has(q, ocr) for q in quotes):
        return ocr
    return native


def page_documents(facts: pd.DataFrame, diseases, text_dir: Path) -> dict:
    """{(disease, side): {text, n_pages, n_missing}}: R57 document of the pages quoted by dimension 5-7 facts."""
    f = _facts(facts)
    out = {}
    for d in diseases:
        for side in ("human", "animal"):
            g = f[(f.disease_id == d) & (f.side == side)]
            seen, parts, missing = set(), [], 0
            for dim in ("5", "6", "7"):
                gd = g[g.dimension == dim]
                pages = sorted({(r.source_id, int(r.pdf_page)) for r in gd.itertuples()})
                for sid, pg in pages:
                    if (sid, pg) in seen:
                        continue
                    seen.add((sid, pg))
                    quotes = [r.quote for g2 in (g,) for r in g2.itertuples()
                              if r.source_id == sid and int(r.pdf_page) == pg]
                    t = _page_text(text_dir, sid, pg, quotes)
                    if t:
                        parts.append(t)
                    else:
                        missing += 1
            out[(d, side)] = {"text": " ".join(parts), "n_pages": len(seen), "n_missing": missing}
    return out


# ---------------------------------------------------------------- TF-IDF

def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]{2,}", normalise(text))


def tfidf_vectors(docs: dict) -> tuple[list[str], np.ndarray]:
    """Rows in the order of `docs`; columns = sorted vocabulary. l2-normalised tf (raw) x idf (smooth)."""
    toks = [tokenize(t) for t in docs.values()]
    vocab = sorted({w for t in toks for w in t})
    idx = {w: i for i, w in enumerate(vocab)}
    tf = np.zeros((len(toks), len(vocab)))
    for i, t in enumerate(toks):
        for w in t:
            tf[i, idx[w]] += 1
    n = len(toks)
    df = (tf > 0).sum(axis=0)
    idf = np.log((1 + n) / (1 + df)) + 1
    m = tf * idf
    norm = np.sqrt((m ** 2).sum(axis=1, keepdims=True))
    return vocab, np.divide(m, norm, out=np.zeros_like(m), where=norm > 0)


def tfidf_cosine_table(docs: dict, diseases) -> pd.DataFrame:
    live = {k: v["text"] for k, v in docs.items() if tokenize(v["text"])}
    _, m = tfidf_vectors(live) if live else ([], np.zeros((0, 0)))
    row = {k: m[i] for i, k in enumerate(live)}
    rows = []
    for d in diseases:
        h, a = docs[(d, "human")], docs[(d, "animal")]
        cos = NOT_COMPUTABLE
        if (d, "human") in row and (d, "animal") in row:
            cos = f"{float(row[(d, 'human')] @ row[(d, 'animal')]):.4f}"
        rows.append({"disease_id": d, "n_pages_human": h["n_pages"], "n_pages_animal": a["n_pages"],
                     "n_missing_pages_human": h["n_missing"], "n_missing_pages_animal": a["n_missing"],
                     "cosine": cos})
    return pd.DataFrame(rows, columns=TFIDF_COLUMNS)
