"""The coding manual and the extraction prompt must stay in step with zrh.schema.

The dimension table in docs/CODING_MANUAL.md has rows `| <n> | <key> | <definition> | <compatibility rule> |`
for n = 1..10; its keys must be exactly the DIMENSIONS keys, and every controlled value the extractors
write (ratings, host strata, endemicity) must be defined in the manual.
"""
import re
from pathlib import Path

from zrh.schema import (CASE_DEF_ELEMENTS, DIMENSIONS, ENDEMICITY, EXCLUSIVE_TOKENS, FACT_ELEMENTS,
                        HOST_STRATA, RATINGS, SET_LISTS, STATE_STATUS, TABLES, VALUE_LIST_OF, VALUE_LISTS)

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


MANUAL = (DOCS / "CODING_MANUAL.md").read_text(encoding="utf-8")
TICK = re.compile(r"`([^`]*)`")


def _section(heading: str) -> str:
    """Text after the first heading line matching `heading` (regex), up to the next heading of any level."""
    m = re.search(rf"^#+ {heading}.*$", MANUAL, flags=re.M)
    assert m, f"manual has no heading matching {heading!r}"
    rest = MANUAL[m.end():]
    nxt = re.search(r"^#+ ", rest, flags=re.M)
    return rest[:nxt.start()] if nxt else rest


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def _rows(section: str) -> list[list[str]]:
    return [_cells(ln) for ln in section.splitlines()
            if ln.strip().startswith("|") and not re.match(r"^\|[\s|:-]+\|$", ln.strip())][1:]


def _bullet_terms(section: str) -> set[str]:
    return {m.group(1) for m in re.finditer(r"^- `([a-z_0-9]+)` ", section, flags=re.M)}


def test_element_table_equals_schema():
    parsed = {}
    for cells in _rows(_section(r"6\.0 ")):
        dim = int(re.match(r"\d+", cells[0]).group(0))
        parsed[dim] = set(TICK.findall(cells[1])) or {""}
    assert parsed == {d: set(els) for d, els in FACT_ELEMENTS.items()}
    assert set(CASE_DEF_ELEMENTS) == parsed[5] | parsed[6] | parsed[7]


def _token_table(heading: str) -> set[str]:
    return {TICK.findall(c[1])[0] for c in _rows(_section(heading))}


def test_closed_value_lists_equal_schema():
    lists, kinds, alone, used_by = {}, {}, set(), {}
    for cells in _rows(_section("Closed value lists")):
        name, used, kind, toks = TICK.findall(cells[0])[0], cells[1], cells[2], cells[3]
        if toks.startswith("section 7."):
            lists[name] = _token_table(rf"{re.escape(toks.split()[-1])} `{name}`")
        else:
            lists[name] = set(TICK.findall(toks))
        alone |= set(re.findall(r"`([a-z_0-9]+)` \(alone\)", toks))
        kinds[name] = kind
        dim, _, el = used.partition(",")
        dim, el = int(dim), el.strip()
        els = FACT_ELEMENTS[dim] if el in ("", "every element") else (el,)
        used_by.update({(dim, e): name for e in els})
    assert lists == {k: set(v) for k, v in VALUE_LISTS.items()}
    assert {k for k, v in kinds.items() if v == "set"} == set(SET_LISTS)
    assert {k for k, v in kinds.items() if v != "set"} == {k for k, v in kinds.items() if v == "one code"}
    assert alone == set(EXCLUSIVE_TOKENS)
    assert used_by == VALUE_LIST_OF


def test_vocabulary_lists_equal_schema():
    assert _bullet_terms(_section(r"4\. Rating vocabulary")) == set(RATINGS)
    assert _bullet_terms(_section(r"11\.1 ")) == set(STATE_STATUS)
    s91 = _section(r"9\.1 ")
    for col, values in (("endemicity", ENDEMICITY), ("host_stratum", HOST_STRATA)):
        line = re.search(rf"^- `{col}` — one of: (.*)$", s91, flags=re.M)
        assert line, f"9.1 has no 'one of:' line for {col}"
        assert set(TICK.findall(line.group(1).split("(")[0])) == set(values)


def test_prompt_has_placeholders_and_table_columns():
    text = (DOCS / "EXTRACTION_PROMPT.md").read_text(encoding="utf-8")
    for ph in ("{DISEASES}", "{SOURCE_TEXT_DIRS}", "{OUTPUT_DIR}"):
        assert ph in text, f"prompt lacks placeholder {ph}"
    for table, cols in TABLES.items():
        assert ",".join(cols) in text, f"prompt lacks the exact header line for {table}"
    assert "CODING_MANUAL.md" in text


def test_manual_9_1_names_every_universe_column():
    s91 = _section(r"9\.1 ")
    missing = [c for c in TABLES["universe"] if f"`{c}`" not in s91]
    assert not missing, f"manual 9.1 does not define universe column(s) {missing}"


def test_manual_9_1_benchmark_flags_equal_the_rule():
    """C2: the flag tokens of manual 9.1, in order, are the frozen rule's FLAGS and the schema's."""
    from zrh.rule import FLAGS
    from zrh.schema import BENCHMARK_FLAGS, NO_BENCHMARK, NOT_CLASSIFIED
    line = re.search(r"^- `benchmark_flags` .*?(?=^- `)", _section(r"9\.1 "), flags=re.M | re.S).group(0)
    assert tuple(re.findall(r"`([a-z_]+)` \(", line)) == FLAGS == BENCHMARK_FLAGS
    assert f"`{NO_BENCHMARK}`" in line and f"`{NOT_CLASSIFIED}`" in _section(r"9\.1 ")


def test_prompt_codes_every_compared_universe_column_with_the_marker():
    """I1 (R51): the prompt has the passes code every compared universe column, or write the marker."""
    from zrh.schema import NOT_CLASSIFIED
    from zrh.workbook import UNIVERSE_COMPARED
    text = (DOCS / "EXTRACTION_PROMPT.md").read_text(encoding="utf-8")
    part = text[text.index("`universe.csv`"):text.index("`state_matrix.csv`")]
    assert f"`{NOT_CLASSIFIED}`" in part and "`none`" in part
    assert all(f"`{c}`" in part for c in UNIVERSE_COMPARED)
    assert "Leave `in_scope` and `exclusion_reason` empty" not in text
    assert "disease_id,field,value,basis,reference,note" in text
