"""The coding manual and the extraction prompt must stay in step with zrh.schema.

The dimension table in docs/CODING_MANUAL.md has rows `| <n> | <key> | <definition> | <compatibility rule> |`
for n = 1..10; its keys must be exactly the DIMENSIONS keys, and every controlled value the extractors
write (ratings, host strata, endemicity) must be defined in the manual.
"""
import re
from pathlib import Path

from zrh.schema import (CASE_DEF_ELEMENTS, DIMENSIONS, ENDEMICITY, FACT_ELEMENTS, HOST_STRATA, RATINGS,
                        STATE_STATUS, TABLES)

DOCS = Path(__file__).resolve().parents[1] / "docs"
ROW = re.compile(r"^\|\s*(\d+)\s*\|\s*`?([a-z_]+)`?\s*\|([^|]+)\|([^|]+)\|\s*$")


def _dimension_rows(text: str) -> list[tuple[int, str, str, str]]:
    """Rows of the table under the heading that names the dimension table (up to the next heading)."""
    m = re.search(r"^#+ .*Dimension table.*$", text, flags=re.M)
    assert m, "manual has no heading containing 'Dimension table'"
    section = text[m.end():]
    nxt = re.search(r"^#+ ", section, flags=re.M)
    section = section[:nxt.start()] if nxt else section
    rows = []
    for line in section.splitlines():
        r = ROW.match(line.strip())
        if r:
            rows.append((int(r.group(1)), r.group(2), r.group(3).strip(), r.group(4).strip()))
    return rows


def test_manual_lists_every_dimension_and_rating():
    text = (DOCS / "CODING_MANUAL.md").read_text(encoding="utf-8")
    rows = _dimension_rows(text)
    assert len(rows) == 10, f"expected 10 dimension rows, found {len(rows)}"
    assert {k for _, k, _, _ in rows} == set(DIMENSIONS.values())
    assert {n: k for n, k, _, _ in rows} == DIMENSIONS
    for n, k, definition, rule in rows:
        assert definition and rule, f"dimension {n} ({k}) has an empty definition or rule cell"
    for value in (*RATINGS, *HOST_STRATA, *ENDEMICITY, *STATE_STATUS):
        assert re.search(rf"(?<![a-z_]){value}(?![a-z_])", text), f"manual never mentions {value!r}"


def test_manual_defines_every_fact_element():
    text = (DOCS / "CODING_MANUAL.md").read_text(encoding="utf-8")
    for dim, elements in FACT_ELEMENTS.items():
        for el in elements:
            if el:
                assert f"`{el}`" in text, f"manual never defines element {el!r} (dimension {dim})"
    assert all(f"`{el}`" in text for el in CASE_DEF_ELEMENTS)


def test_prompt_has_placeholders_and_table_columns():
    text = (DOCS / "EXTRACTION_PROMPT.md").read_text(encoding="utf-8")
    for ph in ("{DISEASES}", "{SOURCE_TEXT_DIRS}", "{OUTPUT_DIR}"):
        assert ph in text, f"prompt lacks placeholder {ph}"
    for table, cols in TABLES.items():
        assert ",".join(cols) in text, f"prompt lacks the exact header line for {table}"
    assert "CODING_MANUAL.md" in text
