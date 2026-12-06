"""Verify the India Code consolidated text of Act 27 of 2009 against the two Gazettes (author decision of 6 Dec 2026).

For every provision that Act 8 of 2026, Schedule serial 65, items (A) to (N) amends (read from the registered Gazette
text of `jan_vishwas_act_2026`), the expected in-force text is rebuilt: the 2009 text of the section with the
amending words applied. The 2009 text is the Gazette copy (`pcicda_act_2009_gazette`); when its native text is empty,
the PRS copy (`pcicda_act_2009`) is used and the note says so. The rebuilt section is compared with the same section
of the India Code text (`indiacode_pcicda_2009_as_on_2026_07_01`), word for word after normalising:
- whitespace, letter case and quotation marks (all quote characters compared as one);
- dashes and hyphens, compared as spaces (the copies differ in "in charge" / "in-charge" and "- (1)" / "—(1)");
- India Code's footnote anchors ("1[", "]") and omission marks ("***"), page numbers, running heads and footnotes;
  the PRS copy's "@ ... % ... !" heading duplicates and chapter headings.

Writes outputs/<run>/consolidation_check.csv (provision, item, status, note) and exits 1 when any row is not
`match`, printing each such row. A mismatch is reported, never resolved: no text is changed.

Status values: `match`; `mismatch` (the India Code text differs from the rebuilt text; the note shows where);
`base_words_not_found` (the words the amendment acts on are not in the 2009 text, so it cannot be applied);
`not_found` (the provision could not be located in a text).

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
COLUMNS = ["provision", "item", "status", "note"]
CONTEXT = 3


# ---------------------------------------------------------------------------------------------------- text loading

def _pages(root: Path, sid: str) -> list[str]:
    d = Path(root) / "data_local" / "text" / sid
    if not d.is_dir():
        raise FileNotFoundError(f"no text folder data_local/text/{sid}/")
    return [f.read_text(encoding="utf-8") for f in sorted(d.glob("p[0-9][0-9][0-9].txt"))]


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


def _diff_note(expected: str, actual: str) -> str:
    """Every word-level difference, each as rebuilt 'words' vs India Code 'words' with two words of context."""
    a, b = expected.split(), actual.split()
    parts = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag == "equal":
            continue
        pre = " ".join(a[max(0, i1 - CONTEXT):i1])
        post = " ".join(a[i2:i2 + CONTEXT])
        old = " ".join(a[i1:i2]) or "(nothing)"
        new = " ".join(b[j1:j2]) or "(nothing)"
        parts.append(f"after '{pre}': rebuilt '{old}' vs India Code '{new}' (before '{post}')")
    return f"{len(parts)} word-level difference(s): " + " | ".join(parts)


def _provision(op: dict) -> str:
    return f"s.{op['section']}" + "".join(f"({u})" for u in op["scope"])


def check(root: Path) -> tuple[list[dict], str]:
    """Rows of the check and the note on which 2009 copy was used."""
    root = Path(root)
    ops = parse_ops(serial_65_items(_pages(root, AMENDING)))
    gaz = _gazette_2009_body(_pages(root, GAZETTE_2009))
    if gaz.strip():
        base_text, base_note = gaz, f"2009 base: {GAZETTE_2009} (Gazette text)"
    else:
        base_text = _prs_body(_pages(root, PRS_2009))
        base_note = (f"2009 base: {PRS_2009} (PRS copy), because the native text of {GAZETTE_2009} is empty")
    base = {k: norm(v) for k, v in sections(_collapse(_strip_chapters(base_text))).items()}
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
                if nsid not in ic:
                    rows.append(dict(provision=prov, item=sops[0]["item"], status="not_found",
                                     note=f"s.{nsid} not found in the India Code text"))
                elif norm(ntext) == ic[nsid]:
                    rows.append(dict(provision=prov, item=sops[0]["item"], status="match",
                                     note="section text as substituted or inserted by the item"))
                else:
                    rows.append(dict(provision=prov, item=sops[0]["item"], status="mismatch",
                                     note=_diff_note(norm(ntext), ic[nsid])))
            continue
        items = " ".join(o["item"] for o in sops)
        if sid not in base or sid not in ic:
            where = "2009 text" if sid not in base else "India Code text"
            rows.append(dict(provision=f"s.{sid}", item=items, status="not_found", note=f"s.{sid} not found in the {where}"))
            continue
        expected, failed = base[sid], []
        for op in sops:
            try:
                expected = apply_op(expected, op)
                rows.append(dict(provision=_provision(op), item=op["item"], status="applied", note=op["kind"]))
            except LookupError as exc:
                failed.append(op["item"])
                rows.append(dict(provision=_provision(op), item=op["item"], status="base_words_not_found",
                                 note=f"{op['kind']}: {exc}"))
        if expected == ic[sid]:
            status, note = "match", "whole section: India Code text equals the rebuilt text"
        else:
            status, note = "mismatch", "whole section: " + _diff_note(expected, ic[sid])
        if failed:
            note += f" (items {', '.join(failed)} could not be applied)"
        rows.append(dict(provision=f"s.{sid}", item=items, status=status, note=note))
    # a per-operation row takes the result of its whole-section comparison
    final = {r["provision"].split("(")[0]: r["status"] for r in rows if r["note"].startswith("whole section")}
    for r in rows:
        if r["status"] == "applied":
            r["status"] = final[r["provision"].split("(")[0]]
            r["note"] = f"{r['note']}; see the whole-section row"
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
    bad = [r for r in rows if r["status"] != "match"]
    print(base_note)
    for r in bad:
        print(f"NOT MATCHED: {r['provision']} {r['item']}: {r['status']}: {r['note']}")
    print(f"{len(rows)} rows; {len(rows) - len(bad)} match; {len(bad)} not matched -> {out.relative_to(root)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
