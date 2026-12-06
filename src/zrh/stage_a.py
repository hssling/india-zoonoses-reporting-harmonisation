"""Stage A of the universe step: the candidate listing of the lists of 14 sources (Phase 2 Task 4a, deviation
addendum ADD-2; the 14th source, the Schedule in force under Act 8 of 2026, added by deviation DEV-9).

Both passes list every printed item of those lists in `candidates.csv` (instruction: docs/UNIVERSE_STAGE_A_PROMPT.md).
`check_stage_a` is the pass's self-check and the union's gate: it fails closed, every problem names the csv line (header =
line 1). `union_passes` merges the two passes into one row per (source_id, normalised printed name) for the controller,
who writes the synonym rows (a commit of its own, manual 8.1); no candidate set is written here.
"""
from __future__ import annotations

import csv
import functools
import io
import re
import unicodedata
from pathlib import Path

import pandas as pd

from zrh.quotes import _MAP, normalise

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


_SLASH_BREAK = re.compile(r"/[ \t]*\r?\n[ \t]*")


def page_variants(text: str) -> tuple[str, ...]:
    """A page's text normalised four ways: words hyphenated across a line break joined (`brucel-` / `losis` ->
    `brucellosis`) or the hyphen kept (`foot-and-` / `mouth` -> `foot-and-mouth`), each with a line break directly
    after "/" joined with a space and without one (`granulosis/` / `multiloculosis` -> `granulosis/multiloculosis`;
    Task 4c); the name may match any of them."""
    t = _prep(text)
    out = []
    for slash in (None, "/"):
        u = t if slash is None else _SLASH_BREAK.sub(slash, t)
        out += [_squash(_HYPHEN_BREAK.sub("", u)), _squash(_HYPHEN_BREAK.sub("-", u))]
    return tuple(out)


# Footnote markers (Task 4c, ruling P2-R34): the text layer fuses a note number onto the name it follows ("Cancer4",
# "Lyme disease⁸" after NFKC) and prints † * ^ after names. Stripped from the name and the page alike before the
# exact comparison (so "H5N1" still meets "h5n1"); a number after a space or a hyphen ("COVID-19") is kept.
_MARK_SYMBOLS = re.compile(r"[†‡*^]")
_FUSED_NOTE = re.compile(r"(?<=[a-z)])\d+(?=[^\w]|$)")


def strip_marks(s: str) -> str:
    """Footnote markers removed from an already normalised (lower-case) text."""
    return _FUSED_NOTE.sub("", _MARK_SYMBOLS.sub(" ", s))


_NAME_BREAK = re.compile(r"-\s+")


def name_keys(name: str) -> set[str]:
    """The keys a printed name may be found under: as written, and with a hyphen-plus-space (a line break inside the
    cell) joined or kept, as `page_variants` does for the page (`Brucel- losis` -> `brucellosis`, `foot-and-mouth`)."""
    t = _prep(name)
    keys = {name_key(name), name_key(_NAME_BREAK.sub("", t)), name_key(_NAME_BREAK.sub("-", t))}
    return {k for k in keys if k}


def _on_page(keys: set[str], variants: tuple[str, ...]) -> bool:
    pats = [re.compile(r"(?<!\w)" + re.escape(k) + r"(?!\w)") for k in keys]
    return any(p.search(v) for p in pats for v in variants)


def _exact(name: str, text: str) -> bool:
    """The exact tier: today's rule on the page's variants, or the same with footnote markers stripped from both."""
    keys, variants = name_keys(name), page_variants(text)
    if _on_page(keys, variants):
        return True
    stripped = {k2 for k in keys if (k2 := re.sub(r"^[\W_]+|[\W_]+$", "", strip_marks(k)))}
    return bool(stripped) and _on_page(stripped, tuple(strip_marks(v) for v in variants))


# ---- the ok_ocr tier (Task 4c, ruling P2-R34) ----
# OCR misreads and text-layer layout. The quote check (zrh.quotes) has no character tolerance of its own: its `ok_ocr`
# is an exact match on OCR text, and its `normalise` is reused here. On top of that the name's tokens are matched, in
# order, against the page's tokens: a token equals a page token, or is within a small edit distance of it (OCR
# misread: none for tokens of 1-4 characters, 1 for 5-7, 2 for 8 or more), or two adjacent tokens on one side equal
# one on the other (OCR joins "of ewes" -> "ofewes" and splits "Poliom yelitis"; a join may carry a misread smaller
# than its shorter part, never a whole dropped token). Every name token must be met; other
# page tokens may stand between them (a line of another cell or box), but the matched span is at most
# 2 x (name tokens) + 6 page tokens. A name whose tokens are not on the page never passes.
WINDOW_FACTOR, WINDOW_EXTRA = 2, 6


def _tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", strip_marks(normalise(_HYPHEN_BREAK.sub("", _prep(text)))))


def _edits(a: str, b: str) -> int:
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _close(a: str, b: str) -> bool:
    if a == b:
        return True
    n = max(len(a), len(b))
    if min(len(a), len(b)) <= 4 or a.isdigit() or b.isdigit():
        return False
    return _edits(a, b) <= (1 if n <= 7 else 2)


def _close_join(parts: tuple[str, str], other: str) -> bool:
    """Two adjacent tokens against one: equal when joined, or a misread no larger than the shorter part, so a join
    never swallows a whole token ("hepatitis" + "a" is not "hepatitis")."""
    joined = "".join(parts)
    if joined == other:
        return True
    return _close(joined, other) and _edits(joined, other) < min(len(x) for x in parts)


def tolerant_match(name: str, text: str) -> bool:
    """Whether the name's tokens are on the page under the OCR/layout tolerance above."""
    nt, pt = _tokens(name), _tokens(text)
    if not nt or not pt:
        return False
    k, span = len(nt), WINDOW_FACTOR * len(nt) + WINDOW_EXTRA

    @functools.lru_cache(maxsize=None)
    def walk(a: int, b: int, start: int) -> bool:
        """Name tokens a.. met from page position b on, the match having begun at page position `start`."""
        if a == k:
            return True
        for j in range(b, min(len(pt), start + span)):
            if a == 0 and j != start:
                break
            if _close(nt[a], pt[j]) and walk(a + 1, j + 1, start):
                return True
            if (j + 1 < min(len(pt), start + span) and _close_join((pt[j], pt[j + 1]), nt[a])
                    and walk(a + 1, j + 2, start)):
                return True
            if a + 1 < k and _close_join((nt[a], nt[a + 1]), pt[j]) and walk(a + 2, j + 1, start):
                return True
        return False

    return any(walk(0, s, s) for s in range(len(pt)))


def _page_texts(root: Path, source_id: str, page: int) -> dict[str, str] | None:
    """The page's texts by kind, `native` (pNNN.txt) and `ocr` (pNNN.ocr.txt), for the files that exist (None if
    neither exists); ValueError naming the file if one is not UTF-8."""
    d = Path(root) / "data_local" / "text" / source_id
    files = {"native": d / f"p{page:03d}.txt", "ocr": d / f"p{page:03d}.ocr.txt"}
    found = {k: f for k, f in files.items() if f.exists()}
    if not found:
        return None
    out = {}
    for kind, f in found.items():
        try:
            out[kind] = f.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as exc:
            raise ValueError(f"{f.name} of {source_id} cannot be read as UTF-8 ({exc})") from exc
    return out


def locate(name: str, texts: dict[str, str]) -> str | None:
    """How a printed name is found on its page: `ok` (exact on the text layer), an `ok_ocr` reason (exact on the OCR
    text; OCR tolerance on the OCR text; layout tolerance on the text layer), or None (not on the page)."""
    native, ocr = texts.get("native", ""), texts.get("ocr", "")
    if native and _exact(name, native):
        return "ok"
    if ocr and _exact(name, ocr):
        return "ok_ocr: OCR page, exact"
    if ocr and tolerant_match(name, ocr):
        return "ok_ocr: OCR page, OCR tolerance"
    if native and tolerant_match(name, native):
        return "ok_ocr: text layer, layout tolerance"
    return None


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
    """Problems with one stage A pass folder (empty list = OK). Fails closed; every row problem names its csv line.
    Rows accepted in the `ok_ocr` tier are not problems; check_stage_a_detail lists them."""
    return check_stage_a_detail(folder, root)[0]


def check_stage_a_detail(folder: Path, root: Path) -> tuple[list[str], list[dict]]:
    """(problems, ok_ocr rows) of one stage A pass folder. An ok_ocr row (csv_line, source_id, pdf_page,
    printed_name, reason) is a name found only on an OCR page or only under the OCR/layout tolerance (Task 4c,
    ruling P2-R34): not a problem, but listed for confirmation against the page image."""
    folder, root = Path(folder), Path(root)
    problems: list[str] = []
    ok_ocr: list[dict] = []
    path = folder / CANDIDATES
    if not path.exists():
        return [f"{CANDIDATES}: missing file {path}"], ok_ocr
    syn_path = root / "data" / "disease_synonyms.csv"
    if not syn_path.exists():
        return ["data/disease_synonyms.csv: missing; the disease_id mapping cannot be checked"], ok_ocr
    syn = pd.read_csv(syn_path, dtype=str, keep_default_na=False)
    known_ids = set(syn["disease_id"])
    variants: dict[str, set[str]] = {}
    for did, nv in zip(syn["disease_id"], syn["name_variant"]):
        variants.setdefault(name_key(nv), set()).add(did)
    header, rows, io_problems = _read_rows(path)
    if io_problems:
        return io_problems, ok_ocr
    if header != STAGE_A_COLUMNS:
        return [f"{CANDIDATES} csv_line 1: header must be exactly {','.join(STAGE_A_COLUMNS)}"], ok_ocr
    if folder.name not in STAGE_A_EXTRACTORS:
        problems.append(f"{folder.name}: the folder must be named one of {' or '.join(STAGE_A_EXTRACTORS)}")
    pages: dict[tuple[str, int], dict[str, str] | str | None] = {}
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
                    pages[(sid, page)] = _page_texts(root, sid, page)
                except ValueError as exc:
                    pages[(sid, page)] = str(exc)
            texts = pages[(sid, page)]
            if texts is None:
                problems.append(f"{tag}: no text file data_local/text/{sid}/p{page:03d}.txt or .ocr.txt")
            elif isinstance(texts, str):
                problems.append(f"{tag}: {texts}")
            else:
                found = locate(r["printed_name"], texts)
                if found is None:
                    problems.append(f"{tag}: printed_name {r['printed_name']!r} is not on page {page} of {sid}")
                elif found != "ok":
                    ok_ocr.append({"csv_line": line, "source_id": sid, "pdf_page": page,
                                   "printed_name": r["printed_name"], "reason": found.split(": ", 1)[1]})
        dup = (sid, r["list_part"], r["printed_name"], r["pdf_page"])
        if dup in seen:
            problems.append(f"{tag}: duplicate of csv_line {seen[dup]} (source_id, list_part, printed_name, "
                            "pdf_page)")
        else:
            seen[dup] = line
    problems.extend(f"{CANDIDATES}: source {s} has no rows" for s, n in per_source.items() if n == 0)
    if not (folder / NOTES).exists():
        problems.append(f"{NOTES}: missing file {folder / NOTES}")
    return problems, ok_ocr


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


def add_ok_ocr_flags(union: pd.DataFrame, ok1: list[dict], ok2: list[dict]) -> pd.DataFrame:
    """The union with `ok_ocr_pass1` / `ok_ocr_pass2` (Task 4c): `yes` when a row of that pass under the union row's
    (source_id, normalised printed name) was accepted in the ok_ocr tier, `no` when the pass has the row otherwise,
    empty when the pass does not have it."""
    out = union.copy()
    for suffix, ok in (("pass1", ok1), ("pass2", ok2)):
        keys = {(r["source_id"], name_key(r["printed_name"])) for r in ok}
        out[f"ok_ocr_{suffix}"] = [
            "" if present != "yes" else ("yes" if (sid, name_key(n)) in keys else "no")
            for sid, n, present in zip(out["source_id"], out["printed_name"], out[f"in_{suffix}"])]
    return out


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
