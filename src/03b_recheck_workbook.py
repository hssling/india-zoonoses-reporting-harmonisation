"""Write the author re-check workbook for six adjudicated pilot ratings (ruling R67 (e); author decision, 6 Dec 2026).

Run: python -I src/03b_recheck_workbook.py [--run {pilot,full}]   (default and `--pilot`: the pilot; ruling P2-R1)

Full run (ruling P2-R6): no hard-coded list. The rows come from the flags that 03_author_agreement.py --run full
held back in data/extraction/full/adjudicated/pending/<table>_flags.json, read with the pending (else final)
adjudicated tables: sheet `recheck` has every I7 rating and every rating resting on a flagged fact; sheet
`recheck_facts` has every facts row flagged by I3 (governing source) or I5 (OCR-only quote), for `keep` or
`element_not_supported`. Written once to data_local/author/full/recheck_author_check.xlsx through the same writer
and guards; read back by 03_author_agreement.py --run full --recheck. The list below is the pilot's only.

Reads the adjudicated pilot tables (data/extraction/pilot/adjudicated/facts.csv, ratings.csv) and the two ratings
passes, and writes a NEW workbook data_local/author/recheck_author_check.xlsx (sheet `recheck`, author cells
blank). It is written once: an existing file is never overwritten (zrh.workbook.write_recheck_workbook; R17, R59).
The three author check workbooks are not opened. No pilot pass or adjudicated value is changed; the author's
re-check entries are read back with zrh.workbook.read_recheck_workbook.

The six ratings:
- scrub_typhus D6 and rabies D8: their agreed rationales do not state the adjudicated facts (final review I7);
- rabies D5, D6, D7, D9: they rest on animal-side facts from napre_2021, accepted at rank 3 on the animal side by
  the author's ruling on final review I3 (a) (DEV-8), so each is re-checked at that rank.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.adjudication import rating_fact_mismatches  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402
from zrh.workbook import recheck_fact_rows, recheck_rows, write_recheck_workbook  # noqa: E402

I7_ITEMS = (("scrub_typhus", "6"), ("rabies", "8"))
NAPRE_ITEMS = (("rabies", "5"), ("rabies", "6"), ("rabies", "7"), ("rabies", "9"))
JOINT_SOURCE = "napre_2021"
OUT = Path("data_local") / "author" / "recheck_author_check.xlsx"


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def reasons(facts: pd.DataFrame, ratings: pd.DataFrame) -> list[tuple[str, str, str]]:
    """(disease_id, dimension, reason) for the six ratings, in the order of the author's decision."""
    mism = rating_fact_mismatches(facts, ratings)
    out = []
    for d, dim in I7_ITEMS:
        found = [f"{m['side']} {m['kind']} {m['detail']}" for m in mism
                 if (m["disease_id"], m["dimension"]) == (d, dim)]
        if not found:
            raise SystemExit(f"{d} D{dim}: no rationale-vs-facts item found; the re-check list is out of date")
        out.append((d, dim, "Final review I7: the agreed rationale does not state the adjudicated facts ("
                    + "; ".join(found) + "). Author's decision of 6 Dec 2026: re-adjudicate this rating. Is the "
                    "rating still right on the adjudicated facts? Enter the rating and, in author_note, the corrected "
                    "rationale (manual 13.2)."))
    for d, dim in NAPRE_ITEMS:
        rows = facts[(facts["disease_id"] == d) & (facts["dimension"] == dim) & (facts["side"] == "animal")
                     & (facts["source_id"] == JOINT_SOURCE)]
        if not len(rows):
            raise SystemExit(f"{d} D{dim}: no animal-side {JOINT_SOURCE} fact; the re-check list is out of date")
        cited = "; ".join(f"{r['element'] + '=' if r['element'] else ''}{r['value']} p{r['pdf_page']}"
                          for _, r in rows.iterrows())
        out.append((d, dim, f"Rests on animal-side facts from {JOINT_SOURCE} ({cited}), flagged under final review "
                    "I3 (a) and accepted by the author's ruling of 6 Dec 2026 (DEV-8: a jointly issued instrument "
                    "governs both sides at its rank; napre_2021 is rank 3 on the animal side). Author's decision of "
                    "6 Dec 2026: re-check the rating at that rank, by rule 2.4 A (the strongest animal-side rank "
                    "with a provision on this dimension; pcicda_act_2009 is rank 1) and 2.1 (only passages that "
                    "assign a duty or procedure to animal-health actors)."))
    return out


def default_out(root: Path, run: str = "pilot") -> Path:
    """The re-check workbook of a run (pilot: <root>/OUT)."""
    return run_paths(root, run).author_dir / OUT.name


def _table(paths, table: str) -> pd.DataFrame:
    """A full run's adjudicated table: the pending one while it is held back, else the final one."""
    path = paths.pending_dir / f"{table}.csv"
    path = path if path.exists() else paths.adjudicated_dir / f"{table}.csv"
    if not path.exists():
        raise SystemExit(f"no adjudicated {table} table (pending or final); run 03_author_agreement.py --run full")
    return _read(path)


def full_items(facts_flags: dict, ratings_flags: dict) -> tuple[list[tuple[str, str, str]], dict]:
    """The re-check rows of a full run from its raised flags (ruling P2-R6; no hard-coded list):
    ratings items (disease_id, dimension, reason): every I7 rating, and every rating resting on a flagged fact of
    its disease and dimension; facts items {(disease_id, side, dimension, element): [flag texts]} for I3 and I5."""
    reasons_by: dict[tuple[str, str], list[str]] = {}
    for m in ratings_flags.get("rationale_vs_facts", []):
        if m.get("kind") == "not_checked":
            raise SystemExit(f"ratings were not checked against the facts ({m.get('detail')}); run "
                             "03_author_agreement.py --run full for facts and ratings first")
        reasons_by.setdefault((m["disease_id"], m["dimension"]), []).append(
            f"Final review I7: the rationale does not state the adjudicated facts ({m['side'] or '-'} {m['kind']} "
            f"{m['detail']}). Enter the rating and, in author_note, the corrected rationale (manual 13.2).")
    fact_flags: dict[tuple[str, str, str, str], list[str]] = {}
    for kind, label in (("governing_source", "I3"), ("ocr_unconfirmed", "I5")):
        for g in facts_flags.get(kind, []):
            k = (g["disease_id"], g["side"], g["dimension"], g["element"])
            what = g.get("issue") or g.get("status", "")
            fact_flags.setdefault(k, []).append(f"{label} {kind}: {what} ({g['source_id']} p{g['pdf_page']})")
    for (d, side, dim, el), texts in sorted(fact_flags.items()):
        reasons_by.setdefault((d, dim), []).append(
            f"Rests on the {side}-side fact {el or '-'} flagged by {'; '.join(texts)}; see sheet recheck_facts "
            "(keep, or element_not_supported to withdraw it). Re-check the rating on the facts that stand and "
            "enter the corrected rationale in author_note (manual 13.2).")
    items = [(d, dim, " ".join(reasons_by[(d, dim)]))
             for d, dim in sorted(reasons_by, key=lambda k: (k[0], int(k[1]) if k[1].isdigit() else 99))]
    return items, fact_flags


def main_full(root: Path, out: Path | None = None) -> int:
    """Full run: the re-check workbook from the flags 03_author_agreement.py --run full held back (P2-R6)."""
    paths = run_paths(root, "full")
    flags = {}
    for table in ("facts", "ratings"):
        path = paths.pending_dir / f"{table}_flags.json"
        if path.exists():
            flags[table] = json.loads(path.read_text(encoding="utf-8"))["flags"]
    if not flags:
        raise SystemExit(f"no pending flags in {paths.pending_dir.relative_to(root).as_posix()}/; nothing to "
                         "re-check (run 03_author_agreement.py --run full first)")
    items, fact_flags = full_items(flags.get("facts", {}), flags.get("ratings", {}))
    facts, ratings = _table(paths, "facts"), _table(paths, "ratings")
    passes = [_read(paths.pass_dir(p) / "ratings.csv") for p in ("pass1", "pass2")]
    try:
        rows = recheck_rows(ratings, facts, *passes, items)
        frows = recheck_fact_rows(facts, fact_flags)
    except ValueError as e:
        raise SystemExit(f"re-check rows: {e}")
    out = default_out(root, "full") if out is None else Path(out)
    write_recheck_workbook(rows, out, facts_rows=frows)
    print(f"wrote {out.name} ({len(rows)} ratings, {len(frows)} facts): "
          + ", ".join(f"{r.disease_id} D{r.dimension}" for r in rows.itertuples()))
    return 0


def main(root: Path = REPO_ROOT, out: Path | None = None, run: str = "pilot") -> int:
    root, paths = Path(root), run_paths(root, run)
    if run == "full":
        return main_full(root, out)
    out = default_out(root, run) if out is None else Path(out)
    adj = paths.adjudicated_dir
    facts, ratings = _read(adj / "facts.csv"), _read(adj / "ratings.csv")
    passes = [_read(paths.pass_dir(p) / "ratings.csv") for p in ("pass1", "pass2")]
    rows = recheck_rows(ratings, facts, *passes, reasons(facts, ratings))
    write_recheck_workbook(rows, out)
    print(f"wrote {out} ({len(rows)} rows): "
          + ", ".join(f"{r.disease_id} D{r.dimension}" for r in rows.itertuples()))
    return 0


def parse_args(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path,
                    help=f"default: <repo>/{OUT.as_posix()} (full run: data_local/author/full/{OUT.name})")
    add_run_argument(ap, default="pilot")
    return ap.parse_args(argv)


if __name__ == "__main__":
    a = parse_args()
    sys.exit(main(out=a.out, run=a.run))
