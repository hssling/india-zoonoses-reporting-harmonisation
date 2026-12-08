"""P4 State tracer layer: matrix and map (analysis plan sections 5 P4 and 8).

Run: python -I src/12_state_layer.py [--root <repo root>]

Reads data/extraction/full/adjudicated/state_matrix.csv if it exists; otherwise the provisional matrix from the two
passes (pass-agreed status, a disagreement shown as `pending_adjudication`). Writes outputs/full/p4_state_matrix.csv
(36 x 3), p4_status_counts.csv, p4_basis.txt (adjudicated or provisional) and outputs/full/figures/fig_p4_state_map
.png/.pdf: one panel per tracer on the official LGD boundaries (data_raw/boundaries/districts_lgd.geojson, from study
01, dissolved to the 36 States/UTs). `not_located` is its own class (hatched), never drawn as not notified.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.runs import run_paths  # noqa: E402
from zrh.state_layer import PENDING, STATES, TRACERS, provisional_matrix, status_counts, wide_matrix  # noqa: E402

COLOURS = {"notified": "#1b6ca8", "not_notified": "#d95f02", "not_located": "#f0f0f0", PENDING: "#bdbdbd"}
LABELS = {"notified": "Notified (State instrument located)", "not_notified": "Not notified (State list located)",
          "not_located": "Not located (search ended; not a legal absence)", PENDING: "Passes disagree (pending)"}
TITLES = {"rabies": "Rabies", "brucellosis": "Brucellosis", "scrub_typhus": "Scrub typhus"}
BOUNDARY = Path("data_raw") / "boundaries" / "districts_lgd.geojson"


def _matrix(root: Path) -> tuple[pd.DataFrame, str]:
    paths = run_paths(root, "full")
    adj = paths.adjudicated_dir / "state_matrix.csv"
    if adj.exists():
        return pd.read_csv(adj, dtype=str, keep_default_na=False)[["state", "disease_id", "status"]], "adjudicated"
    p = [pd.read_csv(paths.pass_dir(k) / "state_matrix.csv", dtype=str, keep_default_na=False)
         for k in ("pass1", "pass2")]
    return provisional_matrix(*p), "provisional (pass-agreed; disagreements pending author adjudication)"


def draw_map(m: pd.DataFrame, boundary: Path, out_stem: Path) -> None:
    import geopandas as gpd
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch

    g = gpd.read_file(boundary)
    states = g[g["district"].notna()].dissolve(by="st_nm").reset_index()[["st_nm", "geometry"]].to_crs(7755)
    if set(states["st_nm"]) != set(STATES):
        raise ValueError(f"boundary States differ from the protocol's 36: {sorted(set(states['st_nm']) ^ set(STATES))}")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": "#191919"})
    fig, axes = plt.subplots(1, 3, figsize=(11, 4.6))
    for ax, d in zip(axes, TRACERS):
        s = states.merge(m[m["disease_id"] == d][["state", "status"]], left_on="st_nm", right_on="state")
        for cls, colour in COLOURS.items():
            part = s[s["status"] == cls]
            if len(part):
                part.plot(ax=ax, color=colour, edgecolor="#4d4d4d", linewidth=0.3,
                          hatch="////" if cls == "not_located" else None)
        ax.set_title(TITLES[d], fontsize=10, loc="left")
        ax.set_axis_off()
    handles = [Patch(facecolor=COLOURS[c], edgecolor="#4d4d4d", hatch="////" if c == "not_located" else None,
                     label=LABELS[c]) for c in COLOURS if (m["status"] == c).any()]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=8)
    fig.text(0.01, 0.005, "Boundaries: LGD / Survey of India compilation (official boundary).", fontsize=6,
             color="#666666")
    fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.14, wspace=0.02)
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_stem.with_suffix(".png"), dpi=300)
    fig.savefig(out_stem.with_suffix(".pdf"))
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    ap.add_argument("--no-map", action="store_true", help="tables only")
    args = ap.parse_args(argv)
    root = Path(args.root)
    try:
        m, basis = _matrix(root)
        wide, counts = wide_matrix(m), status_counts(m)
    except (ValueError, FileNotFoundError) as e:
        raise SystemExit(f"12_state_layer: {e}")
    out = run_paths(root, "full").outputs_dir
    out.mkdir(parents=True, exist_ok=True)
    wide.to_csv(out / "p4_state_matrix.csv")
    counts.to_csv(out / "p4_status_counts.csv")
    (out / "p4_basis.txt").write_text(basis + "\n", encoding="utf-8")
    if not args.no_map:
        draw_map(m, root / BOUNDARY, out / "figures" / "fig_p4_state_map")
    print(f"wrote P4 ({basis}) to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
