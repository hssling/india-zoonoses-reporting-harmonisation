"""State search log and candidates (docs/SEARCH_PROTOCOL.md sections 3, 4 and 6; manual 11.2; DEVIATIONS ADD-8,
ADD-9).

Each State's search agent writes `data_local/state_search/<stem>/search_log.csv` and `candidates.csv`. `collect`
merges them; `log_problems` checks the log against the protocol: known State, tracer and outcome; the reference
`SL-<stem>-<disease_id>`; an integer `results_examined`; steps 1, 2, ... with no gap; the first
`instrument_located` ends the sequence; with none, the sequence reaches step 5. `seed_rows` turns located and
doubtful documents (never cross-check statements) into `data/source_seed.csv` rows (side `state`), one per URL.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from zrh.state_layer import STATES, TRACERS, search_log_ref

LOG_COLUMNS = ["search_log_ref", "state", "disease_id", "step", "date", "where", "results_examined", "outcome"]
CANDIDATE_COLUMNS = ["disease_id", "step", "url", "title", "issuing_authority", "instrument_number",
                     "instrument_date", "is_pdf", "declaring_words", "page_hint", "note"]
OUTCOMES = ("instrument_located", "nothing_relevant", "cross_check_only", "site_unavailable", "no_search_function")
SEARCH_DIR = Path("data_local") / "state_search"
SEED_COLUMNS = ["source_id", "title", "owner", "side", "jurisdiction", "version_date", "url", "fetch_method",
                "expect", "notes"]


def stem(state: str) -> str:
    return state.lower().replace(" ", "_")


def log_problems(log: pd.DataFrame) -> list[str]:
    out = []
    missing = [c for c in LOG_COLUMNS if c not in log.columns]
    if missing:
        return [f"search log: missing column(s) {missing}"]
    for i, r in log.astype(str).iterrows():
        where = f"row {i + 2} ({r['state']}, {r['disease_id']}, step {r['step']})"
        if r["state"] not in STATES:
            out.append(f"{where}: unknown State {r['state']!r}")
        if r["disease_id"] not in TRACERS:
            out.append(f"{where}: unknown tracer {r['disease_id']!r}")
        if r["outcome"] not in OUTCOMES:
            out.append(f"{where}: bad outcome {r['outcome']!r} (one of {', '.join(OUTCOMES)})")
        if r["state"] in STATES and r["search_log_ref"] != search_log_ref(r["state"], r["disease_id"]):
            out.append(f"{where}: search_log_ref {r['search_log_ref']!r} should be "
                       f"{search_log_ref(r['state'], r['disease_id'])!r}")
        if not r["results_examined"].strip().isdigit():
            out.append(f"{where}: results_examined {r['results_examined']!r} is not a whole number")
        if not r["step"].strip().isdigit() or not 1 <= int(r["step"]) <= 5:
            out.append(f"{where}: step must be 1-5")
    if out:
        return out
    for (state, dis), g in log.astype(str).groupby(["state", "disease_id"], sort=False):
        steps = [int(s) for s in g["step"]]
        if steps != list(range(1, len(steps) + 1)):
            out.append(f"{state}, {dis}: steps {steps} have a gap or are out of order (1, 2, ... expected)")
            continue
        located = [s for s, o in zip(steps, g["outcome"]) if o == "instrument_located"]
        if located and located[0] != steps[-1]:
            out.append(f"{state}, {dis}: steps run after the instrument located at step {located[0]} (stop rule)")
        if not located and steps[-1] != 5:
            out.append(f"{state}, {dis}: no instrument located and the sequence stops at step {steps[-1]}, "
                       "not step 5")
    return out


def collect(root: Path) -> tuple[pd.DataFrame, pd.DataFrame, list[str]]:
    """(merged log in protocol State order, merged candidates with a `state` column, States with no folder)."""
    base = Path(root) / SEARCH_DIR
    logs, cands, missing = [], [], []
    for state in STATES:
        d = base / stem(state)
        if not (d / "search_log.csv").exists():
            missing.append(state)
            continue
        logs.append(pd.read_csv(d / "search_log.csv", dtype=str, keep_default_na=False))
        if (d / "candidates.csv").exists():
            c = pd.read_csv(d / "candidates.csv", dtype=str, keep_default_na=False)
            c.insert(0, "state", state)
            cands.append(c)
    log = pd.concat(logs, ignore_index=True)[LOG_COLUMNS] if logs else pd.DataFrame(columns=LOG_COLUMNS)
    cand = (pd.concat(cands, ignore_index=True)[["state"] + CANDIDATE_COLUMNS] if cands
            else pd.DataFrame(columns=["state"] + CANDIDATE_COLUMNS))
    return log, cand, missing


def seed_rows(cands: pd.DataFrame) -> pd.DataFrame:
    """One `data/source_seed.csv` row per distinct URL of a located or doubtful document (cross-checks excluded),
    numbered per State in candidate order: `state_<stem>_NN`."""
    keep = cands[~cands["note"].astype(str).str.strip().str.lower().str.startswith("cross_check")
                 & cands["url"].astype(str).str.strip().ne("")]
    rows, seen, n = [], set(), {}
    for r in keep.itertuples():
        if r.url in seen:
            continue
        seen.add(r.url)
        n[r.state] = n.get(r.state, 0) + 1
        is_pdf = str(r.is_pdf).strip().lower() in ("yes", "true", "1") or r.url.lower().split("?")[0].endswith(".pdf")
        rows.append({"source_id": f"state_{stem(r.state)}_{n[r.state]:02d}",
                     "title": r.title, "owner": r.issuing_authority, "side": "state", "jurisdiction": r.state,
                     "version_date": r.instrument_date or "not verified", "url": r.url, "fetch_method": "script",
                     "expect": "pdf" if is_pdf else "html",
                     "notes": f"State search (Phase 3); {r.instrument_number}; {r.note}".strip("; ")})
    return pd.DataFrame(rows, columns=SEED_COLUMNS)
