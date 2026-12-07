"""Derive the reference tables stage B cites for `taylor=`, the WAHIS animal leg (Task 4f; addendum ADD-4; ruling
P2-R61) and `woah=no_page` (Task 4h; addendum ADD-6); design: zrh.derived.

  taylor_2001__pathogen_database_bold          Taylor et al. 2001 Appendix A, one row per species with its group and
                                               bold flag (zoonotic yes/no), from capture taylor_2001__pathogen_database
  wahis_animal_reports__india_union_2015_2026  the de-duplicated union of the India rows of the WAHIS India export
                                               (capture wahis_animal_reports__india_six_monthly_2016_2026) and the
                                               author's world export (data_raw/author_downloads/wahis_companion/)
  woah_disease_pages__index                    the WOAH animal-diseases index, one row per disease-page URL (title,
                                               url, index_page), from captures woah_disease_pages__index_p01..p14
                                               (Task 4h; addendum ADD-6)
  woah_terrestrial_manual__contents            the Terrestrial Manual contents, one row per chapter (chapter, title,
                                               adopted, url), from capture woah_terrestrial_manual__contents_2024

The inputs and their sha256 are pinned in data/derived_references.csv (derived_capture_id,input,input_sha256,rule,
rows; `input` is a capture id or a path from the repository root; `rows`, when not blank, is the derived table's row
count, the same on every input row of one id); an input whose sha256 differs, or a table whose row count differs
from its pin, stops the run before anything is written. Each table goes to data_raw/captures/<id>.csv (UTF-8, no BOM, LF), its text pages to
data_local/text/<id>/pNNN.txt (zrh.capture.sheet_pages: header on every page, 200 rows a page), and it gets a
`captured` row in data/reference_captures.csv (other rows are kept byte for byte). Re-running on the same inputs
changes nothing; an existing derived row that would change stops the run (remove it deliberately to re-derive).
src/04_capture_reference.py never fetches or retries these rows: they have no target, and a row with no target is
kept as it is.

--check  verify only: inputs against the manifest, and the derived csv, its pages and its register row against a
         fresh derivation; writes nothing; exit 1 on any difference

Run: python -I src/04e_derive_references.py [--check]
"""
import argparse
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh import capture as C  # noqa: E402
from zrh import derived as D  # noqa: E402
from zrh import sources as S  # noqa: E402

SCRIPT = "src/04e_derive_references.py"
TAYLOR_ID = "taylor_2001__pathogen_database_bold"
WAHIS_ID = "wahis_animal_reports__india_union_2015_2026"
WOAH_INDEX_ID = "woah_disease_pages__index"
WOAH_MANUAL_ID = "woah_terrestrial_manual__contents"


def build_taylor(paths):
    (pdf,) = paths
    df = D.taylor_species(pdf)
    return df, [f"zoonotic yes {int((df['zoonotic'] == 'yes').sum())}"]


def build_wahis(paths):
    india, world = paths
    return D.wahis_union(india, world), []


def build_woah_index(paths):
    return D.woah_disease_index(paths), []


def build_woah_manual(paths):
    if len(paths) != 1:
        raise D.DerivedError(f"WOAH Terrestrial Manual contents: one input expected, got {len(paths)}")
    return D.woah_manual_contents(paths[0]), []


BUILDERS = {TAYLOR_ID: build_taylor, WAHIS_ID: build_wahis, WOAH_INDEX_ID: build_woah_index,
            WOAH_MANUAL_ID: build_woah_manual}


class Stop(Exception):
    pass


def _inputs(man: pd.DataFrame, captures: pd.DataFrame, root: Path, builders) -> dict:
    """{derived id: [(input, sha256, path, capture row or None)]}, every input's hash checked against the manifest."""
    unknown = sorted(set(man["derived_capture_id"]) - set(builders))
    if unknown:
        raise Stop(f"{D.MANIFEST_CSV.as_posix()}: unknown derived capture id(s) {unknown}; known: {sorted(builders)}")
    absent = sorted(set(builders) - set(man["derived_capture_id"]))
    if absent:
        raise Stop(f"{D.MANIFEST_CSV.as_posix()}: no input row for {absent}")
    caps = {r["capture_id"]: r for r in captures.to_dict("records")}
    out: dict[str, list] = {}
    for _, m in man.iterrows():
        name, want = m["input"].strip(), m["input_sha256"].strip()
        cap = caps.get(name)
        if cap is not None:
            if cap["status"] != "captured":
                raise Stop(f"input capture {name!r} has status {cap['status']!r}, not 'captured'")
            if cap["sha256"] != want:
                raise Stop(f"input {name}: the register's sha256 {cap['sha256']} differs from the manifest's {want}")
            path = root / cap["local_file"]
        elif C.is_capture_id(name) and not Path(name).suffix:
            raise Stop(f"input {name!r} has no row in {C.CAPTURES_CSV.as_posix()}")
        else:
            path = root / name
        if not path.is_file():
            raise Stop(f"input {name}: file not found: {path}")
        got = S.sha256_file(path)
        if got != want:
            raise Stop(f"input {name}: sha256 {got} differs from the manifest's {want}; refusing to derive")
        out.setdefault(m["derived_capture_id"], []).append((name, want, path, cap))
    for did, ins in out.items():
        if ins[0][3] is None:
            raise Stop(f"{did}: its first input must be a capture id (it supplies the url and access_date)")
    return out


def _row_pins(man: pd.DataFrame) -> dict:
    """{derived id: pinned row count or None}; Stop when one id's input rows disagree or a pin is not a count."""
    out = {}
    for did, g in man.groupby("derived_capture_id", sort=False):
        vals = sorted({v.strip() for v in g["rows"]})
        if len(vals) > 1:
            raise Stop(f"{D.MANIFEST_CSV.as_posix()}: {did} has different `rows` pins {vals}")
        if vals[0] and not vals[0].isdigit():
            raise Stop(f"{D.MANIFEST_CSV.as_posix()}: {did} `rows` must be a count or blank, not {vals[0]!r}")
        out[did] = int(vals[0]) if vals[0] else None
    return out


def _derive(did: str, ins: list, builders, rows: int | None = None) -> tuple[bytes, list[str], dict]:
    df, extra = builders[did]([p for _, _, p, _ in ins])
    if rows is not None and len(df) != rows:
        raise Stop(f"{did}: {len(df)} rows derived, the manifest pins {rows}; refusing to write")
    data = D.derived_csv_bytes(df)
    pages, spans = D.text_pages(df)
    first = ins[0][3]
    sid, dis = did.split(C.SEP, 1)
    note = "; ".join([f"derived by {SCRIPT} from " + "; ".join(f"{n} sha256 {h}" for n, h, _, _ in ins),
                      f"rows {len(df)}", *extra, f"pages: {D.pages_note(spans)}"])
    row = {c: "" for c in C.CAPTURE_COLUMNS}
    row.update(capture_id=did, source_id=sid, disease_id=dis, url=first["url"], expect="csv",
               access_date=first["access_date"], local_file=(C.CAPTURE_DIR / f"{did}.csv").as_posix(),
               sha256=hashlib.sha256(data).hexdigest(), wayback_url="", status="captured", note=note)
    return data, pages, row


def _page_problems(root: Path, did: str, pages: list[str]) -> list[str]:
    probs = []
    tdir = root / C.TEXT_DIR / did
    have = sorted(tdir.glob("p*.txt")) if tdir.exists() else []
    want = [f"p{i:03d}.txt" for i in range(1, len(pages) + 1)]
    if [p.name for p in have] != want:
        probs.append(f"{did}: text pages {[p.name for p in have]} are not {want[0]}-{want[-1]}")
    else:
        for p, text in zip(have, pages):
            if p.read_text(encoding="utf-8") != text:
                probs.append(f"{did}: text page {p.stem} differs from the derivation")
    return probs


def _check(root: Path, did: str, data: bytes, pages: list[str], row: dict, existing: dict | None) -> list[str]:
    probs = []
    csv_path = root / C.CAPTURE_DIR / f"{did}.csv"
    if not csv_path.exists() or csv_path.read_bytes() != data:
        probs.append(f"{did}: {csv_path.relative_to(root).as_posix()} is missing or differs from the derivation")
    probs += _page_problems(root, did, pages)
    if existing is None:
        probs.append(f"{did}: no row in {C.CAPTURES_CSV.as_posix()}")
    elif existing != row:
        diff = sorted(k for k in row if existing.get(k) != row[k])
        probs.append(f"{did}: register row differs from the derivation in {diff}")
    return probs


def main(argv=None, root: Path = REPO_ROOT, builders=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args(argv)
    root, builders = Path(root), builders or BUILDERS
    try:
        man = D.read_manifest(root)
        register = pd.read_csv(root / "data" / "source_register.csv", dtype=str, keep_default_na=False)
        captures = C.read_captures(root)
        inputs = _inputs(man, captures, root, builders)
        pins = _row_pins(man)
        prior = {r["capture_id"]: r for r in captures.to_dict("records")}
        derived = {did: _derive(did, ins, builders, pins.get(did)) for did, ins in inputs.items()}
    except (Stop, D.DerivedError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.check:
        probs = [p for did, (data, pages, row) in derived.items()
                 for p in _check(root, did, data, pages, row, prior.get(did))]
        for p in probs:
            print("PROBLEM:", p, file=sys.stderr)
        print("OK" if not probs else f"{len(probs)} problem(s)")
        return 1 if probs else 0
    changed = {did: row for did, (_, _, row) in derived.items() if prior.get(did) != row}
    clash = [did for did in changed if did in prior]
    if clash:
        for did in clash:
            diff = sorted(k for k in changed[did] if prior[did].get(k) != changed[did][k])
            print(f"ERROR: {did}: the existing register row would change ({diff}); a derived row is never rewritten "
                  "in place: remove it deliberately to re-derive", file=sys.stderr)
        return 1
    for did, (data, pages, row) in derived.items():
        dest = root / row["local_file"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        if not dest.exists() or dest.read_bytes() != data:
            dest.write_bytes(data)
        if _page_problems(root, did, pages):  # missing or stale: rewrite all of them
            C.write_text_pages(root / C.TEXT_DIR / did, pages)
    if changed:
        out = pd.concat([captures, pd.DataFrame(list(changed.values()), columns=C.CAPTURE_COLUMNS)],
                        ignore_index=True)
        out.to_csv(root / C.CAPTURES_CSV, index=False)
    else:
        out = captures
    problems = C.validate_captures(out[out["capture_id"].isin(list(derived))], register, root)
    for p in problems:
        print("PROBLEM:", p, file=sys.stderr)
    for did, (_, pages, row) in derived.items():
        state = "added" if did in changed else "unchanged"
        print(f"{did}: {state}; {row['note']}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
