import shutil
from pathlib import Path

import fitz
import pytest

from zrh.quotes import normalise, ocr_sparse_pages, verify_facts, verify_quote

TESS = Path("C:/Program Files/Tesseract-OCR/tessdata")


def _pages(tmp_path, *texts, sid="src"):
    d = tmp_path / sid
    d.mkdir(parents=True, exist_ok=True)
    for i, t in enumerate(texts, start=1):
        (d / f"p{i:03d}.txt").write_text(t, encoding="utf-8")
    return tmp_path


def test_normalise():
    assert normalise("It\u2019s  a \u201cX\u201d \u2013 y\n z") == 'it\'s a "x" - y z'


def test_verify_quote_ok_across_line_breaks(tmp_path):
    t = _pages(tmp_path, "Rabies is a\nnotifiable disease")
    assert verify_quote("Rabies is a notifiable disease", "src", 1, t) == "ok"


def test_verify_quote_curly_quotes(tmp_path):
    t = _pages(tmp_path, "Aujeszky\u2019s disease is listed")
    assert verify_quote("Aujeszky's disease is listed", "src", 1, t) == "ok"


def test_verify_quote_wrong_page(tmp_path):
    t = _pages(tmp_path, "nothing here", "the unique sentence")
    assert verify_quote("the unique sentence", "src", 1, t) == "found_other_page:2"


def test_verify_quote_hallucinated(tmp_path):
    t = _pages(tmp_path, "abc")
    assert verify_quote("not in the page", "src", 1, t) == "not_found"


def test_verify_quote_no_text_and_empty_quote(tmp_path):
    t = _pages(tmp_path, "abc", "   ")
    assert verify_quote("abc", "src", 5, t) == "no_text"
    assert verify_quote("abc", "src", 2, t) == "no_text"
    assert verify_quote("abc", "missing_source", 1, t) == "no_text"
    assert verify_quote("   ", "src", 1, t) == "not_found"


def test_verify_quote_ocr_fallback(tmp_path):
    t = _pages(tmp_path, "", "other text")
    (tmp_path / "src" / "p001.ocr.txt").write_text("Annex 2 Smallpox", encoding="utf-8")
    assert verify_quote("annex 2 smallpox", "src", 1, t) == "ok_ocr"
    assert verify_quote("annex 2 smallpox", "src", 2, t) == "found_other_page:1"
    # native text is checked first
    (tmp_path / "src" / "p001.txt").write_text("Annex 2 Smallpox", encoding="utf-8")
    assert verify_quote("annex 2 smallpox", "src", 1, t) == "ok"


def test_verify_facts_adds_column(tmp_path):
    import pandas as pd
    t = _pages(tmp_path, "good quote here")
    df = pd.DataFrame({"quote": ["good quote here", "bad"], "source_id": ["src", "src"],
                       "pdf_page": [1, 1]})
    out = verify_facts(df, t)
    assert list(out["quote_check"]) == ["ok", "not_found"]
    assert "quote_check" not in df.columns


def _blank_pdf(path, with_image_text=None):
    doc = fitz.open()
    doc.new_page().insert_text((72, 72), "This page has plenty of selectable native text "
                                          "so it is never sparse at all.", fontsize=11)
    p2 = doc.new_page(width=600, height=200)
    if with_image_text:
        src = fitz.open()
        sp = src.new_page(width=600, height=200)
        sp.insert_text((20, 100), with_image_text, fontsize=36)
        pix = sp.get_pixmap(dpi=150)
        p2.insert_image(p2.rect, pixmap=pix)
    doc.save(path)
    doc.close()


def test_ocr_skips_dense_pages_and_never_overwrites(tmp_path, monkeypatch):
    pdf = tmp_path / "a.pdf"
    _blank_pdf(pdf)
    tdir = tmp_path / "text"
    (tdir / "s").mkdir(parents=True)
    (tdir / "s" / "p001.txt").write_text("x" * 100, encoding="utf-8")
    (tdir / "s" / "p002.txt").write_text("", encoding="utf-8")
    calls = []
    import zrh.quotes as Q
    monkeypatch.setattr(Q, "_ocr_page", lambda page: calls.append(page.number) or "ocr text")
    assert ocr_sparse_pages("s", pdf, tdir) == [2]
    assert calls == [1]
    assert (tdir / "s" / "p002.ocr.txt").read_text(encoding="utf-8") == "ocr text"
    assert not (tdir / "s" / "p001.ocr.txt").exists()
    assert (tdir / "s" / "p002.txt").read_text(encoding="utf-8") == ""


@pytest.mark.skipif(not TESS.exists(), reason="Tesseract not installed")
def test_ocr_real_image_page(tmp_path):
    pdf = tmp_path / "img.pdf"
    _blank_pdf(pdf, with_image_text="Smallpox Poliomyelitis")
    tdir = tmp_path / "text"
    (tdir / "s").mkdir(parents=True)
    (tdir / "s" / "p001.txt").write_text("y" * 100, encoding="utf-8")
    (tdir / "s" / "p002.txt").write_text("", encoding="utf-8")
    assert ocr_sparse_pages("s", pdf, tdir) == [2]
    assert verify_quote("smallpox poliomyelitis", "s", 2, tdir) == "ok_ocr"


def _text_plus_image_pdf(path, img_w, img_h):
    doc = fitz.open()
    pg = doc.new_page(width=600, height=800)
    pg.insert_text((72, 72), "A full line of selectable native text, comfortably over fifty characters.",
                   fontsize=9)
    src = fitz.open()
    sp = src.new_page(width=img_w, height=img_h)
    sp.draw_rect(sp.rect, fill=(0.5, 0.5, 0.5))
    pg.insert_image(fitz.Rect(10, 100, 10 + img_w, 100 + img_h), pixmap=sp.get_pixmap(dpi=36))
    doc.save(path)
    doc.close()


@pytest.mark.parametrize("w,h,selected", [(500, 600, True), (60, 40, False)])
def test_ocr_selects_by_image_fraction(tmp_path, monkeypatch, w, h, selected):
    pdf = tmp_path / "i.pdf"
    _text_plus_image_pdf(pdf, w, h)
    tdir = tmp_path / "text"
    (tdir / "s").mkdir(parents=True)
    (tdir / "s" / "p001.txt").write_text("z" * 100, encoding="utf-8")
    import zrh.quotes as Q
    monkeypatch.setattr(Q, "_ocr_page", lambda page: "ocr")
    assert ocr_sparse_pages("s", pdf, tdir) == ([1] if selected else [])
    assert (tdir / "s" / "p001.txt").read_text(encoding="utf-8") == "z" * 100
