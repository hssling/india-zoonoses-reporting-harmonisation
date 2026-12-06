"""Author Hold H (6 Dec 2026): differences the author ruled editorial are listed in
data/consolidation_accepted_differences.csv; 04c gives a difference that exactly matches a listed row the status
`accepted_editorial`, which does not fail the run. Any other difference still exits 1. Synthetic texts only."""
import csv

from test_consolidation_check import INDIA_CODE, PRS_2009, V, _root, _rows

RULING = "editorial; author 6 Dec 2026 (Hold H)"


def _accept(root, *rows):
    d = root / "data"
    d.mkdir(exist_ok=True)
    with open(d / "consolidation_accepted_differences.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(V.ACCEPTED_COLUMNS)
        for provision, rebuilt, india_code in rows:
            w.writerow([provision, rebuilt, india_code, "synthetic cause", RULING])
    return root


def test_an_accepted_difference_passes(tmp_path, capsys):
    root = _accept(_root(tmp_path, india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")),
                   ("s.4", "once", "one time"))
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
    root = _accept(_root(tmp_path, india_code=ic), ("s.4", "once", "one time"))
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.4"]["status"] == "mismatch"
    # the same forms under another provision are not accepted either
    root = _accept(_root(tmp_path / "other", india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")),
                   ("s.2", "once", "one time"))
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.4"]["status"] == "mismatch"


def test_a_section_with_one_accepted_and_one_new_difference_still_fails(tmp_path):
    ic = INDIA_CODE.replace("any cow", "any cattle").replace("a keeper", "the keeper")
    root = _accept(_root(tmp_path, india_code=ic), ("s.2", "cow;", "cattle;"))
    assert V.main([], root) == 1
    s2 = {r["provision"]: r for r in _rows(root)}["s.2"]
    assert s2["status"] == "mismatch" and "1 of 2 difference(s) accepted as editorial" in s2["note"]


def test_a_new_mismatch_still_fails(tmp_path, capsys):
    ic = INDIA_CODE.replace("2[at once]", "2[at one time]").replace("a keeper", "the keeper")
    root = _accept(_root(tmp_path, india_code=ic), ("s.4", "once", "one time"))
    assert V.main([], root) == 1
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.4"]["status"] == "accepted_editorial" and by["s.2"]["status"] == "mismatch"
    assert "NOT MATCHED: s.2 (A): mismatch" in capsys.readouterr().out


def test_an_accepted_difference_covers_the_item_that_could_not_be_applied(tmp_path):
    # the s.29 pattern: the amending words are not in the base, so the item is not applied, and the one remaining
    # difference (the base wording vs the India Code wording) is an accepted row
    prs = PRS_2009.replace("old words", "older words")
    root = _root(tmp_path, prs=prs)
    assert V.main([], root) == 1
    _accept(root, ("s.2", "older", "new"))
    assert V.main([], root) == 0
    by = {r["provision"]: r for r in _rows(root)}
    assert by["s.2(b)"]["status"] == by["s.2"]["status"] == "accepted_editorial"
    assert by["s.2(b)"]["operation_result"] == "base_words_not_found"


def test_an_item_that_could_not_be_applied_is_not_covered_without_an_accepted_difference(tmp_path):
    prs = PRS_2009.replace("old words", "older words")
    root = _accept(_root(tmp_path, prs=prs, india_code=INDIA_CODE.replace("2[at once]", "2[at one time]")),
                   ("s.4", "once", "one time"))
    assert V.main([], root) == 1
    assert {r["provision"]: r for r in _rows(root)}["s.2(b)"]["status"] == "base_words_not_found"


def test_a_malformed_accepted_file_stops_the_check(tmp_path, capsys):
    root = _root(tmp_path)
    (root / "data").mkdir()
    (root / "data" / "consolidation_accepted_differences.csv").write_text("provision,rebuilt_form\ns.4,once\n",
                                                                         encoding="utf-8")
    assert V.main([], root) == 1
    assert "consolidation_accepted_differences.csv" in capsys.readouterr().err
    _accept(root, ("s.4", "once", "one time"))
    p = root / "data" / "consolidation_accepted_differences.csv"
    p.write_text(p.read_text(encoding="utf-8").replace(RULING, ""), encoding="utf-8")
    assert V.main([], root) == 1
