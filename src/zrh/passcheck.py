"""Self-check of one extraction pass folder (controller ruling R31 (iii)).

Every table is validated first; quotes are then checked only on the rows that passed validation on their own,
so a malformed row (for example a non-integer pdf_page) is reported and cannot crash or hide the other messages.
Extraction-rule checks added after the pilot (v0.1.1; final review I3: a fact's source must govern its side) run on
every pass; on the released pilot pass files they are reported as FLAGGED, never repaired (ruling R65).
"""
from __future__ import annotations

from pathlib import Path

import re

import pandas as pd

from zrh.amended_act import dev9_problems
from zrh.capture import SEP, read_captures, validate_captures
from zrh.governing import governing_problems
from zrh.quotes import verify_facts
from zrh.runs import batch_problems, facts_batch_problems, read_batch, run_batch, run_paths
from zrh.schema import (NOT_CLASSIFIED, TABLES, UNIVERSE_REFERENCED, UNIVERSE_SOURCES, validate_table)
from zrh.workbook import UNIVERSE_COMPARED


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def read_register(root: Path) -> pd.DataFrame:
    return _read(Path(root) / "data" / "source_register.csv")


def universe_problems(df: pd.DataFrame) -> list[str]:
    """Every compared universe cell is coded or carries `not_classified` (prompt; manual 9.1; final review I1), so a
    skipped cell cannot pass for one the coder could not classify; an out-of-scope or unclassified `in_scope`
    names its `exclusion_reason` (or `not_classified`)."""
    out = []
    for i, r in df.iterrows():
        blank = [c for c in UNIVERSE_COMPARED if str(r[c]).strip() == ""]
        if blank:
            out.append(f"universe row {i} ({r['disease_id']}): blank {blank}; write the code or {NOT_CLASSIFIED}")
        if str(r["in_scope"]) in ("no", NOT_CLASSIFIED) and str(r["exclusion_reason"]).strip() == "":
            out.append(f"universe row {i} ({r['disease_id']}): in_scope {r['in_scope']!r} needs an exclusion_reason "
                       f"(manual 9.1) or {NOT_CLASSIFIED}")
    return out


def _dimension_order(v) -> tuple:
    """Sort key that never raises: integer dimensions in number order, anything else after them as text."""
    t = str(v).strip()
    return (0, int(t), "") if t.isdigit() else (1, 0, str(v))


def ratings_problems(df: pd.DataFrame) -> list[str]:
    """Exactly one rating per disease x dimension 1-10 (manual 13.2; final review I2). The pass self-check calls it
    on the rows that passed validation only (R67 a); the sort key tolerates any value all the same."""
    want = {str(d) for d in range(1, 11)}
    return [f"ratings: {d} has {len(g)} rows, dimensions {sorted(g, key=_dimension_order)}; write exactly 10 rows, "
            "one per dimension 1-10 (manual 13.2)"
            for d, g in df.groupby("disease_id")["dimension"].agg(list).items()
            if len(g) != 10 or {str(x) for x in g} != want]


def rule_problems(df: pd.DataFrame, table: str, root: Path) -> list[str]:
    """Extraction-rule problems beyond the schema (v0.1.1): facts whose source does not govern the row's side (I3);
    universe cells neither coded nor marked (I1); ratings not one per disease x dimension (I2); animal facts quoting
    words serial 65 replaced, schedule rows not citing the substituted Schedule, or facts citing the OCR-only 2009
    Gazette copy (DEV-9; P2-R30; zrh.amended_act)."""
    if table == "facts" and len(df):
        return (governing_problems(df, read_register(root), read_captures(root))
                + dev9_problems(df, text_dir=Path(root) / "data_local" / "text"))
    if table == "universe":
        return universe_problems(df)
    if table == "ratings":
        return ratings_problems(df)
    return []


def universe_sources_problems(out_dir: Path, universe: pd.DataFrame, root: Path) -> list[str]:
    """Every coded zoonotic_ref, endemicity and host_stratum value has its basis in universe_sources.csv (9.1).

    A capture id (`<source_id>__<disease_id>`) cited in a basis row's `reference` must have a row in
    data/reference_captures.csv and name the same disease as the basis row, unless it is a whole-source capture
    (WHOLE_SOURCE_CAPTURE_SOURCES, P2-R65; WHOLE_SOURCE_CAPTURE_IDS, ADD-6); `root` locates that file and the register (without it no capture id can
    be confirmed)."""
    coded = {(str(r["disease_id"]), c) for _, r in universe.iterrows() for c in UNIVERSE_REFERENCED
             if str(r[c]).strip() not in ("", NOT_CLASSIFIED)}
    path = Path(out_dir) / "universe_sources.csv"
    if not path.exists():
        return [f"universe_sources.csv: missing; it records the basis of {len(coded)} coded cell(s)"] if coded else []
    src = _read(path)
    if list(src.columns) != UNIVERSE_SOURCES:
        return [f"universe_sources.csv: header must be {','.join(UNIVERSE_SOURCES)}"]
    have = set(zip(src["disease_id"], src["field"]))
    out = [f"universe_sources.csv: no basis row for {d} {c}" for d, c in sorted(coded - have)]
    out.extend(capture_reference_problems(src, root))
    return out


# Any `<x>__<y>` token in a reference is a capture id, except a file name (`x__y.pdf`): an unknown base source or a
# capture row that does not exist fails, so a typo cannot pass for free text. Only a real file extension exempts the
# token; an id followed by any other `.<letters>` (`x__y.page`, `x__y.p3`) cannot be told from a capture id with a
# stray suffix, so it is treated as a capture id (fail closed; Task 2 N2, Task 4a).
FILE_EXTENSIONS = ("pdf", "html", "htm", "txt", "csv", "xlsx", "xls", "docx", "doc", "pptx", "png", "jpg", "jpeg",
                   "json", "md", "zip", "xml", "tsv", "yaml", "yml", "py", "gif", "tif", "tiff", "rtf", "odt", "ods", "log",
                   "bak", "xlsm", "svg", "bmp", "webp", "eml")
_CAPTURE_TOKEN = re.compile(r"(?<!\w)(\w+" + SEP + r"[\w-]*\w)(?![\w-])(?!\.(?i:" + "|".join(FILE_EXTENSIONS)
                            + r")(?!\w))")


# Ruling P2-R65: captures of these sources are whole-source references (the Taylor 2001 pathogen database and its
# derived bold table, the WAHIS India exports and their union, the IDSP outbreak archive index), so any disease may
# cite them. An explicit list of source ids, never inferred from a capture's disease_id; every other capture keeps
# the own-disease rule.
WHOLE_SOURCE_CAPTURE_SOURCES = ("taylor_2001", "wahis_animal_reports", "idsp_outbreak_archive")
# Addendum ADD-6 (Task 4h): the WOAH animal-diseases index and the Terrestrial Manual contents page, the evidence for
# manual 9.3 `woah=no_page`, are whole-source references by capture id (the other captures of their sources are
# per-disease pages and keep the own-disease rule): the two derived tables and the 15 raw pages.
WHOLE_SOURCE_CAPTURE_IDS = (("woah_disease_pages__index", "woah_terrestrial_manual__contents")
                            + tuple(f"woah_disease_pages__index_p{n:02d}" for n in range(1, 15))
                            + ("woah_terrestrial_manual__contents_2024",))


def capture_reference_problems(src: pd.DataFrame, root: Path) -> list[str]:
    """Capture ids cited in `reference`: a registered base source, a `captured` capture row, and the row's own
    disease unless the capture's source_id is a whole-source reference (WHOLE_SOURCE_CAPTURE_SOURCES; P2-R65) or the
    capture id is one (WHOLE_SOURCE_CAPTURE_IDS; ADD-6)."""
    bases = set(read_register(root)["source_id"])
    caps = {r["capture_id"]: r for r in read_captures(root).to_dict("records")}
    out = []
    for i, r in src.iterrows():
        where = f"universe_sources.csv row {i} ({r['disease_id']} {r['field']})"
        for tok in sorted(set(_CAPTURE_TOKEN.findall(str(r["reference"])))):
            cap = caps.get(tok)
            if tok.split(SEP, 1)[0] not in bases:
                out.append(f"{where}: {tok!r} looks like a capture id but its base source is not in the register")
            elif cap is None:
                out.append(f"{where}: capture id {tok!r} has no row in data/reference_captures.csv")
            elif cap["status"] != "captured":
                out.append(f"{where}: capture {tok!r} has status {cap['status']!r}, not 'captured'")
            elif (cap["disease_id"] != str(r["disease_id"]) and cap["source_id"] not in WHOLE_SOURCE_CAPTURE_SOURCES
                  and tok not in WHOLE_SOURCE_CAPTURE_IDS):
                out.append(f"{where}: basis for {r['disease_id']} cites capture {tok!r}, which was captured for "
                           f"{cap['disease_id']}")
    return out


def cited_capture_ids(out_dir: Path) -> set[str]:
    """Every capture id a pass folder cites: a capture-form `source_id` in a table that has one, or a capture
    token in universe_sources.csv `reference`."""
    out_dir, ids = Path(out_dir), set()
    for table in TABLES:
        path = out_dir / f"{table}.csv"
        if path.exists():
            df = _read(path)
            if "source_id" in df.columns:
                ids.update(v for v in df["source_id"] if SEP in v)
    path = out_dir / "universe_sources.csv"
    if path.exists():
        df = _read(path)
        if "reference" in df.columns:
            for v in df["reference"]:
                ids.update(_CAPTURE_TOKEN.findall(v))
    return ids


def capture_file_problems(out_dir: Path, root: Path) -> list[str]:
    """When a pass cites any capture: validate_captures (raw file present, sha256 as recorded, text extract present)
    on the cited rows, and a cited id with no row is reported."""
    return cited_capture_problems(cited_capture_ids(out_dir), root)


def _basis_capture_ids(folder: Path) -> set[str]:
    path = Path(folder) / "universe_sources.csv"
    if not path.exists():
        return set()
    df = _read(path)
    return {t for v in df["reference"] for t in _CAPTURE_TOKEN.findall(v)} if "reference" in df.columns else set()


def cited_capture_problems(cited, root: Path) -> list[str]:
    """The capture-file check of `capture_file_problems` for an explicit set of cited capture ids."""
    cited = set(cited)
    if not cited:
        return []
    caps = read_captures(root)
    rows = caps[caps["capture_id"].isin(cited)]
    out = [f"capture {c!r} is cited but has no row in data/reference_captures.csv"
           for c in sorted(cited - set(caps["capture_id"]))]
    return out + [f"captures: {p}" for p in validate_captures(rows, read_register(root), root)]


def load_checked_pass(root: Path, table: str, name: str, strict: bool = True, with_quote_check: bool = False,
                      run: str = "pilot"):
    """Read <table>.csv of pass `name` of `run` (pilot: data/extraction/pilot/<name>/, full: data/extraction/full/
    <name>/; zrh.runs.run_paths); stop (SystemExit) on any validation or quote problem.

    Used by the pass comparison and the author-agreement step, so both read a pass under the same checks.
    Extraction-rule problems (rule_problems) stop the run when `strict`; with strict=False (the released pilot
    passes, R65) they are printed as FLAGGED and the pass is returned unchanged. With `with_quote_check` the
    result is (df, quote_check), quote_check being each row's verify_quote result ("" for a table without quotes),
    so OCR-only quotes (`ok_ocr`) can be sent to the author for confirmation (manual 12.6; final review I5).
    """
    root = Path(root)
    path = run_paths(root, run).pass_dir(name) / f"{table}.csv"
    if not path.exists():
        raise SystemExit(f"missing {path}")
    df = _read(path)
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    problems = [f"{name}: {p}" for p in validate_table(df, table, synonyms)]
    if problems:
        raise SystemExit("validation failed:\n" + "\n".join(problems))
    # P2-R13: every capture a loaded table cites must be on disk as recorded (raw file, sha256, text), strict or not
    if "source_id" in df.columns:
        cap_problems = cited_capture_problems({v for v in df["source_id"] if SEP in v}, root)
        if cap_problems:
            raise SystemExit("capture check failed (a cited capture is missing or changed; re-capture it):\n"
                             + "\n".join(f"{name}: {p}" for p in cap_problems))
    flagged = [f"{name}: {p}" for p in rule_problems(df, table, root)]
    if flagged and strict:
        raise SystemExit("extraction-rule check failed (return these rows to the extracting pass):\n"
                         + "\n".join(flagged))
    if flagged:
        print("FLAGGED (released pilot pass, not altered; R65):\n" + "\n".join(flagged))
    quote_check = pd.Series("", index=df.index, dtype=object)
    if table in ("facts", "state_matrix"):
        rows = df if table == "facts" else df[df["status"] != "not_located"]
        checked = verify_facts(rows, root / "data_local" / "text")
        bad = checked[~checked["quote_check"].isin(["ok", "ok_ocr"])]
        if len(bad):
            lines = [f"{name}: row {i} {r['disease_id']} {r['source_id']} p{r['pdf_page']}: {r['quote_check']}"
                     for i, r in bad.iterrows()]
            raise SystemExit("quote check failed (return these rows to the extracting pass):\n" + "\n".join(lines))
        quote_check.loc[checked.index] = checked["quote_check"]
    return (df, quote_check) if with_quote_check else df


# Tables whose passes must hold exactly the diseases of their batch in a full run (the universe has its own check).
BATCH_TABLES = ("facts", "ratings")


def load_pass_pair(root: Path, table: str, run: str, with_quote_check: bool = False):
    """Both passes of `run` under load_checked_pass (strict in a full run, flag-only on the released pilot, R65).

    Full run, facts and ratings (Review Focus 1): the two `batch_facts.txt` files must be identical (zrh.runs.run_batch; P2-R88);
    ratings must hold exactly the batch's disease_ids; facts may not hold an id outside the batch, and may lack a
    batch disease only if the same pass rates it G1 (ruling P2-R5; zrh.runs.facts_batch_problems). Any problem is a
    SystemExit naming the pass and the ids; the intersection is never compared. Returns (pass1, pass2), each as
    load_checked_pass returns it."""
    strict = run == "full"
    out = [load_checked_pass(root, table, name, strict=strict, with_quote_check=with_quote_check, run=run)
           for name in ("pass1", "pass2")]
    if strict and table == "universe":  # the basis of every coded reference cell, as check_pass requires (P2-R13)
        problems = []
        for name, got in zip(("pass1", "pass2"), out):
            df = got[0] if with_quote_check else got
            folder = run_paths(root, run).pass_dir(name)
            problems.extend(f"{name}: {p}" for p in universe_sources_problems(folder, df, root))
            # I2 (P2-R23): the capture files cited only in universe_sources.csv are checked too, naming the file
            problems.extend(f"{name}: universe_sources.csv cites a capture that fails its file check: {p}"
                            for p in cited_capture_problems(_basis_capture_ids(folder), root))
        if problems:
            raise SystemExit("universe_sources.csv check failed (return the file to the pass):\n"
                             + "\n".join(problems))
    if strict and table in BATCH_TABLES:
        paths = run_paths(root, run)
        batch = run_batch(paths, table)
        problems = []
        for name, got in zip(("pass1", "pass2"), out):
            df = got[0] if with_quote_check else got
            if table == "ratings":
                problems.extend(batch_problems(batch, df["disease_id"], name))
            else:
                path = paths.pass_dir(name) / "ratings.csv"
                ratings = _read(path) if path.exists() else None
                problems.extend(facts_batch_problems(batch, df["disease_id"], ratings, name))
        if problems:
            raise SystemExit(f"{table}: batch check failed (return the table to the pass, never compare the "
                             "intersection):\n" + "\n".join(problems))
    return tuple(out)


def check_pass(out_dir: Path, root: Path) -> list[str]:
    out_dir, root = Path(out_dir), Path(root)
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    problems: list[str] = []
    for table in TABLES:
        path = out_dir / f"{table}.csv"
        if not path.exists():
            problems.append(f"{table}: missing file {path.name}")
            continue
        df = _read(path)
        table_problems = validate_table(df, table, synonyms)
        problems.extend(f"{table}: {p}" for p in table_problems)
        if any(p.startswith("columns mismatch") for p in table_problems):
            continue
        if table == "universe":
            problems.extend(rule_problems(df, table, root))
            problems.extend(universe_sources_problems(out_dir, df, root))
            continue
        if table == "state_matrix" and not len(df):
            continue
        # rule checks and quote checks run only on the rows that passed validation on their own, so a malformed
        # row (a non-integer pdf_page or dimension) is reported once and cannot crash the check (R31 iii; R67 a)
        good = [i for i in df.index if not validate_table(df.loc[[i]], table, synonyms)]
        if table == "ratings":
            problems.extend(rule_problems(df.loc[good], table, root))
            continue
        problems.extend(f"{table}: {p}" for p in rule_problems(df.loc[good], table, root))
        rows = df.loc[good]
        rows = rows if table == "facts" else rows[rows["status"] != "not_located"]
        if len(rows):
            checked = verify_facts(rows, root / "data_local" / "text")
            problems.extend(f"{table} row {i}: quote {q}" for i, q in checked["quote_check"].items()
                            if q not in ("ok", "ok_ocr"))
    problems.extend(capture_file_problems(out_dir, root))
    return problems


# Universe stage B (Task 4d, ruling P2-R48; addendum ADD-3; docs/UNIVERSE_STAGE_B_PROMPT.md): a pass writes these
# three files only; facts, ratings and State rows are coded later (Task 5) with docs/EXTRACTION_PROMPT.md.
UNIVERSE_STAGE_FILES = ("universe.csv", "universe_sources.csv", "notes.md")


def universe_batch_problems(out_dir: Path, universe: pd.DataFrame, root: Path) -> list[str]:
    """Stage B batch rule: one row per disease, and the disease_ids are exactly those of the folder's `batch.txt`
    (zrh.runs). A full-run pass folder must have its batch.txt; any other folder is checked when it has one."""
    out_dir = Path(out_dir)
    out = [f"universe.csv: {d} has {n} rows; write one row per disease"
           for d, n in universe["disease_id"].value_counts().sort_index().items() if n > 1]
    full_run = out_dir.resolve().parent == run_paths(root, "full").run_dir.resolve()
    if not full_run and not (out_dir / "batch.txt").exists():
        return out
    try:
        batch = read_batch(out_dir)
    except SystemExit as e:
        return out + [f"batch.txt: {e}"]
    return out + [f"universe.csv: {p}" for p in batch_problems(batch, universe["disease_id"], out_dir.name)]


def check_universe_stage(out_dir: Path, root: Path) -> list[str]:
    """The stage B self-check of one pass folder: universe.csv (validate_table, universe_problems, the batch),
    universe_sources.csv (universe_sources_problems: header, a basis row for every coded reference cell, the capture
    ids cited in `reference`), notes.md present, and the capture files of every cited capture (P2-R13). A facts,
    ratings or state_matrix file in the folder is a problem."""
    out_dir, root = Path(out_dir), Path(root)
    problems = [f"{t}: {t}.csv is present; stage B writes only the three universe files "
                f"({', '.join(UNIVERSE_STAGE_FILES)})" for t in TABLES if t != "universe"
                and (out_dir / f"{t}.csv").exists()]
    for name in UNIVERSE_STAGE_FILES[1:]:
        if not (out_dir / name).exists():
            problems.append(f"{name}: missing file {name}")
    path = out_dir / "universe.csv"
    if not path.exists():
        problems.append("universe: missing file universe.csv")
    else:
        df = _read(path)
        table_problems = validate_table(df, "universe", _read(root / "data" / "disease_synonyms.csv"))
        problems.extend(f"universe: {p}" for p in table_problems)
        if not any(p.startswith("columns mismatch") for p in table_problems):
            problems.extend(rule_problems(df, "universe", root))
            problems.extend(universe_sources_problems(out_dir, df, root))
            problems.extend(universe_batch_problems(out_dir, df, root))
    problems.extend(capture_file_problems(out_dir, root))
    return problems


# State stage (Phase 3 Task 4; addendum ADD-10; docs/STATE_STAGE_PROMPT.md): a pass writes state_matrix.csv and
# notes.md only, one row per State x tracer (108).
STATE_STAGE_FILES = ("state_matrix.csv", "notes.md")


def check_state_stage(out_dir: Path, root: Path) -> list[str]:
    """The State stage self-check of one pass folder: state_matrix.csv validates (schema); exactly one row per State
    x tracer of docs/SEARCH_PROTOCOL.md (108); `search_log_ref` = SL-<stem>-<disease_id>; a located row cites a
    registered source of side `state` whose jurisdiction is the row's State, and its quote is on the cited page;
    notes.md present; no other table file."""
    from zrh.state_layer import STATES, TRACERS, search_log_ref

    out_dir, root = Path(out_dir), Path(root)
    problems = [f"{t}: {t}.csv is present; the State stage writes only {', '.join(STATE_STAGE_FILES)}"
                for t in TABLES if t != "state_matrix" and (out_dir / f"{t}.csv").exists()]
    if not (out_dir / "notes.md").exists():
        problems.append("notes.md: missing file notes.md")
    path = out_dir / "state_matrix.csv"
    if not path.exists():
        return problems + ["state_matrix: missing file state_matrix.csv"]
    df = _read(path)
    synonyms = _read(root / "data" / "disease_synonyms.csv")
    table_problems = validate_table(df, "state_matrix", synonyms)
    problems.extend(f"state_matrix: {p}" for p in table_problems)
    if any(p.startswith("columns mismatch") for p in table_problems):
        return problems
    keys = list(zip(df["state"], df["disease_id"]))
    want = {(s, d) for s in STATES for d in TRACERS}
    if len(keys) != 108 or set(keys) != want:
        extra = sorted(set(keys) - want)
        lack = sorted(want - set(keys))
        dup = sorted({k for k in keys if keys.count(k) > 1})
        problems.append(f"state_matrix: needs exactly one row per State x tracer (108); has {len(keys)} rows; "
                        f"missing {lack[:5]}, unknown {extra[:5]}, repeated {dup[:5]}")
    reg = read_register(root).set_index("source_id")
    good = [i for i in df.index if not validate_table(df.loc[[i]], "state_matrix", synonyms)]
    located = []
    for i in good:
        r = df.loc[i]
        tag = f"state_matrix row {i} ({r['state']}, {r['disease_id']})"
        if r["state"] in STATES and r["search_log_ref"] != search_log_ref(r["state"], r["disease_id"]):
            problems.append(f"{tag}: search_log_ref {r['search_log_ref']!r} should be "
                            f"{search_log_ref(r['state'], r['disease_id'])!r}")
        if r["status"] == "not_located":
            continue
        sid = r["source_id"]
        if sid not in reg.index or reg.at[sid, "side"] != "state":
            problems.append(f"{tag}: source_id {sid!r} is not a registered state source (register side `state`)")
            continue
        if reg.at[sid, "jurisdiction"] != r["state"]:
            problems.append(f"{tag}: source {sid!r} is an instrument of {reg.at[sid, 'jurisdiction']!r}, "
                            f"not of {r['state']!r}")
            continue
        located.append(i)
    if located:
        checked = verify_facts(df.loc[located], root / "data_local" / "text")
        problems.extend(f"state_matrix row {i}: quote {q}" for i, q in checked["quote_check"].items()
                        if q not in ("ok", "ok_ocr"))
    return problems
