"""Fix round 1 (c): the DEV-9 guard (author decision of 6 Dec 2026). An animal fact may not quote words serial 65
replaced from a 2009 copy of the Act, and an animal dimension-1 `schedule` row must cite the Schedule substituted by
serial 65. A full run fails closed naming the row; the released pilot is only flagged."""
import csv
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

import zrh.amended_act as A
from zrh.passcheck import check_pass, load_checked_pass
from zrh.schema import ELEMENT_NOT_SUPPORTED, TABLES

REPO = Path(__file__).resolve().parents[1]
REGISTER = pd.read_csv(REPO / "data" / "source_register.csv", dtype=str, keep_default_na=False)
TEXT = REPO / "data_local" / "text"
QUOTE = "the State Government may, by Public  Notice, direct the owners to vaccinate"


def _fact(source_id="pcicda_act_2009", side="animal", dimension="5", element="", value="x", quote=QUOTE):
    return {"disease_id": "d1", "side": side, "dimension": dimension, "element": element, "value": value,
            "quote": quote, "source_id": source_id, "pdf_page": "1", "extractor": "pass1"}


def _issues(*rows):
    return A.dev9_issues(pd.DataFrame(list(rows)))


KINDS = ("substitute_words", "omit_words", "substitute_units", "substitute_sections")


def test_the_replaced_words_file_holds_every_wording_serial_65_replaced_or_omitted():
    """Fix round 2 N2: word substitutions, the (G) omissions and the superseded whole units and sections."""
    rw = A.read_replaced_words()
    assert list(rw.columns) == ["item", "provision", "kind", "replaced_words", "match_text"]
    assert set(rw["kind"]) == set(KINDS)
    assert list(zip(rw["item"], rw["provision"])) == [
        ("(A)(i)", "s.2(a)"), ("(A)(iii)", "s.2(k)"), ("(A)(iv)", "s.2(o)"), ("(A)(iv)", "s.2(p)"),
        ("(A)(iv)", "s.2(q)"), ("(A)(iv)", "s.2(r)"), ("(B)(i)", "s.4(1)"), ("(B)(ii)", "s.4(3)"), ("(C)", "s.5(3)"),
        ("(D)(i)", "s.6(3)"), ("(D)(ii)", "s.6(4)"), ("(G)", "s.13"), ("(G)", "s.13"), ("(H)(i)", "s.26"),
        ("(J)", "s.29(3)"), ("(K)", "s.30"), ("(L)", "s.32"), ("(L)", "s.33"), ("(M)", "s.39")]
    for r in rw[rw["kind"].isin(["substitute_words", "omit_words"])].itertuples():
        # the match text is the words, a distinctive part of them, or them with the 2009 words around them
        assert A.norm(r.match_text) in A.norm(r.replaced_words) or A.norm(r.replaced_words) in A.norm(r.match_text)


@pytest.mark.skipif(not (TEXT / A.AMENDING / "p134.txt").exists(), reason="registered texts not present")
def test_the_replaced_words_are_those_of_the_registered_gazette_and_unique_in_the_2009_text():
    spec = importlib.util.spec_from_file_location("v4c", REPO / "src" / "04c_verify_consolidation.py")
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    ops = v.parse_ops(v.serial_65_items(v._pages(REPO, A.AMENDING)))
    expected = []
    for o in ops:
        prov = f"s.{o['section']}" + "".join(f"({u})" for u in o["scope"])
        if o["kind"] in ("substitute_words", "omit_words"):
            expected.append((o["item"], prov, o["kind"], o["old"]))
        elif o["kind"] == "substitute_units":
            expected += [(o["item"], f"{prov}({u})", o["kind"], f"the 2009 text of {prov}({u}), whole unit")
                         for u in o["units"]]
        elif o["kind"] == "substitute_sections":
            expected += [(o["item"], f"s.{x}", o["kind"], f"the 2009 text of s.{x}, whole section")
                         for x in o["sections"]]
    rw = A.read_replaced_words()
    assert sorted(expected) == sorted(zip(rw["item"], rw["provision"], rw["kind"], rw["replaced_words"]))
    secs = {k: A.norm(s) for k, s in v.sections(v._collapse(v._strip_chapters(
        v._prs_body(v._pages(REPO, "pcicda_act_2009"))))).items()}
    whole = A.norm(" ".join(secs.values()))
    for r in rw.itertuples():
        m = A.norm(r.match_text)
        assert whole.count(m) == 1, (r.item, r.provision, whole.count(m))        # once in the whole 2009 Act
        sid, *units = r.provision[2:].replace(")", "").split("(")
        assert m in secs[sid], (r.item, r.provision)
        if r.kind == "substitute_units":                                         # and inside the superseded unit
            lo, hi = v._scope_span(secs[sid], units)
            assert m in secs[sid][lo:hi], (r.item, r.provision)


def test_a_2009_copy_quoting_replaced_words_is_an_issue_naming_the_row_and_item():
    (g,) = _issues(_fact("pcicda_act_2009", side="animal", dimension="4"), _fact("pcicda_act_2009_gazette"))[:1]
    assert g["csv_line"] == 2 and "(D)(i)" in g["issue"] and "public notice" in g["issue"]
    assert len(_issues(_fact("pcicda_act_2009"), _fact("pcicda_act_2009_gazette"))) == 2


def test_the_in_force_text_or_other_words_pass():
    assert _issues(_fact("jan_vishwas_act_2026"), _fact("indiacode_pcicda_2009_as_on_2026_07_01")) == []
    assert _issues(_fact(quote="every owner shall report the disease to the nearest Veterinarian")) == []
    assert _issues(_fact(side="human")) == []    # the governing check handles the side; this guard is animal-side


def test_quotes_are_compared_without_case_whitespace_dashes_or_quote_marks():
    q = "it shall be OBLIGATORY on the\npart of every owner"
    (g,) = _issues(_fact(quote=q))
    assert "(D)(ii)" in g["issue"]
    (g,) = _issues(_fact(quote="every “non governmental organisation, public bodies or the village "
                               "panchayat”"))
    assert "(B)(i)" in g["issue"]


def test_an_animal_schedule_row_must_cite_the_substituted_schedule(monkeypatch):
    sched = dict(dimension="1", element="schedule", value="listed", quote="Anthrax")
    (g,) = _issues(_fact("pcicda_act_2009", **sched))
    assert "schedule" in g["issue"] and "jan_vishwas_act_2026" in g["issue"]
    assert _issues(_fact("pcicda_act_2009_gazette", **sched))
    assert _issues(_fact("jan_vishwas_act_2026", **sched), _fact("indiacode_pcicda_2009_as_on_2026_07_01",
                                                                **sched)) == []
    assert _issues(_fact("s38_test", **sched))
    monkeypatch.setattr(A, "S38_NOTIFICATIONS", ("s38_test",))      # a section-38 notification, once registered
    assert _issues(_fact("s38_test", **sched)) == []
    assert _issues(_fact("pcicda_act_2009", **dict(sched, element="s38_notification"))) == []


def test_element_not_supported_rows_are_not_facts():
    assert _issues(_fact(value=ELEMENT_NOT_SUPPORTED),
                   _fact(dimension="1", element="schedule", value=ELEMENT_NOT_SUPPORTED, quote="")) == []


def test_problems_are_messages_naming_the_csv_line():
    (msg,) = A.dev9_problems(pd.DataFrame([_fact()]))
    assert msg.startswith("facts csv_line 2 (d1 animal dimension 5 -, pcicda_act_2009 p1): DEV-9:")


def _root(tmp_path):
    (tmp_path / "data").mkdir()
    pd.DataFrame({"disease_id": ["d1"]}).to_csv(tmp_path / "data" / "disease_synonyms.csv", index=False)
    REGISTER.to_csv(tmp_path / "data" / "source_register.csv", index=False)
    sdir = tmp_path / "data_local" / "text" / "pcicda_act_2009"
    sdir.mkdir(parents=True)
    (sdir / "p001.txt").write_text(QUOTE, encoding="utf-8")
    out = tmp_path / "data" / "extraction" / "pilot" / "pass1"
    out.mkdir(parents=True)
    for t, cols in TABLES.items():
        pd.DataFrame(columns=cols).to_csv(out / f"{t}.csv", index=False)
    facts = pd.DataFrame([_fact(dimension="4", value="weekly")], columns=TABLES["facts"])
    facts.to_csv(out / "facts.csv", index=False)
    return out


def test_the_guard_fails_closed_unless_pilot(tmp_path, capsys):
    out = _root(tmp_path)
    assert any("DEV-9" in p and "csv_line 2" in p for p in check_pass(out, tmp_path))
    with pytest.raises(SystemExit, match="csv_line 2 .*DEV-9"):
        load_checked_pass(tmp_path, "facts", "pass1")
    df = load_checked_pass(tmp_path, "facts", "pass1", strict=False)   # pilot: released files are flagged only
    assert len(df) == 1 and "DEV-9" in capsys.readouterr().out


def test_the_data_file_is_utf8_csv_with_one_header():
    with open(A.REPLACED_WORDS, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))
    assert rows[0] == ["item", "provision", "kind", "replaced_words", "match_text"] and len(rows) == 20


def test_p2_r30_ocr_text_is_not_a_text_extract_under_r8(tmp_path):
    """Ruling P2-R30: while the 2009 Gazette copy has no native text (OCR only), the PRS copy is the quotation copy,
    so an animal fact citing the Gazette copy is an issue; once native text exists, R8 prefers the Gazette copy."""
    fact = _fact("pcicda_act_2009_gazette", quote="every owner shall vaccinate the animal")
    gdir = tmp_path / "pcicda_act_2009_gazette"
    gdir.mkdir()
    (gdir / "p001.txt").write_text(" \n", encoding="utf-8")
    (gdir / "p001.ocr.txt").write_text("every owner shall vaccinate the animal", encoding="utf-8")
    (g,) = A.dev9_issues(pd.DataFrame([fact]), text_dir=tmp_path)
    assert "P2-R30" in g["issue"] and "pcicda_act_2009" in g["issue"]
    assert A.dev9_issues(pd.DataFrame([_fact("pcicda_act_2009", quote=fact["quote"])]), text_dir=tmp_path) == []
    (gdir / "p001.txt").write_text("every owner shall vaccinate the animal", encoding="utf-8")
    assert A.dev9_issues(pd.DataFrame([fact]), text_dir=tmp_path) == []
    assert "P2-R30" in (REPO / "docs" / "CODING_MANUAL.md").read_text(encoding="utf-8")


def test_omitted_words_and_superseded_units_are_issues():
    """Fix round 2 N2: the reviewer's scenarios, a 2009 s.2(r) or s.2(o) definition, or the (G) knowledge condition."""
    for quote, item in (("“Village Officer”, in relation to a village, means any person who is authorised "
                         "or designated as such", "(A)(iv)"),
                        ("\"scheduled disease\" means any disease included in the Schedule", "(A)(iv)"),
                        ("any animal which is known to be infected with a scheduled disease", "(G)"),
                        ("shall be guilty of an offence punishable with fine which may extend to one thousand rupees",
                         "(L)")):
        (g,) = _issues(_fact(quote=quote))
        assert item in g["issue"], quote
