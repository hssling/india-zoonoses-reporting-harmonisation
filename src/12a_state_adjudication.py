"""Adjudicate the State matrix (plan sections 6 and 8; DEV-20).

Run: python -I src/12a_state_adjudication.py [--root <repo root>]

Reads the two State passes, the author's blind-sample workbook (data_local/author/full/state_matrix_blind.xlsx; its
values are copied to data/extraction/full/adjudicated/state_blind_sample.csv so the run is reproducible without
data_local), the disagreement workbook (state_matrix_disagreements.xlsx: a filled author_decision wins) and the
controller resolutions (data/extraction/full/state_resolutions.csv, DEV-20). Writes
data/extraction/full/adjudicated/state_matrix.csv (read by 12_state_layer.py) and
outputs/full/author_agreement_state_matrix.json.
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))

from zrh import REPO_ROOT  # noqa: E402
from zrh.runs import run_paths  # noqa: E402
from zrh.state_layer import KEY, adjudicate_state, blind_agreement  # noqa: E402


def _read(p: Path) -> pd.DataFrame:
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    root = Path(ap.parse_args(argv).root)
    paths = run_paths(root, "full")
    ext = root / "data" / "extraction" / "full"
    p1, p2 = _read(ext / "state_pass1" / "state_matrix.csv"), _read(ext / "state_pass2" / "state_matrix.csv")
    author = root / "data_local" / "author" / "full"
    kept = paths.adjudicated_dir / "state_blind_sample.csv"
    book = author / "state_matrix_blind.xlsx"
    if book.exists():
        b = pd.read_excel(book, dtype=str).fillna("")
        b = b[KEY + ["author_value", "author_note", "decision_entry"]]
        if (b["author_value"] == "").any():
            raise SystemExit("12a: the blind-sample workbook has blank author_value cells")
        b.to_csv(kept, index=False)
    blind = _read(kept)
    res = _read(ext / "state_resolutions.csv")
    dis = author / "state_matrix_disagreements.xlsx"
    if dis.exists():
        d = pd.read_excel(dis, dtype=str).fillna("")
        d = d[d["author_decision"] != ""]
        if len(d):
            res = res[~res.set_index(KEY).index.isin(d.set_index(KEY).index)]
            res = pd.concat([res, pd.DataFrame({"state": d["state"], "disease_id": d["disease_id"],
                                                "status": d["author_decision"], "decided_by": "author",
                                                "rationale": d["author_note"]})], ignore_index=True)
    try:
        agree = blind_agreement(p1, p2, blind)
        adj = adjudicate_state(p1, p2, resolutions=res, blind=blind)
    except ValueError as e:
        raise SystemExit(f"12a: {e}")
    adj.to_csv(paths.adjudicated_dir / "state_matrix.csv", index=False)
    vs = {"n_cells": agree["n_units"], "percent_agreement": agree["percent_agreement"],
          "alpha_nominal": agree["alpha_nominal"]}
    agree = {"table": "state_matrix", "entry_provenance": "author_direct; not blind (the workbook's cited column "
             "shows where an instrument was cited) - disclosed", "blinding_documented": False,
             "blind_sample": {"n_units": agree["n_units"], "author_vs_pass1": vs, "author_vs_pass2": vs,
                              "disagreeing_units": agree["disagreeing_units"]},
             "disagreements": {"n": int((adj["adjudication"] != "pass_agreed").sum())},
             "cells_changed_by_author": int((adj["adjudication"] == "author_blind_sample").sum()),
             "resolutions": res.to_dict("records")}
    paths.outputs_dir.mkdir(parents=True, exist_ok=True)
    (paths.outputs_dir / "author_agreement_state_matrix.json").write_text(json.dumps(agree, indent=2), encoding="utf-8")
    print(f"state matrix adjudicated: {adj['adjudication'].value_counts().to_dict()}; author vs passes "
          f"{vs['percent_agreement']:.3f} on {vs['n_cells']} units")
    return 0


if __name__ == "__main__":
    sys.exit(main())
