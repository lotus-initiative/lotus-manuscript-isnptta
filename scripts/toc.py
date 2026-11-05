#!/usr/bin/env python3
"""Generate Table-of-Contents (TOC) graphic (8.25 x 4.45 cm, ACS maximum) in pure Python
using matplotlib, exact Wikidata brand colors (#990000, #339966, #006699, #484848),
and Fabio Crameri / Paul Tol colorblind-safe palettes.

Designed with clean white space, native vector RDKit chemical structure, and zero
nested rounded-box clutter.

Run via uv:
    uv run python scripts/toc.py
"""

from __future__ import annotations

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np

from palette import (
    CMAP_WD_GREEN,
    INK,
    ROOT,
    TINT_GREEN,
    TINT_RED,
    WD_BLUE,
    WD_GREEN,
    WD_GREY,
    WD_RED,
    add_rdkit_svg_inset,
    apply_style,
    read_tsv,
)


def build_toc() -> None:
    apply_style()
    fig = plt.figure(figsize=(8.25 / 2.54, 4.45 / 2.54))
    gs = gridspec.GridSpec(
        1,
        3,
        figure=fig,
        width_ratios=[1.02, 1.26, 0.98],
        wspace=0.38,
        left=0.13,
        right=0.98,
        top=0.77,
        bottom=0.17,
    )

    fig.suptitle(
        "Nature's Living Pharmacopeia: From the Tree of Life to a Stereocenter",
        fontsize=5.9,
        fontweight="bold",
        color=INK,
        y=0.96,
    )

    # ------------------------------------------------------------------
    # Panel 1 (Left): Tree of Life chemical portrait
    # ------------------------------------------------------------------
    ax1 = fig.add_subplot(gs[0, 0])
    rows_a = read_tsv("data/processed/gallery_A_classes.tsv")
    keep_lin = [
        "Flowering plants",
        "Liverworts",
        "Ascomycetes",
        "Basidiomycetes",
        "Actinomycetes",
        "Sponges",
        "Cnidarians",
        "Echinoderms",
        "Bryozoans",
    ]
    lin_short = {
        "Flowering plants": "Angiosperms",
        "Liverworts": "Liverworts",
        "Ascomycetes": "Ascomycetes",
        "Basidiomycetes": "Basidiomyc.",
        "Actinomycetes": "Actinomyc.",
        "Sponges": "Sponges",
        "Cnidarians": "Cnidarians",
        "Echinoderms": "Echinoderms",
        "Bryozoans": "Bryozoans",
    }
    keep_chem = ["alkaloid", "flavonoid", "peptide", "polyketide", "steroid", "terpenoid"]
    chem_short = ["Alk", "Flav", "Pep", "PK", "Ster", "Terp"]

    mat = np.zeros((len(keep_lin), len(keep_chem)))
    for r in rows_a:
        if r["lineage"] in keep_lin and r["chem"] in keep_chem:
            mat[keep_lin.index(r["lineage"]), keep_chem.index(r["chem"])] = float(r["pct"])

    ax1.imshow(mat, aspect="auto", cmap=CMAP_WD_GREEN, vmin=0, vmax=70)
    for i in range(len(keep_lin)):
        for j in range(len(keep_chem)):
            if mat[i, j] >= 38.0:
                ax1.text(j, i, f"{mat[i, j]:.0f}", ha="center", va="center", fontsize=3.4, fontweight="bold", color="white")
    ax1.set_yticks(range(len(keep_lin)))
    ax1.set_yticklabels([lin_short[x] for x in keep_lin], fontsize=4.1)
    ax1.set_xticks(range(len(keep_chem)))
    ax1.set_xticklabels(chem_short, rotation=35, ha="right", fontsize=4.1)
    ax1.set_xticks(np.arange(-0.5, len(keep_chem), 1), minor=True)
    ax1.set_yticks(np.arange(-0.5, len(keep_lin), 1), minor=True)
    ax1.grid(which="minor", color="white", linestyle="-", linewidth=0.45)
    ax1.tick_params(which="minor", bottom=False, left=False)
    ax1.tick_params(axis="both", length=1.4, pad=1.1)
    for sp in ax1.spines.values():
        sp.set_visible(False)

    ax1.text(0.0, 1.17, "TREE OF LIFE", transform=ax1.transAxes, fontsize=4.9, fontweight="bold", color=INK)
    ax1.text(0.0, 1.05, "543,779 pairs · 37,509 taxa", transform=ax1.transAxes, fontsize=3.9, fontweight="bold", color=WD_GREEN)

    # ------------------------------------------------------------------
    # Panel 2 (Center): Linked Open Data hub (clean vector layout, zero rounded cards)
    # ------------------------------------------------------------------
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 10)
    ax2.axis("off")

    # Top accent rule in Wikidata Blue
    ax2.plot([0.1, 9.9], [9.85, 9.85], color=WD_BLUE, lw=1.2, solid_capstyle="butt")

    # Vector Carnosic acid structure on clean white background
    add_rdkit_svg_inset(
        ax2,
        "carnosic_acid",
        bounds=(-0.02, 0.48, 0.45, 0.48),
        lw_scale=0.19,
        box_facecolor=None,
        box_edgecolor=None,
    )

    ax2.text(4.80, 8.95, "Carnosic acid", ha="left", va="center", fontsize=3.8, fontweight="bold", color=INK)
    ax2.text(
        4.80,
        7.35,
        "wd:Q412827 · P703:\nR. officinalis (279) +\nS. rosmarinus (25)",
        ha="left",
        va="center",
        fontsize=3.3,
        fontstyle="italic",
        color=WD_GREY,
        linespacing=1.12,
    )
    ax2.text(4.80, 5.55, "4-switch: 304 cpds", ha="left", va="center", fontsize=3.5, fontweight="bold", color=WD_BLUE)

    # Middle divider + LOTUS Explorer hub line
    ax2.plot([0.1, 9.9], [4.55, 4.55], color="#E0E0E0", lw=0.5)
    ax2.annotate(
        "",
        xy=(5.0, 3.85),
        xytext=(5.0, 4.52),
        arrowprops=dict(arrowstyle="-|>,head_length=0.20,head_width=0.12", color=WD_GREEN, lw=0.75),
    )
    ax2.text(5.0, 3.35, "LOTUS Explorer · lotus.nprod.net", ha="center", va="center", fontsize=3.8, fontweight="bold", color=WD_GREEN)

    # Three radiating hairline arrows to the downstream ecosystems
    for x_src, x_dst, col in [(3.2, 1.65, WD_BLUE), (5.0, 5.0, WD_GREEN), (6.8, 8.35, WD_RED)]:
        ax2.annotate(
            "",
            xy=(x_dst, 2.25),
            xytext=(x_src, 2.95),
            arrowprops=dict(arrowstyle="-|>,head_length=0.18,head_width=0.11", color=col, lw=0.65),
        )

    sub_items = [
        (0.15, 3.0, WD_BLUE, "PubChem\n220k links"),
        (3.50, 3.0, WD_GREEN, "NP Graphs\n& MS/NMR"),
        (6.85, 3.0, WD_RED, "85 SPARQL\nTemplates"),
    ]
    for x0, w, ecol, txt in sub_items:
        ax2.plot([x0 + 0.15, x0 + w - 0.15], [2.10, 2.10], color=ecol, lw=1.1)
        ax2.text(x0 + 0.5 * w, 1.05, txt, ha="center", va="center", fontsize=3.5, fontweight="bold", color=ecol, linespacing=1.12)

    ax2.text(0.0, 1.17, "LINKED OPEN DATA", transform=ax2.transAxes, fontsize=4.9, fontweight="bold", color=INK)
    ax2.text(0.0, 1.05, "One statement feeds 4 doors", transform=ax2.transAxes, fontsize=3.9, fontweight="bold", color=WD_BLUE)

    # ------------------------------------------------------------------
    # Panel 3 (Right): Reopen the flow (JNP coverage)
    # ------------------------------------------------------------------
    ax3 = fig.add_subplot(gs[0, 2])
    cr_map = {
        int(r["year"]): int(r["articles"])
        for r in read_tsv("data/raw/crossref_jnp_articles_by_year.tsv")
        if r["year"].strip()
    }
    lt_map = {
        int(r["year"]): int(r["jnp_references"])
        for r in read_tsv("data/processed/export_jnp_refs_by_year.tsv")
        if r["year"].strip()
    }
    yrs = sorted(y for y, art in cr_map.items() if 1982 <= y <= 2026 and art > 0)
    cov = [min(100.0, 100.0 * lt_map.get(y, 0) / cr_map[y]) for y in yrs]

    ax3.axvspan(1998, 2004, color=TINT_GREEN, alpha=0.88, zorder=0)
    ax3.axvspan(2022.5, 2026.5, color=TINT_RED, alpha=0.88, zorder=0)
    ax3.plot(yrs, cov, color=INK, lw=0.85, zorder=2)

    rec_y = [2026, 2027, 2029, 2030]
    rec_c = [cov[-1], 45.0, 85.0, 92.0]
    ax3.plot(rec_y, rec_c, color=WD_GREEN, lw=1.0, ls="--", zorder=3)
    ax3.scatter([2027, 2030], [45.0, 92.0], color=WD_GREEN, s=8, zorder=4)

    ax3.text(1997.5, 86, "76%\n(1998–04)", ha="right", va="center", fontsize=3.3, fontweight="bold", color=WD_GREEN, linespacing=1.12)
    ax3.text(
        2021.5,
        13,
        "0.5%\n(2023–26)",
        ha="right",
        va="center",
        fontsize=3.3,
        fontweight="bold",
        color=WD_RED,
        linespacing=1.12,
    )
    ax3.text(
        2020.0,
        83,
        "2027 SI:\nSMILES +\nOrganism",
        ha="center",
        va="center",
        fontsize=3.0,
        fontweight="bold",
        color=WD_GREEN,
        linespacing=1.08,
    )

    ax3.set_xlim(1982, 2034.5)
    ax3.set_ylim(0, 105)
    ax3.set_xticks([1985, 2005, 2025])
    ax3.set_xticklabels(["1985", "2005", "2025"], fontsize=4.1)
    ax3.set_yticks([0, 50, 100])
    ax3.set_yticklabels(["0%", "50%", "100%"], fontsize=4.1)
    ax3.tick_params(axis="both", length=1.4, pad=1.1)
    ax3.yaxis.grid(True, color="#EBEBEB", linewidth=0.4)
    ax3.set_axisbelow(True)

    ax3.text(0.0, 1.17, "REOPEN THE FLOW", transform=ax3.transAxes, fontsize=4.9, fontweight="bold", color=INK)
    ax3.text(0.0, 1.05, "JNP articles in commons", transform=ax3.transAxes, fontsize=3.9, fontweight="bold", color=WD_RED)

    toc_dir = ROOT / "toc"
    toc_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(toc_dir / "toc.pdf", format="pdf")
    fig.savefig(toc_dir / "toc.png", format="png", dpi=400)
    plt.close(fig)
    print("[fig] Wrote toc/toc.pdf and toc/toc.png")


if __name__ == "__main__":
    build_toc()
