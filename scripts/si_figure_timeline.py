#!/usr/bin/env python3
"""Build Supporting Figure S1: Two millennia of natural products knowledge transmission."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

from palette import (
    INK,
    SLATE_MUTE,
    TOL_AMBER,
    TOL_CRIMSON,
    TOL_NAVY,
    TOL_TEAL,
    apply_style,
    read_tsv,
    save_figure,
)


def build_figure_s1() -> None:
    """Render Figure S1 in Paul Tol categorical era colors."""
    apply_style()
    rows = read_tsv("data/raw/timeline.tsv")
    rows.sort(key=lambda r: int(r["year"]))

    fig, ax = plt.subplots(figsize=(18.0 / 2.54, 11.8 / 2.54))
    ax.set_xlim(0.2, 10.2)
    ax.set_ylim(-0.3, 15.8)
    ax.axis("off")

    eras = [
        (12.65, 15.35, "Generation I\nEmpirical herbals\n& binomials", TOL_AMBER),
        (8.65, 12.35, "Generation II\nPurified molecules\n& journal volumes", SLATE_MUTE),
        (4.65, 8.35, "Generation III\nOpen repositories\n& MS/NMR omics", TOL_NAVY),
        (0.65, 4.35, "Generation IV\nLinked open data\n& knowledge graphs", TOL_TEAL),
    ]
    for y0, y1, label, col in eras:
        ax.plot([0.25, 0.25], [y0, y1], color=col, lw=2.2, solid_capstyle="butt")
        ax.text(
            0.40,
            (y0 + y1) / 2.0,
            label,
            va="center",
            ha="left",
            fontsize=5.8,
            fontweight="bold",
            color=col,
            linespacing=1.15,
        )

    ax.plot([2.55, 2.55], [0.55, 15.35], color="#CBD5E1", lw=1.0, zorder=1)

    era_color = {
        "Shared by copying": TOL_AMBER,
        "Enclosed by volume": SLATE_MUTE,
        "Opened by deposition": TOL_TEAL,
    }
    repo_years = {1971, 2004, 2012}

    notes = {
        60: "Hand-copied codices across 15 centuries",
        1544: "Woodcuts, Italian & Latin vernacular synonyms",
        1753: "Standardizes species naming across Europe",
        1804: "Birth of organic natural products chemistry",
        1813: "Predictive phylogenetics before Darwin",
        1938: "Dedicated journal archive established",
        1971: "Compulsory deposition before publication",
        1975: "First computerized NP literature index",
        2004: "Open compound-structure portal (NCBI)",
        2012: "Multilingual, federated linked-data commons",
        2016: "Machine-actionable data & mass-spectral network",
        2020: "Indigenous sovereignty & provenance governance",
        2021: "AlphaFold trained on 170k open PDB entries",
        2022: "276k initial occurrence pairs integrated (2022)",
        2026: "Machine-readable data policy at J. Nat. Prod.",
    }

    for idx, r in enumerate(rows):
        y = 14.9 - idx * 1.0
        yr = int(r["year"])
        yr_str = f"ca. {yr}" if yr == 60 else str(yr)
        col = era_color.get(r["era"], TOL_NAVY)
        if yr in repo_years:
            col = TOL_NAVY
        if yr == 2026:
            col = TOL_CRIMSON

        ax.scatter([2.55], [y], s=32, color=col, edgecolor="white", linewidth=0.65, zorder=3)
        ax.text(2.40, y, yr_str, ha="right", va="center", fontsize=6.0, fontweight="bold", color=col)
        ax.text(
            2.72,
            y + 0.14,
            r["event"],
            ha="left",
            va="center",
            fontsize=6.1,
            fontweight="bold" if yr in (2022, 2026) else "normal",
            color=TOL_CRIMSON if yr == 2026 else INK,
        )
        note = notes.get(yr, "")
        if note:
            ax.text(2.72, y - 0.19, note, ha="left", va="center", fontsize=5.2, color=SLATE_MUTE)

    handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=TOL_AMBER,
            markeredgecolor="none",
            markersize=5.8,
            label="Shared by copying (Gen. I)",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=SLATE_MUTE,
            markeredgecolor="none",
            markersize=5.8,
            label="Enclosed by volume (Gen. II)",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=TOL_NAVY,
            markeredgecolor="none",
            markersize=5.8,
            label="Open repository (Gen. III)",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=TOL_TEAL,
            markeredgecolor="none",
            markersize=5.8,
            label="Linked commons (Gen. IV)",
        ),
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=TOL_CRIMSON,
            markeredgecolor="none",
            markersize=5.8,
            label="2026 inflection point",
        ),
    ]
    ax.legend(
        handles=handles,
        loc="upper center",
        bbox_to_anchor=(0.50, 0.015),
        ncol=5,
        frameon=False,
        fontsize=5.2,
        handletextpad=0.35,
        columnspacing=0.95,
    )

    save_figure(fig, "figureS1_timeline")


if __name__ == "__main__":
    build_figure_s1()
