"""Author Hold H (6 Dec 2026; fix round 1, ruling P2-R38): the differences of the option the author chose are listed
in data/consolidation_accepted_differences.csv, each with its place (provision, three words before and after) and, for
an item that could not be applied, the item; 04c gives a difference that exactly matches a listed row the status
`accepted_editorial`, which does not fail the run. Anything else still exits 1. Synthetic texts only."""
import csv

from test_consolidation_check import ACCEPTED_HEADER, INDIA_CODE, PRS_2009, V, _root, _rows

RULING = "editorial; option chosen by the author 6 Dec 2026 (Hold H)"
COLUMNS = ["provision", "item", "before", "rebuilt_form", "india_code_form", "after", "cause", "ruling"]
ONCE = ("s.4", "", "the anchor at", "once", "one time", "to the officer.")
OLDER = ("s.2", "(A)", '(b) "disease" means', "older", "new", "words here; (c)")


def _accept(root, *rows):
    with open(root / "data" / "consolidation_accepted_differences.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(COLUMNS)
        for r in rows:
            w.writerow([*r, "synthetic cause", RULING])
    return root


def test_the_file_has_the_place_and_item_columns():
    assert V.ACCEPTED_COLUMNS == COLUMNS and ACCEPTED_HEADER.strip() == ",".join(COLUMNS)


def test_an_accepted_difference_passes(tmp_path, capsys):
    root = _accept(_root(tmp_path, india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")), ONCE)
    assert V.main([], root) == 0
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.4"]["status"] == by["s.4(1)"]["status"] == "accepted_editorial"
    assert by["s.2"]["status"] == "match"
    assert "accepted as editorial" in by["s.4"]["note"] and RULING in by["s.4"]["note"]
    out = capsys.readouterr().out
    assert "ACCEPTED (editorial): s.4 (B)" in out and "NOT MATCHED" not in out
    assert "4 rows; 2 match; 2 accepted_editorial; 0 not matched" in out


def test_the_same_provision_with_a_different_text_still_fails(tmp_path):
    ic = INDIA_CODE.replace("2[at once]", "2[at one moment]")
    root = _accept(_root(tmp_path, india_code=ic), ONCE)
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.4"]["status"] == "mismatch"
    # the same forms under another provision are not accepted either
    root = _accept(_root(tmp_path / "other", india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")),
                   ("s.2",) + ONCE[1:])
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.4"]["status"] == "mismatch"


def test_the_same_change_at_a_second_place_in_the_section_is_not_accepted(tmp_path):
    prs = PRS_2009.replace("(2) Nothing else.", "(2) Nothing else once.")
    ic = INDIA_CODE.replace("2[at once]", "2[at one time]").replace("(2) Nothing else.", "(2) Nothing else one time.")
    root = _accept(_root(tmp_path, prs=prs, india_code=ic), ONCE)
    assert V.main([], root) == 1
    s4 = {r["provision"]: r for r in _rows(root)}["s.4"]
    assert s4["status"] == "mismatch" and "1 of 2 difference(s) accepted as editorial" in s4["note"]
    # the place is part of the key: the same forms with other words before them are not the listed row
    root = _accept(_root(tmp_path / "ctx", india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")),
                   ("s.4", "", "the anchor by", "once", "one time", "to the officer."))
    assert V.main([], root) == 1


def test_a_section_with_one_accepted_and_one_new_difference_still_fails(tmp_path):
    ic = INDIA_CODE.replace("any cow", "any cattle").replace("a keeper", "the keeper")
    root = _accept(_root(tmp_path, india_code=ic), ("s.2", "", '"animal" means any', "cow;", "cattle;",
                                                    '(b) "disease" means'))
    assert V.main([], root) == 1
    s2 = {r["provision"]: r for r in _rows(root)}["s.2"]
    assert s2["status"] == "mismatch" and "1 of 2 difference(s) accepted as editorial" in s2["note"]


def test_a_new_mismatch_still_fails(tmp_path, capsys):
    ic = INDIA_CODE.replace("2[at once]", "2[at one time]").replace("a keeper", "the keeper")
    root = _accept(_root(tmp_path, india_code=ic), ONCE)
    assert V.main([], root) == 1
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.4"]["status"] == "accepted_editorial" and by["s.2"]["status"] == "mismatch"
    assert "NOT MATCHED: s.2 (A): mismatch" in capsys.readouterr().out


def test_an_item_named_in_the_accepted_row_is_covered(tmp_path):
    # the s.29 pattern: the amending words are not in the base, so the item is not applied, and the one remaining
    # difference (the base wording vs the India Code wording) is an accepted row naming the item
    root = _root(tmp_path, prs=PRS_2009.replace("old words", "older words"))
    assert V.main([], root) == 1
    _accept(root, OLDER)
    assert V.main([], root) == 0
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.2(b)"]["status"] == by["s.2"]["status"] == "accepted_editorial"
    assert by["s.2(b)"]["operation_result"] == "base_words_not_found"


def test_a_failed_item_other_than_the_named_one_is_not_accepted(tmp_path):
    for item in ("", "(B)"):
        root = _accept(_root(tmp_path / (item or "blank"), prs=PRS_2009.replace("old words", "older words")),
                       (OLDER[0], item) + OLDER[2:])
        assert V.main([], root) == 1
        by = {r["provision"]: r for r in _rows(root)}
        assert by["s.2"]["status"] == "accepted_editorial"            # the difference itself is listed
        assert by["s.2(b)"]["status"] == "base_words_not_found"       # the item that failed is not


def test_an_item_that_could_not_be_applied_is_not_covered_without_an_accepted_difference(tmp_path):
    prs = PRS_2009.replace("old words", "older words")
    root = _accept(_root(tmp_path, prs=prs, india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")), ONCE)
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.2(b)"]["status"] == "base_words_not_found"


def test_a_missing_accepted_file_stops_the_check(tmp_path, capsys):
    root = _root(tmp_path, accepted=None)
    assert V.main([], root) == 1
    err = capsys.readouterr().err
    assert "ERROR" in err and "consolidation_accepted_differences.csv" in err
    assert not (root / "outputs" / "full" / "consolidation_check.csv").exists()


def test_a_malformed_accepted_file_stops_the_check(tmp_path, capsys):
    root = _root(tmp_path, accepted="provision,rebuilt_form\ns.4,once\n")
    assert V.main([], root) == 1
    assert "consolidation_accepted_differences.csv" in capsys.readouterr().err
    p = root / "data" / "consolidation_accepted_differences.csv"
    _accept(root, ONCE)
    p.write_text(p.read_text(encoding="utf-8").replace(RULING, ""), encoding="utf-8")
    assert V.main([], root) == 1
    # a row with more fields than the header (M3)
    _accept(root, ONCE)
    p.write_text(p.read_text(encoding="utf-8").rstrip("\n") + ",extra\n", encoding="utf-8")
    assert V.main([], root) == 1
    assert "more fields" in capsys.readouterr().err
