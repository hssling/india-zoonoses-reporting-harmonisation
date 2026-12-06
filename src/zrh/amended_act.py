"""The animal-side statute as amended (deviation DEV-9; author decision of 6 Dec 2026; fix round 1 (c)).

Act 27 of 2009 is in force as amended by Act 8 of 2026, Schedule serial 65. Two checks keep the superseded 2009
wording out of the animal-side facts:

1. An animal fact citing a 2009 copy of the Act (`pcicda_act_2009`, `pcicda_act_2009_gazette`) may not quote words
   that serial 65 replaced. The replaced words are the literal "for the words ..." phrases of items (B) to (N),
   kept in data/serial65_replaced_words.csv; `match_text` is the part of them (or, for the one-word phrase of item
   (D)(ii), the 2009 words around it) that occurs once in the 2009 Act, so a quote of another provision is not
   caught. Quotes are compared after `norm` (case, whitespace, quote marks and dashes ignored).
2. An animal dimension-1 `schedule` row cites the Schedule substituted by serial 65, item (O): `jan_vishwas_act_2026`,
   the India Code citation copy `indiacode_pcicda_2009_as_on_2026_07_01`, or a registered section-38 notification.
3. Citation copy rule R8 as ruled by P2-R30: OCR text is not a text extract, so while `pcicda_act_2009_gazette` has
   no native text (its pages are OCR only), an animal fact cites the PRS copy `pcicda_act_2009`, not the Gazette
   copy. The Gazette OCR serves only the stage A historical Schedule and the consolidation check.

zrh.passcheck runs both as extraction-rule checks: a full run fails closed naming the row's csv_line; the released
pilot passes are only flagged (R65).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

import pandas as pd

from zrh import REPO_ROOT
from zrh.capture import base_source_id
from zrh.schema import ELEMENT_NOT_SUPPORTED

AMENDING = "jan_vishwas_act_2026"
INDIA_CODE = "indiacode_pcicda_2009_as_on_2026_07_01"
PRS_2009, GAZETTE_2009 = "pcicda_act_2009", "pcicda_act_2009_gazette"
COPIES_2009 = (PRS_2009, GAZETTE_2009)
# Section-38 notifications (manual 2.2, rank 1, "when registered"): none registered on 6 Dec 2026. List each here
# when it is registered; a schedule row may then cite it.
S38_NOTIFICATIONS: tuple[str, ...] = ()
REPLACED_WORDS = REPO_ROOT / "data" / "serial65_replaced_words.csv"
QUOTES = "‘’“”„‟′″'`\""
DASHES = "‐‑‒–—―−-"


def norm(s: str) -> str:
    """Comparison form: NFKC; one quote character; dashes and hyphens as spaces; lower case; whitespace collapsed
    (none before , . ; : ) and none after ( )."""
    s = unicodedata.normalize("NFKC", str(s))
    s = re.sub(f"[{re.escape(QUOTES)}]", '"', s)
    s = re.sub(f"[{re.escape(DASHES)}]", " ", s)
    s = re.sub(r"\s+", " ", s.lower())
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    s = re.sub(r"([(])\s+", r"\1", s)
    return s.strip()


def read_replaced_words(path: Path | str = REPLACED_WORDS) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def has_native_text(text_dir: Path | str, source_id: str) -> bool:
    """Whether any native page file data_local/text/<source_id>/pNNN.txt holds text (OCR files do not count)."""
    d = Path(text_dir) / source_id
    return d.is_dir() and any(f.read_text(encoding="utf-8").strip() for f in d.glob("p[0-9][0-9][0-9].txt"))


def dev9_issues(facts: pd.DataFrame, replaced: pd.DataFrame | None = None,
                text_dir: Path | str | None = None) -> list[dict]:
    """Animal facts rows that quote replaced 2009 words, `schedule` rows that do not cite the substituted
    Schedule, and (with `text_dir`, the data_local/text folder) rows citing the 2009 Gazette copy while it has no
    native text (R8 as ruled by P2-R30); [] when there are none. Rows adjudicated `element_not_supported` are not facts and are skipped. Each
    issue names the row by `csv_line` (1-based, header = line 1), as zrh.governing does."""
    rw = read_replaced_words() if replaced is None else replaced
    phrases = [(r["item"], r["provision"], norm(r["match_text"])) for r in rw.to_dict("records")]
    schedule_sources = (AMENDING, INDIA_CODE) + tuple(S38_NOTIFICATIONS)
    gazette_ocr_only = text_dir is not None and not has_native_text(text_dir, GAZETTE_2009)
    out = []
    for i, r in facts.iterrows():
        if str(r["side"]) != "animal" or str(r.get("value", "")) == ELEMENT_NOT_SUPPORTED:
            continue
        sid = base_source_id(str(r["source_id"]))
        issues = []
        if str(r["dimension"]) == "1" and str(r["element"]) == "schedule" and sid not in schedule_sources:
            issues.append(f"an animal schedule row cites the Schedule substituted by serial 65, item (O): one of "
                          f"{', '.join(schedule_sources)}, not {sid!r} (manual 2.2, 6.1)")
        if sid == GAZETTE_2009 and gazette_ocr_only:
            issues.append(f"{GAZETTE_2009} has OCR text only, which is not a text extract under the citation copy "
                          f"rule R8 (ruling P2-R30): cite {PRS_2009} (manual 2.2)")
        if sid in COPIES_2009:
            q = norm(r["quote"])
            hits = [f"{item} ({prov}): '{text}'" for item, prov, text in phrases if text in q]
            if hits:
                issues.append(f"the quote contains words serial 65 replaced ({'; '.join(hits)}); quote the "
                              f"in-force wording from {INDIA_CODE} or {AMENDING} (manual 2.2)")
        if issues:
            out.append({"csv_line": int(i) + 2 if str(i).isdigit() else str(i), "disease_id": str(r["disease_id"]),
                        "side": "animal", "dimension": str(r["dimension"]), "element": str(r["element"]),
                        "source_id": str(r["source_id"]), "pdf_page": str(r["pdf_page"]),
                        "issue": "DEV-9: " + " AND ".join(issues)})
    return out


def dev9_problems(facts: pd.DataFrame, replaced: pd.DataFrame | None = None,
                  text_dir: Path | str | None = None) -> list[str]:
    """dev9_issues as messages, one per row."""
    return [f"facts csv_line {g['csv_line']} ({g['disease_id']} {g['side']} dimension {g['dimension']} "
            f"{g['element'] or '-'}, {g['source_id']} p{g['pdf_page']}): {g['issue']}"
            for g in dev9_issues(facts, replaced, text_dir)]
