"""Verify the India Code consolidated text of Act 27 of 2009 against the 2009 text and the Act 8 of 2026 amending
words (author decision of 6 Dec 2026, DEV-9 decision (3); rulings P2-R30 and P2-R32).

For every provision that Act 8 of 2026, Schedule serial 65, items (A) to (N) amends (read from the registered Gazette
text of `jan_vishwas_act_2026`), the expected in-force text is rebuilt: the 2009 text of the section with the
amending words applied. The comparison base is a native-text copy of the 2009 Act: the Gazette copy
(`pcicda_act_2009_gazette`) if its native text is not empty, otherwise the PRS copy (`pcicda_act_2009`), and every
note names the base used. The 2009 Gazette's native text is empty (a scan), so the base is the PRS copy, which stands
in for the Gazette as the native-text base (P2-R30). The rebuilt section is compared with the same section of the
India Code text (`indiacode_pcicda_2009_as_on_2026_07_01`), word for word after normalising:
- whitespace, letter case and quotation marks (all quote characters compared as one);
- dashes and hyphens, compared as spaces (the copies differ in "in charge" / "in-charge" and "- (1)" / "—(1)");
- India Code's footnote anchors ("1[", "]") and omission marks ("***"), page numbers, running heads and footnotes;
  the PRS copy's "@ ... % ... !" heading duplicates and chapter headings.

Gazette-OCR diagnostic (P2-R32): every row is also looked up in the OCR text of the 2009 Gazette
(`pcicda_act_2009_gazette/pNNN.ocr.txt`). OCR is noisy (joined words, misread letters, marginal notes in the running
text), so the lookup is fuzzy, letters, digits and brackets only, and it is reported in its own columns; it never
makes a row match and never changes the exit status. For an operation that acts on words, it says whether those
words are in the Gazette OCR of the section; for a section that does not match, it says, difference by difference,
whether the Gazette OCR has the rebuilt (base) form or the India Code form.

Accepted differences (Hold H: the option the author chose on 6 Dec 2026; fix round 1, ruling P2-R38):
`data/consolidation_accepted_differences.csv` lists each accepted difference with its place (columns `provision`,
`item`, `before`, `rebuilt_form`, `india_code_form`, `after`, `cause`, `ruling`; `before` and `after` are the three
words around the difference and the forms are written as the note prints them, all in comparison form). A section
whose every difference exactly matches a listed row of the same provision, place included, gets the status
`accepted_editorial`, and so do its operation rows that applied. An operation that could not be applied is accepted
only when a matching row names its item in `item` (its own result stays in `operation_result`). A section with any
unlisted difference stays `mismatch`. The file is required: a missing or malformed file stops the check.

Writes outputs/<run>/consolidation_check.csv and exits 1 when any row's `status` (the native-text base) is neither
`match` nor `accepted_editorial`, printing each such row. A mismatch is reported, never resolved: no text is changed.

Columns: `provision`, `item`; `operation_result` (an operation row: `applied` or `base_words_not_found` on the
native-text base; empty on a whole-section row); `status` (the row's result on the native-text base: an operation
row that applied takes its section's result); `note`; `gazette_ocr_result` and `gazette_ocr_note` (the diagnostic).

Status values: `match`; `accepted_editorial` (every difference is a listed accepted difference); `mismatch` (the
India Code text differs from the rebuilt text; the note lists every difference); `base_words_not_found` (the words
the amendment acts on are not in the base, so it cannot be applied); `not_found` (the provision could not be located
in a text).

Run: python -I src/04c_verify_consolidation.py [--run full]
"""
from __future__ import annotations

import argparse
import csv
import difflib
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.amended_act import AMENDING, INDIA_CODE, norm  # noqa: E402

GAZETTE_2009 = "pcicda_act_2009_gazette"
PRS_2009 = "pcicda_act_2009"
COLUMNS = ["provision", "item", "operation_result", "status", "note", "gazette_ocr_result", "gazette_ocr_note"]
NEAR = 0.85     # Gazette-OCR diagnostic: a fuzzy ratio from here up counts as "near" (OCR noise)
CONTEXT = 3
ACCEPTED_FILE = Path("data") / "consolidation_accepted_differences.csv"
ACCEPTED_COLUMNS = ["provision", "item", "before", "rebuilt_form", "india_code_form", "after", "cause", "ruling"]
AcceptKey = tuple[str, str, str, str, str]   # provision, before, rebuilt form, India Code form, after
PASSING = ("match", "accepted_editorial")


def load_accepted(root: Path) -> dict[AcceptKey, tuple[str, str]]:
    """(provision, before, rebuilt_form, india_code_form, after) -> (item, ruling), from the accepted-differences file
    (Hold H). FileNotFoundError naming the path when the file is missing; ValueError for wrong columns, a row with
    missing or extra fields, an empty provision, cause or ruling, or a repeated row."""
    path = Path(root) / ACCEPTED_FILE
    if not path.is_file():
        raise FileNotFoundError(f"no accepted-differences file {ACCEPTED_FILE.as_posix()} (required; it may hold the "
                                f"header only) at {path}")
    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames != ACCEPTED_COLUMNS:
            raise ValueError(f"{ACCEPTED_FILE.as_posix()}: columns must be {ACCEPTED_COLUMNS}, got {reader.fieldnames}")
        out: dict[AcceptKey, tuple[str, str]] = {}
        for r in reader:
            n = reader.line_num
            if None in r:
                raise ValueError(f"{ACCEPTED_FILE.as_posix()} line {n}: more fields than the {len(ACCEPTED_COLUMNS)} "
                                 "columns")
            if any(r[c] is None for c in ACCEPTED_COLUMNS):
                raise ValueError(f"{ACCEPTED_FILE.as_posix()} line {n}: fewer fields than the {len(ACCEPTED_COLUMNS)} "
                                 "columns")
            if not all(r[c].strip() for c in ("provision", "cause", "ruling")):
                raise ValueError(f"{ACCEPTED_FILE.as_posix()} line {n}: provision, cause and ruling must be filled")
            key = (r["provision"], r["before"], r["rebuilt_form"], r["india_code_form"], r["after"])
            if key in out:
                raise ValueError(f"{ACCEPTED_FILE.as_posix()} line {n}: repeated row {key}")
            out[key] = (r["item"].strip(), r["ruling"])
    return out


def _accepted(provision: str, diffs: list[tuple[str, str, str, str]],
              accepted: dict[AcceptKey, tuple[str, str]]) -> tuple[str, str, set[str]]:
    """(status, note suffix, items the matching rows name) of a section that differs: `accepted_editorial` only when
    every difference, with the three words before and after it, exactly matches an accepted row of the provision."""
    hits = [accepted.get((provision, pre, old, new, post)) for pre, old, new, post in diffs]
    found = [h for h in hits if h is not None]
    if diffs and len(found) == len(diffs):
        rulings = "; ".join(dict.fromkeys(r for _, r in found))
        return ("accepted_editorial", f" (all {len(diffs)} difference(s) accepted as editorial: {rulings}; "
                f"{ACCEPTED_FILE.as_posix()})", {i for i, _ in found if i})
    if found:
        return ("mismatch", f" ({len(found)} of {len(diffs)} difference(s) accepted as editorial; the others are not)",
                set())
    return "mismatch", "", set()


# ---------------------------------------------------------------------------------------------------- text loading

def _pages(root: Path, sid: str, ocr: bool = False) -> list[str]:
    d = Path(root) / "data_local" / "text" / sid
    if not d.is_dir():
        raise FileNotFoundError(f"no text folder data_local/text/{sid}/")
    pattern = "p[0-9][0-9][0-9].ocr.txt" if ocr else "p[0-9][0-9][0-9].txt"
    return [f.read_text(encoding="utf-8") for f in sorted(d.glob(pattern))]


def _lines_without_furniture(page: str) -> list[str]:
    """A page's lines without page numbers, running heads and India Code page marks."""
    out = []
    for ln in page.splitlines():
        t = ln.strip()
        if not t or re.fullmatch(r"\d{1,3}", t) or t == "IndiaCode" or "GAZETTE OF INDIA" in t:
            continue
        if re.fullmatch(r"\[Part II\W*|Sec\. 1\]", t):
            continue
        out.append(t)
    return out


def _india_code_body(pages: list[str]) -> str:
    """India Code text without page furniture and without the footnotes printed at the foot of each page."""
    keep = []
    for page in pages:
        lines = _lines_without_furniture(page)
        for i, t in enumerate(lines):
            if re.match(r"1\.\s+(?:Subs\.|Ins\.|The words|Omitted|Rep\.|Cl\.|Sub-s)", t):
                lines = lines[:i]
                break
        keep.extend(lines)
    text = " ".join(keep)
    text = re.sub(r"\d+\[", "", text)          # footnote anchor plus opening bracket
    text = text.replace("]", "")
    text = re.sub(r"\d*\s*\*(?:\s*\*)+", " ", text)  # omission marks
    return text


def _prs_body(pages: list[str]) -> str:
    text = " ".join(t for p in pages for t in _lines_without_furniture(p))
    return re.sub(r"@[^!@]*!", " ", text)     # "@ 4. % heading ! 4. heading" -> " 4. heading"


def _gazette_2009_body(pages: list[str]) -> str:
    return " ".join(t for p in pages for t in _lines_without_furniture(p))


def _strip_chapters(text: str) -> str:
    return re.sub(r"\bCHAPTER [IVXL]+\b(?:\s+[A-Z][A-Z,\-]*)+(?=\s)", " ", text)


def _collapse(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


# ------------------------------------------------------------------------------------------- structure: sections

# "4. Heading. - (1)", "9. Heading - Every" (no full stop), "27. Heading. - 1) Where" (no opening bracket) and
# "30. Village Officers, etc., to assist. - All" (full stops inside the heading); a hyphen inside a word
# ("post-mortem") is not the heading dash
HEADING = re.compile(r"(?<!\S)(\d{1,2}[A-D]?)\.\s+([A-Z][^–—]{2,160}?)\.?(?:\s*[–—]{1,2}|\s+-{1,2}|\.-{1,2})\s*"
                     r"(?=\(|\d\)|[A-Z])")


def sections(text: str) -> dict[str, str]:
    """Section id -> section text (heading included), in document order; the first heading of each id wins."""
    found = [(m.group(1), m.start()) for m in HEADING.finditer(text)]
    out: dict[str, str] = {}
    for i, (sid, start) in enumerate(found):
        end = found[i + 1][1] if i + 1 < len(found) else len(text)
        out.setdefault(sid, text[start:end].strip())
    return out


def _unit_start(text: str, uid: str, start: int = 0) -> int:
    """Start of the sub-section or clause `(uid)` in a section's comparison form: a marker preceded by the start, by
    punctuation, or by `(n)` heading text, never by the words "section" or "clause" (a cross-reference)."""
    u = re.escape(uid)
    m = re.compile(r"(?:^|(?<=[.;:,]\s)|(?<=[.;:,]))\(" + u + r"\)\s").search(text, start)
    if m is None:   # a last clause run on after "; or" / "; and" is preceded by the conjunction itself
        m = re.compile(r"(?:(?<=[;,] or )|(?<=[;,] and ))\(" + u + r"\)\s").search(text, start)
    return -1 if m is None else m.start()


def _next_uid(uid: str) -> str:
    return str(int(uid) + 1) if uid.isdigit() else uid[:-1] + chr(ord(uid[-1]) + 1)


def _unit_span(text: str, uid: str, upto: str | None = None) -> tuple[int, int] | None:
    """(start, end) of unit `uid` (or of the run uid..upto) in a comparison-form section; end = start of the next
    unit or the section end."""
    s = _unit_start(text, uid)
    if s < 0:
        return None
    last = upto or uid
    e = _unit_start(text, _next_uid(last), s + 1)
    return s, (len(text) if e < 0 else e)


# -------------------------------------------------------------------------------------- the amendments (A) to (N)

def serial_65_items(pages: list[str]) -> str:
    """Items (A) to (N) of serial 65 as one string (original characters, whitespace collapsed)."""
    keep = []
    for page in pages:
        lines = _lines_without_furniture(page)
        # the column heads "(1)" .. "(5)" printed at the top of every page of the Act's Schedule
        while lines and re.fullmatch(r"\(\d\)", lines[0]):
            lines = lines[1:]
        keep.extend(lines)
    text = _collapse(" ".join(keep))
    m = re.search(r"(?<!\S)65\.\s", text)
    if m is None:
        raise ValueError(f"{AMENDING}: serial 65 not found")
    a = text.find("(A) In section 2", m.end())
    o = text.find("(O) For the Schedule", a)
    if a < 0 or o < 0:
        raise ValueError(f"{AMENDING}: items (A) and (O) of serial 65 not found")
    return text[a:o].strip()


_ITEM = re.compile(r"\(([A-N])\)\s+(?=In section|For section)")
_SUB = re.compile(r"\((i|ii|iii|iv|v)\)\s+(?=in sub-section|in clause|for clause|after clause|for the word|after the words|"
                  r"after sub-section|in the opening)")
_Q = "[“‘\"']"
_QE = "[”’\"']"


def _new_text(s: str) -> str:
    s = s.strip()
    s = re.sub(r"^[“‘\"']", "", s)
    s = re.sub(r"[”’\"'][.;,]*$", "", s.strip())
    return s.strip()


def parse_ops(items_text: str) -> list[dict]:
    """One dict per amending operation: item, section, scope (sub-section / clause path), kind and words."""
    ops = []
    starts = list(_ITEM.finditer(items_text))
    for i, m in enumerate(starts):
        item = m.group(1)
        body = items_text[m.end():starts[i + 1].start() if i + 1 < len(starts) else len(items_text)].strip()
        sec = re.match(r"(?:In|For) sections? (\d+[A-D]?)(?: and (\d+[A-D]?))?", body)
        if sec is None:
            raise ValueError(f"item ({item}): no section named")
        if body.startswith("For sections"):
            new = re.search(r"shall be substituted, namely:[\s\u2014\u2013:-]*(.*)$", body).group(1)
            ops.append(dict(item=f"({item})", section=sec.group(1), scope=[], kind="substitute_sections",
                            sections=[sec.group(1), sec.group(2)], new=_new_text(new)))
            continue
        head = body[sec.end():]
        subs = list(_SUB.finditer(head))
        item_scope = _lead_scope(head[:subs[0].start()] if subs else "")
        parts = ([(f"({item})({s.group(1)})", head[s.end():subs[j + 1].start() if j + 1 < len(subs) else len(head)])
                  for j, s in enumerate(subs)] if subs else [(f"({item})", head)])
        for label, part in parts:
            ops.extend(_parse_part(label, sec.group(1), _collapse(part), item_scope))
    return ops


def _lead_scope(text: str) -> list[str]:
    """Unit ids of the leading "in sub-section (n), in clause (x)," words only (never words inside new text)."""
    lead = re.match(r"^[\s,—–-]*((?:in (?:sub-section|clause) \([0-9a-z]+\),?[\s—–-]*)*)", text)
    return re.findall(r"\(([0-9a-z]+)\)", lead.group(1))


def _parse_part(label: str, section: str, part: str, item_scope: list[str] | None = None) -> list[dict]:
    base = dict(item=label, section=section, scope=(item_scope or []) + _lead_scope(part))
    m = re.search(rf"for the words?(?:,? (?:figures|and figures|figures and brackets))?,? {_Q}(.+?){_QE},? the "
                  rf"words?(?:,? (?:figures|and figures|figures and letter)(?: and letter)?)? {_Q}(.+?){_QE} shall be "
                  rf"substituted", part)
    if m:
        return [dict(base, kind="substitute_words", old=m.group(1), new=m.group(2))]
    m = re.search(rf"after the words {_Q}(.+?){_QE},? the words {_Q}(.+?){_QE} shall be inserted", part)
    if m:
        return [dict(base, kind="insert_words", anchor=m.group(1), new=m.group(2))]
    m = re.search(rf"the words {_Q}(.+?){_QE} and the words {_Q}(.+?){_QE} shall be omitted", part)
    if m:
        return [dict(base, kind="omit_words", old=w) for w in (m.group(1), m.group(2))]
    m = re.search(r"for (?:clauses?|sub-sections?) ((?:\([0-9a-z]+\)(?:, | and )?)+), the following .*?shall be "
                  r"substituted, namely:[\s\u2014\u2013:-]*(.*)$", part)
    if m:
        ids = re.findall(r"\(([0-9a-z]+)\)", m.group(1))
        return [dict(base, kind="substitute_units", units=ids, new=_new_text(m.group(2)))]
    m = re.search(r"after (?:clause|sub-section) \(([0-9a-z]+)\), the following .*?shall be inserted, namely:[\s\u2014\u2013:-]*(.*)$",
                  part)
    if m:
        return [dict(base, kind="insert_units", after=m.group(1), new=_new_text(m.group(2)))]
    raise ValueError(f"{label}: amendment wording not recognised: {part[:120]!r}")


# --------------------------------------------------------------------------------------------- applying and check

def _scope_span(sec: str, scope: list[str]) -> tuple[int, int]:
    lo, hi = 0, len(sec)
    for uid in scope:
        sub = sec[lo:hi]
        span = _unit_span(sub, uid)
        if span is None:
            raise LookupError(f"({uid}) not found")
        lo, hi = lo + span[0], lo + span[1]
    return lo, hi


def apply_op(sec: str, op: dict) -> str:
    """The comparison-form section with one operation applied; LookupError when the base lacks its target."""
    kind = op["kind"]
    lo, hi = _scope_span(sec, op["scope"])
    region = sec[lo:hi]
    if kind in ("substitute_words", "omit_words", "insert_words"):
        target = norm(op["anchor"] if kind == "insert_words" else op["old"])
        n = region.count(target)
        if n != 1:
            raise LookupError(f"words {target!r} found {n} times in the 2009 text of the scope")
        if kind == "substitute_words":
            region = region.replace(target, norm(op["new"]))
        elif kind == "omit_words":
            region = region.replace(target, "")
        else:
            region = region.replace(target, f"{target} {norm(op['new'])}")
        return norm(sec[:lo] + region + sec[hi:])
    if kind == "substitute_units":
        span = _unit_span(region, op["units"][0], op["units"][-1])
        if span is None:
            raise LookupError(f"unit ({op['units'][0]}) not found")
        a, b = span
        return norm(sec[:lo] + region[:a] + norm(op["new"]) + " " + region[b:] + sec[hi:])
    if kind == "insert_units":
        span = _unit_span(region, op["after"])
        if span is None:
            raise LookupError(f"unit ({op['after']}) not found")
        b = span[1]
        return norm(sec[:lo] + region[:b] + " " + norm(op["new"]) + " " + region[b:] + sec[hi:])
    raise ValueError(kind)


def _diffs(expected: str, actual: str) -> list[tuple[str, str, str, str]]:
    """Every word-level difference as (words before, rebuilt words, India Code words, words after)."""
    a, b = expected.split(), actual.split()
    return [(" ".join(a[max(0, i1 - CONTEXT):i1]), " ".join(a[i1:i2]), " ".join(b[j1:j2]), " ".join(a[i2:i2 + CONTEXT]))
            for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
            if tag != "equal"]


def _diff_note(expected: str, actual: str) -> str:
    """Every word-level difference, each as rebuilt 'words' vs India Code 'words' with three words of context."""
    parts = [f"after '{pre}': rebuilt '{old or '(nothing)'}' vs India Code '{new or '(nothing)'}' (before '{post}')"
             for pre, old, new, post in _diffs(expected, actual)]
    return f"{len(parts)} word-level difference(s): " + " | ".join(parts)


# ------------------------------------------------------------------------------- Gazette-OCR diagnostic (P2-R32)

def _squash(s: str) -> str:
    """Letters, digits and brackets of the comparison form only: OCR joins and splits words and misreads marks."""
    return re.sub(r"[^a-z0-9()]", "", norm(s))


def gazette_ocr_sections(pages: list[str]) -> dict[str, str]:
    """Section id -> squashed text of the Gazette OCR. The Gazette prints headings in the margin, so a section starts
    at a line opening with its number and a full stop or comma ("27. (1) Where", "'33. Whoever", "31, If"). Of all
    such lines, the longest run whose numbers rise in page order is taken (Schedule items "1. Anthrax" and misread
    numbers fall out of it)."""
    text = "\n".join(pages)
    cands = [(int(m.group(1)), m.start()) for m in re.finditer(r"(?m)^\W{0,3}(\d{1,2})[.,](?:\s|$)", text)
             if 1 <= int(m.group(1)) <= 45]
    length, prev = [1] * len(cands), [-1] * len(cands)
    for j in range(len(cands)):
        for i in range(j):
            if cands[i][0] < cands[j][0] and length[i] + 1 > length[j]:
                length[j], prev[j] = length[i] + 1, i
    k = max(range(len(cands)), key=lambda x: (length[x], -x)) if cands else -1
    chain = []
    while k >= 0:
        chain.append(cands[k])
        k = prev[k]
    starts = [(str(n), pos) for n, pos in reversed(chain)]
    return {sid: _squash(text[st:(starts[i + 1][1] if i + 1 < len(starts) else len(text))])
            for i, (sid, st) in enumerate(starts)}


def _best(needle: str, hay: str) -> tuple[float, str]:
    """(ratio, span) of the window of `hay` closest to `needle` (1.0 when it occurs exactly)."""
    if not needle or needle in hay:
        return 1.0, needle
    best, span, n = 0.0, "", len(needle)
    for i in range(max(1, len(hay) - n + 1)):
        window = hay[i:i + n]
        sm = difflib.SequenceMatcher(None, needle, window, autojunk=False)
        if sm.real_quick_ratio() > best and sm.quick_ratio() > best:
            r = sm.ratio()
            if r > best:
                best, span = r, window
    return best, span


def _free(form: str, other: str, hay: str) -> bool:
    """Whether `form` occurs in `hay` other than inside an occurrence of `other` ("1)where" inside "(1)where")."""
    covers = [(m.start(), m.start() + len(other)) for m in re.finditer(re.escape(other), hay)] if other else []
    return any(not any(a <= m.start() and m.start() + len(form) <= b for a, b in covers)
               for m in re.finditer(re.escape(form), hay)) if form else False


def ocr_words(words: str, hay: str | None) -> tuple[str, str]:
    """Diagnostic for words an operation acts on: (result, note)."""
    if hay is None:
        return "section_not_found", "section not located in the Gazette OCR"
    ratio, span = _best(_squash(words), hay)
    result = "found" if ratio == 1.0 else ("near" if ratio >= NEAR else "not_found")
    return f"base_words_{result}", f"Gazette OCR, closest span (ratio {ratio:.2f}): '{span}'"


def ocr_differences(diffs: list[tuple[str, str, str, str]], hay: str | None) -> tuple[str, str]:
    """Diagnostic for the differences of a section that does not match: which form the Gazette OCR has, each
    difference read with the three words after it (not before: the Gazette's marginal headings break that side)."""
    if hay is None:
        return "section_not_found", "section not located in the Gazette OCR"
    verdicts, parts = [], []
    for pre, old, new, post in diffs:
        rb, ic = _squash(f"{old} {post}"), _squash(f"{new} {post}")
        rb_in, ic_in = _free(rb, ic, hay), _free(ic, rb, hay)
        if rb == ic:
            v = "punctuation_or_spacing_only"
            parts.append(f"'{old}' vs '{new}': the forms differ only in marks or spacing, which the OCR lookup ignores")
        elif rb_in != ic_in:
            v = "rebuilt_form" if rb_in else "india_code_form"
            parts.append(f"'{old}' vs '{new}': Gazette OCR has the {v.replace('_', ' ')}")
        else:
            (r1, s1), (r2, s2) = _best(rb, hay), _best(ic, hay)
            v = "both_forms" if rb_in else ("neither_form" if max(r1, r2) < NEAR else
                                            ("near_rebuilt_form" if r1 > r2 else
                                             "near_india_code_form" if r2 > r1 else "tie"))
            parts.append(f"'{old}' vs '{new}': {v.replace('_', ' ')} (rebuilt {r1:.2f} '{s1}'; India Code {r2:.2f} "
                         f"'{s2}')")
        verdicts.append(v)
    result = verdicts[0] if len(set(verdicts)) == 1 else "mixed"
    return result, " | ".join(parts)


def _provision(op: dict) -> str:
    return f"s.{op['section']}" + "".join(f"({u})" for u in op["scope"])


def check(root: Path) -> tuple[list[dict], str]:
    """Rows of the check and the note on which 2009 copy was used."""
    root = Path(root)
    accepted = load_accepted(root)
    ops = parse_ops(serial_65_items(_pages(root, AMENDING)))
    gaz = _gazette_2009_body(_pages(root, GAZETTE_2009))
    if gaz.strip():
        base_text, base_note = gaz, f"2009 base: {GAZETTE_2009} (Gazette text)"
    else:
        base_text = _prs_body(_pages(root, PRS_2009))
        base_note = (f"2009 base: {PRS_2009} (PRS copy, native text), because the native text of {GAZETTE_2009} "
                     "is empty (P2-R30); the Gazette OCR is a diagnostic only (P2-R32)")
    base = {k: norm(v) for k, v in sections(_collapse(_strip_chapters(base_text))).items()}
    ocr_pages = _pages(root, GAZETTE_2009, ocr=True)
    ocr = gazette_ocr_sections(ocr_pages) if any(p.strip() for p in ocr_pages) else None
    ic = {k: norm(v) for k, v in sections(_collapse(_strip_chapters(_india_code_body(_pages(root, INDIA_CODE)))))
          .items()}
    rows: list[dict] = []
    by_section: dict[str, list[dict]] = {}
    for op in ops:
        by_section.setdefault(op["section"], []).append(op)
    for sid, sops in by_section.items():
        if sops[0]["kind"] == "substitute_sections":
            new = sections(_collapse(sops[0]["new"]))
            for nsid, ntext in new.items():
                prov = f"s.{nsid}"
                na = dict(gazette_ocr_result="not_applicable",
                          gazette_ocr_note="the section text comes from the amending Act, not the 2009 text")
                if nsid not in ic:
                    rows.append(dict(provision=prov, item=sops[0]["item"], status="not_found",
                                     note=f"s.{nsid} not found in the India Code text", **na))
                elif norm(ntext) == ic[nsid]:
                    rows.append(dict(provision=prov, item=sops[0]["item"], status="match",
                                     note="section text as substituted or inserted by the item", **na))
                else:
                    status, suffix, _ = _accepted(prov, _diffs(norm(ntext), ic[nsid]), accepted)
                    rows.append(dict(provision=prov, item=sops[0]["item"], status=status,
                                     note=_diff_note(norm(ntext), ic[nsid]) + suffix, **na))
            continue
        items = " ".join(o["item"] for o in sops)
        if sid not in base or sid not in ic:
            where = "2009 text" if sid not in base else "India Code text"
            rows.append(dict(provision=f"s.{sid}", item=items, status="not_found",
                             note=f"s.{sid} not found in the {where}", gazette_ocr_result="not_applicable",
                             gazette_ocr_note=""))
            continue
        hay = None if ocr is None else ocr.get(sid)
        expected, failed = base[sid], []
        op_rows = []
        for op in sops:
            words = op.get("old") or op.get("anchor")
            if ocr is None:
                diag = ("no_ocr_text", f"no OCR text for {GAZETTE_2009}")
            elif words:
                diag = ocr_words(words, hay)
            else:
                diag = ("not_applicable", "the operation replaces or inserts whole units; no 2009 words to look up")
            try:
                expected = apply_op(expected, op)
                result, note = "applied", op["kind"]
            except LookupError as exc:
                failed.append(op["item"])
                result, note = "base_words_not_found", f"{op['kind']}: {exc}"
            op_rows.append(dict(provision=_provision(op), item=op["item"], operation_result=result, status=result,
                                note=note, gazette_ocr_result=diag[0], gazette_ocr_note=diag[1]))
        if expected == ic[sid]:
            status, note = "match", "whole section: India Code text equals the rebuilt text"
            diag, items_named = ("not_applicable", "no difference to look up"), set()
        else:
            status, suffix, items_named = _accepted(f"s.{sid}", _diffs(expected, ic[sid]), accepted)
            note = "whole section: " + _diff_note(expected, ic[sid]) + suffix
            diag = (("no_ocr_text", f"no OCR text for {GAZETTE_2009}") if ocr is None
                    else ocr_differences(_diffs(expected, ic[sid]), hay))
        if failed:
            note += f" (items {', '.join(failed)} could not be applied)"
        # an operation row that applied takes its section's result; its own result stays in operation_result
        for r in op_rows:
            if r["operation_result"] == "applied":
                r["status"], r["note"] = status, f"{r['note']} applied; section result: see the whole-section row"
            elif status == "accepted_editorial" and r["item"] in items_named:   # Hold H: the row names the item
                r["status"] = status
                r["note"] += (f"; covered by the section's accepted difference, whose row names item {r['item']} "
                              "(see the whole-section row)")
        rows.extend(op_rows)
        rows.append(dict(provision=f"s.{sid}", item=items, operation_result="", status=status, note=note,
                         gazette_ocr_result=diag[0], gazette_ocr_note=diag[1]))
    for r in rows:
        r.setdefault("operation_result", "")
    return rows, base_note


def main(argv: list[str] | None = None, root: Path = REPO_ROOT) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", default="full", choices=["full"])
    args = ap.parse_args(argv)
    try:
        rows, base_note = check(root)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    out = Path(root) / "outputs" / args.run / "consolidation_check.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    rows = [dict(r, note=f"{r['note']} [{base_note}]") for r in rows]
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    bad = [r for r in rows if r["status"] not in PASSING]
    ok_editorial = [r for r in rows if r["status"] == "accepted_editorial"]
    print(base_note)
    for r in ok_editorial:
        print(f"ACCEPTED (editorial): {r['provision']} {r['item']}: {r['note']}")
    for r in bad:
        print(f"NOT MATCHED: {r['provision']} {r['item']}: {r['status']}: {r['note']}")
    n_match = len(rows) - len(bad) - len(ok_editorial)
    print(f"{len(rows)} rows; {n_match} match; {len(ok_editorial)} accepted_editorial; {len(bad)} not matched -> "
          f"{out.relative_to(root)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
