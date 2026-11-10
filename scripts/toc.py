#!/usr/bin/env python3
"""Table of contents graphic (3.25 in x 1.75 in): carnosol linked to shifting rosemary names and provenance."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from palette import (
    INK,
    ROOT,
    SLATE_BODY,
    SLATE_RING,
    SLATE_SUB,
    TINT_BLUE,
    TINT_GREEN,
    TINT_RED,
    TOL_CRIMSON,
    TOL_NAVY,
    TOL_TEAL,
    apply_style,
    draw_rdkit_svg_on_axes,
    save_figure,
)
from svg_logo import draw_svg


def _card(ax: plt.Axes, x0: float, y0: float, w: float, h: float, fc: str, ec: str, lw: float = 0.85) -> None:
    ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0.0,rounding_size=2.6", fc=fc, ec=ec, lw=lw, zorder=2))


def build_toc() -> None:
    """Build an original 3.25 x 1.75 in (975 x 525 px at 300 DPI) ACS JNP TOC graphic."""
    apply_style()
    fig = plt.figure(figsize=(3.25, 1.75))
    ax = fig.add_axes((0.0, 0.0, 1.0, 1.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Left card: carnosol chemical structure + entity label
    _card(ax, 2.5, 7.0, 35.5, 86.0, TINT_RED, TOL_CRIMSON)
    ax_mol = fig.add_axes((0.04, 0.25, 0.325, 0.63))
    draw_rdkit_svg_on_axes(ax_mol, ROOT / "figures" / "structures" / "carnosol.svg")
    ax.text(20.25, 19.5, "carnosol", ha="center", va="center", fontsize=6.8, fontweight="bold", color=TOL_CRIMSON, zorder=4)
    ax.text(20.25, 11.5, "Q16634054 · InChIKey", ha="center", va="center", fontsize=6.0, color=SLATE_BODY, zorder=4)

    # Center-top vertex: LOTUS emblem above the statement-provenance junction
    ax_logo = fig.add_axes((0.398, 0.72, 0.135, 0.24))
    draw_svg(ax_logo, ROOT / "toc" / "lotus_logo.svg")

    # Semantic links matching Figure 2A: found in taxon statement with stated in branching from the statement node
    ax.add_patch(FancyArrowPatch((38.2, 49.0), (54.8, 57.5), arrowstyle="-|>", mutation_scale=7.5, lw=0.95, color=TOL_TEAL, zorder=3))
    ax.scatter([44.5], [52.2], s=16, color=SLATE_SUB, zorder=5)
    ax.text(46.5, 56.8, "found in\ntaxon", ha="center", va="bottom", fontsize=6.0, color=TOL_TEAL, fontweight="bold", linespacing=0.95)

    ax.add_patch(
        FancyArrowPatch(
            (44.5, 52.2),
            (54.8, 24.5),
            arrowstyle="-|>",
            mutation_scale=7.5,
            lw=0.95,
            color=TOL_NAVY,
            connectionstyle="arc3,rad=0.18",
            zorder=3,
        )
    )
    ax.text(44.0, 26.5, "stated in", ha="center", va="top", fontsize=6.0, color=TOL_NAVY, fontweight="bold")

    # Right-top card: taxonomic name change where link remains invariant
    _card(ax, 55.2, 54.0, 42.3, 39.0, TINT_GREEN, TOL_TEAL)
    ax.text(76.35, 84.5, "Rosmarinus officinalis", ha="center", va="center", fontsize=6.3, style="italic", color=SLATE_SUB, zorder=4)
    ax.text(76.35, 73.5, "↔  replaced synonym", ha="center", va="center", fontsize=6.0, color=SLATE_BODY, zorder=4)
    ax.text(
        76.35,
        62.0,
        "Salvia rosmarinus",
        ha="center",
        va="center",
        fontsize=6.9,
        fontweight="bold",
        style="italic",
        color=TOL_TEAL,
        zorder=4,
    )

    # Right-bottom card: primary article provenance + CC0 open data
    _card(ax, 55.2, 7.0, 42.3, 38.0, TINT_BLUE, TOL_NAVY)
    ax.text(76.35, 36.0, "Article DOI", ha="center", va="center", fontsize=6.8, fontweight="bold", color=TOL_NAVY, zorder=4)
    ax.text(76.35, 25.0, "referenced occurrence", ha="center", va="center", fontsize=6.1, color=SLATE_BODY, zorder=4)
    ax.text(
        76.35,
        14.0,
        "Wikidata · CC0",
        ha="center",
        va="center",
        fontsize=6.1,
        color=INK,
        bbox={"boxstyle": "round,pad=0.22", "fc": "white", "ec": SLATE_RING, "lw": 0.55},
        zorder=4,
    )

    renderer = fig.canvas.get_renderer()
    for txt in ax.texts:
        box = txt.get_window_extent(renderer)
        assert fig.bbox.x0 <= box.x0 and box.x1 <= fig.bbox.x1 and fig.bbox.y0 <= box.y0 and box.y1 <= fig.bbox.y1, (
            f"TOC text {txt.get_text()!r} must stay inside the graphic"
        )
    save_figure(fig, "toc", out_dir=ROOT / "toc", dpi=300, bbox_inches=None, pad_inches=0.0)


if __name__ == "__main__":
    build_toc()
