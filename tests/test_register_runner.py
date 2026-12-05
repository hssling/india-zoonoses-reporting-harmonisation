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
