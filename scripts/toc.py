#!/usr/bin/env python3
"""Table of contents graphic (8.25 cm x 4.45 cm): the tree of life and one linked statement in the colors of the LOTUS logo."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from palette import ROOT, apply_style, save_figure
from showcase import draw_tree
from svg_logo import draw_svg

# Colors of the LOTUS logo petals (left red, center green, right blue) and its grey wordmark.
LOGO_RED, LOGO_GREEN, LOGO_BLUE, LOGO_GREY = "#990000", "#339966", "#006699", "#484848"
NODES = (("compound", LOGO_RED, (14, 68)), ("article", LOGO_BLUE, (86, 68)), ("organism", LOGO_GREEN, (50, 21)))


def build_toc() -> None:
    apply_style()
    fig = plt.figure(figsize=(8.25 / 2.54, 4.45 / 2.54))
    ax_tree = fig.add_axes((0.0, 0.0, 0.5, 1.0), projection="polar")
    ax_tree.set_rlim(0, 1.36)
    draw_tree(ax_tree, scale=0.45, labels=False)

    ax = fig.add_axes((0.52, 0.0, 0.48, 1.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    # The LOTUS logo sits at the center of the statement it links: compound, organism, article.
    cx, cy = (sum(node[2][0] for node in NODES) / 3, sum(node[2][1] for node in NODES) / 3)
    fx, fy = 0.52 + 0.48 * cx / 100, cy / 100
    logo = fig.add_axes((fx - 0.075, fy - 0.12, 0.15, 0.24))
    draw_svg(logo, ROOT / "toc" / "lotus_logo.svg")
    title = ax.text(50, 96, "Names change, links remain", fontsize=6.6, fontweight="bold", color=LOGO_GREY, ha="center", va="top")
    for (_, _c1, (x, y)), (_, _c2, (x2, y2)) in ((NODES[0], NODES[1]), (NODES[0], NODES[2]), (NODES[1], NODES[2])):
        ax.add_patch(FancyArrowPatch((x, y), (x2, y2), arrowstyle="-", color=LOGO_GREY, lw=0.9, shrinkA=9, shrinkB=9))
    for label, col, (x, y) in NODES:
        ax.scatter([x], [y], s=150, color=col, zorder=3)
        ax.text(x, y - 12 if y < 30 else y + 11, label, fontsize=6.0, color=col, ha="center", va="center", fontweight="bold")
    renderer = fig.canvas.get_renderer()
    for txt in ax.texts:
        box = txt.get_window_extent(renderer)
        assert fig.bbox.x0 <= box.x0 and box.x1 <= fig.bbox.x1 and fig.bbox.y0 <= box.y0 and box.y1 <= fig.bbox.y1, (
            f"TOC text {txt.get_text()!r} must stay inside the graphic"
        )
    save_figure(fig, "toc", out_dir=ROOT / "toc")


if __name__ == "__main__":
    build_toc()
