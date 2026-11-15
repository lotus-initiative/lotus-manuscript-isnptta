#!/usr/bin/env python3
"""Table of contents graphic (8.25 cm x 4.45 cm): the tree of life and one linked statement."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

from palette import INK, ROOT, SLATE_SUB, apply_style, save_figure
from showcase import draw_tree

NODES = (("structure", "#990000", (20, 52)), ("organism", "#339966", (78, 52)), ("article", "#006699", (49, 14)))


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
    logo = fig.add_axes((0.80, 0.70, 0.19, 0.29))
    logo.imshow(plt.imread(ROOT / "toc" / "lotus_logo.png"))
    logo.axis("off")
    ax.text(4, 92, "Names change,\nlinks remain", fontsize=7.2, fontweight="bold", color=INK, ha="left", va="top", linespacing=1.1)
    for (_, _c1, (x, y)), (_, _c2, (x2, y2)) in ((NODES[0], NODES[1]), (NODES[0], NODES[2]), (NODES[1], NODES[2])):
        ax.add_patch(FancyArrowPatch((x, y), (x2, y2), arrowstyle="-", color=SLATE_SUB, lw=0.9, shrinkA=9, shrinkB=9))
    for label, col, (x, y) in NODES:
        ax.scatter([x], [y], s=150, color=col, zorder=3)
        ax.text(x, y - 12 if y < 30 else y + 11, label, fontsize=6.0, color=col, ha="center", va="center", fontweight="bold")
    save_figure(fig, "toc", out_dir=ROOT / "toc")


if __name__ == "__main__":
    build_toc()
