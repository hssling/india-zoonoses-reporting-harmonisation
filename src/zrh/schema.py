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

# Closed value lists (CODING_MANUAL.md 6.0 and 7.2-7.5; controller ruling R31 (ii)). A "set" list takes one or
# more tokens joined by "+" in sorted order; any other list takes exactly one code. Exclusive tokens stand alone.
VALUE_LISTS: dict[str, tuple[str, ...]] = {
    "listing": ("listed", "listed_restricted"),
    "legal_basis": ("statute_names_disease", "statute_covers_disease", "executive_instrument"),
    "recipient": ("local_body", "own_sector_authority", "other_sector_authority", "not_stated"),
    "timeframe": ("immediate", "24h", "weekly", "longer_than_weekly", "none"),
    "tier": ("confirmed", "probable", "suspected", "single_untiered"),
    "clinical": ("fever", "haemorrhagic", "neurological", "respiratory", "gastrointestinal", "skin_or_mucosa",
                 "lymph_node", "reproductive", "musculoskeletal", "visceral", "ocular", "constitutional",
                 "sudden_death", "production_loss", "other_sign"),
    "epi_link": ("human_case", "infected_animal_or_herd", "wildlife_source", "animal_contact", "animal_product",
                 "vector", "environment", "area_or_travel", "other_link"),
    "specimen": ("blood", "csf", "tissue", "milk", "aborted_material", "urine", "faeces", "secretion_or_swab",
                 "other_specimen"),
    "test": ("antibody_paired", "nucleic_acid", "antigen_detection", "culture", "animal_inoculation",
             "antibody_single", "microscopy", "histopathology", "other_test"),
    "unit": ("individual_case", "aggregate_count", "outbreak"),
    "platform": ("ihip", "nadrs", "bharat_pashudhan", "other_named_system", "paper_or_email"),
    "data_link": ("documented_link", "planned_link"),
    "alert": ("mandatory", "discretionary"),
    "route": ("international_route", "national_route"),
    "obligation": ("applies",),
}
SET_LISTS = frozenset({"recipient", "tier", "clinical", "epi_link", "specimen", "test", "unit", "platform"})
EXCLUSIVE_TOKENS = frozenset({"not_stated", "single_untiered"})
_LIST_BY_DIM = {1: "listing", 2: "legal_basis", 3: "recipient", 4: "timeframe", 9: "alert"}
VALUE_LIST_OF: dict[tuple[int, str], str] = {
    (d, e): _LIST_BY_DIM.get(d, e) for d, els in FACT_ELEMENTS.items() for e in els
}
# The author may enter this instead of a value (controller ruling R25); it disagrees with both passes.
ELEMENT_NOT_SUPPORTED = "element_not_supported"


def check_fact_value(dimension: int, element: str, value: str) -> list[str]:
    """Problems with one (dimension, element, value) triple; [] if the value is a canonical closed-list value."""
    if element not in FACT_ELEMENTS[dimension]:
        need = "required, one of" if dimension in (5, 6, 7) else "allowed"
        shown = ", ".join(repr(e) for e in FACT_ELEMENTS[dimension])
        return [f"bad element {element!r} for dimension {dimension} ({need}: {shown})"]
    name = VALUE_LIST_OF[(dimension, element)]
    allowed = VALUE_LISTS[name]
    where = f"dimension {dimension} element {element!r}"
    if name not in SET_LISTS:
        if value in allowed:
            return []
        return [f"bad value {value!r} for {where} (one of: {', '.join(allowed)})"]
    tokens = value.split("+")
    bad = [t for t in tokens if t not in allowed]
    if bad:
        return [f"bad value {value!r} for {where}: unknown token(s) {bad} (allowed: {', '.join(allowed)})"]
    if len(set(tokens)) != len(tokens):
        return [f"bad value {value!r} for {where}: repeated token"]
    lone = [t for t in tokens if t in EXCLUSIVE_TOKENS]
    if lone and len(tokens) > 1:
        return [f"bad value {value!r} for {where}: {lone[0]} must stand alone"]
    canon = "+".join(sorted(tokens))
    if value != canon:
        return [f"bad value {value!r} for {where}: write the tokens in sorted order, {canon!r}"]
    return []


TABLES: dict[str, list[str]] = {
    "facts": ["disease_id", "side", "dimension", "element", "value", "quote", "source_id", "pdf_page", "extractor"],
    "ratings": ["disease_id", "dimension", "rating", "rationale", "extractor"],
    "universe": ["disease_id", "zoonotic_ref", "on_priority", "on_idsp_p", "on_idsp_l",
                 "on_animal_schedule", "schedule_group", "benchmark_flags", "endemicity",
                 "host_stratum", "in_scope", "exclusion_reason", "extractor"],
    "state_matrix": ["state", "disease_id", "status", "instrument", "instrument_date", "source_id",
                     "pdf_page", "quote", "search_log_ref"],
}

# Universe yes/no columns (CODING_MANUAL.md 9.1); blank = not yet classified.
UNIVERSE_BOOLEANS = ("on_priority", "on_idsp_p", "on_idsp_l", "on_animal_schedule", "in_scope")
YES_NO = ("yes", "no")

# column -> allowed values, per table (empty universe classification cells are allowed: not yet classified;
# `extractor` is always required)
_VOCAB = {
    "facts": {"side": SIDES, "extractor": EXTRACTORS},
    "ratings": {"rating": RATINGS, "extractor": EXTRACTORS},
    "universe": {"endemicity": ENDEMICITY, "host_stratum": HOST_STRATA,
                 **{c: YES_NO for c in UNIVERSE_BOOLEANS}, "extractor": EXTRACTORS},
    "state_matrix": {"status": STATE_STATUS},
}
_OPTIONAL_VOCAB = {("universe", "endemicity"), ("universe", "host_stratum"),
                   *(("universe", c) for c in UNIVERSE_BOOLEANS)}
# key columns (R31 (i)): surrounding whitespace is reported, never stripped
KEY_COLUMNS = {"facts": ["disease_id", "side", "dimension", "element"], "ratings": ["disease_id", "dimension"],
               "universe": ["disease_id"], "state_matrix": ["state", "disease_id"]}


# Benchmark flags (manual 9.1), in the manual's order; equal to zrh.rule.FLAGS (pinned by test). `none` = all seven
# benchmark texts read and none lists the disease; blank = not yet classified (final review C2).
BENCHMARK_FLAGS = ("woah", "ihr", "eu_ah", "eu_zoo", "eu_hum", "us_nndss", "us_nlrad")
NO_BENCHMARK = "none"
# A universe classification cell the coder could not classify because a source it needs is not available (manual
# 9.1; final review I1). Compared as blank (R58); the author may enter it as the answer (I2).
NOT_CLASSIFIED = "not_classified"
UNIVERSE_CLASSIFICATION = tuple(c for c in TABLES["universe"] if c not in ("disease_id", "extractor"))
# The basis of every coded zoonotic_ref, endemicity and host_stratum value (manual 9.1), one file per pass.
UNIVERSE_SOURCES = ["disease_id", "field", "value", "basis", "reference", "note"]
UNIVERSE_REFERENCED = ("zoonotic_ref", "endemicity", "host_stratum")
# Dimension-1 list elements belong to one side (manual 6.0, 6.1; final review minor 5).
LIST_ELEMENT_SIDE = {"idsp_p": "human", "idsp_l": "human", "schedule": "animal", "s38_notification": "animal"}


def check_benchmark_flags(value: str) -> list[str]:
    """Problems with one non-blank benchmark_flags value: `none`, `not_classified`, or known flags joined by `;`
    with no spaces, each once, in the manual 9.1 order."""
    if value in (NO_BENCHMARK, NOT_CLASSIFIED):
        return []
    tokens = value.split(";")
    bad = [t for t in tokens if t not in BENCHMARK_FLAGS]
    if bad:
        return [f"bad benchmark_flags {value!r}: unknown token(s) {bad} (flags {', '.join(BENCHMARK_FLAGS)} joined "
                f"by ';', or {NO_BENCHMARK} alone)"]
    canon = ";".join(t for t in BENCHMARK_FLAGS if t in tokens)
    if len(set(tokens)) != len(tokens) or value != canon:
        return [f"bad benchmark_flags {value!r}: write each flag once in the manual 9.1 order, {canon!r}"]
    return []


def check_universe_value(column: str, value: str) -> list[str]:
    """Problems with one non-blank universe value; `not_classified` is accepted in every classification column;
    benchmark_flags is checked by check_benchmark_flags; zoonotic_ref, schedule_group and exclusion_reason have no
    closed vocabulary here, as in validate_table."""
    if column not in TABLES["universe"] or column == "disease_id":
        return [f"unknown universe column {column!r}"]
    if value == NOT_CLASSIFIED and column in UNIVERSE_CLASSIFICATION:
        return []
    if column == "benchmark_flags":
        return check_benchmark_flags(value)
    allowed = _VOCAB["universe"].get(column)
    if allowed is None or value in allowed:
        return []
    return [f"bad {column} {value!r} (allowed: {', '.join(allowed)})"]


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
        spaced = [c for c in KEY_COLUMNS[kind] if str(r[c]) != str(r[c]).strip()]
        for c in spaced:
            problems.append(f"{tag}: {c} {r[c]!r} has leading or trailing whitespace")
        if r["disease_id"] not in known:
            problems.append(f"{tag}: disease_id {r['disease_id']!r} not in synonym table")
        for col, allowed in _VOCAB[kind].items():
            if (kind, col) in _OPTIONAL_VOCAB and r[col] in ("", NOT_CLASSIFIED):
                continue
            if r[col] not in allowed:
                problems.append(f"{tag}: bad {col} {r[col]!r} (allowed: {', '.join(allowed)})")
        if kind == "universe" and str(r["benchmark_flags"]) != "":
            problems.extend(f"{tag}: {m}" for m in check_benchmark_flags(str(r["benchmark_flags"])))
        if "dimension" in cols:
            if not _is_int(r["dimension"]) or int(str(r["dimension"])) not in DIMENSIONS:
                problems.append(f"{tag}: dimension {r['dimension']!r} is not an integer 1-10")
            elif "element" in cols and "element" not in spaced:
                dim, el, val = int(str(r["dimension"])), str(r["element"]), str(r["value"])
                if not (val == ELEMENT_NOT_SUPPORTED and r["extractor"] == "author"
                        and el in FACT_ELEMENTS[dim]):
                    problems.extend(f"{tag}: {m}" for m in check_fact_value(dim, el, val))
                if dim == 1 and el in LIST_ELEMENT_SIDE and r["side"] in SIDES and r["side"] != LIST_ELEMENT_SIDE[el]:
                    problems.append(f"{tag}: element {el!r} is a {LIST_ELEMENT_SIDE[el]}-side list, not {r['side']} "
                                    "side (manual 6.0, 6.1)")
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
    if kind == "facts":  # the platform data link is one pair-level row per disease (manual 6.8)
        link = df[(df["dimension"].astype(str) == "8") & (df["element"].astype(str) == "data_link")]
        for d, n in link.groupby("disease_id").size().items():
            if n > 1:
                problems.append(f"facts: {n} data_link rows for {d!r}; write one row per disease (manual 6.8)")
    return problems
