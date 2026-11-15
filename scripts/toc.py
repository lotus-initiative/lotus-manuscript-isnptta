#!/usr/bin/env python3
"""Table of contents graphic (8.25 cm x 4.45 cm): the tree and the rosemary dereplication case."""

from __future__ import annotations

import matplotlib.pyplot as plt

from metrics import fmt, n
from palette import INK, ROOT, SLATE_SUB, apply_style, save_figure
from showcase import draw_tree

BLUE = "#2F6DB5"


def build_toc() -> None:
    apply_style()
    fig = plt.figure(figsize=(8.25 / 2.54, 4.45 / 2.54))

    ax_tree = fig.add_axes((0.0, 0.02, 0.46, 0.96), projection="polar")
    ax_tree.set_rlim(0, 1.32)
    draw_tree(ax_tree, scale=0.45, labels=False)
    ax_tree.text(
        0, 0, f"{fmt(n['pairs'])}\nstructure–\norganism\npairs", ha="center", va="center", fontsize=4.0, color=INK, linespacing=1.0
    )

    ax = fig.add_axes((0.47, 0.0, 0.53, 1.0))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.text(2, 95, "Everything flows", fontsize=7.4, fontweight="bold", color=INK, va="top")
    ax.text(2, 83, "names change, links remain", fontsize=5.2, color=SLATE_SUB, va="top")
    ax.text(2, 66, "Magnolia officinalis", fontsize=6.0, style="italic", color=BLUE, va="top")
    ax.text(6, 56, "↕ linked name", fontsize=5.0, color=SLATE_SUB, va="top")
    ax.text(2, 47, "Houpoea officinalis", fontsize=6.0, style="italic", color=BLUE, va="top")
    ax.text(2, 35, f"{n['magnolia_bas']} compounds, found from either name", fontsize=5.2, fontweight="bold", color=INK, va="top")
    ax.text(2, 15, "2027 SI: SMILES", fontsize=5.4, color=INK, va="top")
    ax.text(2, 7, "+ organism + new/known", fontsize=5.4, color=BLUE, fontweight="bold", va="top")
    save_figure(fig, "toc", out_dir=ROOT / "toc")


if __name__ == "__main__":
    build_toc()
