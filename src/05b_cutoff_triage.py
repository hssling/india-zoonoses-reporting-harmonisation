"""Triage the cut-off re-check's `changed` rows: compare the extracted text of the archived and the re-fetched copy.

Run: python -I src/05b_cutoff_triage.py . cutoff_recheck_2026-12-09.csv  (DEV-21; read-only)
Prints, per changed row: kind, words old/new, word-level similarity, whether any inserted/deleted word chunk
contains a substantive keyword, and the first few differing chunks.
"""
import difflib
import re
import sys
from pathlib import Path

import pandas as pd

root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "src"))
from zrh.sources import _TextExtractor, sniff_kind  # noqa: E402

KEY = re.compile(r"rabi|brucell|scrub|typhus|notif|zoono|disease|epidemic|surveillance|idsp|ihip|schedule|"
                 r"gazette|order|act\b|amend|repeal", re.I)


def words(path: Path) -> list[str]:
    if sniff_kind(path) == "html":
        p = _TextExtractor()
        p.feed(path.read_bytes().decode("utf-8", errors="replace"))
        text = " ".join(p.parts)
    else:
        import fitz
        with fitz.open(path) as doc:
            text = " ".join(page.get_text() for page in doc)
    return re.sub(r"\s+", " ", text).strip().split(" ")


res = pd.read_csv(root / "data" / sys.argv[2], dtype=str, keep_default_na=False)
reg = pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False)
cap = pd.read_csv(root / "data" / "reference_captures.csv", dtype=str, keep_default_na=False)
local = dict(zip(reg["source_id"], reg["local_file"])) | dict(zip(cap["capture_id"], cap["local_file"]))
print(res["status"].value_counts().to_dict())
for r in res[res["status"] == "changed"].itertuples():
    old_p, new_p = root / local[r.source_or_capture_id], root / r.new_file
    try:
        a, b = words(old_p), words(new_p)
    except Exception as exc:  # report, keep going
        print(f"\n## {r.source_or_capture_id}: could not extract ({type(exc).__name__}: {exc})")
        continue
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    chunks = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            chunks.append((op, " ".join(a[i1:i2])[:160], " ".join(b[j1:j2])[:160]))
    subst = [c for c in chunks if KEY.search(c[1] + " " + c[2])]
    print(f"\n## {r.source_or_capture_id} [{r.kind}] words {len(a)}->{len(b)} similarity {sm.ratio():.4f} "
          f"chunks {len(chunks)} keyword-chunks {len(subst)} affected: {r.affected_rows or '-'}")
    for op, x, y in (subst or chunks)[:4]:
        print(f"   {op}: OLD «{x}» NEW «{y}»")
