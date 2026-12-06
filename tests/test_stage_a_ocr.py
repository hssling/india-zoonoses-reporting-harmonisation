"""Task 4c (ruling P2-R34): the stage A checker's two tiers. Exact (today's rule, plus a line break directly after
"/" joined with no space, and footnote markers stripped from name and page) and `ok_ocr` (an OCR page, or OCR/layout
tolerance on any page; listed for confirmation against the page image, not a problem). Synthetic files only."""
import pandas as pd

from test_stage_a import (CHECKER, STAGE_A_SOURCES, UNION, _folder, _good_rows, _root, _row, _write, _compare)
from zrh.stage_a import (add_ok_ocr_flags, check_stage_a, check_stage_a_detail, locate, name_key,
                         tolerant_match, union_key, union_passes)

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
    # fix round 1 (I1): "Viral hemorrhagic fevers" with whole lines of another column between two of its tokens, as
    # the CDC text layer prints it (p2); at most 3 skipped page tokens in total
    near = "Viral\nhemorrhagic\nSuspected\ncases\nfevers2\nintentional release\n"
    _, (problems, ok) = _run(tmp_path, near, "Viral hemorrhagic fevers")
    assert problems == [] and [r["printed_name"] for r in ok] == ["Viral hemorrhagic fevers"]
    assert "layout" in ok[0]["reason"]
    _, (problems, ok) = _run(tmp_path / "one", "Rabies, x animal other\n", "Rabies, animal")
    assert problems == [] and len(ok) == 1      # one skipped token on the line is allowed
    for i, far in enumerate(("Viral\nhemorrhagic\nSuspected cases\nreported now\nfevers\n",   # 4 skipped tokens
                             "Rabies, " + " ".join(f"word{i}x" for i in range(12)) + " animal\n")):
        _, (problems, ok) = _run(tmp_path / f"far{i}", far, "Viral hemorrhagic fevers" if i == 0 else "Rabies, animal")
        assert len(problems) == 1 and "is not on page 2" in problems[0] and ok == []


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


# ---- fix round 1 (review task-4c-review.md C1, I1, I2; ruling P2-R36 U1) ----

def _where(name, page, kind="native"):
    return locate(name, {kind: page})


def test_c1_a_name_token_with_a_digit_meets_its_page_token_exactly():
    rejected = [("H5N1", "H5N8\n"), ("H7N9", "H7N3\n"), ("Influenza A(H1N1)", "Influenza A(H1N2)\n"),
                ("Vibrio cholerae O1", "Vibrio cholerae O139\n"),
                ("Escherichia coli O157:H7", "Escherichia coli O157:H5\n")]
    for name, page in rejected:
        for kind in ("native", "ocr"):
            assert _where(name, page, kind) is None, (name, page, kind)


def test_c1_footnote_markers_still_pass_exact():
    passed = [("H5N1", "H5N1\n"), ("Cancer", "Cancer4\n"), ("Cancer⁴", "Cancer4\n"),
              ("Lyme disease⁸", "Lyme disease8\n"), ("Rift Valley fever†", "Rift Valley fever†\n"),
              ("COVID-19", "COVID-19\n")]
    for name, page in passed:
        assert _where(name, page) == "ok", (name, page)


def test_c1_plain_digits_are_never_stripped_from_the_name():
    # "Cancer4" as a name is not a footnote: only superscript digits and † ‡ * ^ are markers on the name side
    assert _where("Cancer4", "Cancer\n") is None
    assert _where("Cancer4", "Cancer\n", "ocr") is None
    assert _where("Anthrax¹", "Anthrax\n") == "ok" and _where("Brucellosis‡", "Brucellosis\n") == "ok"


def test_i1_the_layout_tier_does_not_assemble_a_name_from_other_items():
    for name, page in (("Hepatitis A", "Hepatitis C, a\n"), ("Hepatitis E", "Hepatitis B e\n"),
                       ("Bovine tuberculosis", "Bovine spongiform encephalopathy / Tuberculosis\n"),
                       ("Lyme disease", "Lyme borreliosis; Kyasanur disease\n")):
        assert _where(name, page) is None, (name, page)


def test_i2_no_edit_distance_on_a_text_layer_page():
    for name, page in (("Avian influenza", "Asian influenza\n"), ("Bovine tuberculosis", "Ovine tuberculosis\n"),
                       ("Rabies", "Babies\n"), ("Plague", "Plaque\n")):
        assert _where(name, page) is None, (name, page)
        assert _where(name, page, "ocr") == "ok_ocr: OCR page, OCR tolerance", (name, page)
        assert tolerant_match(name, page, fuzzy=True) and not tolerant_match(name, page, fuzzy=False)


def _pass(*rows, extractor):
    return pd.DataFrame([_row(S, name=n, did="", prop=p, extractor=extractor) for n, p in rows])


def test_u1_the_union_key_drops_footnote_markers_only():
    p1 = _pass(("Anthrax¹", "anthrax"), ("Rift Valley fever†", "rvf"), ("Brucellosis* (Brucella abortus)", "bru"),
               ("H5N1", "h5n1"), extractor="stageA_pass1")
    p2 = _pass(("Anthrax", "anthrax"), ("Rift Valley fever", "rvf"), ("Brucellosis (Brucella abortus)", "bru"),
               ("H5N8", "h5n8"), extractor="stageA_pass2")
    u = union_passes(p1, p2)
    by = {n: r for n, r in zip(u["printed_name"], u.to_dict("records"))}
    assert len(u) == 5
    for name in ("Anthrax¹", "Rift Valley fever†", "Brucellosis* (Brucella abortus)"):
        assert (by[name]["in_pass1"], by[name]["in_pass2"], by[name]["mapping_agree"]) == ("yes", "yes", "yes")
    assert (by["H5N1"]["in_pass1"], by["H5N1"]["in_pass2"]) == ("yes", "no")
    assert (by["H5N8"]["in_pass1"], by["H5N8"]["in_pass2"]) == ("no", "yes")
    assert union_key("Anthrax¹") == union_key("Anthrax") and union_key("Cancer4") != union_key("Cancer")
    # the step-3 synonym comparison keeps its rule: name_key is unchanged
    assert name_key("Anthrax¹") == "anthrax1"


def test_u1_ok_ocr_flags_use_the_union_key():
    p1 = _pass(("Anthrax¹", "anthrax"), extractor="stageA_pass1")
    p2 = _pass(("Anthrax", "anthrax"), extractor="stageA_pass2")
    u = add_ok_ocr_flags(union_passes(p1, p2), [], [{"source_id": S, "printed_name": "Anthrax"}])
    assert (u.loc[0, "ok_ocr_pass1"], u.loc[0, "ok_ocr_pass2"]) == ("no", "yes")
