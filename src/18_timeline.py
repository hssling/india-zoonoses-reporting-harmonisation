"""A6 version timeline (analysis plan section 5 A6; addendum ADD-11): table and figure.

Run: python -I src/18_timeline.py [--root <repo root>]
Reads the A6 passes (data/extraction/full/a6_pass{1,2}/), the stage A passes (the 2009 Schedule and the 2020 ToT
lists), the controller's resolutions (data/extraction/full/a6_resolutions.csv), the adjudicated universe and facts.
Writes outputs/full/a6_timeline.csv (one row per state), a6_classes.csv (disease x state), a6_changes.csv,
a6_disagreements.csv, a6_summary.json and outputs/full/figures/fig_a6_timeline.png. Fails closed while a one-pass
listing has no resolution, and if the last state does not reproduce the primary P2 split.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402
from zrh.timeline import CLASSES, apply_resolutions, timeline, version_listings  # noqa: E402

STAGE_A_VERSIONS = ("pcicda_act_2009_gazette", "idsp_tot_manual_2020")
NON_LIST = ("napre_2021", "ncdc_zdphi_manual_2025")
COLOURS = {"both": "#257de0", "human_only": "#9cc5f0", "animal_only": "#f47230", "neither": "#d9d9d9"}
LABELS = {"both": "Both sides", "human_only": "Human side only", "animal_only": "Animal side only",
          "neither": "Neither side"}


def _rd(p: Path) -> pd.DataFrame:
    if not p.exists():
        raise SystemExit(f"missing {p}")
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def figure(states: pd.DataFrame, stem: Path):
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": "#191919",
                         "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": "#666666",
                         "xtick.color": "#666666", "ytick.color": "#666666"})
    fig, ax = plt.subplots(figsize=(7.2, 3.9))
    x = range(len(states))
    left = [0] * len(states)
    for c in CLASSES:
        vals = states[c].astype(int).tolist()
        ax.barh(list(x), vals, left=left, color=COLOURS[c], edgecolor="white", linewidth=1.2, height=0.62,
                label=LABELS[c], hatch=["//" if d == "yes" else "" for d in states["draft"]])
        for i, (l0, v) in enumerate(zip(left, vals)):
            if v >= 1:
                hatched = states["draft"].iloc[i] == "yes"
                narrow = v < 3 and not hatched  # too narrow to hold its number: label just above the bar
                ax.text(l0 + v / 2, i - 0.34 if narrow else i, str(v), ha="center",
                        va="bottom" if narrow else "center", fontsize=7 if v >= 3 else 6,
                        color="#191919" if narrow or hatched or c not in ("both", "animal_only") else "white",
                        bbox=dict(fc="white", ec="none", pad=0.8, alpha=0.85) if hatched else None)
        left = [a + b for a, b in zip(left, vals)]
    ax.set_yticks(list(x))
    ax.set_yticklabels([f"{r.date}  {r.label}" for r in states.itertuples()], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlim(0, max(left))
    ax.set_xlabel(f"In-scope zoonoses (n = {max(left)}, fixed set), by the list versions in force on each date")
    ax.legend(ncol=4, frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.4, -0.16))
    ax.text(0, -0.36, "Hatched: draft bill, not in force. The 2009 Schedule is paired with every human version "
            "until the 2026 substitution.", transform=ax.transAxes, fontsize=6.5, color="#666666")
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=300, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    a = ap.parse_args(argv)
    F = a.root / "data" / "extraction" / "full"
    out = a.root / "outputs" / "full"
    universe = _rd(F / "adjudicated" / "universe.csv")
    facts = _rd(F / "adjudicated" / "facts.csv")
    ids = set(universe.loc[universe["in_scope"] == "yes", "disease_id"])
    passes = []
    for n in (1, 2):
        s = _rd(F / f"stageA_pass{n}" / "candidates.csv")
        passes.append(pd.concat([_rd(F / f"a6_pass{n}" / "candidates.csv"),
                                 s[s["source_id"].isin(STAGE_A_VERSIONS)]], ignore_index=True))
    agreed, dis = version_listings(passes[0], passes[1], ids)
    res = _rd(F / "a6_resolutions.csv")
    listings = apply_resolutions(agreed, dis, res)
    dis.merge(res, on=["source_id", "disease_id"], how="left").to_csv(out / "a6_disagreements.csv", index=False)
    states, cls, changes = timeline(universe, listings)
    p2 = json.loads((out / "p2_coverage.json").read_text(encoding="utf-8"))["all"]
    last = states.iloc[-1]
    if any(int(last[c]) != p2[c]["n"] for c in CLASSES):
        raise SystemExit(f"A6 last state {[int(last[c]) for c in CLASSES]} does not reproduce P2 "
                         f"{[p2[c]['n'] for c in CLASSES]}")
    states.to_csv(out / "a6_timeline.csv", index=False)
    cls.to_csv(out / "a6_classes.csv", index=False)
    changes.to_csv(out / "a6_changes.csv", index=False)
    cur_a = set(cls.loc[cls["S6"].isin(["both", "animal_only"]), "disease_id"])
    cites = {s: sorted(set(facts.loc[(facts["source_id"] == s) & facts["disease_id"].isin(ids), "disease_id"]))
             for s in NON_LIST}
    summary = {"plan_section": "5 A6 (ADD-11)", "status": "provisional (pre-cut-off)",
               "version_listings": {k: sorted(v) for k, v in sorted(listings.items())},
               "n_one_pass_resolved": len(dis), "n_resolution_rows": len(res),
               "states": states.to_dict("records"),
               "changes_by_transition": {f"{f}->{t}": g.groupby("effect")["disease_id"].apply(sorted).to_dict()
                                         for (f, t), g in changes.groupby(["from_state", "to_state"], sort=False)},
               "non_list_instruments_cited_by_facts": cites,
               "schedule_2009_to_2026": {"added": sorted(cur_a - listings["pcicda_act_2009_gazette"]),
                                         "dropped": sorted(listings["pcicda_act_2009_gazette"] - cur_a)},
               "draft_bill_vs_2026": {"draft_only": sorted(listings["dahd_draft_amendment_bill_2025"] - cur_a),
                                      "in_force_only": sorted(cur_a - listings["dahd_draft_amendment_bill_2025"])},
               "note": ("Fixed denominator: the primary analysis's in-scope diseases. The legacy set has no "
                        "registered L-form companion. Non-list instruments open or close no listing gap.")}
    (out / "a6_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    figure(states, out / "figures" / "fig_a6_timeline")
    print(states[["state", "date", "n_human_listed", "n_animal_listed", *CLASSES]].to_string(index=False))
    for k, v in summary["changes_by_transition"].items():
        print(k, {e: len(d) for e, d in v.items()})
    print({k: len(v) for k, v in cites.items()})
    return 0


if __name__ == "__main__":
    sys.exit(main())
