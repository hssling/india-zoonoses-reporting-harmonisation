import importlib.util
from pathlib import Path

import pandas as pd

import zrh.sources as S

_spec = importlib.util.spec_from_file_location(
    "register_runner", Path(__file__).resolve().parents[1] / "src" / "01_register_sources.py")
R = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(R)

SEED_COLS = "source_id,title,owner,side,jurisdiction,version_date,url,fetch_method,notes\n"


def _seed(root, *rows):
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "data" / "source_seed.csv").write_text(
        SEED_COLS + "".join(f"{r},T,O,human,India,2020,http://x/{r}.pdf,script,\n" for r in rows),
        encoding="utf-8")


def _write_register(root, **row):
    rec = {c: "" for c in S.REGISTER_COLUMNS}
    rec.update(row)
    pd.DataFrame([rec]).to_csv(root / "data" / "source_register.csv", index=False)


def _read(root):
    return pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False)


def _patch(monkeypatch, data=b"%PDF-1.4 fake"):
    monkeypatch.setattr(S, "_download", lambda url: data)
    monkeypatch.setattr(S, "wayback_save", lambda url: "https://web.archive.org/snap")
    monkeypatch.setattr(S, "extract_text", lambda *a, **k: 1)


def test_changed_archive_not_overwritten(tmp_path, monkeypatch, capsys):
    _patch(monkeypatch, b"%PDF-network")
    _seed(tmp_path, "s1")
    f = tmp_path / "data_raw" / "sources" / "s1.pdf"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"%PDF-edited")
    _write_register(tmp_path, source_id="s1", side="human", fetch_method="script",
                    sha256="A" * 64, local_file="data_raw/sources/s1.pdf")
    code = R.main(tmp_path)
    assert code != 0
    assert f.read_bytes() == b"%PDF-edited"
    assert _read(tmp_path).loc[0, "sha256"] == "A" * 64
    assert "s1" in capsys.readouterr().err


def test_extract_failure_keeps_register(tmp_path, monkeypatch, capsys):
    _patch(monkeypatch)

    def boom(sid, path, out):
        if sid == "s2":
            raise RuntimeError("corrupt pdf")
        return 1

    monkeypatch.setattr(S, "extract_text", boom)
    _seed(tmp_path, "s1", "s2")
    code = R.main(tmp_path)
    df = _read(tmp_path)
    assert code != 0
    assert list(df["source_id"]) == ["s1", "s2"]
    assert df.loc[0, "sha256"] and df.loc[0, "local_file"] == "data_raw/sources/s1.pdf"
    assert "s2" in capsys.readouterr().err


def test_upsert_preserves_hand_filled(tmp_path, monkeypatch):
    _patch(monkeypatch)
    _seed(tmp_path, "s1")
    _write_register(tmp_path, source_id="s1", aacods_authority="yes", notes="hand",
                    wayback_url="https://web.archive.org/x")
    R.main(tmp_path)
    row = _read(tmp_path).iloc[0]
    assert row["aacods_authority"] == "yes"
    assert row["notes"] == "hand"
    assert row["wayback_url"] == "https://web.archive.org/x"
    assert row["sha256"]


# ---- final review I4: a re-run never overwrites register provenance; L42: a local_file needs a sha256 ----

REPO = Path(__file__).resolve().parents[1]


def _author_row(root, sid="a1", content=b"%PDF-author", **extra):
    f = root / "data_raw" / "author_downloads" / f"{sid}.pdf"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(content)
    row = dict(source_id=sid, title="T", owner="O", side="human", jurisdiction="India", version_date="2009-03-20",
               url=f"http://x/{sid}", access_date="2026-12-06", fetch_method="author",
               local_file=f"data_raw/author_downloads/{sid}.pdf", sha256=S.sha256_file(f), notes="author note")
    row.update(extra)
    return row


def _seed_author(root, sid="a1", version_date=""):
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "data" / "source_seed.csv").write_text(
        SEED_COLS + f"{sid},T,O,human,India,{version_date},http://x/{sid},author,\n", encoding="utf-8")


def test_rerun_keeps_author_row_provenance(tmp_path, monkeypatch):
    _patch(monkeypatch)
    _seed_author(tmp_path)  # the seed has no version_date for this row
    _write_register(tmp_path, **_author_row(tmp_path))
    assert R.main(tmp_path) == 0
    row = _read(tmp_path).iloc[0]
    assert row["version_date"] == "2009-03-20"
    assert row["access_date"] == "2026-12-06"
    assert row["local_file"] == "data_raw/author_downloads/a1.pdf"
    assert row["notes"] == "author note"
    assert not (tmp_path / "data_raw" / "sources" / "a1.pdf").exists()  # not re-ingested


def test_rerun_keeps_access_date_of_an_archived_script_row(tmp_path, monkeypatch):
    _patch(monkeypatch, b"%PDF-1.4 fake")
    _seed(tmp_path, "s1")
    f = tmp_path / "data_raw" / "sources" / "s1.pdf"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"%PDF-1.4 fake")
    _write_register(tmp_path, source_id="s1", side="human", fetch_method="script", version_date="2019",
                    access_date="2026-11-01", sha256=S.sha256_file(f), local_file="data_raw/sources/s1.pdf")
    assert R.main(tmp_path) == 0
    row = _read(tmp_path).iloc[0]
    assert row["access_date"] == "2026-11-01"
    assert row["version_date"] == "2019"  # register value kept over the seed's 2020


def test_new_row_gets_access_date_and_seed_values(tmp_path, monkeypatch):
    _patch(monkeypatch)
    _seed(tmp_path, "s1")
    assert R.main(tmp_path) == 0
    row = _read(tmp_path).iloc[0]
    assert row["access_date"] and row["version_date"] == "2020" and row["sha256"]


def test_validate_register_flags_local_file_without_sha(tmp_path):
    f = tmp_path / "data_raw" / "sources" / "s1.pdf"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"%PDF")
    rec = {c: "" for c in S.REGISTER_COLUMNS}
    rec.update(source_id="s1", side="human", fetch_method="script", local_file="data_raw/sources/s1.pdf")
    problems = S.validate_register(pd.DataFrame([rec]), tmp_path)
    assert any("no sha256" in p for p in problems)


def test_author_downloads_keeps_hand_written_text(tmp_path, monkeypatch):
    _patch(monkeypatch)
    _seed_author(tmp_path, "a2")
    md = tmp_path / "docs" / "AUTHOR_DOWNLOADS.md"
    md.parent.mkdir(parents=True)
    md.write_text("# Hand notes\n\nKeep this paragraph.\n", encoding="utf-8")
    R.main(tmp_path)
    R.main(tmp_path)
    text = md.read_text(encoding="utf-8")
    assert "Keep this paragraph." in text
    assert text.count("`a2`") == 1  # the generated block is replaced, not appended twice


def test_rerun_on_a_copy_of_the_current_register_changes_no_provenance(tmp_path, monkeypatch):
    """Regression (I4): the current seed and register, with stand-in files for every archived source."""
    _patch(monkeypatch)
    (tmp_path / "data").mkdir()
    for name in ("source_seed.csv", "source_register.csv"):
        (tmp_path / "data" / name).write_bytes((REPO / "data" / name).read_bytes())
    reg = _read(tmp_path)
    for i, r in reg.iterrows():  # stand-in archive files; the copy's hashes are set to match them
        if r["local_file"]:
            f = tmp_path / r["local_file"]
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(b"%PDF stand-in " + r["source_id"].encode())
            reg.loc[i, "sha256"] = S.sha256_file(f)
    reg.to_csv(tmp_path / "data" / "source_register.csv", index=False)
    R.main(tmp_path)
    after = _read(tmp_path)
    cols = [c for c in S.REGISTER_COLUMNS if c != "wayback_url"]  # a failed snapshot may be retried
    pd.testing.assert_frame_equal(after[cols], reg[cols])


def test_unregistered_archive_file_is_never_overwritten(tmp_path, monkeypatch):
    _patch(monkeypatch, b"%PDF-network")
    _seed(tmp_path, "s1")
    f = tmp_path / "data_raw" / "sources" / "s1.pdf"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"%PDF-earlier")
    assert R.main(tmp_path) != 0
    assert f.read_bytes() == b"%PDF-earlier"


def test_a_resolved_author_row_is_not_listed_as_awaiting_download(tmp_path, monkeypatch):
    """R68: an author-fetched row with no file whose notes start `RESOLVED:` needs no download."""
    _patch(monkeypatch)
    _seed_author(tmp_path, "a3")
    _write_register(tmp_path, source_id="a3", title="T", owner="O", side="human", jurisdiction="India",
                    url="http://x/a3", fetch_method="author", notes="RESOLVED: covered by two other sources.")
    assert R.main(tmp_path) == 0
    text = (tmp_path / "docs" / "AUTHOR_DOWNLOADS.md").read_text(encoding="utf-8")
    assert "`a3`" not in text and "None outstanding." in text


def test_portal_method_is_valid_and_needs_no_file():
    """R72: a dynamic portal (evidence saved as dated per-disease query exports at extraction) has no archive file."""
    rec = {c: "" for c in S.REGISTER_COLUMNS}
    rec.update(source_id="p1", side="benchmark", fetch_method="portal")
    assert "portal" in S.FETCH_METHODS
    assert not any("fetch_method" in p for p in S.validate_register(pd.DataFrame([rec]), Path(".")))
    rec["fetch_method"] = "web"
    assert any("bad fetch_method" in p for p in S.validate_register(pd.DataFrame([rec]), Path(".")))


def test_runner_leaves_a_portal_row_alone(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(S, "_download", lambda url: calls.append(url) or b"%PDF")
    monkeypatch.setattr(S, "wayback_save", lambda url: calls.append(url) or "x")
    (tmp_path / "data").mkdir()
    (tmp_path / "data" / "source_seed.csv").write_text(
        SEED_COLS + "p1,T,O,benchmark,Intl,,http://x/p1,portal,N\n", encoding="utf-8")
    assert R.main(tmp_path) == 0 and calls == []
    row = _read(tmp_path).iloc[0]
    assert row["fetch_method"] == "portal" and row["local_file"] == "" and row["sha256"] == ""
