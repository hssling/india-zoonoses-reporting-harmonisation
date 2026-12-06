"""Task 4e: spreadsheet and csv author files for the `wahis_animal_reports` and `taylor_2001` reference targets.
Tiny synthetic files in tmp_path only; no network."""
import io
import sys
import types

import openpyxl
import pandas as pd

from zrh import capture as C
from zrh.capture import CAPTURE_COLUMNS, capture_one, run_targets, sheet_pages, validate_captures
from zrh.sources import sha256_file

REGISTER = pd.DataFrame([{"source_id": s, "side": "benchmark", "fetch_method": "portal"}
                         for s in ("wahis_animal_reports", "taylor_2001", "woah_disease_pages",
                                   "pubmed_india_2016_2026")])


def _target(source_id="wahis_animal_reports", disease_id="india_six_monthly_2016_2026", expect="xlsx"):
    return {"source_id": source_id, "disease_id": disease_id, "url": "https://example.test/x", "expect": expect}


def _xlsx(sheets: dict) -> bytes:
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for name, rows in sheets.items():
        ws = wb.create_sheet(name)
        for r in rows:
            ws.append(r)
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()


def _author(tmp_path, cid, ext, data: bytes):
    d = tmp_path / "data_raw" / "author_downloads"
    d.mkdir(parents=True, exist_ok=True)
    p = d / f"{cid}.{ext}"
    p.write_bytes(data)
    return p


def _pages(tmp_path, cid):
    tdir = tmp_path / "data_local" / "text" / cid
    return [p.read_text(encoding="utf-8") for p in sorted(tdir.glob("p*.txt"))]


def test_allowed_expects_per_source():
    assert C.target_expects("wahis_animal_reports") == ("pdf", "html", "xlsx", "csv")
    assert C.target_expects("taylor_2001") == ("pdf", "html", "xlsx", "xls", "csv")
    assert C.target_expects("woah_disease_pages") == ("pdf", "html")
    assert C.target_expects("pubmed_india_2016_2026") == ("xml",)


def test_other_sources_still_refuse_spreadsheets(tmp_path):
    for ext in ("xlsx", "xls", "csv"):
        row = capture_one(_target("woah_disease_pages", "rabies", ext), tmp_path)
        assert row["status"] == "failed" and "bad target" in row["note"] and "pdf|html" in row["note"]
    row = capture_one(_target("wahis_animal_reports", expect="xls"), tmp_path)  # xls is Taylor's only
    assert row["status"] == "failed" and "pdf|html|xlsx|csv" in row["note"]
    row = capture_one(_target("taylor_2001", "pathogen_database", "xml"), tmp_path)
    assert row["status"] == "failed"


def test_validate_captures_expect_per_source():
    def caps(sid, expect):
        return pd.DataFrame([{**{c: "" for c in CAPTURE_COLUMNS}, "capture_id": f"{sid}__d", "source_id": sid,
                              "disease_id": "d", "expect": expect, "status": "author_needed"}],
                            columns=CAPTURE_COLUMNS)
    assert validate_captures(caps("wahis_animal_reports", "xlsx"), REGISTER) == []
    assert validate_captures(caps("wahis_animal_reports", "csv"), REGISTER) == []
    assert validate_captures(caps("taylor_2001", "xls"), REGISTER) == []
    msgs = validate_captures(caps("woah_disease_pages", "xlsx"), REGISTER)
    assert msgs and "takes pdf or html" in msgs[0]
    msgs = validate_captures(caps("wahis_animal_reports", "xls"), REGISTER)
    assert msgs and "takes pdf or html or xlsx or csv" in msgs[0]
    assert validate_captures(caps("pubmed_india_2016_2026", "csv"), REGISTER)


def test_sheet_pages_split_and_repeat_header():
    rows = [["year", "n"]] + [[2016 + i, i] for i in range(450)]
    pages, spans = sheet_pages([("Outbreaks", rows), ("Empty", []), ("Notes", [["a\tb", None, "c\nd", None]])])
    assert len(pages) == 4  # 200 + 200 + 50 rows, then the one-row sheet; the empty sheet gives no page
    assert all(p.split("\n")[0] == "year\tn" for p in pages[:3])
    assert [len(p.split("\n")) - 1 for p in pages[:3]] == [200, 200, 50]
    assert pages[0].split("\n")[1] == "2016\t0" and pages[2].split("\n")[-1] == "2465\t449"
    assert pages[3] == "a b\t\tc d"  # tabs and line breaks in a cell become spaces; trailing empty cells dropped
    assert spans == [("Outbreaks", 1, 3), ("Notes", 4, 4)]


def test_ingest_xlsx_author_file(tmp_path):
    t = _target()
    cid = "wahis_animal_reports__india_six_monthly_2016_2026"
    data = _xlsx({"Outbreaks": [["Disease", "Year", "Cases"], ["Anthrax", 2016, 3], ["Rabies", 2017, None]],
                  "Blank": [], "Notes": [["Source", "WAHIS"]]})
    _author(tmp_path, cid, "xlsx", data)
    _author(tmp_path, cid, "pdf", b"%PDF-1.4 not this one")
    out = run_targets(pd.DataFrame([t]), pd.DataFrame(columns=CAPTURE_COLUMNS), tmp_path, ingest_author=True)
    row = out.iloc[0]
    assert row["status"] == "captured", row["note"]
    assert row["local_file"] == f"data_raw/captures/{cid}.xlsx"
    assert row["sha256"] == sha256_file(tmp_path / row["local_file"])
    assert (tmp_path / row["local_file"]).read_bytes() == data
    assert _pages(tmp_path, cid) == ["Disease\tYear\tCases\nAnthrax\t2016\t3\nRabies\t2017", "Source\tWAHIS"]
    assert "Outbreaks p001" in row["note"] and "Notes p002" in row["note"]
    assert validate_captures(out, REGISTER, tmp_path) == []


def test_ingest_csv_author_file_with_semicolons_and_bom(tmp_path):
    t = _target(expect="csv")
    cid = "wahis_animal_reports__india_six_monthly_2016_2026"
    body = "Disease;Year;Cases\r\n" + "".join(f"Anthrax;{2016 + i};{i}\r\n" for i in range(201))
    _author(tmp_path, cid, "csv", "﻿".encode("utf-8") + body.encode("utf-8"))
    row = run_targets(pd.DataFrame([t]), pd.DataFrame(columns=CAPTURE_COLUMNS), tmp_path,
                      ingest_author=True).iloc[0]
    assert row["status"] == "captured", row["note"]
    pages = _pages(tmp_path, cid)
    assert len(pages) == 2 and all(p.startswith("Disease\tYear\tCases\n") for p in pages)
    assert pages[1] == "Disease\tYear\tCases\nAnthrax\t2216\t200"


def test_taylor_csv_and_pdf_still_work(tmp_path):
    cid = "taylor_2001__pathogen_database"
    _author(tmp_path, cid, "csv", b"Species,Zoonotic\nBacillus anthracis,1\n")
    row = run_targets(pd.DataFrame([_target("taylor_2001", "pathogen_database", "csv")]),
                      pd.DataFrame(columns=CAPTURE_COLUMNS), tmp_path, ingest_author=True).iloc[0]
    assert row["status"] == "captured" and _pages(tmp_path, cid) == ["Species\tZoonotic\nBacillus anthracis\t1"]


def test_wrong_kind_for_spreadsheet_expect(tmp_path):
    html = b"<!DOCTYPE html><html><body>" + b"WAHIS dashboard " * 40 + b"</body></html>"
    row = capture_one(_target(), tmp_path, fetcher=lambda url: html)
    assert row["status"] == "author_needed" and "expected xlsx, got html" in row["note"]
    row = capture_one(_target(expect="csv"), tmp_path, fetcher=lambda url: b"%PDF-1.4")
    assert row["status"] == "failed" and "expected csv, got pdf" in row["note"]
    row = capture_one(_target(), tmp_path, fetcher=lambda url: b"Disease,Year\nA,1\n")
    assert row["status"] == "failed" and "expected xlsx, got text" in row["note"]
    row = capture_one(_target(), tmp_path, fetcher=lambda url: b"PK\x03\x04 not really a workbook")
    assert row["status"] == "failed" and "text extraction failed" in row["note"]


def test_empty_spreadsheet_fails(tmp_path):
    row = capture_one(_target(expect="csv"), tmp_path, fetcher=lambda url: b"\r\n\r\n")
    assert row["status"] == "failed" and "no rows" in row["note"]


def test_xls_without_xlrd_is_refused_clearly(tmp_path, monkeypatch):
    monkeypatch.setitem(sys.modules, "xlrd", None)  # import xlrd raises ImportError
    ole = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64
    row = capture_one(_target("taylor_2001", "pathogen_database", "xls"), tmp_path, fetcher=lambda url: ole)
    assert row["status"] == "failed" and "xlrd" in row["note"] and "xlsx or csv" in row["note"]
    assert not (tmp_path / "data_raw" / "captures" / "taylor_2001__pathogen_database.xls").exists()


def test_xls_read_through_xlrd(tmp_path, monkeypatch):
    class Sheet:
        name = "Appendix"
        nrows = 3

        def row(self, i):
            cell = types.SimpleNamespace
            return [[cell(ctype=1, value="Species"), cell(ctype=1, value="Zoonotic")],
                    [cell(ctype=1, value="Bacillus anthracis"), cell(ctype=2, value=1.0)],
                    [cell(ctype=1, value="Vibrio cholerae"), cell(ctype=2, value=0.5)]][i]

    fake = types.SimpleNamespace(open_workbook=lambda file_contents: types.SimpleNamespace(
        sheets=lambda: [Sheet()], datemode=0), XL_CELL_DATE=3, XL_CELL_NUMBER=2, XL_CELL_EMPTY=0,
        xldate_as_datetime=None)
    monkeypatch.setitem(sys.modules, "xlrd", fake)
    ole = b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\0" * 64
    row = capture_one(_target("taylor_2001", "pathogen_database", "xls"), tmp_path, fetcher=lambda url: ole)
    assert row["status"] == "captured", row["note"]
    assert _pages(tmp_path, "taylor_2001__pathogen_database") == [
        "Species\tZoonotic\nBacillus anthracis\t1\nVibrio cholerae\t0.5"]


def test_ingest_ignores_a_file_of_another_type(tmp_path):
    cid = "wahis_animal_reports__india_six_monthly_2016_2026"
    _author(tmp_path, cid, "csv", b"a,b\n1,2\n")
    row = run_targets(pd.DataFrame([_target()]), pd.DataFrame(columns=CAPTURE_COLUMNS), tmp_path,
                      ingest_author=True).iloc[0]
    assert row["status"] == "author_needed"  # the target expects xlsx; the controller sets expect, not the code
