"""Figures 1-3 of the manuscript (analysis plan section 10; Fig 4, the State tracer map, is src/12_state_layer.py).

Fig 1: source and disease flow (P1) with the P2 listing classes of the in-scope diseases.
Fig 2: crosswalk heat map, in-scope diseases x dimensions 1-10 (P3, G2 applied, DEV-16).
Fig 3: benchmark overlap (A1, Jaccard) and the silo comparison India / EU / US (A2, weighted modularity Q).

Run: python -I src/19_figures.py [--root <repo root>]. Reads outputs/full/ only; writes outputs/full/figures/
fig{1,2,3}_*.png (300 dpi) and .pdf. Every number drawn is read from an output file; nothing is typed in here.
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
from matplotlib.patches import FancyBboxPatch, Patch  # noqa: E402

from zrh import REPO_ROOT  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
# Ordered rating scale: the two validated reference slots (blue, orange) carry the poles, a light blue step the
# middle; the two non-ratings are neutral grays, not hues.
RATING_COLOURS = {"aligned": "#257de0", "partly_aligned": "#9cc5f0", "not_aligned": "#f47230",
                  "not_determinable": "#9c9c9c", "not_applicable": "#efefef"}
RATING_LABELS = {"aligned": "Aligned", "partly_aligned": "Partly aligned", "not_aligned": "Not aligned",
                 "not_determinable": "Not determinable", "not_applicable": "Not applicable (G1/G2)"}
DIMENSIONS = {1: "Listed", 2: "Legal basis", 3: "Who reports", 4: "Timeframe", 5: "Definition tiers",
              6: "Clinical criteria", 7: "Lab confirmation", 8: "Unit and platform", 9: "Cross-sector alert",
              10: "International obligation"}  # manual 6.1-6.10 headings
SECTOR = {"human": "#257de0", "animal": "#f47230"}
NODE_LABELS = {"idsp_p": "IDSP P", "idsp_l": "IDSP L", "animal_schedule": "Animal\nSchedule",
               "eu_human": "EU human\n(2018/945)", "eu_zoonoses_directive": "EU zoonoses\n(2003/99)",
               "eu_animal": "EU animal\n(2018/1882)", "us_nndss": "US NNDSS", "us_nlrad": "US NLRAD"}
LIST_LABELS = {"india_human": "India human", "india_animal": "India animal", "woah": "WOAH", "ihr": "IHR Annex 2",
               "eu_human": "EU human", "eu_animal": "EU animal", "eu_zoonoses_directive": "EU zoonoses directive",
               "us_human": "US human", "us_animal": "US animal"}


def _style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "text.color": INK, "axes.edgecolor": INK2,
                         "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                         "axes.spines.top": False, "axes.spines.right": False})


def _save(fig, stem: Path):
    stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(stem.with_suffix(".png"), dpi=300, bbox_inches="tight")
    fig.savefig(stem.with_suffix(".pdf"), bbox_inches="tight")
    plt.close(fig)


def _box(ax, x, y, w, h, text, fc="#ffffff", ec=INK2, size=7.5, weight="normal"):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.004,rounding_size=0.012",
                                fc=fc, ec=ec, lw=0.8))
    ax.text(x, y, text, ha="center", va="center", fontsize=size, weight=weight, wrap=True)


def _arrow(ax, x0, y0, x1, y1):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0), arrowprops=dict(arrowstyle="-|>", color=INK2, lw=0.8))


def fig1(out: Path, flow: dict, p2: dict):
    c, ex, a = flow["candidates_by_list"], flow["excluded"], p2["all"]
    fig, ax = plt.subplots(figsize=(7.2, 4.9))
    ax.set_xlim(0, 1.01), ax.set_ylim(0.1, 1), ax.axis("off")
    _box(ax, 0.5, 0.915, 0.86, 0.13,
         "Lists read, one row per printed item (a disease can be on several lists):\n"
         f"national priority zoonoses {c['on_priority']}; IDSP P form {c['on_idsp_p']}; IDSP L form "
         f"{c['on_idsp_l']}\nanimal Schedule (Act 8 of 2026) {c['on_animal_schedule']}; "
         f"benchmark lists only (WOAH, IHR, EU, US) {c['benchmark_only']}\n"
         f"other route {flow['candidates_other_route']}")
    _arrow(ax, 0.5, 0.85, 0.5, 0.80)
    _box(ax, 0.5, 0.76, 0.32, 0.07, f"Candidate diseases (universe)\nn = {flow['n_candidates']}", weight="bold")
    _arrow(ax, 0.5, 0.725, 0.5, 0.567)
    _arrow(ax, 0.5, 0.645, 0.678, 0.645)
    _box(ax, 0.835, 0.645, 0.31, 0.14,
         f"Excluded (n = {sum(ex.values())})\nnot zoonotic {ex['not_zoonotic']}\n"
         f"syndrome or reporting slot {ex['syndrome_or_slot']}\nbenchmark-listed only, exotic "
         f"{ex['benchmark_only_exotic']}", fc="#f7f7f7", size=7)
    _box(ax, 0.42, 0.53, 0.5, 0.07, f"In-scope zoonoses, audited on 10 dimensions\nn = {flow['n_in_scope']}",
         weight="bold")
    xs = [0.14, 0.38, 0.62, 0.86]
    labels = [("both", "Listed on both sides"), ("human_only", "Human side only"),
              ("animal_only", "Animal side only"), ("neither", "Neither side\n(benchmark-listed)")]
    for x, (k, lab) in zip(xs, labels):
        _arrow(ax, 0.42, 0.495, x, 0.40)
        _box(ax, x, 0.34, 0.21, 0.11, f"{lab}\nn = {a[k]['n']} ({a[k]['share'] * 100:.0f}%)")
    pr = p2["priority"]
    ax.text(0.5, 0.2, f"Of the {pr['n_in_scope']} national priority zoonoses: both sides {pr['both']['n']}, "
            f"human side only {pr['human_only']['n']}, animal side only {pr['animal_only']['n']}, "
            f"neither {pr['neither']['n']}.", ha="center", fontsize=7.5, color=INK2)
    ax.text(0.5, 0.14, "Human side: IDSP P or L form (2024 IHIP sets). Animal side: the Schedule of Act 27 of 2009 "
            "as substituted by Act 8 of 2026.", ha="center", fontsize=6.5, color=INK2)
    _save(fig, out / "fig1_flow")


def fig2(out: Path, heat: pd.DataFrame, universe: pd.DataFrame):
    u = universe.set_index("disease_id")
    h = heat.set_index("disease_id")
    dims = [str(d) for d in DIMENSIONS]
    human = (u["on_idsp_p"] == "yes") | (u["on_idsp_l"] == "yes")
    animal = u["on_animal_schedule"] == "yes"
    group = {d: ("Both sides" if human[d] and animal[d] else "Human only" if human[d] else
                 "Animal only" if animal[d] else "Neither side") for d in h.index}
    order = ["Both sides", "Human only", "Animal only", "Neither side"]
    score = h[dims].replace({"aligned": 2, "partly_aligned": 1}).apply(pd.to_numeric, errors="coerce").fillna(0)
    rows = sorted(h.index, key=lambda d: (order.index(group[d]), -score.loc[d].sum(), d))
    codes = list(RATING_COLOURS)
    mat = h.loc[rows, dims].apply(lambda col: col.map(codes.index))
    from matplotlib.colors import ListedColormap
    fig, ax = plt.subplots(figsize=(6.3, 0.105 * len(rows) + 1.6))
    ax.imshow(mat.values, aspect="auto", cmap=ListedColormap(list(RATING_COLOURS.values())), vmin=-0.5,
              vmax=len(codes) - 0.5, interpolation="nearest")
    # 2 px surface gaps between cells
    for i in range(len(rows) + 1):
        ax.axhline(i - 0.5, color="white", lw=0.6)
    for j in range(len(dims) + 1):
        ax.axvline(j - 0.5, color="white", lw=1.2)
    start = 0
    for g in order:
        n = sum(group[d] == g for d in rows)
        if n == 0:
            continue
        ax.axhline(start - 0.5, color=INK, lw=0.9)
        ax.text(len(dims) - 0.4, start + n / 2 - 0.5, f"{g} (n = {n})", va="center", ha="left", fontsize=6.5,
                rotation=270)
        start += n
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r.replace("_", " ") for r in rows], fontsize=4.6)
    ax.set_xticks(range(len(dims)))
    ax.set_xticklabels([f"D{d} {DIMENSIONS[int(d)]}" for d in dims], rotation=45, ha="left", fontsize=6.5)
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    counts = pd.Series(mat.values.ravel()).map(dict(enumerate(codes))).value_counts()
    handles = [Patch(fc=c, ec=GRID, label=f"{RATING_LABELS[k]} ({int(counts.get(k, 0))})")
               for k, c in RATING_COLOURS.items()]
    fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=6.5, bbox_to_anchor=(0.5, -0.01))
    fig.subplots_adjust(bottom=0.06)
    _save(fig, out / "fig2_crosswalk_heatmap")


def fig3(out: Path, overlap: pd.DataFrame, silo: dict):
    fig = plt.figure(figsize=(7.2, 6.2))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.15, 1], hspace=0.45, wspace=0.5)
    # A: India human / animal list vs each benchmark list (Jaccard), dot plot
    ax = fig.add_subplot(gs[0, :2])
    b = overlap[overlap["comparison"] == "india_vs_benchmark"].copy()
    bench = list(dict.fromkeys(b["list_b"]))
    for k, (side, col, off) in enumerate([("india_human", SECTOR["human"], -0.13),
                                          ("india_animal", SECTOR["animal"], 0.13)]):
        s = b[b["list_a"] == side].set_index("list_b").reindex(bench)
        y = [i + off for i in range(len(bench))]
        ax.hlines(y, 0, s["jaccard"].astype(float), color=GRID, lw=1)
        ax.scatter(s["jaccard"].astype(float), y, s=22, color=col, zorder=3, edgecolor="white", linewidth=0.8,
                   label=LIST_LABELS[side] + " list")
    ax.set_yticks(range(len(bench)))
    ax.set_yticklabels([LIST_LABELS[x] for x in bench])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("Jaccard overlap with India's list (in-scope zoonoses)")
    ax.grid(axis="x", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, fontsize=7, loc="center right", bbox_to_anchor=(1.0, 0.36))
    ax.set_title("A  India's lists against each benchmark list", loc="left", fontsize=8.5, weight="bold")
    # B: human vs animal overlap within each system
    ax = fig.add_subplot(gs[0, 2])
    hv = overlap[overlap["comparison"] == "human_vs_animal"].reset_index(drop=True)
    names = [x.split("_")[0].upper().replace("INDIA", "India") for x in hv["list_a"]]
    ax.bar(range(len(hv)), hv["jaccard"].astype(float), width=0.55, color="#9c9c9c")
    for i, r in hv.iterrows():
        ax.text(i, float(r["jaccard"]) + 0.01, f"{float(r['jaccard']):.2f}\n({r['n_both']}/{r['n_union']})",
                ha="center", va="bottom", fontsize=6.5)
    ax.set_xticks(range(len(hv)))
    ax.set_xticklabels(names)
    ax.set_ylim(0, 0.4)
    ax.set_ylabel("Jaccard, human vs animal list")
    ax.set_title("B  Human-animal overlap", loc="left", fontsize=8.5, weight="bold")
    # C: silo networks
    for k, key in enumerate(["india", "eu", "us"]):
        ax = fig.add_subplot(gs[1, k])
        ax.axis("off")
        ax.set_xlim(-1.45, 1.45), ax.set_ylim(-1.75, 1.45)
        s = silo["systems"][key]
        nodes = s["nodes"]
        sectors = s.get("sectors") or ["human", "animal"]
        if len(nodes) == 3:
            pos = dict(zip(nodes, [(-0.85, 0.75), (0.85, 0.75), (0, -0.7)]))
        else:
            pos = dict(zip(nodes, [(-0.8, 0.2), (0.8, 0.2)]))
        for e in s["edges"]:
            (x0, y0), (x1, y1) = pos[e["a"]], pos[e["b"]]
            ax.plot([x0, x1], [y0, y1], color=INK2, lw=0.6 + 9 * e["jaccard"], solid_capstyle="round", zorder=1)
            ax.text((x0 + x1) / 2, (y0 + y1) / 2, f"{e['jaccard']:.2f}", fontsize=6.5, ha="center", va="center",
                    bbox=dict(fc="white", ec="none", pad=0.6), zorder=2)
        for n, sec in zip(nodes, sectors):
            x, y = pos[n]
            ax.scatter([x], [y], s=380, color=SECTOR[sec], edgecolor="white", linewidth=1.5, zorder=3)
            if y < 0:  # bottom node: label to its right, clear of the Q note below
                ax.text(x + 0.3, y, NODE_LABELS.get(n, n), ha="left", va="center", fontsize=6.5)
            else:
                ax.text(x, y + 0.3, NODE_LABELS.get(n, n), ha="center", va="bottom", fontsize=6.5)
        title = {"india": "India", "eu": "EU", "us": "US"}[key]
        if s.get("q_obs") is not None:
            sub = (f"Q = {s['q_obs']:.3f}; {s['k']} of {s['n_labellings']} sector labellings\n"
                   f"give Q at least as high")
        else:
            sub = "two lists, one per sector:\nQ not defined"
        ax.text(0, -1.3, sub, ha="center", va="top", fontsize=6.3, color=INK2)
        ax.set_title(("C  Silo networks (edge = Jaccard)\n" if k == 0 else "\n") + title, loc="left" if k == 0
                     else "center", fontsize=8.5, weight="bold" if k == 0 else "normal")
    handles = [Patch(fc=SECTOR["human"], label="human-health list"), Patch(fc=SECTOR["animal"],
                                                                           label="animal-health list")]
    fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, fontsize=7, bbox_to_anchor=(0.5, -0.02))
    _save(fig, out / "fig3_benchmarks_silos")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", type=Path, default=REPO_ROOT)
    a = ap.parse_args(argv)
    o = a.root / "outputs" / "full"
    fig_dir = o / "figures"
    _style()
    rd = lambda f: json.loads((o / f).read_text(encoding="utf-8"))  # noqa: E731
    fig1(fig_dir, rd("p1_flow.json"), rd("p2_coverage.json"))
    universe = pd.read_csv(a.root / "data" / "extraction" / "full" / "adjudicated" / "universe.csv", dtype=str,
                           keep_default_na=False)
    fig2(fig_dir, pd.read_csv(o / "p3_heatmap.csv", dtype=str, keep_default_na=False), universe)
    fig3(fig_dir, pd.read_csv(o / "a1_overlap.csv", dtype=str, keep_default_na=False), rd("a2_silo.json"))
    print("wrote", ", ".join(sorted(p.name for p in fig_dir.glob("fig[123]_*.png"))))
    return 0


if __name__ == "__main__":
    sys.exit(main())
