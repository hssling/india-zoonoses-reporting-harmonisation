"""Source register: archive documents, guard against HTML error pages, prove versions by hash."""
from __future__ import annotations

import hashlib
import shutil
import tempfile
from html.parser import HTMLParser
from pathlib import Path

import pandas as pd
import requests

from zrh import REPO_ROOT

REGISTER_COLUMNS = [
    "source_id", "title", "owner", "side", "jurisdiction", "version_date", "url",
    "access_date", "fetch_method", "local_file", "sha256", "wayback_url",
    "aacods_authority", "aacods_accuracy", "aacods_coverage", "aacods_objectivity",
    "aacods_date", "aacods_significance", "notes",
]
SIDES = {"human", "animal", "priority", "benchmark", "state", "context"}
# script: the runner downloads and archives a fixed file; author: the author saves it in a browser; portal (R72): a
# dynamic portal with no fixed file, whose evidence is saved as dated per-disease query exports at extraction.
FETCH_METHODS = {"script", "author", "portal"}
USER_AGENT = "research-archiver/1.0"
TIMEOUT = 60


class SourceError(Exception):
    """A source could not be archived or verified."""


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sniff_kind(path: Path) -> str:
    with open(path, "rb") as fh:
        head = fh.read(2048)
    if head.startswith(b"%PDF"):
        return "pdf"
    low = head.lstrip(b"\xef\xbb\xbf \t\r\n").lower()
    if low.startswith(b"<!doctype html") or low.startswith(b"<html"):
        return "html"
    return "other"


def _download(url: str) -> bytes:
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
    resp.raise_for_status()
    return resp.content


def _archive(source_id: str, src: Path, dest_dir: Path, expect: str) -> Path:
    kind = sniff_kind(src)
    if kind != expect:
        raise SourceError(f"{source_id}: expected {expect}, got {kind} (likely an error page)")
    dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / f"{source_id}.{expect}"
    if src.resolve() != dest.resolve():
        shutil.copyfile(src, dest)
    return dest


def fetch(source_id: str, url: str, dest_dir: Path, expect: str = "pdf") -> Path:
    data = _download(url)
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "download"
        tmp.write_bytes(data)
        return _archive(source_id, tmp, dest_dir, expect)


def ingest_local(source_id: str, path: Path, dest_dir: Path, expect: str = "pdf") -> Path:
    return _archive(source_id, Path(path), dest_dir, expect)


def wayback_save(url: str) -> str:
    try:
        # The save endpoint answers 302 with the snapshot address in 'Location' (observed
        # 6 Dec 2026); older behaviour used 'Content-Location'. Do not follow the redirect.
        resp = requests.get("https://web.archive.org/save/" + url,
                            headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT,
                            allow_redirects=False)
        h = {k.lower(): v for k, v in resp.headers.items()}
        loc = h.get("content-location") or h.get("location")
        if resp.status_code < 400 and loc and "/web/" in loc:
            return "https://web.archive.org" + loc if loc.startswith("/") else loc
        return f"failed: HTTP {resp.status_code}, no snapshot location"
    except Exception as exc:  # never raises by contract
        return f"failed: {type(exc).__name__}: {exc}"


class _TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts: list[str] = []
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self._skip += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self._skip:
            self._skip -= 1

    def handle_data(self, data):
        if not self._skip and data.strip():
            self.parts.append(data.strip())


def extract_text(source_id: str, path: Path, out_dir: Path) -> int:
    path = Path(path)
    target = Path(out_dir) / source_id
    target.mkdir(parents=True, exist_ok=True)
    if sniff_kind(path) == "html":
        parser = _TextExtractor()
        parser.feed(path.read_bytes().decode("utf-8", errors="replace"))
        (target / "p001.txt").write_text("\n".join(parser.parts), encoding="utf-8")
        return 1
    import fitz  # PyMuPDF
    with fitz.open(path) as doc:
        for i, page in enumerate(doc, start=1):
            (target / f"p{i:03d}.txt").write_text(page.get_text(), encoding="utf-8")
        return doc.page_count


def recheck(register: pd.DataFrame, dest_dir: Path) -> pd.DataFrame:
    rows = []
    for _, r in register[register["fetch_method"] == "script"].iterrows():
        old = r["sha256"]
        try:
            data = _download(r["url"])
            new = hashlib.sha256(data).hexdigest()
            status = "unchanged" if new == old else "changed"
        except Exception:
            new, status = "", "unreachable"
        rows.append({"source_id": r["source_id"], "old_sha256": old,
                     "new_sha256": new, "status": status})
    return pd.DataFrame(rows, columns=["source_id", "old_sha256", "new_sha256", "status"])


def validate_register(df: pd.DataFrame, root: Path = REPO_ROOT) -> list[str]:
    problems: list[str] = []
    missing = [c for c in REGISTER_COLUMNS if c not in df.columns]
    if missing:
        problems.append(f"missing columns: {missing}")
        return problems
    for sid in df.loc[df["source_id"].duplicated(keep=False), "source_id"].unique():
        problems.append(f"duplicate source_id: {sid}")
    for _, r in df.iterrows():
        sid = r["source_id"]
        if r["side"] not in SIDES:
            problems.append(f"{sid}: bad side {r['side']!r}")
        if r["fetch_method"] not in FETCH_METHODS:
            problems.append(f"{sid}: bad fetch_method {r['fetch_method']!r}")
        lf = r["local_file"]
        if lf and not r["sha256"]:
            problems.append(f"{sid}: local_file {lf} has no sha256 (no version proof)")
        if lf:
            p = Path(lf)
            if not p.is_absolute():
                p = root / p
            if not p.exists():
                problems.append(f"{sid}: local_file missing on disk: {lf}")
            elif r["sha256"] and sha256_file(p) != r["sha256"]:
                problems.append(f"{sid}: sha256 mismatch with {lf}")
    return problems
