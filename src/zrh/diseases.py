"""Map printed disease names to canonical disease_ids via data/disease_synonyms.csv.

Variants are compared case- and whitespace-insensitively (Unicode NFKC, casefold, runs of
whitespace collapsed). A name with no matching variant raises UnmappedDisease: a new name
must be added to the synonym table with its source, never guessed.
"""
from __future__ import annotations

import re
import unicodedata

import pandas as pd

SYNONYM_COLUMNS = ["disease_id", "name_variant", "source_id"]


class UnmappedDisease(KeyError):
    """A disease name has no variant in the synonym table."""

    def __init__(self, name: str):
        super().__init__(name)
        self.name = name

    def __str__(self) -> str:
        return f"unmapped disease name: {self.name!r} (add it to data/disease_synonyms.csv with its source)"


def normalise(name: str) -> str:
    text = unicodedata.normalize("NFKC", str(name))
    return re.sub(r"\s+", " ", text).strip().casefold()


def _lookup(synonyms: pd.DataFrame) -> dict[str, str]:
    missing = [c for c in SYNONYM_COLUMNS if c not in synonyms.columns]
    if missing:
        raise ValueError(f"synonym table missing columns: {missing}")
    table: dict[str, str] = {}
    for variant, disease_id in zip(synonyms["name_variant"], synonyms["disease_id"]):
        key = normalise(variant)
        if key in table and table[key] != disease_id:
            raise ValueError(f"ambiguous variant {variant!r}: {table[key]!r} vs {disease_id!r}")
        table[key] = disease_id
    return table


def canonical(name: str, synonyms: pd.DataFrame) -> str:
    try:
        return _lookup(synonyms)[normalise(name)]
    except KeyError:
        raise UnmappedDisease(name) from None


def canonicalise_column(df: pd.DataFrame, col: str, synonyms: pd.DataFrame,
                        out_col: str = "disease_id") -> tuple[pd.DataFrame, list[str]]:
    """Return a copy of df with out_col added, plus the unmapped names (first-seen order).

    Unmapped rows get an empty out_col; the caller must fail if the list is non-empty.
    """
    table = _lookup(synonyms)
    out = df.copy()
    ids, unmapped = [], []
    for name in out[col]:
        disease_id = table.get(normalise(name), "")
        if not disease_id and name not in unmapped:
            unmapped.append(name)
        ids.append(disease_id)
    out[out_col] = ids
    return out, unmapped
