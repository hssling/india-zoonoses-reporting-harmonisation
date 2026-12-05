"""Extraction-table schemas and vocabularies; validate_table reports problems, never repairs."""
from __future__ import annotations

import pandas as pd

DIMENSIONS: dict[int, str] = {
    1: "listed", 2: "legal_basis", 3: "who_reports", 4: "timeframe", 5: "definition_tiers",
    6: "clinical_criteria", 7: "lab_confirmation", 8: "unit_and_platform",
    9: "cross_sector_alert", 10: "international_obligation",
}
RATINGS = ("aligned", "partly_aligned", "not_aligned", "not_determinable", "not_applicable")
STATE_STATUS = ("notified", "not_notified", "not_located")
HOST_STRATA = ("domestic", "wildlife_vector_only", "both")
ENDEMICITY = ("endemic", "sporadic", "exotic")
SIDES = ("human", "animal")
EXTRACTORS = ("pass1", "pass2", "author", "adjudicated")

# Case-definition elements (CODING_MANUAL.md section 7), coded in dimensions 5-7 (controller ruling R19).
CASE_DEF_ELEMENTS = ("tier", "clinical", "epi_link", "specimen", "test")
# facts.element per dimension (CODING_MANUAL.md section 6); "" = the dimension has a single value per side.
FACT_ELEMENTS: dict[int, tuple[str, ...]] = {
    1: ("idsp_p", "idsp_l", "schedule", "s38_notification"),
    2: ("",),
    3: ("owner_or_public", "practitioner", "laboratory", "institution"),
    4: ("",),
    5: ("tier",),
    6: ("clinical", "epi_link"),
    7: ("specimen", "test"),
    8: ("unit", "platform", "data_link"),
    9: ("",),
    10: ("route", "obligation"),
}

TABLES: dict[str, list[str]] = {
    "facts": ["disease_id", "side", "dimension", "element", "value", "quote", "source_id", "pdf_page", "extractor"],
    "ratings": ["disease_id", "dimension", "rating", "rationale", "extractor"],
    "universe": ["disease_id", "zoonotic_ref", "on_priority", "on_idsp_p", "on_idsp_l",
                 "on_animal_schedule", "schedule_group", "benchmark_flags", "endemicity",
                 "host_stratum", "in_scope", "exclusion_reason"],
    "state_matrix": ["state", "disease_id", "status", "instrument", "instrument_date", "source_id",
                     "pdf_page", "quote", "search_log_ref"],
}

# column -> allowed values, per table (empty universe cells are allowed: not yet classified)
_VOCAB = {
    "facts": {"side": SIDES, "extractor": EXTRACTORS},
    "ratings": {"rating": RATINGS, "extractor": EXTRACTORS},
    "universe": {"endemicity": ENDEMICITY, "host_stratum": HOST_STRATA},
    "state_matrix": {"status": STATE_STATUS},
}
_OPTIONAL_VOCAB = {("universe", "endemicity"), ("universe", "host_stratum")}


def _is_int(v) -> bool:
    try:
        return int(str(v).strip()) == float(str(v).strip())
    except (ValueError, TypeError):
        return False


def validate_table(df: pd.DataFrame, kind: str, synonyms: pd.DataFrame) -> list[str]:
    if kind not in TABLES:
        return [f"unknown table kind {kind!r}"]
    cols = TABLES[kind]
    missing = [c for c in cols if c not in df.columns]
    extra = [c for c in df.columns if c not in cols]
    if missing or extra:
        return [f"columns mismatch for {kind}: missing {missing}, unexpected {extra}"]
    problems: list[str] = []
    known = set(synonyms["disease_id"])
    for i, r in df.iterrows():
        tag = f"{kind} row {i}"
        if r["disease_id"] not in known:
            problems.append(f"{tag}: disease_id {r['disease_id']!r} not in synonym table")
        for col, allowed in _VOCAB[kind].items():
            if (kind, col) in _OPTIONAL_VOCAB and r[col] == "":
                continue
            if r[col] not in allowed:
                problems.append(f"{tag}: bad {col} {r[col]!r} (allowed: {', '.join(allowed)})")
        if "dimension" in cols:
            if not _is_int(r["dimension"]) or int(str(r["dimension"])) not in DIMENSIONS:
                problems.append(f"{tag}: dimension {r['dimension']!r} is not an integer 1-10")
            elif "element" in cols:
                dim, el = int(str(r["dimension"])), str(r["element"]).strip()
                if el not in FACT_ELEMENTS[dim]:
                    need = "required, one of" if dim in (5, 6, 7) else "allowed"
                    shown = ", ".join(repr(e) for e in FACT_ELEMENTS[dim])
                    problems.append(f"{tag}: bad element {el!r} for dimension {dim} ({need}: {shown})")
        if "pdf_page" in cols:
            if not _is_int(r["pdf_page"]) or int(str(r["pdf_page"])) < 1:
                if not (kind == "state_matrix" and r["status"] == "not_located"
                        and str(r["pdf_page"]).strip() == ""):
                    problems.append(f"{tag}: pdf_page {r['pdf_page']!r} is not a 1-based integer")
        if kind == "state_matrix" and r["status"] == "not_located":
            if str(r["instrument"]).strip():
                problems.append(f"{tag}: not_located must have empty instrument")
            if not str(r["search_log_ref"]).strip():
                problems.append(f"{tag}: not_located needs a non-empty search_log_ref")
    return problems
