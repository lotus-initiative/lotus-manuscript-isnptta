#!/usr/bin/env python3
"""Figure 1: the chemistry recorded across the tree of life, how much, and how specific to each lineage."""

from __future__ import annotations

from collections import OrderedDict

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from metrics import fmt, n
from palette import (
    INK,
    KINGDOM_COLORS,
    SLATE_BODY,
    SLATE_RING,
    SLATE_SUB,
    apply_style,
    draw_polar_branch,
    microshade_hex,
    read_tsv,
    save_figure,
)

KINGDOM_LABELS = {
    "Plantae": "Plants",
    "Fungi": "Fungi",
    "Bacteria & Archaea": "Bacteria &\nArchaea",
    "Animalia": "Animals",
    "Algae & Protists": "Algae &\nProtists",
}
SHORT = {
    "Shikimates and Phenylpropanoids": "Shikimates & phenylpropanoids",
    "Amino acids and Peptides": "Amino acids & peptides",
    "Polycyclic aromatic polyketides": "Polycyclic aromatic",
    "Aminosugars and aminoglycosides": "Aminosugars",
    "Fatty Acids and Conjugates": "Fatty acids & conjugates",
}
CAP = 5000  # compounds; the outer ring is linear up to here
SQUEEZE = 4  # and 1/SQUEEZE as steep beyond


def _short(label: str) -> str:
    base = label.replace(" (other)", "")
    return "other" if label.endswith("(other)") else SHORT.get(base, base)


def draw_tree(ax: plt.Axes, scale: float = 1.0, labels: bool = True):
    """Draw tree, lineage-specificity bars on the leaves and the compound-class ring on polar *ax*."""
    rows = sorted(read_tsv("data/processed/tree_of_life_clades.tsv"), key=lambda r: int(r["ord"]))
    kg_totals = {
        r["kingdom_group"]: int(r["total_taxa"])
        for r in read_tsv("data/processed/tree_kingdom_summary.tsv")
        if r["kingdom_group"] != "TOTAL"
    }
    counts = {r["clade_id"]: (int(r["n_compounds"]), int(r["n_unique"])) for r in read_tsv("data/processed/tree_clade_unique.tsv")}
    legend = read_tsv("data/processed/tree_npclassifier_legend.tsv")
    order = {r["bin_label"]: int(r["ord"]) for r in legend}
    bins: dict[str, list[tuple[int, str, int, int]]] = {}
    for r in read_tsv("data/processed/tree_npclassifier_clades.tsv"):
        bins.setdefault(r["clade_id"], []).append((order[r["bin_label"]], r["palette_key"], int(r["shade_idx"]), int(r["compound_count"])))

    ax.set_theta_zero_location("N")
    ax.set_theta_direction(-1)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.spines["polar"].set_visible(False)

    gap = np.radians(16.0)
    breaks = sum(1 for i in range(1, len(rows)) if rows[i]["kingdom_group"] != rows[i - 1]["kingdom_group"])
    dt = (2 * np.pi - gap) / (len(rows) - 1 + 1.5 * breaks)
    theta, slot = [], 0.0
    for i, r in enumerate(rows):
        if i and r["kingdom_group"] != rows[i - 1]["kingdom_group"]:
            slot += 1.5
        theta.append(gap / 2 + slot * dt)
        slot += 1.0

    r_root, r_king, r_sup, r_tip = 0.26, 0.40, 0.56, 0.72
    r_bar0, r_bar1 = 0.75, 0.88
    r_comp0, r_comp1 = 0.91, 1.35

    tree: OrderedDict[str, OrderedDict[str, list[int]]] = OrderedDict()
    for i, r in enumerate(rows):
        tree.setdefault(r["kingdom_group"], OrderedDict()).setdefault(r["supergroup"], []).append(i)
    king_theta = []
    for kg, groups in tree.items():
        col = KINGDOM_COLORS[kg]
        sup = []
        for idxs in groups.values():
            th_s = 0.5 * (theta[idxs[0]] + theta[idxs[-1]])
            sup.append(th_s)
            for i in idxs:
                draw_polar_branch(ax, r_sup, r_tip, th_s, theta[i], col, lw=0.55 * scale)
        th_k = 0.5 * (sup[0] + sup[-1])
        king_theta.append((kg, th_k))
        for th_s in sup:
            draw_polar_branch(ax, r_king, r_sup, th_k, th_s, col, lw=0.8 * scale)
    for kg, th_k in king_theta:
        draw_polar_branch(ax, r_root, r_king, np.pi, th_k, KINGDOM_COLORS[kg], lw=1.0 * scale)

    for i, r in enumerate(rows):
        size = scale * scale * (2 + 6 * np.log10(max(1, int(r["n_taxa"]))))
        ax.scatter([theta[i]], [r_tip], s=size, color=KINGDOM_COLORS[r["kingdom_group"]], edgecolor="white", lw=0.25 * scale, zorder=5)

    # Outer ring: distinct compounds per clade, stacked by pathway (hue) and superclass (shade). The radial scale is
    # linear up to CAP compounds and one quarter as steep beyond it, so the few very rich clades do not flatten
    # the rest; segment boundaries are mapped through the same scale, so every boundary stays an absolute count.
    top = max(sum(c[3] for c in v) for v in bins.values())
    unit = (r_comp1 - r_comp0) / (CAP + max(0, top - CAP) / SQUEEZE)

    def ring(x: float) -> float:
        return r_comp0 + unit * (min(x, CAP) + max(0.0, x - CAP) / SQUEEZE)

    for i, r in enumerate(rows):
        cum = 0
        for _, pal, sh, cnt in sorted(bins.get(r["clade_id"], [])):
            lo, hi = ring(cum), ring(cum + cnt)
            ax.bar(theta[i], hi - lo, width=0.9 * dt, bottom=lo, color=microshade_hex(pal, sh), edgecolor="none", zorder=4)
            cum += cnt

    # Bars on the leaves: share of the clade's compounds recorded in no other clade.
    for i, r in enumerate(rows):
        n_all, n_uni = counts[r["clade_id"]]
        col = KINGDOM_COLORS[r["kingdom_group"]]
        ax.bar(theta[i], r_bar1 - r_bar0, width=0.62 * dt, bottom=r_bar0, color=col, alpha=0.18, edgecolor="none", zorder=4)
        ax.bar(
            theta[i], (r_bar1 - r_bar0) * n_uni / n_all, width=0.62 * dt, bottom=r_bar0, color=col, alpha=0.9, edgecolor="none", zorder=4
        )

    if labels:
        t_arc = np.linspace(theta[0] - dt / 2, theta[-1] + dt / 2, 400)
        halo = {"boxstyle": "round,pad=0.10", "fc": "white", "ec": "none", "alpha": 0.9}
        for ref in (1000, 2500, CAP, 10000, 20000, 25000):
            rr = ring(ref)
            ax.plot(
                t_arc,
                np.full_like(t_arc, rr),
                color=SLATE_SUB if ref == CAP else SLATE_RING,
                lw=0.45 if ref == CAP else 0.3,
                ls=(0, (1, 2)),
                zorder=1,
            )
            ax.text(0.0, rr, f"{ref:,}", ha="center", va="center", fontsize=4.8, color=SLATE_SUB, zorder=6, bbox=halo)
        for share in (0.5, 1.0):
            rr = r_bar0 + (r_bar1 - r_bar0) * share
            ax.text(0.0, rr, f"{int(share * 100)}%", ha="center", va="center", fontsize=4.8, color=SLATE_SUB, zorder=6, bbox=halo)
        clade_tot = {r["clade_id"]: sum(c[3] for c in bins.get(r["clade_id"], [])) for r in rows}
        for i, r in enumerate(rows):
            deg = np.degrees(theta[i]) % 360
            ax.text(
                theta[i],
                ring(clade_tot[r["clade_id"]]) + 0.03,
                r["clade_label"],
                rotation=90 - deg if deg <= 180 else 270 - deg,
                rotation_mode="anchor",
                ha="left" if deg <= 180 else "right",
                va="center",
                fontsize=6.0,
                color=SLATE_BODY,
                zorder=6,
            )
        for kg, th_k in king_theta:
            n_sp = sum(int(r["n_taxa"]) for r in rows if r["kingdom_group"] == kg)
            ax.text(
                th_k,
                0.5 * (r_king + r_sup),
                f"{KINGDOM_LABELS[kg]}\n{fmt(n_sp)} / {fmt(kg_totals[kg])}\ntaxa",
                ha="center",
                va="center",
                fontsize=5.2,
                fontweight="bold",
                color=KINGDOM_COLORS[kg],
                linespacing=1.05,
                zorder=6,
                bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": "none", "alpha": 0.92},
            )
    return rows, theta, dt, king_theta


def build_figure1() -> None:
    apply_style()
    fig = plt.figure(figsize=(17.8 / 2.54, 21.0 / 2.54))
    ax = fig.add_axes((0.0, 0.25, 1.0, 0.75), projection="polar")
    ax.set_rlim(0, 1.68)
    draw_tree(ax)
    ax.text(
        0,
        0,
        f"{n['tree_clades']} clades\n"
        f"{fmt(n['tree_compounds'])} / {fmt(n['compounds'])}\n"
        f"compounds ({n['tree_compounds_pct']}%)\n"
        f"{fmt(n['tree_pairs'])} / {fmt(n['pairs'])}\n"
        f"pairs ({n['tree_pairs_pct']}%)",
        ha="center",
        va="center",
        fontsize=4.6,
        color=INK,
        linespacing=1.14,
        zorder=6,
    )

    leg = fig.add_axes((0.04, 0.0, 0.92, 0.245))
    leg.set_xlim(0, 100)
    leg.set_ylim(0, 100)
    leg.axis("off")
    entries = sorted(read_tsv("data/processed/tree_npclassifier_legend.tsv"), key=lambda r: int(r["ord"]))
    groups: OrderedDict[str, list[dict[str, str]]] = OrderedDict()
    for e in entries:
        groups.setdefault(e["pathway"], []).append(e)
    uncl = groups.pop("Unclassified", [])
    for k, (pw, items) in enumerate(groups.items()):
        x, y = 25.0 * (k % 4), 96 - 44 * (k // 4)
        leg.text(x, y, _short(pw), fontsize=5.8, fontweight="bold", color=INK, va="top")
        for j, it in enumerate(items[:5]):
            yy = y - 8.5 - j * 6.6
            leg.add_patch(Rectangle((x, yy - 2.2), 2.4, 4.4, color=microshade_hex(it["palette_key"], int(it["shade_idx"])), lw=0))
            leg.text(x + 3.4, yy, _short(it["bin_label"]), fontsize=5.4, color=SLATE_BODY, va="center")
    x0, y0 = 75.0, 52.0
    if uncl:
        leg.add_patch(Rectangle((x0, y0 - 2.2), 2.4, 4.4, color=microshade_hex(uncl[0]["palette_key"], int(uncl[0]["shade_idx"])), lw=0))
        leg.text(x0 + 3.4, y0, "Unclassified", fontsize=5.4, color=SLATE_BODY, va="center")
    y0 -= 9.0
    leg.text(x0, y0, "Rings", fontsize=5.8, fontweight="bold", color=INK, va="top")
    leg.text(
        x0, y0 - 10.0, f"outer: distinct compounds by class,\n1/{SQUEEZE} scale beyond {CAP:,}", fontsize=5.4, color=SLATE_BODY, va="center"
    )
    leg.add_patch(Rectangle((x0, y0 - 21.2), 2.4, 4.4, color=SLATE_SUB, alpha=0.85, lw=0))
    leg.text(x0 + 3.4, y0 - 19.0, "inner: share found in no other clade", fontsize=5.4, color=SLATE_BODY, va="center")
    leg.text(x0, y0 - 27.0, "Dots: taxa with recorded compounds", fontsize=5.4, color=SLATE_BODY, va="center")
    for j, k in enumerate((10, 100, 1000)):
        xx = x0 + 1.2 + j * 7.5
        leg.scatter([xx], [y0 - 34.0], s=2 + 6 * np.log10(k), color=SLATE_SUB, edgecolor="white", lw=0.25)
        leg.text(xx + 1.4, y0 - 34.0, f"{k:,}", fontsize=5.0, color=SLATE_SUB, va="center")
    save_figure(fig, "figure1_tree")


if __name__ == "__main__":
    build_figure1()
