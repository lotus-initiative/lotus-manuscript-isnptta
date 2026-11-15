#!/usr/bin/env python3
"""Build ACS / JNP Table of Contents graphic (8.25 cm x 4.45 cm)."""

from __future__ import annotations

from collections import OrderedDict

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import FancyBboxPatch

from metrics import n, s
from palette import (
    BORDER,
    INK,
    KINGDOM_COLORS,
    KINGDOM_ORDER,
    ROOT,
    SLATE_MUTE,
    SLATE_RING,
    TINT_GREEN,
    TINT_NAVY,
    TINT_OCHER,
    TINT_RED,
    TOL_AMBER,
    TOL_CRIMSON,
    TOL_NAVY,
    TOL_TEAL,
    apply_style,
    draw_polar_branch,
    draw_rdkit_svg_on_axes,
    ethno_branch_color,
    microshade_hex,
    read_tsv,
    save_figure,
)


def build_toc() -> None:
    """Create ACS TOC graphic (8.25 x 4.45 cm): LOD Tree of Life, missing-link hub, and JNP curve."""
    apply_style()
    fig = plt.figure(figsize=(8.25 / 2.54, 4.45 / 2.54))
    gs = gridspec.GridSpec(
        1,
        3,
        figure=fig,
        width_ratios=[1.12, 1.15, 0.96],
        wspace=0.14,
        left=0.02,
        right=0.985,
        top=0.87,
        bottom=0.13,
    )

    # Left panel: Miniature circular Tree of Life fan across all 96 clades
    ax1 = fig.add_subplot(gs[0, 0], projection="polar")
    rows = read_tsv("data/processed/tree_of_life_clades.tsv")
    rows.sort(key=lambda r: int(r["ord"]))

    gap_deg = 22.0
    king_breaks = sum(1 for i in range(1, len(rows)) if rows[i]["kingdom_group"] != rows[i - 1]["kingdom_group"])
    king_gap_slots = 1.5
    total_slots = (len(rows) - 1) + king_breaks * king_gap_slots
    dt = np.radians(360.0 - gap_deg) / max(1.0, total_slots)
    start_theta = np.radians(gap_deg / 2.0)

    slot = 0.0
    tip_thetas: list[float] = []
    for i, r in enumerate(rows):
        if i > 0 and r["kingdom_group"] != rows[i - 1]["kingdom_group"]:
            slot += king_gap_slots
        tip_thetas.append(start_theta + slot * dt)
        slot += 1.0

    ax1.set_theta_zero_location("N")
    ax1.set_theta_direction(-1)
    ax1.set_rlim(0.0, 1.24)
    ax1.set_rticks([])
    ax1.set_xticks([])
    ax1.spines["polar"].set_visible(False)

    r_root, r_king, r_sup, r_tip = 0.08, 0.30, 0.58, 0.86
    ethno_vals = [float(r["ethno_pct"]) for r in rows]
    max_ethno = max(55.0, max(ethno_vals))

    t_arc = np.linspace(tip_thetas[0], tip_thetas[-1], 140)
    for rr in (r_king, r_sup, r_tip):
        ax1.plot(t_arc, np.full_like(t_arc, rr), color=SLATE_RING, lw=0.25, ls=":", zorder=1)

    tree_data: OrderedDict[str, OrderedDict[str, list[int]]] = OrderedDict()
    for i, r in enumerate(rows):
        tree_data.setdefault(r["kingdom_group"], OrderedDict()).setdefault(r["supergroup"], []).append(i)

    king_nodes: list[tuple[float, float, float]] = []
    taxa_weights = [max(1.0, float(r["n_taxa"])) for r in rows]
    for _kg, sgroups in tree_data.items():
        kg_tips = [i for idxs in sgroups.values() for i in idxs]
        sup_nodes: list[tuple[float, float]] = []
        for _sg, idxs in sgroups.items():
            th_s = 0.5 * (tip_thetas[idxs[0]] + tip_thetas[idxs[-1]])
            val_s = float(np.average([ethno_vals[i] for i in idxs], weights=[taxa_weights[i] for i in idxs]))
            sup_nodes.append((th_s, val_s))
            for i in idxs:
                draw_polar_branch(ax1, r_sup, r_tip, th_s, tip_thetas[i], ethno_branch_color(ethno_vals[i], max_ethno), lw=0.35, zorder=3)
        th_k = 0.5 * (sup_nodes[0][0] + sup_nodes[-1][0])
        val_k = float(np.average([ethno_vals[i] for i in kg_tips], weights=[taxa_weights[i] for i in kg_tips]))
        king_nodes.append((th_k, val_k, sum(taxa_weights[i] for i in kg_tips)))
        for th_s, val_s in sup_nodes:
            draw_polar_branch(ax1, r_king, r_sup, th_k, th_s, ethno_branch_color(val_s, max_ethno), lw=0.48, zorder=3)
    for th_k, val_k, _w in king_nodes:
        draw_polar_branch(ax1, r_root, r_king, np.pi, th_k, ethno_branch_color(val_k, max_ethno), lw=0.60, zorder=3)

    npc_legend = read_tsv("data/processed/tree_npclassifier_legend.tsv")
    npc_clades = read_tsv("data/processed/tree_npclassifier_clades.tsv")
    npc_counts: dict[tuple[str, str], float] = {(r["clade_id"], r["bin_label"]): float(r["compound_count"]) for r in npc_clades}
    bottoms = np.full(len(rows), 0.90, dtype=float)
    totals = np.array(
        [max(1.0, sum(npc_counts.get((r["clade_id"], b["bin_label"]), 0.0) for b in npc_legend)) for r in rows],
        dtype=float,
    )
    for b in npc_legend:
        blbl = b["bin_label"]
        col = microshade_hex(b["palette_key"], int(b["shade_idx"]))
        heights = np.array(
            [npc_counts.get((r["clade_id"], blbl), 0.0) / tot * 0.18 for r, tot in zip(rows, totals, strict=True)],
            dtype=float,
        )
        ax1.bar(tip_thetas, heights, width=0.80 * dt, bottom=bottoms, color=col, edgecolor="none", align="center", zorder=4)
        bottoms += heights

    for kg, _col in KINGDOM_ORDER:
        kg_key = "Algae & Protists" if kg.startswith("Algae") else kg
        idxs = [i for i, r in enumerate(rows) if r["kingdom_group"] == kg_key]
        if idxs:
            ts = np.linspace(tip_thetas[idxs[0]], tip_thetas[-1 if len(idxs) == 0 else idxs[-1]], max(4, len(idxs)))
            ax1.plot(ts, np.full_like(ts, 1.13), color=KINGDOM_COLORS[kg_key], lw=1.35, solid_capstyle="butt", zorder=5)

    ax1.text(
        0.50,
        1.07,
        f"LOD Tree ({n['tree_ott_linked']}/{n['tree_clades']} OTT)",
        transform=ax1.transAxes,
        ha="center",
        va="bottom",
        fontsize=4.0,
        fontweight="bold",
        color=TOL_NAVY,
    )
    ax1.text(
        0.50,
        -0.09,
        f"{round(int(n['pairs']) / 1000)}k pairs · {round(int(n['ethno_taxa_total']) / 1000, 1)}k med./ethno taxa",
        transform=ax1.transAxes,
        ha="center",
        va="top",
        fontsize=3.4,
        color=SLATE_MUTE,
    )

    # Center panel: RDF triple + lotus curate + missing-link bridges
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")

    ax2.plot([0.1, 9.9], [9.85, 9.85], color=TOL_NAVY, lw=1.2, solid_capstyle="butt")
    ax2.add_patch(
        FancyBboxPatch(
            (0.1, 4.4), 9.8, 5.45, boxstyle="round,pad=0.0,rounding_size=0.25", facecolor=TINT_NAVY, edgecolor=BORDER, lw=0.45, zorder=1
        )
    )

    ax2_mol = ax2.inset_axes([0.04, 0.46, 0.42, 0.49], zorder=3)
    draw_rdkit_svg_on_axes(ax2_mol, ROOT / "figures" / "structures" / "carnosic_acid.svg", lw_scale=0.18)

    ax2.text(4.7, 8.85, "Carnosic acid", ha="left", va="center", fontsize=4.0, fontweight="bold", color=INK)
    ax2.text(4.7, 7.62, "+1 organism col.\nSMILES + DOI", ha="left", va="center", fontsize=3.05, color=SLATE_MUTE, linespacing=1.08)
    ax2.text(4.7, 6.28, "Salvia rosmarinus", ha="left", va="center", fontsize=3.5, fontstyle="italic", color=TOL_TEAL)
    ax2.text(4.7, 5.20, "Rosemary: 304 cpds", ha="left", va="center", fontsize=3.45, fontweight="bold", color=TOL_NAVY)

    ax2.annotate(
        "", xy=(5.0, 3.85), xytext=(5.0, 4.45), arrowprops=dict(arrowstyle="-|>,head_length=0.20,head_width=0.12", color=TOL_TEAL, lw=0.75)
    )
    ax2.text(5.0, 3.35, "lotus.nprod.net · curate", ha="center", va="center", fontsize=3.7, fontweight="bold", color=TOL_TEAL)

    for x_src, x_dst, col in [(3.2, 1.65, TOL_NAVY), (5.0, 5.0, TOL_AMBER), (6.8, 8.35, TOL_CRIMSON)]:
        ax2.annotate(
            "",
            xy=(x_dst, 2.05),
            xytext=(x_src, 2.85),
            arrowprops=dict(arrowstyle="-|>,head_length=0.16,head_width=0.10", color=col, lw=0.65),
        )

    pills = [
        (0.15, 3.0, TOL_NAVY, TINT_NAVY, f"PubChem\n{round(int(s['pubchem_annotations'].replace(',', '')) / 1000)}k links"),
        (3.50, 3.0, TOL_AMBER, TINT_OCHER, f"Ethno & Drugs\n{n['clin_who_drugs']} WHO · {round(int(n['ethno_taxa_total']) / 1000, 1)}k"),
        (6.85, 3.0, TOL_CRIMSON, TINT_RED, f"QLever RDF\n{n['sparql_ttl_total']} .ttl queries"),
    ]
    for px, pw, col, bg_col, txt in pills:
        ax2.add_patch(
            FancyBboxPatch(
                (px, 0.25), pw, 1.75, boxstyle="round,pad=0.0,rounding_size=0.25", facecolor=bg_col, edgecolor=col, lw=0.55, zorder=2
            )
        )
        ax2.text(px + pw / 2.0, 1.12, txt, ha="center", va="center", fontsize=2.95, fontweight="bold", color=INK, linespacing=1.08)

    ax2.text(0.0, 1.07, "Missing links, reconnected", transform=ax2.transAxes, fontsize=4.0, fontweight="bold", color=TOL_NAVY)

    # Right panel: JNP coverage cliff (1979-2026) + pre-publication curation bridge
    ax3 = fig.add_subplot(gs[0, 2])
    cr_map = {int(r["year"]): int(r["articles"]) for r in read_tsv("data/raw/crossref_jnp_articles_by_year.tsv") if r["year"].strip()}
    lt_map = {int(r["year"]): int(r["jnp_references"]) for r in read_tsv("data/processed/export_jnp_refs_by_year.tsv") if r["year"].strip()}
    yrs = sorted(y for y in cr_map if y >= 1979 and cr_map[y] > 0)
    cov = [100.0 * lt_map.get(y, 0) / cr_map[y] for y in yrs]

    yrs_pre = [y for y in yrs if y < 2005]
    cov_pre = [c for y, c in zip(yrs, cov, strict=True) if y < 2005]
    yrs_post = [y for y in yrs if y > 2005]
    cov_post = [c for y, c in zip(yrs, cov, strict=True) if y > 2005]

    ax3.axvspan(1998, 2004.5, color=TINT_GREEN, alpha=0.88, zorder=0)
    ax3.axvspan(2022.0, 2026.8, color=TINT_RED, alpha=0.88, zorder=0)
    ax3.plot(yrs_pre, cov_pre, color=TOL_NAVY, lw=0.85, zorder=2)
    ax3.plot(yrs_post, cov_post, color=TOL_NAVY, lw=0.85, zorder=2)
    ax3.scatter([2005], [102.0], s=8, facecolor="white", edgecolor=TOL_CRIMSON, lw=0.7, zorder=3)
    ax3.scatter([2026], [cov[-1]], color=TOL_CRIMSON, s=8, zorder=3)

    ax3.text(
        1994.0,
        86,
        f"{n['jnp_cov_9804']}%\n(1998-04)",
        ha="center",
        va="center",
        fontsize=3.15,
        fontweight="bold",
        color=TOL_TEAL,
        linespacing=1.08,
    )
    ax3.annotate(
        f"{n['jnp_cov_2326']}%\n(2023-26)",
        xy=(2025.0, 2.0),
        xytext=(2019.0, 72),
        ha="center",
        fontsize=3.25,
        fontweight="bold",
        color=TOL_CRIMSON,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_CRIMSON, lw=0.45),
    )

    ax3.set_xlim(1979, 2027.5)
    ax3.set_ylim(0, 110)
    ax3.set_xticks([1980, 2005, 2026])
    ax3.set_xticklabels(["1980", "'05", "2026"], fontsize=3.4)
    ax3.set_yticks([0, 50, 100])
    ax3.set_yticklabels(["0", "50", "100%"], fontsize=3.4)
    ax3.tick_params(length=1.4, width=0.4, pad=1.2)
    for sp in ax3.spines.values():
        sp.set_linewidth(0.4)
    ax3.text(0.0, 1.07, "JNP articles in commons", transform=ax3.transAxes, fontsize=4.0, fontweight="bold", color=TOL_CRIMSON)
    ax3.set_xlabel("Add 1 organism column at submission", fontsize=3.35, color=TOL_TEAL, fontweight="bold", labelpad=1.5)

    save_figure(fig, "toc", out_dir=ROOT / "toc")


if __name__ == "__main__":
    build_toc()
