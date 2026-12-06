"""Write the author re-check workbook for six adjudicated pilot ratings (ruling R67 (e); author decision, 6 Dec 2026).

Run: python -I src/03b_recheck_workbook.py [--run {pilot,full}]   (default and `--pilot`: the pilot; ruling P2-R1)

A full run reads data/extraction/full/ and writes data_local/author/full/recheck_author_check.xlsx instead
(zrh.runs.run_paths); the six ratings below are the pilot's, so on full-run tables it stops unless they are there.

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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.adjudication import rating_fact_mismatches  # noqa: E402
from zrh.runs import add_run_argument, run_paths  # noqa: E402
from zrh.workbook import recheck_rows, write_recheck_workbook  # noqa: E402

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


def main(root: Path = REPO_ROOT, out: Path | None = None, run: str = "pilot") -> int:
    root, paths = Path(root), run_paths(root, run)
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
