"""Stage A of the universe step: the candidate listing of the lists of 14 sources (Phase 2 Task 4a, deviation
addendum ADD-2; the 14th source, the Schedule in force under Act 8 of 2026, added by deviation DEV-9).

Both passes list every printed item of those lists in `candidates.csv` (instruction: docs/UNIVERSE_STAGE_A_PROMPT.md).
`check_stage_a` is the pass's self-check and the union's gate: it fails closed, every problem names the csv line (header =
line 1). `union_passes` merges the two passes into one row per (source_id, normalised printed name) for the controller,
who writes the synonym rows (a commit of its own, manual 8.1); no candidate set is written here.
"""
from __future__ import annotations

import csv
import io
import re
import unicodedata
from pathlib import Path

import pandas as pd

from zrh.quotes import _MAP

STAGE_A_SOURCES = (
    "tiwari_2025_priority_zoonoses", "idsp_pform_casedef_2024", "idsp_lform_casedef_2024", "idsp_tot_manual_2020",
    "jan_vishwas_act_2026", "pcicda_act_2009_gazette", "woah_tahc_ch1_3", "woah_aahc_ch1_3",
    "who_ihr_2005_consolidated", "eu_reg_2018_1882", "eu_dir_2003_99", "eu_dec_2018_945", "cdc_nndss_nnc_2026",
    "usda_nlrad_2026")
STAGE_A_COLUMNS = ["source_id", "list_part", "printed_name", "pdf_page", "disease_id", "proposed_id", "extractor"]
STAGE_A_EXTRACTORS = ("stageA_pass1", "stageA_pass2")
PROPOSED_ID = re.compile(r"[a-z0-9]+(_[a-z0-9]+)*")
CANDIDATES = "candidates.csv"
NOTES = "notes.md"
UNION_COLUMNS = ["source_id", "list_part_pass1", "list_part_pass2", "printed_name", "pdf_page_pass1", "pdf_page_pass2",
                 "in_pass1", "in_pass2", "disease_id_pass1", "disease_id_pass2", "proposed_id_pass1",
                 "proposed_id_pass2", "mapping_agree"]
JOIN = " | "
_HYPHEN_BREAK = re.compile(r"-[ \t]*\r?\n[ \t]*")


def _prep(s: str) -> str:
    """NFKC with typographic dashes and quotes mapped to ASCII (the quote check's map), nothing else."""
    return unicodedata.normalize("NFKC", str(s)).translate(_MAP)


def _squash(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def name_key(name: str) -> str:
    """A printed name compared as the instruction's step 3 says: NFKC, lower case, repeated whitespace collapsed to
    one space, leading and trailing punctuation removed."""
    return re.sub(r"^[\W_]+|[\W_]+$", "", _squash(_prep(name)))


def page_variants(text: str) -> tuple[str, str]:
    """A page's text normalised two ways: words hyphenated across a line break joined (`brucel-` / `losis` ->
    `brucellosis`), and the hyphen kept (`foot-and-` / `mouth` -> `foot-and-mouth`); the name may match either."""
    t = _prep(text)
    return _squash(_HYPHEN_BREAK.sub("", t)), _squash(_HYPHEN_BREAK.sub("-", t))


_NAME_BREAK = re.compile(r"-\s+")


def name_keys(name: str) -> set[str]:
    """The keys a printed name may be found under: as written, and with a hyphen-plus-space (a line break inside the
    cell) joined or kept, as `page_variants` does for the page (`Brucel- losis` -> `brucellosis`, `foot-and-mouth`)."""
    t = _prep(name)
    keys = {name_key(name), name_key(_NAME_BREAK.sub("", t)), name_key(_NAME_BREAK.sub("-", t))}
    return {k for k in keys if k}


def _on_page(keys: set[str], variants: tuple[str, str]) -> bool:
    pats = [re.compile(r"(?<!\w)" + re.escape(k) + r"(?!\w)") for k in keys]
    return any(p.search(v) for p in pats for v in variants)


def _page_texts(root: Path, source_id: str, page: int) -> list[str] | None:
    """The page's native and OCR texts (None if neither file exists); ValueError naming the file if one is not UTF-8."""
    d = Path(root) / "data_local" / "text" / source_id
    files = [d / f"p{page:03d}.txt", d / f"p{page:03d}.ocr.txt"]
    found = [f for f in files if f.exists()]
    if not found:
        return None
    out = []
    for f in found:
        try:
            out.append(f.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"{f.name} of {source_id} cannot be read as UTF-8 ({exc})") from exc
    return out


def _read_rows(path: Path) -> tuple[list[str] | None, list[tuple[int, list[str]]], list[str]]:
    """(header, [(csv line, cells)], problems); the line is where the record starts (header = line 1)."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return None, [], [f"{path.name}: cannot be read as UTF-8 ({exc})"]
    rows, header, problems = [], None, []
    # csv.reader over the whole text keeps quoted line breaks inside a cell and reports where each record ends
    reader = csv.reader(io.StringIO(text, newline=""))
    prev_end = 0
    for cells in reader:
        start = prev_end + 1
        prev_end = reader.line_num
        if not any(c.strip() for c in cells):
            continue
        if header is None:
            header = cells
        else:
            rows.append((start, cells))
    return header, rows, problems


def check_stage_a(folder: Path, root: Path) -> list[str]:
    """Problems with one stage A pass folder (empty list = OK). Fails closed; every row problem names its csv line."""
    folder, root = Path(folder), Path(root)
    problems: list[str] = []
    path = folder / CANDIDATES
    if not path.exists():
        return [f"{CANDIDATES}: missing file {path}"]
    syn_path = root / "data" / "disease_synonyms.csv"
    if not syn_path.exists():
        return ["data/disease_synonyms.csv: missing; the disease_id mapping cannot be checked"]
    syn = pd.read_csv(syn_path, dtype=str, keep_default_na=False)
    known_ids = set(syn["disease_id"])
    variants: dict[str, set[str]] = {}
    for did, nv in zip(syn["disease_id"], syn["name_variant"]):
        variants.setdefault(name_key(nv), set()).add(did)
    header, rows, io_problems = _read_rows(path)
    if io_problems:
        return io_problems
    if header != STAGE_A_COLUMNS:
        return [f"{CANDIDATES} csv_line 1: header must be exactly {','.join(STAGE_A_COLUMNS)}"]
    if folder.name not in STAGE_A_EXTRACTORS:
        problems.append(f"{folder.name}: the folder must be named one of {' or '.join(STAGE_A_EXTRACTORS)}")
    pages: dict[tuple[str, int], tuple[str, str] | str | None] = {}
    seen: dict[tuple[str, str, str, str], int] = {}
    per_source = {s: 0 for s in STAGE_A_SOURCES}
    for line, cells in rows:
        tag = f"{CANDIDATES} csv_line {line}"
        if len(cells) != len(STAGE_A_COLUMNS):
            problems.append(f"{tag}: {len(cells)} cells, expected {len(STAGE_A_COLUMNS)}")
            continue
        r = dict(zip(STAGE_A_COLUMNS, cells))
        sid = r["source_id"]
        if r["extractor"] != folder.name:
            problems.append(f"{tag}: extractor {r['extractor']!r} must be the folder name {folder.name!r}")
        if sid not in per_source:
            problems.append(f"{tag}: source_id {sid!r} is not one of the {len(STAGE_A_SOURCES)} stage A sources")
        else:
            per_source[sid] += 1
        if not r["printed_name"].strip():
            problems.append(f"{tag}: printed_name is empty")
        did, prop = r["disease_id"].strip(), r["proposed_id"].strip()
        if bool(did) == bool(prop):
            problems.append(f"{tag}: exactly one of disease_id and proposed_id must be filled "
                            f"(disease_id {did!r}, proposed_id {prop!r})")
        if prop and not PROPOSED_ID.fullmatch(prop):
            problems.append(f"{tag}: proposed_id {prop!r} must be lower case letters, digits and single underscores")
        key = name_key(r["printed_name"])
        keys = name_keys(r["printed_name"])
        if r["printed_name"].strip() and not keys:
            problems.append(f"{tag}: printed_name {r['printed_name']!r} has no letters or digits")
        if did:
            if did not in known_ids:
                problems.append(f"{tag}: disease_id {did!r} is not in data/disease_synonyms.csv")
            elif did not in variants.get(key, set()):
                problems.append(f"{tag}: disease_id {did!r} is not justified by data/disease_synonyms.csv: no row has "
                                f"name_variant equal to printed_name {r['printed_name']!r} and disease_id {did!r}; "
                                "leave disease_id empty and write proposed_id")
        if not re.fullmatch(r"[1-9][0-9]*", r["pdf_page"]):
            problems.append(f"{tag}: pdf_page {r['pdf_page']!r} must be a positive integer")
        elif sid in per_source and keys:
            page = int(r["pdf_page"])
            if (sid, page) not in pages:
                try:
                    texts = _page_texts(root, sid, page)
                    pages[(sid, page)] = None if texts is None else tuple(
                        " ".join(v[i] for v in (page_variants(t) for t in texts)) for i in (0, 1))
                except ValueError as exc:
                    pages[(sid, page)] = str(exc)
            variant = pages[(sid, page)]
            if variant is None:
                problems.append(f"{tag}: no text file data_local/text/{sid}/p{page:03d}.txt or .ocr.txt")
            elif isinstance(variant, str):
                problems.append(f"{tag}: {variant}")
            elif not _on_page(keys, variant):
                problems.append(f"{tag}: printed_name {r['printed_name']!r} is not on page {page} of {sid}")
        dup = (sid, r["list_part"], r["printed_name"], r["pdf_page"])
        if dup in seen:
            problems.append(f"{tag}: duplicate of csv_line {seen[dup]} (source_id, list_part, printed_name, "
                            "pdf_page)")
        else:
            seen[dup] = line
    problems.extend(f"{CANDIDATES}: source {s} has no rows" for s, n in per_source.items() if n == 0)
    if not (folder / NOTES).exists():
        problems.append(f"{NOTES}: missing file {folder / NOTES}")
    return problems


def read_candidates(folder: Path) -> pd.DataFrame:
    return pd.read_csv(Path(folder) / CANDIDATES, dtype=str, keep_default_na=False)


def _joined(values) -> str:
    return JOIN.join(dict.fromkeys(v for v in values if v != ""))


def _side(df: pd.DataFrame, suffix: str) -> pd.DataFrame:
    """One row per (source_id, normalised printed name) of one pass; repeated values of the merged rows are joined."""
    df = df.assign(_key=[name_key(n) for n in df["printed_name"]],
                   disease_id=df["disease_id"].str.strip(), proposed_id=df["proposed_id"].str.strip())
    out = []
    for (sid, key), g in df.groupby(["source_id", "_key"], sort=False):
        ids = {x for x in (g["disease_id"].tolist() + g["proposed_id"].tolist()) if x}
        out.append({"source_id": sid, "_key": key, "printed_name": g["printed_name"].iloc[0],
                    f"list_part_{suffix}": _joined(g["list_part"]), f"pdf_page_{suffix}": _joined(g["pdf_page"]),
                    f"disease_id_{suffix}": _joined(g["disease_id"]),
                    f"proposed_id_{suffix}": _joined(g["proposed_id"]), f"_ids_{suffix}": frozenset(ids)})
    return pd.DataFrame(out)


def union_passes(p1: pd.DataFrame, p2: pd.DataFrame) -> pd.DataFrame:
    """One row per (source_id, normalised printed_name) over both passes (columns UNION_COLUMNS). `mapping_agree` is
    `yes` when the filled id or proposal (disease_id, else proposed_id) is the same in both passes, `no` otherwise and
    empty when only one pass has the row. A pass that holds the same name twice under one source (two list parts)
    contributes one row with its list parts and pages joined by ' | '."""
    a, b = _side(p1, "pass1"), _side(p2, "pass2")
    m = a.merge(b, on=["source_id", "_key"], how="outer", suffixes=("", "_b"), indicator=True)
    m["printed_name"] = m["printed_name"].where(m["printed_name"].notna(), m["printed_name_b"])
    for c in UNION_COLUMNS:
        if c not in m.columns and not c.startswith(("in_", "mapping")):
            m[c] = ""
    m["in_pass1"] = (m["_merge"] != "right_only").map({True: "yes", False: "no"})
    m["in_pass2"] = (m["_merge"] != "left_only").map({True: "yes", False: "no"})
    m["mapping_agree"] = [
        "" if (i1 == "no" or i2 == "no") else ("yes" if x == y else "no")
        for i1, i2, x, y in zip(m["in_pass1"], m["in_pass2"], m["_ids_pass1"], m["_ids_pass2"])]
    m = m.astype(object).fillna("")
    m = m.assign(_o=m["source_id"].map({s: i for i, s in enumerate(STAGE_A_SOURCES)}).fillna(99)).sort_values(
        ["_o", "_key"], kind="stable")
    return m[UNION_COLUMNS].reset_index(drop=True)


def union_counts(p1: pd.DataFrame, p2: pd.DataFrame, union: pd.DataFrame) -> dict:
    """The counts the union script prints."""
    both = union[(union["in_pass1"] == "yes") & (union["in_pass2"] == "yes")]
    ids = lambda col: {v for x in union[col] for v in x.split(JOIN) if v}  # noqa: E731
    return {
        "rows_per_source_pass1": {s: int((p1["source_id"] == s).sum()) for s in STAGE_A_SOURCES},
        "rows_per_source_pass2": {s: int((p2["source_id"] == s).sum()) for s in STAGE_A_SOURCES},
        "in_one_pass_only": int(len(union) - len(both)),
        "mapping_disagreements": int((union["mapping_agree"] == "no").sum()),
        "distinct_mapped_ids": len(ids("disease_id_pass1") | ids("disease_id_pass2")),
        "distinct_proposals": len(ids("proposed_id_pass1") | ids("proposed_id_pass2")),
    }


SHORT_NAME_CHARS = 3


def union_warnings(union: pd.DataFrame) -> list[str]:
    """Controller warnings (not failures): one-word printed names of at most 3 characters (a substring of any page can
    pass the on-page check) and rows listed by one pass only."""
    out = []
    for _, r in union.iterrows():
        n = str(r["printed_name"]).strip()
        if len(n.split()) == 1 and len(n) <= SHORT_NAME_CHARS:
            out.append(f"short one-word name {n!r} ({r['source_id']})")
    for _, r in union.iterrows():
        if r["in_pass1"] == "no" or r["in_pass2"] == "no":
            only = "pass1" if r["in_pass2"] == "no" else "pass2"
            out.append(f"one pass only ({only}): {r['printed_name']!r} ({r['source_id']})")
    return out
