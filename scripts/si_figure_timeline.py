#!/usr/bin/env python3
"""Generate Supporting Information Figure S1 (Two-millennium timeline of natural products
knowledge transmission across four epistemological generations) in pure Python using exact
Wikidata brand colors (#990000, #339966, #006699, #484848) and Paul Tol colorblind-safe accents.

Run via uv:
    uv run python scripts/si_figure_timeline.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from palette import (
    INK,
    TOL_AMBER,
    WD_BLUE,
    WD_GREEN,
    WD_GREY,
    WD_RED,
    apply_style,
    read_tsv,
    save_figure,
)


def build_si_timeline() -> None:
    apply_style()
    rows = read_tsv("data/raw/timeline.tsv")
    rows = sorted(rows, key=lambda r: int(r["year"]))
    n_rows = len(rows)

    fig, ax = plt.subplots(figsize=(18.0 / 2.54, 11.8 / 2.54))
    ax.set_xlim(-2.4, 7.05)
    ax.set_ylim(0.3, n_rows + 0.8)
    ax.axis("off")

    brackets = [
        (12.65, 15.35, "Generation I\nEmpirical herbals\n& binomials", TOL_AMBER),
        (8.65, 12.35, "Generation II\nPurified molecules\n& journal volumes", WD_GREY),
        (4.65, 8.35, "Generation III\nOpen repositories\n& MS/NMR omics", WD_BLUE),
        (0.65, 4.35, "Generation IV\nLinked open data\n& knowledge graphs", WD_GREEN),
    ]
    for ymin, ymax, label, col in brackets:
        ax.plot([-2.30, -2.30], [ymin, ymax], color=col, lw=2.5, solid_capstyle="butt")
        ax.plot([-2.30, -2.16], [ymin, ymin], color=col, lw=0.9)
        ax.plot([-2.30, -2.16], [ymax, ymax], color=col, lw=0.9)
        ax.text(
            -2.10,
            0.5 * (ymin + ymax),
            label,
            ha="left",
            va="center",
            fontsize=5.8,
            fontweight="bold",
            color=col,
            linespacing=1.16,
        )
    for y_sep in (4.5, 8.5, 12.5):
        ax.plot([-2.30, 6.6], [y_sep, y_sep], color="#E0E0E0", lw=0.55, ls=":")

    era_color = {
        "Shared by copying": TOL_AMBER,
        "Enclosed by volume": WD_GREY,
        "Opened by deposition": WD_GREEN,
    }
    right_notes = {
        60: "Whole organisms · Vernacular & Greek/Latin names",
        1544: "Commented Renaissance woodcuts · Multilingual glosses",
        1753: "Binomial nomenclature · Universal species index",
        1804: "First isolated alkaloid (morphine from Papaver somniferum)",
        1813: "Taxonomic kinship as predictive guide to plant chemistry",
        1938: "Dedicated natural products periodical (J. Nat. Prod. 1979)",
        1971: "Publication-time coordinate deposition habit established",
        1975: "Early relational compilation of ethnomedical & NP literature",
        2004: "Public chemical structure & bioassay repository (NIH)",
        2012: "Collaborative, multilingual RDF statement graph (CC0)",
        2016: "Findable/Accessible/Interoperable/Reusable + MS/MS networks",
        2020: "Collective benefit, Authority to control, Responsibility, Ethics",
        2021: "Enabled by 50 years of open PDB coordinate deposition",
        2022: ">500,000 referenced structure–organism pairs in Wikidata",
        2026: "Machine-readable SMILES in Supporting Information (from 2027)",
    }

    ax.plot([0.0, 0.0], [0.8, n_rows + 0.2], color="#BBBBBB", lw=0.9, zorder=1)
    for idx, r in enumerate(rows):
        y = n_rows - idx
        yr = int(r["year"])
        yr_lbl = f"ca. {yr} CE" if yr < 1000 else str(yr)
        col = era_color.get(r["era"], WD_BLUE)
        if yr in (2004, 2016):
            col = WD_BLUE
        elif yr == 2026:
            col = WD_RED
        ax.scatter([0.0], [y], color=col, edgecolor="white", linewidth=0.6, s=34, zorder=3)
        ax.text(-0.16, y, yr_lbl, ha="right", va="center", fontsize=6.0, fontweight="bold", color=INK)
        ev_lbl = "AlphaFold (built on 50 years of PDB)" if yr == 2021 else r["event"]
        ax.text(
            0.18,
            y,
            ev_lbl,
            ha="left",
            va="center",
            fontsize=6.0,
            fontweight="bold" if yr in (2022, 2026) else "normal",
            color=WD_RED if yr == 2026 else INK,
        )
        note = right_notes.get(yr, "")
        if note:
            ax.text(3.55, y, note, ha="left", va="center", fontsize=5.2, color=WD_GREY)

    ax.legend(
        handles=[
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=TOL_AMBER,
                markeredgecolor="none",
                markersize=5.8,
                label="Shared by copying",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_GREY,
                markeredgecolor="none",
                markersize=5.8,
                label="Enclosed by volume",
            ),
            Line2D(
                [0], [0], marker="o", color="none", markerfacecolor=WD_BLUE, markeredgecolor="none", markersize=5.8, label="Open repository"
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_GREEN,
                markeredgecolor="none",
                markersize=5.8,
                label="Linked open commons",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_RED,
                markeredgecolor="none",
                markersize=5.8,
                label="2027 JNP SI mandate",
            ),
        ],
        loc="lower center",
        bbox_to_anchor=(0.48, -0.04),
        ncol=5,
        frameon=False,
        fontsize=5.6,
        handletextpad=0.3,
        columnspacing=1.0,
    )
    save_figure(fig, "figureS1_timeline")


if __name__ == "__main__":
    build_si_timeline()
