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


# ---- fix round 1 (review I1-I4, M2-M6) ----
import importlib.util  # noqa: E402
from pathlib import Path  # noqa: E402

from zrh.governing import governing_issues  # noqa: E402
from zrh.passcheck import check_pass  # noqa: E402
from zrh.schema import UNIVERSE_SOURCES  # noqa: E402

QUOTE = "rabies is a zoonotic viral disease affecting domestic and wild animals"
JOINT_REG = pd.DataFrame([
    {"source_id": "woah_disease_pages", "side": "benchmark", "fetch_method": "portal"},
    {"source_id": "idsp_tot_manual_2020", "side": "human", "fetch_method": "script"}])


def _real_root(tmp_path, disease="rabies", status="captured", tamper=None):
    """A root holding one real capture (raw file + text) of woah_disease_pages for `disease`."""
    (tmp_path / "data").mkdir(parents=True, exist_ok=True)
    JOINT_REG.to_csv(tmp_path / "data" / "source_register.csv", index=False)
    f, _ = _fetcher(HTML.encode())
    row = capture_one(_target(disease_id=disease), tmp_path, fetcher=f)
    row["status"] = status
    if tamper == "file":
        (tmp_path / row["local_file"]).write_bytes(b"<html>edited</html>")
    if tamper == "missing_file":
        (tmp_path / row["local_file"]).unlink()
    if tamper == "missing_text":
        (tmp_path / "data_local" / "text" / row["capture_id"] / "p001.txt").unlink()
    pd.DataFrame([row], columns=CAPTURE_COLUMNS).to_csv(tmp_path / "data" / "reference_captures.csv", index=False)
    pd.DataFrame({"disease_id": ["rabies", "nipah", "anthrax"]}).to_csv(
        tmp_path / "data" / "disease_synonyms.csv", index=False)
    return tmp_path, row["capture_id"]


def _fact_for(disease, source_id, side="animal", **kw):
    r = {"disease_id": disease, "side": side, "dimension": "1", "element": "", "value": "listed", "quote": QUOTE,
         "source_id": source_id, "pdf_page": "1", "extractor": "pass1"}
    r.update(kw)
    return pd.DataFrame([r], columns=TABLES["facts"])


def test_governing_checks_status_and_disease_of_a_cited_capture():
    caps = _caps(("woah_disease_pages", "rabies"))
    ok = governing_issues(_fact_for("rabies", "woah_disease_pages__rabies"), JOINT_REG, caps)
    assert ok and "benchmark" in ok[0]["issue"]  # reaches the base-source side judgement
    wrong = governing_issues(_fact_for("nipah", "woah_disease_pages__rabies"), JOINT_REG, caps)
    assert "nipah" in wrong[0]["issue"] and "rabies" in wrong[0]["issue"]
    for st in ("failed", "author_needed"):
        c = caps.copy()
        c["status"] = st
        iss = governing_issues(_fact_for("rabies", "woah_disease_pages__rabies"), JOINT_REG, c)
        assert st in iss[0]["issue"] and "woah_disease_pages__rabies" in iss[0]["issue"]


def test_03_author_agreement_uses_captures_like_the_pass_check(tmp_path):
    root, cid = _real_root(tmp_path)
    spec = importlib.util.spec_from_file_location(
        "agree03", Path(__file__).resolve().parents[1] / "src" / "03_author_agreement.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for facts in (_fact_for("rabies", cid), _fact_for("nipah", cid), _fact_for("rabies", "woah_disease_pages__zz")):
        at_pass = rule_problems(facts, "facts", root)
        adj = facts.assign(adjudication="")
        at_03 = mod._flags(root, "facts", adj, root / "none.xlsx", root)["governing_source"]
        assert len(at_pass) == len(at_03) == 1
        assert at_03[0]["issue"] in at_pass[0]
        assert "no row" not in at_03[0]["issue"] or cid not in facts["source_id"].tolist()


def _us(out, disease, reference):
    out.mkdir(exist_ok=True)
    pd.DataFrame([{"disease_id": disease, "field": "zoonotic_ref", "value": "yes", "basis": "WOAH page",
                   "reference": reference, "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
        out / "universe_sources.csv", index=False)
    u = pd.DataFrame([{c: "" for c in TABLES["universe"]}])
    u.loc[0, ["disease_id", "zoonotic_ref"]] = [disease, "yes"]
    return u


def test_universe_sources_requires_captured_status(tmp_path):
    for st in ("failed", "author_needed"):
        root, cid = _real_root(tmp_path / st, status=st)
        out = root / "out"
        u = _us(out, "rabies", cid)
        probs = universe_sources_problems(out, u, root)
        assert any(cid in p and st in p for p in probs)


def test_universe_sources_unknown_prefix_and_hyphen_and_filename(tmp_path):
    root, cid = _real_root(tmp_path)
    out = root / "out"
    u = _us(out, "rabies", "see woah_dissease_pagess__rabies p3")
    assert any("woah_dissease_pagess__rabies" in p for p in universe_sources_problems(out, u, root))
    u = _us(out, "rabies", "woah_disease_pages__foot-and-mouth")
    assert any("woah_disease_pages__foot-and-mouth" in p for p in universe_sources_problems(out, u, root))
    u = _us(out, "rabies", "supplement AAa2009__27.pdf and " + cid)
    assert universe_sources_problems(out, u, root) == []
    try:
        universe_sources_problems(out, u)  # root is required
    except TypeError:
        pass
    else:
        raise AssertionError("root must be required")


def test_check_pass_rejects_tampered_or_missing_capture_files(tmp_path):
    for tamper in ("file", "missing_file", "missing_text"):
        root, cid = _real_root(tmp_path / tamper, tamper=tamper)
        out = root / "out"
        out.mkdir()
        for t, cols in TABLES.items():
            pd.DataFrame(columns=cols).to_csv(out / f"{t}.csv", index=False)
        pd.DataFrame([{"disease_id": "rabies", "field": "zoonotic_ref", "value": "yes", "basis": "b",
                       "reference": cid, "note": ""}], columns=UNIVERSE_SOURCES).to_csv(
            out / "universe_sources.csv", index=False)
        row = {c: "not_classified" for c in TABLES["universe"]}
        row.update(disease_id="rabies", schedule_group="", extractor="pass1", zoonotic_ref="yes",
                   endemicity="not_classified", host_stratum="not_classified")
        pd.DataFrame([row], columns=TABLES["universe"]).to_csv(out / "universe.csv", index=False)
        probs = check_pass(out, root)
        assert any(cid in p for p in probs), (tamper, probs)


def test_failed_rows_listed_for_author_and_htmlish_other_is_author_needed(tmp_path):
    for body in (b"<!-- c --><html><body>x</body></html>", b"<head><title>x</title></head><body>y</body>"):
        f, _ = _fetcher(body)
        assert capture_one(_target(expect="pdf"), tmp_path, fetcher=f)["status"] == "author_needed"
    spec = importlib.util.spec_from_file_location(
        "cap04b", Path(__file__).resolve().parents[1] / "src" / "04_capture_reference.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    caps = _caps(("woah_disease_pages", "rabies"))
    caps.loc[0, ["status", "note"]] = ["failed", "HTTP 500"]
    assert "woah_disease_pages__rabies" in mod.author_block(caps)


def test_wayback_failure_is_blank_with_note(tmp_path):
    f, _ = _fetcher(HTML.encode())
    row = capture_one(_target(), tmp_path, fetcher=f, wayback=lambda u: "failed: HTTP 429, no snapshot location")
    assert row["status"] == "captured" and row["wayback_url"] == "" and "HTTP 429" in row["note"]
    bad = _caps(("woah_disease_pages", "rabies"))
    bad.loc[0, "wayback_url"] = "failed: x"
    assert any("wayback" in p for p in validate_captures(bad, REGISTER))


def test_csv_written_after_each_target(tmp_path):
    seen = []
    targets = pd.DataFrame([_target(disease_id="a1"), _target(disease_id="a2")])
    f, _ = _fetcher(HTML.encode())
    run_targets(targets, pd.DataFrame(columns=CAPTURE_COLUMNS), tmp_path, fetcher=f, save=lambda df: seen.append(len(df)))
    assert seen == [1, 2]


def test_html_charset_honoured(tmp_path):
    text = PAGE + "Caf\u00e9 \u00fcber " + PAGE
    for body in (('<!DOCTYPE html><html><head><meta charset="windows-1252"></head><body><p>' + text
                  + "</p></body></html>").encode("cp1252"),
                 b"\xef\xbb\xbf" + ("<!DOCTYPE html><html><body><p>" + text + "</p></body></html>").encode("utf-8")):
        f, _ = _fetcher(body)
        row = capture_one(_target(), tmp_path, fetcher=f)
        got = (tmp_path / "data_local" / "text" / row["capture_id"] / "p001.txt").read_text(encoding="utf-8")
        assert "Caf\u00e9 \u00fcber" in got and "\ufffd" not in got
