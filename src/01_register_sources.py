"""Register, archive and text-extract the study's sources.

Reads data/source_seed.csv, upserts rows into data/source_register.csv by source_id
(never blanking existing aacods_*, notes or wayback_url values), archives files under
data_raw/sources/, extracts text under data_local/text/, and writes
docs/AUTHOR_DOWNLOADS.md listing author-fetched rows still missing a file.

Run: python -I src/01_register_sources.py
"""
import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh import sources as S  # noqa: E402

SEED_FIELDS = ["title", "owner", "side", "jurisdiction", "version_date", "url", "fetch_method"]
PRESERVE = ["wayback_url", "notes"] + [c for c in S.REGISTER_COLUMNS if c.startswith("aacods_")]


def read_csv(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def main(root: Path = REPO_ROOT) -> int:
    SEED = root / "data" / "source_seed.csv"
    REGISTER = root / "data" / "source_register.csv"
    SOURCES_DIR = root / "data_raw" / "sources"
    AUTHOR_DIR = root / "data_raw" / "author_downloads"
    TEXT_DIR = root / "data_local" / "text"
    AUTHOR_MD = root / "docs" / "AUTHOR_DOWNLOADS.md"

    def rel(p: Path) -> str:
        return p.resolve().relative_to(root.resolve()).as_posix()

    if not SEED.exists():
        print(f"ERROR: seed file not found: {SEED}\n"
              "Create data/source_seed.csv (source_id,title,owner,side,jurisdiction,"
              "version_date,url,fetch_method,notes) first.", file=sys.stderr)
        return 1
    seed = read_csv(SEED)
    if "source_id" not in seed.columns:
        print("ERROR: seed file has no source_id column", file=sys.stderr)
        return 1
    if REGISTER.exists():
        reg = read_csv(REGISTER)
    else:
        reg = pd.DataFrame(columns=S.REGISTER_COLUMNS)
    for c in S.REGISTER_COLUMNS:
        if c not in reg.columns:
            reg[c] = ""
    records = {r["source_id"]: r for r in reg.to_dict("records")}
    order = list(records)
    failures: list[str] = []
    today = datetime.date.today().isoformat()

    for s in seed.to_dict("records"):
        sid = s["source_id"].strip()
        if not sid:
            continue
        if sid not in records:
            records[sid] = {c: "" for c in S.REGISTER_COLUMNS}
            order.append(sid)
        rec = records[sid]
        rec["source_id"] = sid
        for f in SEED_FIELDS:
            if f in s:
                rec[f] = s[f]
        # seed notes only fill an empty notes cell
        if not rec["notes"] and s.get("notes"):
            rec["notes"] = s["notes"]
        expect = (s.get("expect") or "pdf").strip() or "pdf"

        archived = None
        existing = SOURCES_DIR / f"{sid}.{expect}"
        try:
            if existing.exists() and rec["sha256"]:
                if S.sha256_file(existing) == rec["sha256"]:
                    archived = existing  # already archived and verified; do not refetch
                else:
                    failures.append(f"{sid}: archived file changed on disk (hash differs "
                                    "from register); not overwritten - use recheck")
            elif rec["fetch_method"] == "script":
                archived = S.fetch(sid, rec["url"], SOURCES_DIR, expect)
                rec["access_date"] = today
            elif rec["fetch_method"] == "author":
                found = sorted(AUTHOR_DIR.glob(f"{sid}.*")) if AUTHOR_DIR.exists() else []
                if found:
                    archived = S.ingest_local(sid, found[0], SOURCES_DIR, expect)
                    rec["access_date"] = today
            else:
                failures.append(f"{sid}: bad fetch_method {rec['fetch_method']!r}")
        except Exception as exc:
            failures.append(f"{sid}: {type(exc).__name__}: {exc}")

        if archived is not None:
            rec["local_file"] = rel(archived)
            rec["sha256"] = S.sha256_file(archived)
            try:
                S.extract_text(sid, archived, TEXT_DIR)
            except Exception as exc:
                failures.append(f"{sid}: text extraction failed: {type(exc).__name__}: {exc}")
            if (not rec["wayback_url"] or rec["wayback_url"].startswith("failed")) and rec["url"]:
                rec["wayback_url"] = S.wayback_save(rec["url"])

    out = pd.DataFrame([records[i] for i in order], columns=S.REGISTER_COLUMNS)
    REGISTER.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(REGISTER, index=False)

    missing = out[(out["fetch_method"] == "author") & (out["local_file"] == "")]
    lines = ["# Author downloads still needed", "",
             "Save each file in browser, named exactly as shown, under `data_raw/author_downloads/`.", ""]
    if missing.empty:
        lines.append("None outstanding.")
    for _, r in missing.iterrows():
        lines += [f"- `{r['source_id']}` - {r['title']}", f"  - URL: {r['url']}",
                  f"  - Save as: `data_raw/author_downloads/{r['source_id']}.pdf`"]
    AUTHOR_MD.parent.mkdir(parents=True, exist_ok=True)
    AUTHOR_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")

    problems = S.validate_register(out, root)
    for msg in failures + problems:
        print("PROBLEM:", msg, file=sys.stderr)
    print(f"{len(out)} sources in register; {len(missing)} awaiting author download.")
    return 1 if (failures or problems) else 0


if __name__ == "__main__":
    sys.exit(main())
