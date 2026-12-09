"""Cut-off re-check (plan Task 6): re-fetch every registered `script` source and every captured reference page,
report `unchanged|changed|unreachable` against the archived sha256, and list the adjudicated rows that cite a changed
one. The archived files are never replaced; a changed file's new bytes are saved beside it as `<id>.cutoff.<ext>`.

Not re-fetched here: `author` and `portal` register rows (saved by the author in a browser), literature captures
(re-run as a query by src/04d_capture_literature.py at the cut-off, P2-R48) and the derived CSV captures (built from
other captures). Every `changed` row needs a DEVIATIONS entry and re-extraction of its affected rows (Task 6 step 5).
"""
from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from zrh.capture import DERIVED_CSV_CAPTURES, LITERATURE_SOURCES
from zrh.sources import recheck_items

CUTOFF = date(2026, 12, 9)  # DEV-19 (was 2026-12-31)
IST = timezone(timedelta(hours=5, minutes=30), "Asia/Kolkata")  # no daylight saving in India
OUT_NAME = f"cutoff_recheck_{CUTOFF.isoformat()}.csv"
COLUMNS = ["source_or_capture_id", "kind", "url", "old_sha256", "new_sha256", "status", "new_file", "affected_rows"]
RUN = "full"


def before_cutoff(now: datetime) -> bool:
    """True while the date in Asia/Kolkata is before the cut-off. `now` must carry a time zone."""
    if now.tzinfo is None:
        raise ValueError("now must be time-zone aware")
    return now.astimezone(IST).date() < CUTOFF


def _read(path: Path) -> pd.DataFrame:
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def register_items(register: pd.DataFrame) -> pd.DataFrame:
    reg = register[register["fetch_method"] == "script"]
    return pd.DataFrame({"id": reg["source_id"], "kind": "register", "url": reg["url"],
                         "local_file": reg["local_file"], "sha256": reg["sha256"]}).reset_index(drop=True)


def capture_items(captures: pd.DataFrame) -> pd.DataFrame:
    keep = ((captures["status"] == "captured") & ~captures["source_id"].isin(LITERATURE_SOURCES)
            & ~captures["capture_id"].isin(DERIVED_CSV_CAPTURES))
    c = captures[keep]
    return pd.DataFrame({"id": c["capture_id"], "kind": "capture", "url": c["url"],
                         "local_file": c["local_file"], "sha256": c["sha256"]}).reset_index(drop=True)


def _cited_ids(reference: str) -> set[str]:
    """The ids a `universe_sources.csv` reference cites: `id p001-p003; id2 p004` -> {id, id2}."""
    return {tok.split()[0] for tok in str(reference).split(";") if tok.strip()}


def affected_rows(item_id: str, facts: pd.DataFrame, universe_sources: list[pd.DataFrame]) -> str:
    """Adjudicated facts rows (`source_id` equal to the id) and universe basis rows of either pass (the id among
    the reference's cited ids) that cite `item_id`, de-duplicated, in table order, joined by '; '."""
    out = [f"facts:{r.disease_id}/{r.side}/D{r.dimension}/{r.element}"
           for r in facts[facts["source_id"] == item_id].itertuples()]
    for us in universe_sources:
        out += [f"universe:{r.disease_id}/{r.field}" for r in us.itertuples() if item_id in _cited_ids(r.reference)]
    return "; ".join(dict.fromkeys(out))


def run_recheck(root: Path, fetcher=None, save: bool = True) -> pd.DataFrame:
    """The cut-off table (COLUMNS) for the repository at `root`; with `save`, changed files' new copies are saved."""
    root = Path(root)
    items = pd.concat([register_items(_read(root / "data" / "source_register.csv")),
                       capture_items(_read(root / "data" / "reference_captures.csv"))], ignore_index=True)
    res = recheck_items(items, root, fetcher=fetcher, save=save)
    out = items.drop(columns=["local_file", "sha256"]).merge(res, on="id", how="left", validate="one_to_one")
    ext = root / "data" / "extraction" / RUN
    facts = _read(ext / "adjudicated" / "facts.csv")
    us = [_read(ext / p / "universe_sources.csv") for p in ("pass1", "pass2")
          if (ext / p / "universe_sources.csv").exists()]
    out["affected_rows"] = [affected_rows(i, facts, us) if s == "changed" else ""
                            for i, s in zip(out["id"], out["status"])]
    return out.rename(columns={"id": "source_or_capture_id"})[COLUMNS]
