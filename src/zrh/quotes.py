"""Verify that each extracted quote is verbatim on the cited physical PDF page.

Page texts live in text_dir/<source_id>/pNNN.txt (native) and, for image-only pages,
pNNN.ocr.txt (OCR). Matching is on normalised text (NFKC, ASCII quotes/dashes, collapsed
whitespace, lowercase), so line breaks and typographic marks do not cause false failures.
"""
from __future__ import annotations

import os
import re
import unicodedata
from pathlib import Path

import pandas as pd

TESSDATA = "C:/Program Files/Tesseract-OCR/tessdata"
_MAP = str.maketrans({
    "\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'",
    "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u2033": '"',
    "\u2010": "-", "\u2011": "-", "\u2012": "-", "\u2013": "-", "\u2014": "-", "\u2015": "-",
    "\u2212": "-", "\u00ad": "",
})


def normalise(s: str) -> str:
    text = unicodedata.normalize("NFKC", str(s)).translate(_MAP)
    return re.sub(r"\s+", " ", text).strip().lower()


MIN_QUOTE_WORDS = 5
MIN_QUOTE_CHARS = 25


def _contains(q: str, text: str) -> bool:
    """Token-boundary match: the quote may not start or end inside a longer word."""
    return re.search(r"(?<!\w)" + re.escape(q) + r"(?!\w)", text) is not None


def _read(path: Path) -> str:
    return normalise(path.read_text(encoding="utf-8")) if path.exists() else ""


def _page_texts(sdir: Path, page: int) -> tuple[str, str]:
    return _read(sdir / f"p{page:03d}.txt"), _read(sdir / f"p{page:03d}.ocr.txt")


def verify_quote(quote: str, source_id: str, pdf_page: int, text_dir: Path) -> str:
    sdir = Path(text_dir) / source_id
    q = normalise(quote)
    if len(q.split()) < MIN_QUOTE_WORDS or len(q) < MIN_QUOTE_CHARS:
        return "too_short"
    native, ocr = _page_texts(sdir, int(pdf_page))
    if not native and not ocr:
        return "no_text"
    if _contains(q, native):
        return "ok"
    if _contains(q, ocr):
        return "ok_ocr"
    pages = sorted({int(m.group(1)) for f in sdir.glob("p*.txt")
                    if (m := re.fullmatch(r"p(\d+)(?:\.ocr)?\.txt", f.name))})
    for n in pages:
        if n == int(pdf_page):
            continue
        if any(_contains(q, t) for t in _page_texts(sdir, n)):
            return f"found_other_page:{n}"
    return "not_found"


def verify_facts(df: pd.DataFrame, text_dir: Path) -> pd.DataFrame:
    out = df.copy()
    out["quote_check"] = [verify_quote(q, s, p, text_dir)
                          for q, s, p in zip(out["quote"], out["source_id"], out["pdf_page"])]
    return out


def _ocr_page(page) -> str:
    os.environ.setdefault("TESSDATA_PREFIX", TESSDATA)
    tp = page.get_textpage_ocr(language="eng", dpi=300, full=True, tessdata=TESSDATA)
    return page.get_text(textpage=tp)


def _image_fraction(page) -> float:
    """Fraction of the page area covered by embedded images (boxes clipped to the page, capped at 1)."""
    area = page.rect.get_area()
    if area <= 0:
        return 0.0
    total = 0.0
    for info in page.get_image_info():
        box = fitz_rect(info["bbox"]) & page.rect
        if not box.is_empty:
            total += box.get_area()
    return min(total, area) / area


def fitz_rect(bbox):
    import fitz
    return fitz.Rect(bbox)


def ocr_sparse_pages(source_id: str, pdf_path: Path, text_dir: Path, min_chars: int = 50,
                     min_image_frac: float = 0.30) -> list[int]:
    """OCR pages with < min_chars non-whitespace native chars OR images covering >= min_image_frac.

    Writes pNNN.ocr.txt; never touches pNNN.txt.
    """
    import fitz
    sdir = Path(text_dir) / source_id
    sdir.mkdir(parents=True, exist_ok=True)
    done: list[int] = []
    with fitz.open(pdf_path) as doc:
        for i, page in enumerate(doc, start=1):
            native = sdir / f"p{i:03d}.txt"
            text = native.read_text(encoding="utf-8") if native.exists() else ""
            if len(re.sub(r"\s+", "", text)) >= min_chars and _image_fraction(page) < min_image_frac:
                continue
            (sdir / f"p{i:03d}.ocr.txt").write_text(_ocr_page(page), encoding="utf-8")
            done.append(i)
    return done
