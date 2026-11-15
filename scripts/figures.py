#!/usr/bin/env python3
"""Figures 2 to 4 of the manuscript and Figure S1 of the Supporting Information."""

from __future__ import annotations

import textwrap
from collections import defaultdict

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import FancyBboxPatch, Patch
from matplotlib.ticker import MaxNLocator

from metrics import fmt, g, n
from palette import (
    INK,
    KINGDOM_COLORS,
    KINGDOM_ORDER,
    ROOT,
    SLATE_BODY,
    SLATE_GRID,
    SLATE_RING,
    SLATE_SUB,
    apply_style,
    draw_rdkit_svg_on_axes,
    read_tsv,
    save_figure,
    unq,
)

STRUCT = ROOT / "figures" / "structures"
GOOD = "#2F6DB5"  # recorded / correct / full
WARN = "#E0A030"  # partial / needs checking
BAD = "#C0504D"  # error / missing
NONE = "#D5DAE1"  # absent
STEREO_COLORS = {"full": GOOD, "partial": WARN, "none": BAD}
STEREO_WORDS = {"full": "stereo defined", "partial": "stereo partly defined", "none": "stereo undefined"}


def panel(ax: plt.Axes, letter: str, title: str, x: float = 0.0, y: float = 1.06) -> None:
    """Bold panel letter followed by a short title, above the top-left corner of *ax*."""
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=9, fontweight="bold", color=INK, ha="left", va="bottom")
    ax.annotate(
        title,
        xy=(x, y),
        xycoords="axes fraction",
        xytext=(10, 0.3),
        textcoords="offset points",
        fontsize=7,
        fontweight="bold",
        color=INK,
        ha="left",
        va="bottom",
    )


def clean(ax: plt.Axes, grid_axis: str = "x") -> None:
    if grid_axis:
        getattr(ax, f"{grid_axis}axis").grid(True, color=SLATE_GRID, lw=0.45)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=5.8)


def structure(fig: plt.Figure, rect: tuple[float, float, float, float], stem: str) -> plt.Axes:
    ax = fig.add_axes(rect)
    draw_rdkit_svg_on_axes(ax, STRUCT / f"{stem}.svg")
    return ax


# ---------------------------------------------------------------------------
# Figure 2: one statement, its links, and the doors it opens
# ---------------------------------------------------------------------------
NODE = {"compound": "#990000", "taxon": "#339966", "article": "#006699", "id": "#484848"}


def _node(ax, x, y, w, h, title, sub, kind, fs=6.2):
    col = NODE[kind]
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.6,rounding_size=1.8", fc="white", ec=col, lw=1.0))
    ax.text(
        x,
        y + (1.6 if sub else 0),
        title,
        ha="center",
        va="center",
        fontsize=fs,
        color=col,
        fontweight="bold",
        style="italic" if kind == "taxon" else "normal",
    )
    if sub:
        ax.text(
            x,
            y - 2.4,
            sub,
            ha="center",
            va="center",
            fontsize=4.4 if len(sub) > 24 else 4.7,
            color=SLATE_SUB,
            family="monospace" if "-" in sub and len(sub) > 24 else None,
        )


def _edge(ax, a, b, label, curve=0.0, color=SLATE_SUB, ls="-", lpos=0.5, dy=1.6):
    ax.annotate(
        "",
        xy=b,
        xytext=a,
        arrowprops={
            "arrowstyle": "-|>",
            "color": color,
            "lw": 0.8,
            "ls": ls,
            "connectionstyle": f"arc3,rad={curve}",
            "shrinkA": 0,
            "shrinkB": 0,
        },
    )
    mx, my = a[0] + lpos * (b[0] - a[0]), a[1] + lpos * (b[1] - a[1])
    ax.text(
        mx,
        my + dy,
        label,
        ha="center",
        va="bottom",
        fontsize=5.0,
        color=color,
        style="italic",
        bbox={"boxstyle": "round,pad=0.15", "fc": "white", "ec": "none"},
        zorder=6,
    )


def build_figure2() -> None:
    apply_style()
    fig = plt.figure(figsize=(17.8 / 2.54, 12.4 / 2.54))
    ax = fig.add_axes((0.0, 0.33, 0.64, 0.64))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 70)
    ax.axis("off")
    panel(ax, "A", "One statement and its links", y=1.0)

    _node(ax, 20, 46, 26, 10, "carnosol", "XUSYGBPHQBWGAD-PJSUUKDQSA-N", "compound")
    _node(ax, 66, 46, 26, 10, "Rosmarinus officinalis", "former name", "taxon")
    _node(ax, 66, 14, 26, 10, "Salvia rosmarinus", "current name", "taxon")
    _node(ax, 20, 14, 26, 10, "Rosmadial, from Rosemary", "article, 1983, with DOI", "article", fs=5.6)
    _edge(ax, (33.5, 46), (52.5, 46), "found in taxon", dy=1.4)
    ax.text(43.0, 42.6, "rank: normal", fontsize=4.5, color=SLATE_SUB, ha="center", va="top")
    _edge(ax, (66, 19.5), (66, 40.5), "replaced synonym", lpos=0.5, dy=-0.8)
    _edge(ax, (43, 39.5), (26, 19.5), "stated in", lpos=0.45, dy=0.5)
    ax.add_patch(plt.Circle((43, 46), 0.9, color=SLATE_SUB, zorder=5))
    for x, y, lab in ((7, 61, "PubChem CID 442009"), (22, 63.5, "isomeric SMILES"), (34, 61, "formula, mass")):
        ax.text(
            x,
            y,
            lab,
            ha="center",
            va="center",
            fontsize=4.8,
            color=NODE["id"],
            bbox={"boxstyle": "round,pad=0.25", "fc": "#F4F5F7", "ec": "none"},
        )
        ax.plot([x, 20], [y - 1.5, 51.5], color=SLATE_RING, lw=0.5)
    for x, y, lab in ((56, 61, "GBIF 2926634"), (69, 63.5, "Open Tree of Life 778824"), (82, 61, "parent taxon")):
        ax.text(
            x,
            y,
            lab,
            ha="center",
            va="center",
            fontsize=4.8,
            color=NODE["id"],
            bbox={"boxstyle": "round,pad=0.25", "fc": "#F4F5F7", "ec": "none"},
        )
        ax.plot([x, 66], [y - 1.5, 51.5], color=SLATE_RING, lw=0.5)

    # B: the heart of the query the LOTUS Explorer generates for this search.
    axB = fig.add_axes((0.66, 0.33, 0.33, 0.64))
    axB.set_xlim(0, 100)
    axB.set_ylim(0, 100)
    axB.axis("off")
    panel(axB, "B", "A query that follows the links", x=0.0, y=1.0)
    axB.add_patch(FancyBboxPatch((1, 3), 97, 86, boxstyle="round,pad=0.5,rounding_size=2", fc="#F7F8FA", ec=SLATE_RING, lw=0.5))
    code = [
        ("# organisms in which carnosol is recorded", SLATE_SUB),
        ("wd:Q16634054 p:P703/ps:P703 ?organism .", INK),
        ("", INK),
        ("# the genus of each organism", SLATE_SUB),
        ("?organism wdt:P171* ?genus .", INK),
        ("?genus wdt:P105 wd:Q34740 .", INK),
        ("", INK),
        ("# other compounds from the same organisms", SLATE_SUB),
        ("?other p:P703/ps:P703 ?organism .", INK),
        ("", INK),
        ("# count organisms per genus and compound", SLATE_SUB),
        ("SELECT ?genus (COUNT(?organism) AS ?n) …", INK),
    ]
    for k, (line, col) in enumerate(code):
        axB.text(4, 85 - k * 6.7, line, fontsize=4.9, family="monospace", color=col, va="top")

    # C: following the links of the statement: carnosol's organisms and their other compounds.
    nb = read_tsv("data/raw/24_carnosol_neighborhood.tsv")
    genera = [(unq(r["?label"]), int(r["?organisms"])) for r in nb if unq(r["?kind"]) == "genus"]
    comps = [
        (unq(r["?label"]).replace("\u2011", "-"), unq(r["?inchikey"]), int(r["?organisms"])) for r in nb if unq(r["?kind"]) != "genus"
    ][:10]
    npc = {}
    for r in read_tsv("data/processed/npclassifier_compound_classes.tsv"):
        npc[r["inchikey"]] = r["superclass"]
    n_org = sum(c for _, c in genera)
    axC1 = fig.add_axes((0.12, 0.05, 0.22, 0.17))
    yy = np.arange(len(genera))[::-1]
    axC1.barh(yy, [c for _, c in genera], height=0.65, color=NODE["taxon"])
    axC1.set_yticks(yy)
    axC1.set_yticklabels([g for g, _ in genera], fontsize=5.2, style="italic")
    axC1.set_xlabel("Organisms with carnosol", fontsize=5.6)
    axC1.xaxis.set_major_locator(MaxNLocator(integer=True))
    clean(axC1)
    panel(axC1, "C", f"Following the links: carnosol in {n_org} organisms", x=-0.48, y=1.08)
    axC2 = fig.add_axes((0.58, 0.05, 0.22, 0.17))
    yy = np.arange(len(comps))[::-1]
    cols = [NODE["compound"] if "iterpen" in npc.get(ik, "") and "Di" in npc.get(ik, "") else "#C9A3A3" for _, ik, _ in comps]
    axC2.barh(yy, [c for _, _, c in comps], height=0.65, color=cols)
    axC2.set_yticks(yy)
    axC2.set_yticklabels([lab for lab, _, _ in comps], fontsize=5.0)
    axC2.set_xlabel("Of these organisms, also containing", fontsize=5.6)
    axC2.text(1.02, 0.95, "diterpenoids", transform=axC2.transAxes, fontsize=5.0, color=NODE["compound"], va="top")
    axC2.text(1.02, 0.82, "other classes", transform=axC2.transAxes, fontsize=5.0, color="#C9A3A3", va="top")
    clean(axC2)
    save_figure(fig, "figure2_statement")


# ---------------------------------------------------------------------------
# Figure 3: the living record
# ---------------------------------------------------------------------------
def build_figure3() -> None:
    apply_style()
    fig = plt.figure(figsize=(17.8 / 2.54, 15.5 / 2.54))

    # A: tanglegram of Magnoliaceae species, as recorded (left) and under the linked names (right).
    rows = read_tsv("data/raw/23_magnoliaceae_name_links.tsv")
    first: dict[str, tuple[str, str, int]] = {}
    for r in rows:
        name, link, lg = unq(r["?taxon_name"]), unq(r["?link_name"]), unq(r["?link_genus"])
        if link and lg != "Liriodendron" and name not in first:
            first[name] = (link, lg, int(r["?n_taxon"]))
    left = sorted(first, key=lambda k: -first[k][2])
    gcount: dict[str, int] = defaultdict(int)
    for v in first.values():
        gcount[v[1]] += 1
    gorder = sorted(gcount, key=lambda g: (-gcount[g], g))
    right = sorted(first, key=lambda k: (gorder.index(first[k][1]), -first[k][2]))
    palette = ["#2F6DB5", "#C04A7E", "#3A8F5C", "#E0872F", "#8A70B9", "#35A9A3", "#B8860B", "#6B7B8C", "#A0522D", "#5F9EA0", "#9ACD32"]
    gcol = {g: palette[i % len(palette)] for i, g in enumerate(gorder)}
    axA = fig.add_axes((0.0, 0.03, 0.56, 0.9))
    axA.set_xlim(0, 100)
    nrow = len(left)
    axA.set_ylim(-1.5, nrow + 4.2)
    axA.axis("off")
    panel(axA, "A", "One family, two classifications", y=1.0)
    maxn = max(v[2] for v in first.values())
    ypos_l = {k: nrow - i for i, k in enumerate(left)}
    ypos_r = {k: nrow - i for i, k in enumerate(right)}
    for k in left:
        yl, yr = ypos_l[k], ypos_r[k]
        link, lg, cnt = first[k]
        axA.barh(yl, -12 * cnt / maxn, left=44, height=0.62, color=SLATE_SUB, alpha=0.55)
        axA.text(31.5, yl, k.replace("Magnolia ", "M. "), fontsize=4.4, style="italic", ha="right", va="center", color=INK)
        axA.plot([44.6, 59.4], [yl, yr], color=gcol[lg], lw=0.6, alpha=0.85)
        axA.text(61, yr, link, fontsize=4.4, style="italic", ha="left", va="center", color=gcol[lg])
    for gen in gorder:
        ys = [ypos_r[k] for k in right if first[k][1] == gen]
        axA.plot([88.5, 88.5], [min(ys) - 0.3, max(ys) + 0.3], color=gcol[gen], lw=1.2)
        tot = sum(first[k][2] for k in right if first[k][1] == gen)
        axA.text(
            89.5,
            (min(ys) + max(ys)) / 2,
            f"$\\it{{{gen}}}$\n0 → {tot}",
            fontsize=5.0,
            fontweight="bold",
            color=gcol[gen],
            va="center",
            linespacing=1.0,
        )
    axA.text(38, nrow + 1.0, f"recorded under Magnolia\n(bars: compounds, max {maxn})", fontsize=5.2, ha="center", va="bottom", color=INK)
    axA.text(
        74,
        nrow + 1.0,
        "linked name in a segregate genus\n(compounds without → with links)",
        fontsize=5.2,
        ha="center",
        va="bottom",
        color=INK,
    )

    gs = gridspec.GridSpec(2, 1, figure=fig, left=0.66, right=0.97, bottom=0.07, top=0.93, hspace=0.45, height_ratios=[1.15, 1.0])

    # B: a structure revision kept with both references.
    axB = fig.add_subplot(gs[0, 0])
    axB.axis("off")
    panel(axB, "B", "Revision of hyperelodione D", x=-0.05, y=1.02)
    pos = axB.get_position()
    hh = pos.height * 0.42
    structure(fig, (pos.x0, pos.y0 + pos.height * 0.52, pos.width, hh), "hyperelodione_d_deprecated")
    structure(fig, (pos.x0, pos.y0 + pos.height * 0.02, pos.width, hh), "hyperelodione_d_normal")
    axB.text(0.5, 0.98, "2020 structure (deprecated)", transform=axB.transAxes, ha="center", va="top", fontsize=5.4, color=BAD)
    axB.text(0.5, 0.49, "revised by synthesis, 2022", transform=axB.transAxes, ha="center", va="top", fontsize=5.4, color=GOOD)

    # C: stereo completeness of every structure with at least one stereo element.
    axC = fig.add_subplot(gs[1, 0])
    st = {r["status"]: int(r["structures"]) for r in read_tsv("data/processed/audit_stereo_summary.tsv")}
    chiral = st["full"] + st["partial"] + st["none"]
    bottom = 0.0
    for key, word in (("full", "fully defined"), ("partial", "partly defined"), ("none", "undefined")):
        share = 100 * st[key] / chiral
        axC.bar([0], [share], bottom=bottom, width=0.55, color=STEREO_COLORS[key])
        axC.text(0.36, bottom + share / 2, f"{word}\n{share:.0f}% ({fmt(st[key])})", va="center", ha="left", fontsize=5.4, color=INK)
        bottom += share
    axC.set_xlim(-0.4, 1.8)
    axC.set_ylim(0, 100)
    axC.set_xticks([])
    axC.set_ylabel("Structures with stereo elements (%)", fontsize=6)
    axC.spines["bottom"].set_visible(False)
    clean(axC, "")
    panel(axC, "C", "Stereochemistry to complete", x=-0.35, y=1.04)

    save_figure(fig, "figure3_living")


# ---------------------------------------------------------------------------
# Figure 3: how wrong is the record?
# ---------------------------------------------------------------------------
def build_figure_s2() -> None:
    apply_style()
    fig = plt.figure(figsize=(17.8 / 2.54, 12.5 / 2.54))
    gs = gridspec.GridSpec(1, 2, figure=fig, left=0.2, right=0.95, bottom=0.1, top=0.53, wspace=0.62)

    # A: 5-fluorouracil, one reported source and many assay controls.
    axA = fig.add_axes((0.02, 0.64, 0.96, 0.3))
    axA.set_xlim(0, 100)
    axA.set_ylim(0, 100)
    axA.axis("off")
    panel(axA, "A", "5-Fluorouracil: source or assay control?", y=1.02)
    pos = axA.get_position()
    structure(fig, (pos.x0, pos.y0 + pos.height * 0.45, pos.width * 0.09, pos.height * 0.45), "fluorouracil")
    axA.text(11, 92, f"{n['fu_distinct_taxa']} organisms linked to 5-fluorouracil", fontsize=6.2, fontweight="bold", va="top", color=INK)
    axA.text(11, 76, "1 reported source:", fontsize=5.8, va="top", color=GOOD, fontweight="bold")
    axA.text(11, 64, "Phakellia fusca (sponge)", fontsize=5.8, va="top", style="italic", color=GOOD)
    axA.text(
        38,
        92,
        f"{n['fu_spurious_taxa']} others, from {n['fu_spurious_refs']} articles reporting other compounds, e.g.:",
        fontsize=5.8,
        va="top",
        color=BAD,
        fontweight="bold",
    )
    rows = read_tsv("data/raw/22_positive_control_audit.tsv")
    seen, shown = set(), []
    for r in rows:
        title = unq(r["?title"])
        if "Phakellia" in title or title in seen:
            continue
        seen.add(title)
        shown.append(title)
    for k, title in enumerate(shown[:6]):
        txt = textwrap.shorten(title, 96, placeholder="…")
        axA.text(39, 78 - k * 12.5, f"“{txt}”", fontsize=5.4, va="top", color=SLATE_BODY)

    # B: errors already flagged by curators.
    axB = fig.add_subplot(gs[0, 0])
    dep = read_tsv("data/raw/21_provenance_deprecations.tsv")
    nice = {
        "retracted scholarly article": "retracted article",
        "misreading of source": "source misread",
        "conflation": "two entities conflated",
        "wrong reconciliation of a text string": "wrong name match",
    }
    vals: dict[str, int] = defaultdict(int)
    for r in dep:
        vals[nice.get(unq(r["?reasonLabel"]), "other")] += int(r["?statements"])
    order = sorted(vals.items(), key=lambda kv: (kv[0] == "other", -kv[1]))[::-1]
    yy = np.arange(len(order))
    axB.barh(yy, [v for _, v in order], height=0.6, color=BAD)
    for yi, (_, v) in zip(yy, order, strict=True):
        axB.text(v + 0.4, yi, str(v), va="center", fontsize=5.6, color=INK)
    axB.set_yticks(yy)
    axB.set_yticklabels([k for k, _ in order], fontsize=5.6)
    axB.set_xlabel("Deprecated statements", fontsize=6)
    clean(axB)
    panel(axB, "B", f"{n['dep_p703_stmts']} records flagged by curators", x=-0.62, y=1.04)
    axB.text(
        0.98,
        0.02,
        f"+{n['uncaught_retracted_stmts']} still cite\na retracted article",
        transform=axB.transAxes,
        ha="right",
        va="bottom",
        fontsize=5.2,
        color=SLATE_SUB,
    )

    # C: the same structure reported from plants and fungi.
    axC = fig.add_subplot(gs[0, 1])
    ex: dict[str, dict[str, int]] = defaultdict(dict)
    for r in read_tsv("data/raw/19b_cross_kingdom_exemplars.tsv"):
        ex[unq(r["?compoundLabel"])][unq(r["?kingdom"])] = int(r["?taxa"])
    cpds = sorted(ex, key=lambda k: ex[k].get("Fungi", 0) / max(1, sum(ex[k].values())))
    yy = np.arange(len(cpds))
    left = np.zeros(len(cpds))
    for kg, col in (
        ("Plants", KINGDOM_COLORS["Plantae"]),
        ("Fungi", KINGDOM_COLORS["Fungi"]),
        ("Bacteria", KINGDOM_COLORS["Bacteria"]),
        ("Animals", KINGDOM_COLORS["Animalia"]),
    ):
        v = np.array([ex[c_].get(kg, 0) for c_ in cpds], dtype=float)
        tot = np.array([sum(ex[c_].values()) for c_ in cpds], dtype=float)
        share = 100 * v / tot
        if v.any():
            axC.barh(yy, share, left=left, height=0.6, color=col, label=kg.lower())
        left += share
    for yi, c_ in zip(yy, cpds, strict=True):
        axC.text(101, yi, f"{sum(ex[c_].values())}", va="center", fontsize=5.2, color=SLATE_SUB)
    axC.set_yticks(yy)
    axC.set_yticklabels(cpds, fontsize=5.8)
    axC.set_xlim(0, 100)
    axC.set_xlabel("Share of linked organisms (%)", fontsize=6)
    axC.legend(loc="upper center", bbox_to_anchor=(0.45, -0.2), ncol=4, fontsize=5.0, frameon=False, handlelength=0.8, columnspacing=0.8)
    clean(axC)
    panel(axC, "C", "One structure, several kingdoms", x=-0.36, y=1.04)
    axC.text(1.0, 1.005, "organisms", transform=axC.transAxes, ha="left", va="bottom", fontsize=5.0, color=SLATE_SUB)

    save_figure(fig, "figureS2_errors")


# ---------------------------------------------------------------------------
# Figure 4: what is missing?
# ---------------------------------------------------------------------------
def build_figure4() -> None:
    apply_style()
    fig = plt.figure(figsize=(17.8 / 2.54, 12.0 / 2.54))
    gs = gridspec.GridSpec(2, 2, figure=fig, left=0.13, right=0.98, bottom=0.08, top=0.93, hspace=0.62, wspace=0.42)

    # A: species with at least one recorded structure.
    axA = fig.add_subplot(gs[0, 0])
    groups = [
        ("Vascular plants", n["plant_pct"], n["plant_investigated"], n["plant_species"], GOOD),
        ("Fungi", n["fungi_pct"], n["fungi_inv"], n["fungi_species"], GOOD),
        ("Bacteria", n["bacteria_pct"], n["bacteria_inv"], n["bacteria_species"], GOOD),
        ("Animals", n["animals_pct"], n["animals_inv"], n["animals_species"], GOOD),
        ("Medicinal plants", n["medicinal_inv_pct"], n["medicinal"], n["medicinal_all"], WARN),
    ][::-1]
    yy = np.arange(len(groups))
    axA.barh(yy, [float(gr[1]) for gr in groups], height=0.6, color=[gr[4] for gr in groups])
    for yi, gr in zip(yy, groups, strict=True):
        axA.text(float(gr[1]) + 0.8, yi, f"{gr[1]}%  ({fmt(gr[2])} of {fmt(gr[3])})", va="center", fontsize=5.4, color=INK)
    axA.set_yticks(yy)
    axA.set_yticklabels([gr[0] for gr in groups], fontsize=6)
    axA.set_xlim(0, 60)
    axA.set_xlabel("Species with at least one recorded structure (%)", fontsize=6)
    clean(axA)
    panel(axA, "A", "Species with recorded chemistry", x=-0.36)

    # B: new structure-organism pairs by year of first report.
    axB = fig.add_subplot(gs[0, 1])
    by_year: dict[int, dict[str, int]] = defaultdict(dict)
    for r in read_tsv("data/processed/export_pairs_by_year_kingdom.tsv"):
        if int(r["year"]) >= 1950:
            by_year[int(r["year"])][r["kingdom_group"]] = int(r["new_pairs"])
    years = sorted(by_year)
    series = [np.array([by_year[yr].get(kg, 0) for yr in years], float) / 1000 for kg, _ in KINGDOM_ORDER]
    labels = ["plants", "fungi", "bacteria", "animals", "algae and other"]
    axB.stackplot(years, series, colors=[KINGDOM_COLORS[kg] for kg, _ in KINGDOM_ORDER], labels=labels, lw=0)
    axB.set_xlim(1950, 2026)
    axB.set_ylabel("New pairs per year (thousands)", fontsize=6)
    axB.set_xlabel("Year of first report", fontsize=6)
    axB.legend(loc="upper left", fontsize=5.0, frameon=False, handlelength=0.8)
    clean(axB, "y")
    panel(axB, "B", "New pairs by year of first report", x=-0.2)

    # C: share of Journal of Natural Products articles cited in the record.
    axC = fig.add_subplot(gs[1, 0])
    cr = {int(r["year"]): int(r["articles"]) for r in read_tsv("data/raw/crossref_jnp_articles_by_year.tsv") if r["year"].strip()}
    lt = {int(r["year"]): int(r["jnp_references"]) for r in read_tsv("data/processed/export_jnp_refs_by_year.tsv") if r["year"].strip()}
    yrs = [yr for yr in range(n["jnp_cov_first_year"], 2027) if cr.get(yr)]
    cov = [100 * lt.get(yr, 0) / cr[yr] for yr in yrs]
    axC.plot(yrs, cov, color=GOOD, lw=1.4, marker="o", ms=2.2)
    axC.fill_between(yrs, cov, color=GOOD, alpha=0.12, lw=0)
    axC.set_ylim(0, 100)
    axC.set_xlim(yrs[0] - 0.5, yrs[-1] + 0.5)
    axC.set_xticks(range(2006, 2027, 4))
    axC.set_ylabel("Articles cited in the record (%)", fontsize=6)
    axC.set_xlabel("Publication year", fontsize=6)
    axC.plot([2023, 2023, 2026, 2026], [6, 9, 9, 6], color=BAD, lw=0.7)
    axC.annotate(
        f"{n['jnp_cov_2326']}% in 2023–2026\n({n['jnp_refs_2326']} of {fmt(n['jnp_articles_2326'])})",
        xy=(2024.5, 9),
        xytext=(2016.2, 62),
        fontsize=5.6,
        color=BAD,
        arrowprops={"arrowstyle": "-", "color": BAD, "lw": 0.6},
    )
    clean(axC, "y")
    panel(axC, "C", "J. Nat. Prod. articles in the record", x=-0.36)

    # D: full structures recovered after publication, older literature vs the latest articles.
    axD = fig.add_subplot(gs[1, 1])
    keys = ("opsin", "cir", "chembl", "pubchem", "decimer")
    groups = [
        (read_tsv("data/raw/structure_recovery_sample_benchmark.tsv"), "all years, random", "#2F6DB5"),
        (read_tsv("data/raw/structure_recovery_benchmark.tsv"), "2023–2026", BAD),
    ]
    tools = [
        ("any", "any of the five"),
        ("pubchem", "PubChem, by name"),
        ("chembl", "ChEMBL, by name"),
        ("cir", "NCI resolver, by name"),
        ("opsin", "OPSIN, parsing names"),
        ("decimer", "DECIMER, from a drawing"),
    ][::-1]

    def share(rows: list[dict[str, str]], key: str) -> float:
        """Full-structure share; a failed query is left out per tool and counted as a miss for "any"."""
        if key == "any":
            return 100 * sum(any(r[f"{k}_exact"] == "1" for k in keys) for r in rows) / len(rows)
        ok = [r for r in rows if r.get(f"{key}_error", "0") == "0"]
        return 100 * sum(int(r[f"{key}_exact"]) for r in ok) / max(1, len(ok))

    yy = np.arange(len(tools))
    for yi, (key, _) in zip(yy, tools, strict=True):
        a_, b_ = share(groups[0][0], key), share(groups[1][0], key)
        axD.plot([min(a_, b_), max(a_, b_)], [yi, yi], color=SLATE_GRID, lw=3.2, solid_capstyle="round", zorder=1)
        for (rows, lab, col), v in zip(groups, (a_, b_), strict=True):
            axD.scatter([v], [yi], s=18, color=col, zorder=3, label=f"{lab} (n = {len(rows)})" if yi == 0 else None)
    axD.set_yticks(yy)
    axD.set_yticklabels([lbl for _, lbl in tools], fontsize=5.6)
    axD.set_xlim(0, 100)
    axD.set_ylim(-0.6, len(tools) - 0.1)
    axD.set_xlabel("Full structures recovered (%)", fontsize=6)
    axD.legend(loc="lower right", fontsize=5.0, frameon=False, handletextpad=0.3, title="JNP compounds", title_fontsize=5.0)
    clean(axD)
    panel(axD, "D", "Recovery after publication", x=-0.42)

    save_figure(fig, "figure4_missing")


# ---------------------------------------------------------------------------
# Figure S1: per-compound recovery matrix
# ---------------------------------------------------------------------------
def build_figure_s1() -> None:
    apply_style()
    rows = read_tsv("data/raw/structure_recovery_benchmark.tsv")
    arms = [("opsin", "OPSIN"), ("cir", "NCI\nresolver"), ("chembl", "ChEMBL"), ("pubchem", "PubChem"), ("decimer", "DECIMER")]
    mat = np.array([[2 if int(r[f"{a}_exact"]) else int(r[f"{a}_planar"]) for a, _ in arms] for r in rows])
    fig, ax = plt.subplots(figsize=(9.0 / 2.54, 12.5 / 2.54))
    ax.imshow(mat, aspect="auto", cmap=ListedColormap([NONE, WARN, GOOD]), vmin=0, vmax=2, interpolation="nearest")
    ax.set_xticks(range(len(arms)))
    ax.set_xticklabels([lbl for _, lbl in arms], fontsize=6)
    ax.xaxis.tick_top()
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r["name"] for r in rows], fontsize=6)
    ax.set_xticks(np.arange(-0.5, len(arms)), minor=True)
    ax.set_yticks(np.arange(-0.5, len(rows)), minor=True)
    ax.grid(which="minor", color="white", lw=1.0)
    ax.tick_params(which="both", length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.legend(
        handles=[
            Patch(color=NONE, label="not recovered"),
            Patch(color=WARN, label="skeleton only"),
            Patch(color=GOOD, label="full structure"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.5, -0.01),
        ncol=3,
        fontsize=5.6,
        frameon=False,
        handlelength=0.9,
    )
    save_figure(fig, "figureS1_recovery")


if __name__ == "__main__":
    build_figure2()
    build_figure3()
    build_figure4()
    build_figure_s1()
    build_figure_s2()
    _ = g  # gallery metrics are read by the manuscript, not by these figures
