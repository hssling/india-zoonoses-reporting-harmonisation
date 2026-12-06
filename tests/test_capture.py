"""Phase 2 Task 2: per-disease reference captures. Injected fetchers and tmp_path fixtures only; no network."""
import fitz
import pandas as pd

from zrh.capture import (CAPTURE_COLUMNS, capture_id, capture_one, html_to_text, read_captures, resolve_source,
                         run_targets, validate_captures)
from zrh.passcheck import rule_problems, universe_sources_problems
from zrh.schema import TABLES
from zrh.sources import sha256_file

PAGE = ("Rabies is a zoonotic viral disease affecting domestic and wild animals; humans are infected through "
        "bites or scratches of infected animals, and the disease is almost invariably fatal once signs appear. ")
HTML = ("<!DOCTYPE html><html><head><title>t</title><style>p{color:red}</style><script>var x=1;</script></head>"
        "<body><nav>Home About Menu</nav><h1>Rabies</h1><p>" + PAGE + "</p><p>" + PAGE + "</p></body></html>")


def _target(**kw):
    t = {"source_id": "woah_disease_pages", "disease_id": "rabies", "url": "https://example.test/rabies",
         "expect": "html"}
    t.update(kw)
    return t


def _fetcher(body: bytes):
    calls = []

    def f(url):
        calls.append(url)
        return body
    return f, calls


def test_capture_id_format():
    assert capture_id("woah_disease_pages", "rabies") == "woah_disease_pages__rabies"


def test_html_to_text_drops_script_style_nav():
    t = html_to_text(HTML)
    assert "Rabies" in t and "zoonotic" in t
    assert "var x" not in t and "color:red" not in t and "Home About" not in t
    assert "  " not in t


def test_html_capture_writes_single_page_text(tmp_path):
    f, _ = _fetcher(HTML.encode())
    row = capture_one(_target(), tmp_path, fetcher=f)
    cid = "woah_disease_pages__rabies"
    assert row["status"] == "captured" and row["capture_id"] == cid
    page = tmp_path / "data_local" / "text" / cid / "p001.txt"
    assert page.exists() and "zoonotic" in page.read_text(encoding="utf-8")
    assert not (tmp_path / "data_local" / "text" / cid / "p002.txt").exists()
    raw = tmp_path / row["local_file"]
    assert raw.read_bytes() == HTML.encode() and row["sha256"] == sha256_file(raw)
    assert row["wayback_url"] == ""  # wayback is skipped unless injected


def test_wayback_is_injectable(tmp_path):
    f, _ = _fetcher(HTML.encode())
    row = capture_one(_target(), tmp_path, fetcher=f, wayback=lambda u: "https://web.archive.org/web/1/" + u)
    assert row["wayback_url"].endswith("https://example.test/rabies")


def test_pdf_capture_extracts_pages(tmp_path):
    doc = fitz.open()
    for n in (1, 2):
        doc.new_page().insert_text((72, 72), f"Page {n} of the chapter on glanders")
    body = doc.tobytes()
    f, _ = _fetcher(body)
    row = capture_one(_target(source_id="woah_terrestrial_manual", disease_id="glanders", expect="pdf"),
                      tmp_path, fetcher=f)
    assert row["status"] == "captured" and row["local_file"].endswith("woah_terrestrial_manual__glanders.pdf")
    tdir = tmp_path / "data_local" / "text" / "woah_terrestrial_manual__glanders"
    assert "Page 2" in (tdir / "p002.txt").read_text(encoding="utf-8")


def test_js_shell_refused(tmp_path):
    for body in ("<!DOCTYPE html><html><body>Loading</body></html>",
                 "<!DOCTYPE html><html><body>" + PAGE + "Please enable JavaScript to continue. " + PAGE + "</body></html>",
                 "<!DOCTYPE html><html><body>" + PAGE + "Access denied " + PAGE + "</body></html>",
                 "<!DOCTYPE html><html><body>" + PAGE + "We use cookies. " + PAGE + "</body></html>"):
        f, _ = _fetcher(body.encode())
        row = capture_one(_target(), tmp_path, fetcher=f)
        assert row["status"] == "author_needed" and row["note"] and not row["local_file"]
    assert not (tmp_path / "data_local" / "text" / "woah_disease_pages__rabies").exists()


def test_fetch_failure_is_a_failed_row(tmp_path):
    def boom(url):
        raise OSError("no route")
    row = capture_one(_target(), tmp_path, fetcher=boom)
    assert row["status"] == "failed" and "no route" in row["note"]


def test_existing_captured_row_preserved(tmp_path):
    f, calls = _fetcher(HTML.encode())
    first = capture_one(_target(), tmp_path, fetcher=f)
    f2, calls2 = _fetcher(b"<html>different</html>")
    again = capture_one(_target(), tmp_path, fetcher=f2, existing=first)
    assert again == first and calls2 == []
    targets = pd.DataFrame([_target()])
    out = run_targets(targets, pd.DataFrame([first], columns=CAPTURE_COLUMNS), tmp_path, fetcher=f2)
    assert out.to_dict("records") == [first] and calls2 == []


def test_run_targets_fetches_new_and_failed_but_leaves_author_needed(tmp_path):
    f, calls = _fetcher(HTML.encode())
    targets = pd.DataFrame([_target(), _target(disease_id="anthrax"), _target(disease_id="brucellosis")])
    prior = pd.DataFrame([
        {**{c: "" for c in CAPTURE_COLUMNS}, "capture_id": "woah_disease_pages__anthrax",
         "source_id": "woah_disease_pages", "disease_id": "anthrax", "expect": "html", "status": "author_needed"},
        {**{c: "" for c in CAPTURE_COLUMNS}, "capture_id": "woah_disease_pages__brucellosis",
         "source_id": "woah_disease_pages", "disease_id": "brucellosis", "expect": "html", "status": "failed"}])
    out = run_targets(targets, prior, tmp_path, fetcher=f)
    st = dict(zip(out["disease_id"], out["status"]))
    assert st == {"rabies": "captured", "anthrax": "author_needed", "brucellosis": "captured"} and len(calls) == 2


def test_ingest_author_download(tmp_path):
    targets = pd.DataFrame([_target()])
    prior = pd.DataFrame([{**{c: "" for c in CAPTURE_COLUMNS}, "capture_id": "woah_disease_pages__rabies",
                           "source_id": "woah_disease_pages", "disease_id": "rabies", "expect": "html",
                           "status": "author_needed"}])
    out = run_targets(targets, prior, tmp_path, ingest_author=True)
    assert out["status"].tolist() == ["author_needed"]  # no file yet
    d = tmp_path / "data_raw" / "author_downloads"
    d.mkdir(parents=True)
    (d / "woah_disease_pages__rabies.html").write_bytes(HTML.encode())
    out = run_targets(targets, prior, tmp_path, ingest_author=True)
    assert out["status"].tolist() == ["captured"]
    assert (tmp_path / "data_local" / "text" / "woah_disease_pages__rabies" / "p001.txt").exists()


def test_bad_target_is_failed_not_raised(tmp_path):
    assert capture_one(_target(expect="docx"), tmp_path)["status"] == "failed"
    assert capture_one(_target(disease_id="a__b"), tmp_path)["status"] == "failed"


REGISTER = pd.DataFrame([
    {"source_id": "woah_disease_pages", "side": "benchmark", "fetch_method": "portal"},
    {"source_id": "idsp_tot_manual_2020", "side": "human", "fetch_method": "script"}])


def _caps(*ids):
    rows = []
    for sid, did in ids:
        rows.append({**{c: "" for c in CAPTURE_COLUMNS}, "capture_id": capture_id(sid, did), "source_id": sid,
                     "disease_id": did, "expect": "html", "status": "captured", "local_file": "x", "sha256": "y"})
    return pd.DataFrame(rows, columns=CAPTURE_COLUMNS)


def test_capture_id_resolves_to_base_source():
    caps = _caps(("woah_disease_pages", "rabies"))
    row = resolve_source("woah_disease_pages__rabies", REGISTER, caps)
    assert row["source_id"] == "woah_disease_pages" and row["side"] == "benchmark"
    assert resolve_source("idsp_tot_manual_2020", REGISTER, caps)["side"] == "human"
    for bad in ("woah_disease_pages__nipah", "nope"):
        try:
            resolve_source(bad, REGISTER, caps)
        except KeyError as e:
            assert bad in str(e)
        else:
            raise AssertionError("expected KeyError")


def test_validate_captures():
    assert validate_captures(_caps(("woah_disease_pages", "rabies")), REGISTER) == []
    bad = _caps(("woah_disease_pages", "rabies"), ("woah_disease_pages", "rabies"), ("ghost", "x"))
    bad.loc[0, "status"] = "weird"
    msgs = " | ".join(validate_captures(bad, REGISTER))
    assert "duplicate" in msgs and "ghost" in msgs and "weird" in msgs


def _root(tmp_path, caps=None):
    (tmp_path / "data").mkdir()
    REGISTER.to_csv(tmp_path / "data" / "source_register.csv", index=False)
    if caps is not None:
        caps.to_csv(tmp_path / "data" / "reference_captures.csv", index=False)
    return tmp_path


def _fact(source_id):
    return pd.DataFrame([{"disease_id": "nipah", "side": "animal", "dimension": "1", "element": "",
                          "value": "listed", "quote": "q", "source_id": source_id, "pdf_page": "1",
                          "extractor": "pass1"}], columns=TABLES["facts"])


def test_unregistered_capture_fails(tmp_path):
    root = _root(tmp_path, _caps(("woah_disease_pages", "rabies")))
    probs = rule_problems(_fact("woah_disease_pages__nipah"), "facts", root)
    assert any("woah_disease_pages__nipah" in p and "capture" in p for p in probs)


def test_registered_capture_inherits_base_side(tmp_path):
    root = _root(tmp_path, _caps(("woah_disease_pages", "nipah")))
    probs = rule_problems(_fact("woah_disease_pages__nipah"), "facts", root)
    # found as a capture, then judged as its base source: a benchmark source is not a governing source
    assert probs and "no row" not in probs[0] and "benchmark" in probs[0]


def test_capture_disease_mismatch_fails(tmp_path):
    from zrh.schema import UNIVERSE_SOURCES
    root = _root(tmp_path, _caps(("woah_disease_pages", "rabies")))
    out = tmp_path / "out"
    out.mkdir()
    pd.DataFrame([{"disease_id": "anthrax", "field": "zoonotic_ref", "value": "yes", "basis": "WOAH page",
                   "reference": "woah_disease_pages__rabies", "note": ""}],
                 columns=UNIVERSE_SOURCES).to_csv(out / "universe_sources.csv", index=False)
    universe = pd.DataFrame([{c: "" for c in TABLES["universe"]}])
    universe.loc[0, ["disease_id", "zoonotic_ref"]] = ["anthrax", "yes"]
    probs = universe_sources_problems(out, universe, root)
    assert any("anthrax" in p and "woah_disease_pages__rabies" in p and "rabies" in p for p in probs)
    pd.DataFrame([{"disease_id": "rabies", "field": "zoonotic_ref", "value": "yes", "basis": "WOAH page",
                   "reference": "woah_disease_pages__rabies", "note": ""}],
                 columns=UNIVERSE_SOURCES).to_csv(out / "universe_sources.csv", index=False)
    universe.loc[0, "disease_id"] = "rabies"
    assert universe_sources_problems(out, universe, root) == []
    pd.DataFrame([{"disease_id": "rabies", "field": "zoonotic_ref", "value": "yes", "basis": "WOAH page",
                   "reference": "woah_disease_pages__nipah", "note": ""}],
                 columns=UNIVERSE_SOURCES).to_csv(out / "universe_sources.csv", index=False)
    assert any("woah_disease_pages__nipah" in p for p in universe_sources_problems(out, universe, root))


def test_read_captures_absent_is_empty(tmp_path):
    assert list(read_captures(tmp_path).columns) == CAPTURE_COLUMNS and len(read_captures(tmp_path)) == 0


def test_script_main_with_empty_targets_writes_block(tmp_path):
    import importlib.util
    from pathlib import Path
    spec = importlib.util.spec_from_file_location(
        "cap04", Path(__file__).resolve().parents[1] / "src" / "04_capture_reference.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    root = _root(tmp_path)
    (root / "docs").mkdir()
    (root / "docs" / "AUTHOR_DOWNLOADS.md").write_text("# Mine\n\nhand-written\n", encoding="utf-8")
    pd.DataFrame(columns=["source_id", "disease_id", "url", "expect"]).to_csv(
        root / "data" / "reference_targets.csv", index=False)
    assert mod.main(["--no-wayback"], root=root) == 0
    md = (root / "docs" / "AUTHOR_DOWNLOADS.md").read_text(encoding="utf-8")
    assert "hand-written" in md and "Reference captures still needed" in md
    assert (root / "data" / "reference_captures.csv").exists()
