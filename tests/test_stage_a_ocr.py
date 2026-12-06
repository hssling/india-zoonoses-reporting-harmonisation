"""Task 4c (ruling P2-R34): the stage A checker's two tiers. Exact (today's rule, plus a line break directly after
"/" joined with no space, and footnote markers stripped from name and page) and `ok_ocr` (an OCR page, or OCR/layout
tolerance on any page; listed for confirmation against the page image, not a problem). Synthetic files only."""
import pandas as pd

from test_stage_a import (CHECKER, STAGE_A_SOURCES, UNION, _folder, _good_rows, _root, _row, _write, _compare)
from zrh.stage_a import check_stage_a, check_stage_a_detail

S = STAGE_A_SOURCES[1]


def _run(tmp_path, page_text, *rows, ocr=False, page="2"):
    root = _root(tmp_path)
    name = f"p{int(page):03d}.ocr.txt" if ocr else f"p{int(page):03d}.txt"
    (root / "data_local" / "text" / S / name).write_text(page_text, encoding="utf-8")
    _write(_folder(root), _good_rows() + [_row(S, name=n, page=page, did="", prop="x") for n in rows])
    return root, check_stage_a_detail(_folder(root), root)


def test_exact_match_is_neither_a_problem_nor_ok_ocr(tmp_path):
    _, (problems, ok) = _run(tmp_path, "Brucellosis\nGlanders\n", "Glanders")
    assert problems == [] and ok == []


def test_a_line_break_directly_after_a_slash_is_joined_without_a_space(tmp_path):
    page = "1. Echinococcosis/hydatidosis/granulosis/\nmultiloculosis.\n2. Leptospirosis / \nWeil disease\n"
    _, (problems, ok) = _run(tmp_path, page, "Echinococcosis/hydatidosis/granulosis/multiloculosis.",
                             "Leptospirosis / Weil disease")
    assert problems == [] and ok == []


def test_footnote_markers_are_stripped_from_name_and_page(tmp_path):
    page = "Cancer4\nLyme disease8\nTRBIV†\nAfrican swine fever*\nCampylobacteriosis^\n"
    _, (problems, ok) = _run(tmp_path, page, "Cancer", "Lyme disease⁸", "TRBIV†", "African swine fever",
                             "Campylobacteriosis")
    assert problems == [] and ok == []


def test_an_exact_match_on_an_ocr_page_is_ok_ocr(tmp_path):
    _, (problems, ok) = _run(tmp_path, "Scrub typhus\n", "Scrub typhus", ocr=True)
    assert problems == [] and [(r["printed_name"], r["pdf_page"]) for r in ok] == [("Scrub typhus", 2)]


def test_ocr_misreads_are_accepted_as_ok_ocr(tmp_path):
    page = ("4, Enzootic abortion ofewes (ovine chlamydiosis).\n12. Surra (Trypanosomaevansi).\n"
            "8. Bacteria! kidney disease (Renibacterium salmoninarum).\n3. Infection with Marieilia refringens.\n"
            "Poliom yelitis due to wild-type\npoliovirus\n")
    _, (problems, ok) = _run(tmp_path, page, "Enzootic abortion of ewes (ovine chlamydiosis)",
                             "Surra (Trypanosoma evansi)", "Bacterial kidney disease (Renibacterium salmoninarum)",
                             "Infection with Marteilia refringens", "Poliomyelitis due to wild-type poliovirus",
                             ocr=True)
    assert problems == [] and len(ok) == 5
    assert all(r["source_id"] == S and r["csv_line"] > 15 for r in ok)


def test_interleaved_lines_are_accepted_within_the_window_and_rejected_beyond_it(tmp_path):
    # "Rabies, animal" with cell text of another column between its two tokens (k = 2: window 2*2+6 = 10 tokens)
    near = "Rabies, Salmonellosis (excluding S. Typhi) animal\n"
    _, (problems, ok) = _run(tmp_path, near, "Rabies, animal")
    assert problems == [] and [r["printed_name"] for r in ok] == ["Rabies, animal"]
    assert "layout" in ok[0]["reason"]
    far = "Rabies, " + " ".join(f"word{i}x" for i in range(12)) + " animal\n"
    _, (problems, ok) = _run(tmp_path / "far", far, "Rabies, animal")
    assert len(problems) == 1 and "'Rabies, animal' is not on page 2" in problems[0] and ok == []


def test_a_name_absent_from_the_page_still_fails(tmp_path):
    _, (problems, ok) = _run(tmp_path, "Brucellosis\nGlanders\n", "Smallpox", "Equine encephalomyelitis (Eastern)",
                             ocr=True)
    assert len(problems) == 2 and ok == []
    # a near neighbour is not the name: two edits in a seven-letter word ("Western") are not an OCR misread
    _, (problems, ok) = _run(tmp_path / "w", "Equine encephalomyelitis (Western)\n",
                             "Equine encephalomyelitis (Eastern)", ocr=True)
    assert len(problems) == 1 and ok == []
    # a short token is never fuzzy: hepatitis A is not hepatitis E
    _, (problems, ok) = _run(tmp_path / "e", "Viral Hepatitis E\n", "Viral Hepatitis A", ocr=True)
    assert len(problems) == 1 and ok == []


def test_an_empty_page_still_fails(tmp_path):
    _, (problems, ok) = _run(tmp_path, "", "Glanders")
    assert len(problems) == 1 and "not on page 2" in problems[0] and ok == []
    _, (problems, ok) = _run(tmp_path / "o", " \n", "Glanders", ocr=True)
    assert len(problems) == 1 and ok == []


def test_check_stage_a_still_returns_the_problems_only(tmp_path):
    root, (problems, ok) = _run(tmp_path, "Bacteria! kidney disease\n", "Bacterial kidney disease", ocr=True)
    assert check_stage_a(_folder(root), root) == problems == [] and len(ok) == 1


def test_04a_lists_ok_ocr_rows_then_prints_ok(tmp_path, capsys):
    root, _ = _run(tmp_path, "Bacteria! kidney disease\n", "Bacterial kidney disease", ocr=True)
    assert CHECKER.main([str(_folder(root))], root=root) == 0
    out = capsys.readouterr().out.strip().splitlines()
    assert out[0] == "ok_ocr (confirm against the page image): 1 row(s)"
    assert f"csv_line {len(STAGE_A_SOURCES) + 2}" in out[1] and S in out[1] and "p2" in out[1]
    assert "Bacterial kidney disease" in out[1]
    assert out[-1] == "OK"


def test_04b_carries_the_ok_ocr_flags_per_pass(tmp_path):
    root = _root(tmp_path)
    (root / "data_local" / "text" / S / "p002.ocr.txt").write_text("Bacteria! kidney disease\n", encoding="utf-8")
    (root / "data_local" / "text" / S / "p003.txt").write_text("Bacterial kidney disease\n", encoding="utf-8")
    extra = dict(name="Bacterial kidney disease", did="", prop="bkd")
    _write(_folder(root, "stageA_pass1"), _good_rows("stageA_pass1") + [_row(S, page="2", **extra)])
    _write(_folder(root, "stageA_pass2"),
           _good_rows("stageA_pass2") + [_row(S, page="3", extractor="stageA_pass2", **extra)])
    assert UNION.main(root=root, run="full") == 0
    df = _compare(root)
    assert list(df.columns)[-2:] == ["ok_ocr_pass1", "ok_ocr_pass2"]
    bkd = df[df["printed_name"] == "Bacterial kidney disease"].iloc[0]
    assert (bkd["ok_ocr_pass1"], bkd["ok_ocr_pass2"]) == ("yes", "no")
    other = df[df["printed_name"] == "Anthrax"].iloc[0]
    assert (other["ok_ocr_pass1"], other["ok_ocr_pass2"]) == ("no", "no")
    assert isinstance(df, pd.DataFrame)
