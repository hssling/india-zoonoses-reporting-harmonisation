"""Task 6: cut-off re-check (src/05_cutoff_recheck.py, zrh.cutoff)."""
import importlib.util
from datetime import datetime, timedelta, timezone

import pandas as pd
import pytest

from zrh import REPO_ROOT
from zrh.capture import CAPTURE_COLUMNS
from zrh.cutoff import COLUMNS, affected_rows, capture_items, register_items, run_recheck
from zrh.sources import REGISTER_COLUMNS, sha256_file

IST = timezone(timedelta(hours=5, minutes=30))


def _script():
    spec = importlib.util.spec_from_file_location("cutoff_script", REPO_ROOT / "src" / "05_cutoff_recheck.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _repo(tmp_path):
    root = tmp_path / "repo"
    files = {"s1": b"%PDF-old-1", "s2": b"%PDF-same", "s3": b"%PDF-gone"}
    reg = []
    for sid, data in files.items():
        p = root / "data_raw" / "sources" / f"{sid}.pdf"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        r = {c: "" for c in REGISTER_COLUMNS}
        r.update(source_id=sid, fetch_method="script", url=f"http://x/{sid}.pdf",
                 local_file=f"data_raw/sources/{sid}.pdf", sha256=sha256_file(p))
        reg.append(r)
    r = {c: "" for c in REGISTER_COLUMNS}
    r.update(source_id="a1", fetch_method="author", url="http://x/a1.pdf", local_file="data_raw/sources/a1.pdf")
    reg.append(r)
    (root / "data").mkdir(parents=True, exist_ok=True)
    pd.DataFrame(reg, columns=REGISTER_COLUMNS).to_csv(root / "data" / "source_register.csv", index=False)
    cap = root / "data_raw" / "captures" / "woah_disease_pages__rabies.html"
    cap.parent.mkdir(parents=True, exist_ok=True)
    cap.write_bytes(b"<html>old page</html>")
    caps = []
    for cid, src, status in (("woah_disease_pages__rabies", "woah_disease_pages", "captured"),
                             ("pubmed_india_2016_2026__rabies", "pubmed_india_2016_2026", "captured"),
                             ("woah_disease_pages__index", "woah_disease_pages", "captured"),
                             ("woah_disease_cards__rabies", "woah_disease_cards", "author_needed")):
        c = {k: "" for k in CAPTURE_COLUMNS}
        c.update(capture_id=cid, source_id=src, disease_id=cid.split("__")[1], url=f"http://x/{cid}",
                 local_file=f"data_raw/captures/{cid}.html", status=status,
                 sha256=sha256_file(cap) if cid == "woah_disease_pages__rabies" else "")
        caps.append(c)
    pd.DataFrame(caps, columns=CAPTURE_COLUMNS).to_csv(root / "data" / "reference_captures.csv", index=False)
    adj = root / "data" / "extraction" / "full" / "adjudicated"
    adj.mkdir(parents=True)
    pd.DataFrame([["rabies", "human", "1", "listed", "listed", "q", "s1", "3", "pass1", "agreed"],
                  ["rabies", "animal", "1", "schedule", "listed", "q", "s2", "5", "pass1", "agreed"]],
                 columns=["disease_id", "side", "dimension", "element", "value", "quote", "source_id", "pdf_page",
                          "extractor", "adjudication"]).to_csv(adj / "facts.csv", index=False)
    for p in ("pass1", "pass2"):
        d = root / "data" / "extraction" / "full" / p
        d.mkdir(parents=True)
        pd.DataFrame([["rabies", "host_stratum", "domestic", "b", "woah_disease_pages__rabies p001; s9 p002", ""]],
                     columns=["disease_id", "field", "value", "basis", "reference", "note"]
                     ).to_csv(d / "universe_sources.csv", index=False)
    return root


def _fetcher(url):
    return {"http://x/s1.pdf": b"%PDF-new-1", "http://x/s2.pdf": b"%PDF-same",
            "http://x/woah_disease_pages__rabies": b"<html>new page</html>"}.get(url) or _raise(url)


def _raise(url):
    raise ConnectionError(url)


def test_items_selected(tmp_path):
    root = _repo(tmp_path)
    reg = register_items(pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False))
    assert reg["id"].tolist() == ["s1", "s2", "s3"]  # author / portal rows are not re-fetched
    caps = capture_items(pd.read_csv(root / "data" / "reference_captures.csv", dtype=str, keep_default_na=False))
    assert caps["id"].tolist() == ["woah_disease_pages__rabies"]  # literature, derived, uncaptured excluded


def test_changed_hash_reported_not_replaced(tmp_path):
    root = _repo(tmp_path)
    out = run_recheck(root, fetcher=_fetcher).set_index("source_or_capture_id")
    assert list(out.reset_index().columns) == COLUMNS
    assert out.loc["s1", "status"] == "changed" and out.loc["s2", "status"] == "unchanged"
    assert out.loc["s3", "status"] == "unreachable" and out.loc["s3", "new_sha256"] == ""
    arch = root / "data_raw" / "sources"
    assert (arch / "s1.pdf").read_bytes() == b"%PDF-old-1"           # archived file kept
    assert (arch / "s1.cutoff.pdf").read_bytes() == b"%PDF-new-1"    # new copy beside it
    assert out.loc["s1", "new_file"] == "data_raw/sources/s1.cutoff.pdf"
    assert not (arch / "s2.cutoff.pdf").exists() and out.loc["s2", "new_file"] == ""
    cap = out.loc["woah_disease_pages__rabies"]
    assert cap["status"] == "changed" and cap["kind"] == "capture"
    assert (root / "data_raw" / "captures" / "woah_disease_pages__rabies.cutoff.html").exists()


def test_dry_run_saves_nothing(tmp_path):
    root = _repo(tmp_path)
    out = run_recheck(root, fetcher=_fetcher, save=False).set_index("source_or_capture_id")
    assert out.loc["s1", "status"] == "changed" and out.loc["s1", "new_file"] == ""
    assert not (root / "data_raw" / "sources" / "s1.cutoff.pdf").exists()


def test_affected_rows_listed(tmp_path):
    root = _repo(tmp_path)
    out = run_recheck(root, fetcher=_fetcher).set_index("source_or_capture_id")
    assert out.loc["s1", "affected_rows"] == "facts:rabies/human/D1/listed"
    assert out.loc["woah_disease_pages__rabies", "affected_rows"] == "universe:rabies/host_stratum"  # de-duplicated
    assert out.loc["s2", "affected_rows"] == ""  # unchanged: not listed
    assert out.loc["s3", "affected_rows"] == ""


def test_affected_rows_exact_token():
    facts = pd.DataFrame({"disease_id": ["d"], "side": ["human"], "dimension": ["2"], "element": ["e"],
                          "source_id": ["s10"]})
    us = pd.DataFrame({"disease_id": ["d"], "field": ["endemicity"], "reference": ["s10 p001"]})
    assert affected_rows("s1", facts, [us]) == ""


def test_refuses_before_cutoff(tmp_path):
    mod, root = _script(), _repo(tmp_path)
    early = datetime(2026, 12, 30, 23, 59, tzinfo=IST)
    with pytest.raises(SystemExit, match="2026-12-31"):
        mod.main(["--root", str(root)], now=early, fetcher=_fetcher)
    assert not (root / "data" / "cutoff_recheck_2026-12-31.csv").exists()
    assert not (root / "data_raw" / "sources" / "s1.cutoff.pdf").exists()
    # --dry-run runs early and writes nothing
    assert mod.main(["--root", str(root), "--dry-run"], now=early, fetcher=_fetcher) == 0
    assert not (root / "data" / "cutoff_recheck_2026-12-31.csv").exists()
    assert not (root / "data_raw" / "sources" / "s1.cutoff.pdf").exists()


def test_runs_on_cutoff_in_kolkata_and_never_overwrites(tmp_path):
    mod, root = _script(), _repo(tmp_path)
    utc_evening = datetime(2026, 12, 30, 19, 0, tzinfo=timezone.utc)  # 31 Dec 00:30 IST
    assert mod.main(["--root", str(root)], now=utc_evening, fetcher=_fetcher) == 0
    out = root / "data" / "cutoff_recheck_2026-12-31.csv"
    df = pd.read_csv(out, dtype=str, keep_default_na=False)
    assert list(df.columns) == COLUMNS and len(df) == 4
    with pytest.raises(SystemExit, match="exists"):
        mod.main(["--root", str(root)], now=utc_evening, fetcher=_fetcher)
