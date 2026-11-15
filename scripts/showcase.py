#!/usr/bin/env python3
"""Build Figures 1 and 2 using strict 3-tier palette semantics and QLever-only RDF outputs."""

from __future__ import annotations

from collections import OrderedDict

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle

from metrics import fmt, g, n
from palette import (
    BORDER,
    CMAP_BATLOW_0_80,
    ETHNO_ZERO_SLATE,
    INK,
    KINGDOM_COLORS,
    KINGDOM_ORDER,
    ROOT,
    SLATE_BODY,
    SLATE_MUTE,
    SLATE_RING,
    SLATE_SUB,
    TINT_AMBER,
    TINT_GREEN,
    TINT_NAVY,
    TINT_RED,
    TOL_AMBER,
    TOL_BLUE,
    TOL_CRIMSON,
    TOL_GREY,
    TOL_INDIGO,
    TOL_NAVY,
    TOL_PURPLE,
    TOL_ROSE,
    TOL_TEAL,
    apply_style,
    draw_polar_branch,
    draw_rdkit_svg_on_axes,
    ethno_branch_color,
    microshade_hex,
    read_tsv,
    save_figure,
    tag_axis,
    unq,
)


def load_timings() -> dict[str, tuple[str, int, float]]:
    """Return latest recorded (endpoint, rows, time_s) for each gallery query."""
    out: dict[str, tuple[str, int, float]] = {}
    path = ROOT / "data" / "raw" / "_gallery_timing.tsv"
    if not path.exists():
        return out
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        q, _dt, ep, rows_s, time_s = parts[:5]
        out[q] = (ep, int(rows_s), float(time_s))
    return out


def load_similarity_stats() -> dict[str, tuple[int, float, float]]:
    """Return latest (hits, cutoff, time_s) for federated IDSM+QLever similarity searches."""
    res: dict[str, tuple[int, float, float]] = {}
    path = ROOT / "data" / "raw" / "_gallery_similarity.tsv"
    if not path.exists():
        return res
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 4:
            name, hits, cutoff, time_s = parts[:4]
            res[name] = (int(hits), float(cutoff), float(time_s))
    return res


def _short_bin_label(label: str) -> str:
    """Shorten long NPClassifier superclass/pathway labels neatly for compact legends."""
    repl = {
        "Shikimates and Phenylpropanoids": "Shikimates & Phenylprop.",
        "Amino acids and Peptides": "Peptides & Amino acids",
        "Polycyclic aromatic polyketides": "Polycyclic arom. PKs",
        "Aminosugars and aminoglycosides": "Aminosugars & glyco.",
        "Fatty Acids and Conjugates": "Fatty acids & conj.",
        "Shikimates and Phenylpropanoids (other)": "Shikimates (other)",
        "Amino acids and Peptides (other)": "Peptides (other)",
    }
    return repl.get(label, label)


def _draw_polar_tree_of_life(fig: plt.Figure, ax_tree: plt.Axes, ax_leg: plt.Axes) -> None:
    """Render Figure 1A: LOD Tree of Life (P171/P9157, Crameri batlow P366, microshades NPClassifier)."""
    rows = read_tsv("data/processed/tree_of_life_clades.tsv")
    rows.sort(key=lambda r: int(r["ord"]))

    npc_clade_rows = read_tsv("data/processed/tree_npclassifier_clades.tsv")
    npc_leg_rows = read_tsv("data/processed/tree_npclassifier_legend.tsv")
    npc_leg_rows.sort(key=lambda r: int(r["ord"]))

    clade_bins: dict[str, list[tuple[str, str, int, int]]] = {}
    clade_totals: dict[str, int] = {}
    for nr in npc_clade_rows:
        cid = nr["clade_id"]
        cnt = int(nr["compound_count"])
        clade_bins.setdefault(cid, []).append((nr["bin_label"], nr["palette_key"], int(nr["shade_idx"]), cnt))
        clade_totals[cid] = clade_totals.get(cid, 0) + cnt

    # Angular positions clockwise from North with an 18 deg gap and 1.6-slot kingdom breaks
    gap_deg = 18.0
    king_breaks = sum(1 for i in range(1, len(rows)) if rows[i]["kingdom_group"] != rows[i - 1]["kingdom_group"])
    king_gap_slots = 1.6
    total_slots = (len(rows) - 1) + king_breaks * king_gap_slots
    total_rad = np.radians(360.0 - gap_deg)
    dt = total_rad / max(1.0, total_slots)
    start_theta = np.radians(gap_deg / 2.0)

    slot = 0.0
    tip_thetas: list[float] = []
    for idx, r in enumerate(rows):
        if idx > 0 and r["kingdom_group"] != rows[idx - 1]["kingdom_group"]:
            slot += king_gap_slots
        tip_thetas.append(start_theta + slot * dt)
        slot += 1.0

    ax_tree.set_theta_zero_location("N")
    ax_tree.set_theta_direction(-1)
    r_root, r_king, r_sup, r_tip = 0.08, 0.30, 0.58, 0.87
    r_ring_base, r_ring_max = 0.92, 1.32
    r_king_arc = 1.37
    r_lbl = 1.42
    ax_tree.set_rlim(0.0, 2.02)
    ax_tree.set_rticks([])
    ax_tree.set_xticks([])
    ax_tree.spines["polar"].set_visible(False)

    # Subtle dotted radial hierarchy rings inside the North-open fan
    t_arc = np.linspace(tip_thetas[0] - 0.5 * dt, tip_thetas[-1] + 0.5 * dt, 300)
    for r_ring, alpha in [(r_king, 0.45), (r_sup, 0.55), (r_tip, 0.70), (r_ring_base, 0.55)]:
        ax_tree.plot(t_arc, np.full_like(t_arc, r_ring), color=SLATE_RING, lw=0.45, ls=":", alpha=alpha, zorder=1)

    tip_ethno = [float(r["ethno_pct"]) for r in rows]
    max_ethno = max(tip_ethno) if tip_ethno else 55.0

    # Group hierarchy (Kingdom -> Supergroup -> Tip indices)
    tree_data: OrderedDict[str, OrderedDict[str, list[int]]] = OrderedDict()
    for idx, r in enumerate(rows):
        tree_data.setdefault(r["kingdom_group"], OrderedDict()).setdefault(r["supergroup"], []).append(idx)

    king_nodes: list[tuple[float, float]] = []
    for _kg, sgroups in tree_data.items():
        kg_tips = [i for idxs in sgroups.values() for i in idxs]
        sup_nodes: list[tuple[float, float]] = []
        for _sg, idxs in sgroups.items():
            th_s = 0.5 * (tip_thetas[idxs[0]] + tip_thetas[idxs[-1]])
            weights_s = np.array([max(1, int(rows[i]["n_taxa"])) for i in idxs], dtype=float)
            val_s = float(np.average([tip_ethno[i] for i in idxs], weights=weights_s))
            sup_nodes.append((th_s, val_s))
            for i in idxs:
                draw_polar_branch(
                    ax_tree,
                    r_sup,
                    r_tip,
                    th_s,
                    tip_thetas[i],
                    ethno_branch_color(tip_ethno[i], max_ethno),
                    lw=0.72,
                    zorder=3,
                )
        th_k = 0.5 * (sup_nodes[0][0] + sup_nodes[-1][0])
        weights_k = np.array([max(1, int(rows[i]["n_taxa"])) for i in kg_tips], dtype=float)
        val_k = float(np.average([tip_ethno[i] for i in kg_tips], weights=weights_k))
        king_nodes.append((th_k, val_k))
        for th_s, val_s in sup_nodes:
            draw_polar_branch(ax_tree, r_king, r_sup, th_k, th_s, ethno_branch_color(val_s, max_ethno), lw=0.92, zorder=3)

    for th_k, val_k in king_nodes:
        draw_polar_branch(ax_tree, r_root, r_king, np.pi, th_k, ethno_branch_color(val_k, max_ethno), lw=1.15, zorder=3)

    # Tip circles sized by log10(n_taxa), plus diamonds for >=2x kingdom ethnobotanical enrichment
    max_ring_log1p = max([np.log1p(max(1, v)) for v in clade_totals.values()] + [1.0])
    for idx, r in enumerate(rows):
        th = tip_thetas[idx]
        n_tax = max(1, int(r["n_taxa"]))
        sz = 5.5 + 9.0 * np.log10(n_tax)
        col = ethno_branch_color(tip_ethno[idx], max_ethno)
        ax_tree.scatter([th], [r_tip], s=sz, color=col, edgecolor="white", linewidth=0.35, zorder=5)
        if r["ethno_enriched"] == "1":
            ax_tree.scatter(
                [th],
                [r_tip + 0.028],
                s=13,
                marker="D",
                color=TOL_AMBER,
                edgecolor=TOL_NAVY,
                linewidth=0.45,
                zorder=6,
            )

    # Outer 2-level NPClassifier microshades stacked bars (log1p total height, subdivided by bin)
    bar_w = 0.80 * dt
    ring_span = r_ring_max - r_ring_base
    for idx, r in enumerate(rows):
        cid = r["clade_id"]
        bins = clade_bins.get(cid, [])
        tot_c = max(1, clade_totals.get(cid, 0))
        bar_h = ring_span * (np.log1p(tot_c) / max_ring_log1p)
        bot = r_ring_base
        for _blbl, pal_key, sh_idx, cnt in bins:
            if cnt <= 0:
                continue
            dh = bar_h * (cnt / tot_c)
            ax_tree.bar(
                tip_thetas[idx],
                dh,
                width=bar_w,
                bottom=bot,
                color=microshade_hex(pal_key, sh_idx),
                edgecolor="none",
                align="center",
                zorder=4,
            )
            bot += dh

    # Reference circular scale guides in the NPClassifier log1p ring
    for c_ref, ref_lbl in [(100, "100"), (1000, "1k"), (10000, "10k")]:
        r_ref = r_ring_base + ring_span * (np.log1p(c_ref) / max_ring_log1p)
        ax_tree.plot(t_arc, np.full_like(t_arc, r_ref), color=SLATE_RING, lw=0.35, ls="--", alpha=0.55, zorder=2)
        ax_tree.text(0.0, r_ref, ref_lbl, ha="center", va="center", fontsize=3.5, color=SLATE_SUB, zorder=6)

    # Paul Tol kingdom outer boundary arcs + subtle curved kingdom labels inside ring 0.68..0.72? No, keep outside/arc clean
    for kg, _col in KINGDOM_ORDER:
        kg_key = "Algae & Protists" if kg.startswith("Algae") else kg
        idxs = [i for i, r in enumerate(rows) if r["kingdom_group"] == kg_key]
        if not idxs:
            continue
        ts = np.linspace(tip_thetas[idxs[0]] - 0.35 * dt, tip_thetas[idxs[-1]] + 0.35 * dt, max(6, len(idxs)))
        kcol = KINGDOM_COLORS[kg_key]
        ax_tree.plot(ts, np.full_like(ts, r_king_arc), color=kcol, lw=2.3, solid_capstyle="butt", zorder=5)

    # Radial clade labels (strictly outside kingdom arc, upright orientation)
    for idx, r in enumerate(rows):
        th = tip_thetas[idx]
        deg = float(np.degrees(th)) % 360.0
        rot = 90.0 - deg if deg <= 180.0 else 270.0 - deg
        ha = "left" if deg <= 180.0 else "right"
        is_enr = r["ethno_enriched"] == "1"
        lbl = f"{r['clade_label']}*" if is_enr else r["clade_label"]
        ax_tree.text(
            th,
            r_lbl,
            lbl,
            rotation=rot,
            rotation_mode="anchor",
            ha=ha,
            va="center",
            fontsize=4.25 if is_enr else 3.9,
            fontweight="bold" if is_enr else "normal",
            color=TOL_NAVY if is_enr else SLATE_BODY,
        )

    ax_tree.text(
        -0.02,
        1.03,
        "A",
        transform=ax_tree.transAxes,
        fontsize=9.4,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )
    ax_tree.text(
        0.035,
        1.03,
        f"Linked Open Tree of Life ({n['tree_clades']} clades · {n['tree_ott_linked']} OTT P9157 anchors)",
        transform=ax_tree.transAxes,
        fontsize=7.3,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )
    ax_tree.text(
        0.035,
        0.992,
        f"{fmt(n['tree_taxa'])} studied species ({n['tree_taxa_pct']}% LOTUS) · batlow: med./ethno. share · microshades: log1p NPClassifier",
        transform=ax_tree.transAxes,
        fontsize=4.95,
        color=SLATE_MUTE,
        va="top",
        ha="left",
    )

    # --- Legend block (ax_leg): Row 1 (Crameri batlow + Paul Tol Kingdoms + key), Rows 2-3 (7-pathway 2-level Microshades in 4x2 grid) ---
    ax_leg.set_xlim(0, 100)
    ax_leg.set_ylim(0, 100)
    ax_leg.axis("off")

    # Top-left: Crameri batlow continuous colorbar for medicinal/ethnobotanical taxon fraction
    ax_leg.text(
        0.5, 95.5, "Medicinal & ethno. use (wdt:P366, % studied spp.)", fontsize=4.65, fontweight="bold", color=INK, va="top", ha="left"
    )
    ax_leg.add_patch(Rectangle((0.5, 84.0), 3.6, 5.2, facecolor=ETHNO_ZERO_SLATE, edgecolor="none"))
    ax_leg.text(2.3, 81.5, "0%", fontsize=4.15, color=SLATE_MUTE, ha="center", va="top")
    ax_cb = ax_leg.inset_axes([0.052, 0.84, 0.34, 0.052])
    cb_arr = np.linspace(0.0, 1.0, 128)[None, :]
    ax_cb.imshow(cb_arr, cmap=CMAP_BATLOW_0_80, aspect="auto", vmin=0.0, vmax=1.0)
    ax_cb.set_xticks([])
    ax_cb.set_yticks([])
    for sp in ax_cb.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(0.35)
    for x_frac, t_lbl in [(0.052, ">0%"), (0.22, f"{max_ethno * 0.5:.0f}%"), (0.392, f"{max_ethno:.0f}%")]:
        ax_leg.text(x_frac * 100.0, 81.5, t_lbl, fontsize=4.15, color=SLATE_MUTE, ha="center", va="top")

    # Top-right: Tip size + enrichment diamond + Paul Tol kingdom arcs
    ax_leg.text(44.5, 95.5, "Taxa per clade & kingdom arcs (Paul Tol)", fontsize=4.8, fontweight="bold", color=INK, va="top", ha="left")
    for x_dot, tax_n, sz_dot in [(45.8, 10, 12), (51.0, 100, 20), (56.5, 1000, 30)]:
        ax_leg.scatter([x_dot], [86.8], s=sz_dot, color=CMAP_BATLOW_0_80(0.35), edgecolor="white", lw=0.35)
        ax_leg.text(x_dot, 81.2, str(tax_n), ha="center", va="top", fontsize=4.15, color=SLATE_MUTE)
    ax_leg.scatter([63.5], [86.8], s=18, marker="D", color=TOL_AMBER, edgecolor=TOL_NAVY, lw=0.45)
    ax_leg.text(
        65.4,
        86.8,
        f"* >=2x Plantae ({n['ethno_enriched_clades']})",
        fontsize=4.25,
        color=TOL_NAVY,
        fontweight="bold",
        va="center",
        ha="left",
    )

    k_items = [
        ("Plantae", 44.5, 72.0),
        ("Fungi", 56.5, 72.0),
        ("Bacteria/Arch.", 67.5, 72.0),
        ("Animalia", 83.0, 72.0),
        ("Algae", 93.0, 72.0),
    ]
    for k_lbl, kx, ky in k_items:
        k_key = "Algae & Protists" if k_lbl == "Algae" else ("Bacteria & Archaea" if k_lbl == "Bacteria/Arch." else k_lbl)
        ax_leg.add_patch(Rectangle((kx, ky - 1.4), 2.3, 2.8, facecolor=KINGDOM_COLORS[k_key], edgecolor="none"))
        ax_leg.text(kx + 2.9, ky, k_lbl, fontsize=4.35, color=INK, va="center", ha="left")

    # Divider line between top key and 4x2 NPClassifier Microshades cascade grid
    ax_leg.plot([0.5, 99.5], [66.2, 66.2], color=SLATE_RING, lw=0.45)
    ax_leg.text(
        0.5,
        64.5,
        "NPClassifier outer ring: 7 Pathways x Top 4 Superclasses + (other) + Unclassified (Microshades CVD-safe)",
        fontsize=4.65,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )

    # Group legend entries by pathway in exact global order
    pw_groups: OrderedDict[str, list[dict[str, str]]] = OrderedDict()
    uncl_row = None
    for lr in npc_leg_rows:
        if lr["pathway"] == "Unclassified":
            uncl_row = lr
        else:
            pw_groups.setdefault(lr["pathway"], []).append(lr)

    col_xs = [0.5, 25.6, 50.8, 76.0]
    row_ys = [55.0, 25.0]
    pw_list = list(pw_groups.items())
    for p_idx, (pw_name, items) in enumerate(pw_list):
        col_i = p_idx % 4
        row_i = p_idx // 4
        x0 = col_xs[col_i]
        y0 = row_ys[row_i]
        ax_leg.text(x0, y0, _short_bin_label(pw_name), fontsize=4.55, fontweight="bold", color=INK, va="top", ha="left")
        for s_i, it in enumerate(items[:5]):
            sy = y0 - 5.2 - s_i * 4.2
            hex_c = microshade_hex(it["palette_key"], int(it["shade_idx"]))
            ax_leg.add_patch(Rectangle((x0, sy - 2.4), 2.6, 2.9, facecolor=hex_c, edgecolor=BORDER, lw=0.2))
            ax_leg.text(x0 + 3.4, sy - 0.9, _short_bin_label(it["bin_label"]), fontsize=4.05, color=SLATE_BODY, va="center", ha="left")

    # 8th cell (row 1, col 3): Unclassified swatch + metadata summary
    if uncl_row is not None:
        ux, uy = col_xs[3], row_ys[1]
        ax_leg.text(ux, uy, "Unclassified & Summary", fontsize=4.55, fontweight="bold", color=INK, va="top", ha="left")
        ax_leg.add_patch(
            Rectangle(
                (ux, uy - 5.2 - 2.4),
                2.6,
                2.9,
                facecolor=microshade_hex(uncl_row["palette_key"], int(uncl_row["shade_idx"])),
                edgecolor=BORDER,
                lw=0.2,
            )
        )
        ax_leg.text(
            ux + 3.4,
            uy - 5.2 - 0.9,
            f"Unclassified ({fmt(uncl_row['compound_count'])})",
            fontsize=4.05,
            color=SLATE_BODY,
            va="center",
            ha="left",
        )
        ax_leg.text(
            ux,
            uy - 11.8,
            f"Classified: {fmt(n['npc_classified'])}/{fmt(n['npc_total'])}\n({n['npc_classified_pct']}%, primary pathway)",
            fontsize=4.05,
            color=SLATE_MUTE,
            va="top",
            ha="left",
            linespacing=1.18,
        )


def build_figure1() -> None:
    """Create Figure 1: LOD Tree of Life (A) + live QLever & Sachem vignettes (B-F)."""
    apply_style()
    fig = plt.figure(figsize=(18.4 / 2.54, 15.6 / 2.54))
    gs_outer = gridspec.GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.54, 1.0],
        wspace=0.14,
        left=0.02,
        right=0.985,
        top=0.96,
        bottom=0.03,
    )
    gs_left = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=gs_outer[0, 0], height_ratios=[3.65, 1.38], hspace=0.05)
    gs_right = gridspec.GridSpecFromSubplotSpec(5, 1, subplot_spec=gs_outer[0, 1], hspace=0.80)

    ax_tree = fig.add_subplot(gs_left[0, 0], projection="polar")
    ax_leg = fig.add_subplot(gs_left[1, 0])
    _draw_polar_tree_of_life(fig, ax_tree, ax_leg)

    timings = load_timings()
    sim_stats = load_similarity_stats()

    # Panel B: Federated QLever + IDSM Sachem Quillaja oleanane analogues
    axB = fig.add_subplot(gs_right[0, 0])
    rows_b = (ROOT / "data" / "raw" / "gallery_quillaja_similarity_by_taxon.tsv").read_text(encoding="utf-8").splitlines()[1:]
    parsed_b = []
    for ln in rows_b:
        if not ln.strip():
            continue
        p = ln.split("\t")
        name_b, cnt_b = unq(p[1]), int(p[2])
        if name_b == "Quillaja" or name_b.endswith(("aceae", "ales", "mycetes", "phyta", "opsida", "oideae", "inae", "ineae")):
            continue
        parsed_b.append((name_b, cnt_b))
    top_b = parsed_b[:7][::-1]
    y_b = np.arange(len(top_b))
    vals_b = [v for _, v in top_b]
    axB.barh(y_b, vals_b, height=0.62, color=TOL_TEAL, edgecolor="none")
    for idx, v in enumerate(vals_b):
        axB.text(v + 1.0, idx, str(v), va="center", ha="left", fontsize=4.6, color=INK, fontweight="bold")
    axB.set_yticks(y_b)
    axB.set_yticklabels([lbl for lbl, _ in top_b], fontsize=4.85, fontstyle="italic")
    axB.set_xlim(0, max(vals_b) * 1.48)
    axB.set_xlabel("Matching compounds per genus", fontsize=4.25, labelpad=1.0)
    axB.xaxis.grid(True, color="#E2E8F0", lw=0.4)
    axB.set_axisbelow(True)
    axB.tick_params(axis="x", labelsize=4.5)

    axB_mol = axB.inset_axes([0.59, 0.06, 0.42, 0.88], zorder=4)
    draw_rdkit_svg_on_axes(axB_mol, ROOT / "figures" / "structures" / "quillaic_acid.svg", lw_scale=0.30)
    axB.text(0.80, 0.01, "Quillaic acid", transform=axB.transAxes, ha="center", va="bottom", fontsize=4.2, color=SLATE_MUTE)
    q_hits, _q_cut, q_time = sim_stats.get("quillaja", (int(g["B_hits"]), 0.9, float(g["B_time"])))
    tag_axis(
        axB,
        "B",
        "Federated triterpenoid analogues",
        f"{q_hits} Sachem hits >=0.90 (Quillaja) in {q_time:.1f} s QLever",
        x_tag=-0.30,
        y_title=1.30,
        y_sub=1.11,
    )

    # Panel C: Piperine cross-kingdom amides (Paul Tol categoricals)
    axC = fig.add_subplot(gs_right[1, 0])
    rows_c = (ROOT / "data" / "raw" / "gallery_piperine_similarity_by_taxon.tsv").read_text(encoding="utf-8").splitlines()[1:]
    parsed_c = []
    for ln in rows_c:
        if not ln.strip():
            continue
        p = ln.split("\t")
        name_c, cnt_c = unq(p[1]), int(p[2])
        if name_c in ("Pleosporales", "Pleosporaceae"):
            kind = "fungi"
        elif name_c.endswith(("aceae", "ales", "ineae")):
            kind = "higher_plant"
        else:
            kind = "genus_plant"
        parsed_c.append((name_c, cnt_c, kind))
    parsed_c = parsed_c[::-1]
    kind_col = {"genus_plant": TOL_NAVY, "higher_plant": TOL_TEAL, "fungi": TOL_AMBER}
    y_c = np.arange(len(parsed_c))
    vals_c = [v for _, v, _ in parsed_c]
    cols_c = [kind_col[k] for _, _, k in parsed_c]
    axC.hlines(y_c, 1.0, vals_c, color=cols_c, lw=1.15, zorder=2)
    axC.scatter(vals_c, y_c, color=cols_c, s=16, edgecolor="white", linewidth=0.35, zorder=3)
    for idx, (_nm, v, k) in enumerate(parsed_c):
        tag_txt = "  [fungus]" if k == "fungi" else ("  [family]" if k == "higher_plant" else "")
        axC.text(
            max(1.05, float(v)) * 1.15,
            idx,
            f"{v}{tag_txt}",
            va="center",
            ha="left",
            fontsize=4.5,
            color=TOL_AMBER if k == "fungi" else INK,
            fontweight="bold" if k == "fungi" else "normal",
        )
    axC.set_yticks(y_c)
    axC.set_yticklabels([nm for nm, _, _ in parsed_c], fontsize=4.65, fontstyle="italic")
    axC.set_xscale("log")
    axC.set_xlim(0.85, max(vals_c) * 4.4)
    axC.set_xticks([1, 3, 10, 30, 100])
    axC.set_xticklabels(["1", "3", "10", "30", "100"], fontsize=4.5)
    axC.set_xlabel("Matching compounds (log10 scale)", fontsize=4.25, labelpad=1.0)
    axC.xaxis.grid(True, color="#E2E8F0", lw=0.4)
    axC.set_axisbelow(True)
    axC.tick_params(axis="x", labelsize=4.5)

    axC_mol = axC.inset_axes([0.62, 0.24, 0.36, 0.62], zorder=4)
    draw_rdkit_svg_on_axes(axC_mol, ROOT / "figures" / "structures" / "piperine.svg", lw_scale=0.30)
    axC.text(0.80, 0.16, "Piperine (>=0.85)", transform=axC.transAxes, ha="center", va="bottom", fontsize=4.2, color=SLATE_MUTE)
    axC.legend(
        handles=[
            Patch(facecolor=TOL_NAVY, label="Plant genus"),
            Patch(facecolor=TOL_TEAL, label="Plant family"),
            Patch(facecolor=TOL_AMBER, label="Fungus"),
        ],
        loc="lower right",
        bbox_to_anchor=(1.02, -0.04),
        ncol=3,
        frameon=False,
        fontsize=3.9,
        handlelength=0.8,
        handletextpad=0.25,
        columnspacing=0.45,
    )
    p_hits, _p_cut, p_time = sim_stats.get("piperine", (int(g["D_hits"]), 0.85, float(g["D_time"])))
    tag_axis(
        axC,
        "C",
        "Cross-kingdom amide analogues",
        f"{p_hits} piperine-like cpds in {p_time:.1f} s QLever (Piper vs Pleosporales)",
        x_tag=-0.30,
        y_title=1.30,
        y_sub=1.11,
    )

    # Panel D: Unified QLever scholarly+bioactivity query on Actinomycetes (native QLever, 0 SERVICE splits)
    axD = fig.add_subplot(gs_right[2, 0])
    bio_rows = (ROOT / "data" / "raw" / "gallery_wd_nps_bioactivity_scholarly_subgraph.tsv").read_text(encoding="utf-8").splitlines()[1:]
    bio_cpds: dict[str, set[str]] = {}
    for ln in bio_rows:
        if not ln.strip():
            continue
        p = ln.split("\t")
        if len(p) < 5:
            continue
        role = unq(p[4]).lower()
        if role:
            bio_cpds.setdefault(role, set()).add(p[2])
    top_roles = sorted(((k, len(v)) for k, v in bio_cpds.items()), key=lambda x: (-x[1], x[0]))[:6][::-1]
    role_short = {
        "protein synthesis inhibitor": "protein synth. inhib.",
        "who essential medicines": "WHO essential med.",
        "antineoplastic antibiotics": "antineoplastic antib.",
        "antimicrobial agent": "antimicrobial",
    }
    y_d = np.arange(len(top_roles))
    vals_d = [v for _, v in top_roles]
    axD.barh(y_d, vals_d, height=0.62, color=TOL_INDIGO, edgecolor="none")
    for idx, v in enumerate(vals_d):
        axD.text(v + 3.0, idx, str(v), va="center", ha="left", fontsize=4.6, color=INK, fontweight="bold")
    axD.set_yticks(y_d)
    axD.set_yticklabels([role_short.get(r_lbl, r_lbl[:22]) for r_lbl, _ in top_roles], fontsize=4.6)
    axD.set_xlim(0, max(vals_d) * 1.25)
    axD.set_xlabel("Distinct bioactive Actinomycetota metabolites", fontsize=4.25, labelpad=1.0)
    axD.xaxis.grid(True, color="#E2E8F0", lw=0.4)
    axD.set_axisbelow(True)
    axD.tick_params(axis="x", labelsize=4.5)
    tag_axis(
        axD,
        "D",
        "Unified scholarly + bioactivity RDF",
        f"Actinomycetes (2014-19): {g['C_cpd']} cpds, {g['C_taxa']} taxa, {g['C_refs']} papers in {g['C_time']} s",
        x_tag=-0.30,
        y_title=1.30,
        y_sub=1.11,
    )

    # Panel E: Stereochemical revision preserving deprecated + normal ranks (Hyperelodione D)
    axE = fig.add_subplot(gs_right[3, 0])
    axE.set_xlim(0, 10)
    axE.set_ylim(0, 10)
    axE.axis("off")

    axE.plot([0.1, 4.75], [9.65, 9.65], color=TOL_CRIMSON, lw=1.4, solid_capstyle="butt")
    axE.plot([5.25, 9.9], [9.65, 9.65], color=TOL_TEAL, lw=1.4, solid_capstyle="butt")
    axE.text(2.42, 9.25, "Deprecated rank (2020)", ha="center", va="top", fontsize=4.7, fontweight="bold", color=TOL_CRIMSON)
    axE.text(2.42, 8.30, "pq:P2241: structural reassignment", ha="center", va="top", fontsize=3.45, fontstyle="italic", color=TOL_CRIMSON)
    axE.text(7.58, 9.25, "Normal rank (2022)", ha="center", va="top", fontsize=4.7, fontweight="bold", color=TOL_TEAL)
    axE.text(7.58, 8.30, "C-2 & dihydropyran revised", ha="center", va="top", fontsize=3.45, fontstyle="italic", color=TOL_TEAL)

    ax_dep = axE.inset_axes([0.02, 0.18, 0.43, 0.56], zorder=3)
    draw_rdkit_svg_on_axes(ax_dep, ROOT / "figures" / "structures" / "hyperelodione_d_deprecated.svg", lw_scale=0.30)
    ax_norm = axE.inset_axes([0.55, 0.18, 0.43, 0.56], zorder=3)
    draw_rdkit_svg_on_axes(ax_norm, ROOT / "figures" / "structures" / "hyperelodione_d_normal.svg", lw_scale=0.30)

    axE.plot([5.0, 5.0], [1.8, 9.2], color=SLATE_RING, lw=0.7, ls="--", zorder=1)
    axE.text(2.42, 1.75, "GBKDFEWPGPDDBU-\nHPEFMPOCSA-N", ha="center", va="top", fontsize=3.7, family="monospace", color=TOL_CRIMSON)
    axE.text(7.58, 1.75, "BYCBKRGQDGTNSG-\nGEAJLEHFSA-N", ha="center", va="top", fontsize=3.7, family="monospace", color=TOL_TEAL)
    tag_axis(
        axE,
        "E",
        "Provenance-preserving structural revision",
        f"Hyperelodione D (Q116482353) via p:P2017 in {timings.get('hyperelodione_d', ('', 0, 0.2))[2]:.2f} s QLever",
        x_tag=-0.30,
        y_title=1.30,
        y_sub=1.11,
    )

    # Panel F: 100% QLever latency profile across all 12 gallery queries (ZERO WDQS, ZERO timeouts)
    axF = fig.add_subplot(gs_right[4, 0])
    f_specs = [
        ("piperine_seed", "Piperine seed", False),
        ("rosemary_both_names", "Rosemary sync", False),
        ("hyperelodione_d", "Hyperelodione D", False),
        ("quillaja_seeds", "Quillaja seeds", False),
        ("piperine_similarity_hits", "Piperine Sachem hits", True),
        ("piperine_similarity_by_taxon", "Piperine Sachem taxa", True),
        ("quillaja_similarity_hits", "Quillaja Sachem hits", True),
        ("quillaja_similarity_by_taxon", "Quillaja Sachem taxa", True),
        ("compound_classes", "184k compound classes", False),
        ("taxon_lineages", "1.0M taxon lineages", False),
        ("wd_nps_bioactivity_scholarly_subgraph", "Actinomycete bioact.", False),
        ("taxon_classes", "39k taxon classes", False),
    ]
    # Sort by measured execution time descending so shortest sit near top or vice-versa (longest at bottom)
    f_items = [(lbl, timings[k][2], is_fed) for k, lbl, is_fed in f_specs if k in timings]
    f_items.sort(key=lambda x: x[1], reverse=True)
    y_f = np.arange(len(f_items))
    times_f = [t for _, t, _ in f_items]
    cols_f = [TOL_TEAL if fed else TOL_NAVY for _, _, fed in f_items]

    axF.axvline(1.0, color=SLATE_RING, lw=0.65, ls="--", zorder=1)
    for idx, (_lbl, t_val, _fed) in enumerate(f_items):
        axF.plot([0.08, t_val], [idx, idx], color=SLATE_RING, lw=0.75, zorder=2)
    axF.scatter(times_f, y_f, c=cols_f, s=16, edgecolor="white", lw=0.35, zorder=3)
    for idx, (_lbl, t_val, is_fed) in enumerate(f_items):
        axF.text(
            t_val * 1.18,
            idx,
            f"{t_val:.2f} s",
            va="center",
            ha="left",
            fontsize=4.05,
            color=TOL_TEAL if is_fed else TOL_NAVY,
            fontweight="bold",
        )

    axF.set_yticks(y_f)
    axF.set_yticklabels([lbl for lbl, _, _ in f_items], fontsize=4.25)
    axF.set_xscale("log")
    axF.set_xlim(0.08, 30.0)
    axF.set_xticks([0.1, 1.0, 10.0])
    axF.set_xticklabels(["0.1 s", "1 s", "10 s"], fontsize=4.6)
    axF.set_xlabel("Live QLever latency (log10 s, 0 timeouts)", fontsize=4.8)
    axF.xaxis.grid(True, color="#E2E8F0", lw=0.4)
    axF.set_axisbelow(True)
    axF.legend(
        handles=[
            Line2D([0], [0], marker="o", color="none", markerfacecolor=TOL_NAVY, markersize=4.2, label="Native QLever"),
            Line2D([0], [0], marker="o", color="none", markerfacecolor=TOL_TEAL, markersize=4.2, label="QLever+Sachem"),
        ],
        loc="upper right",
        bbox_to_anchor=(1.00, 1.02),
        ncol=1,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        fontsize=4.0,
        handletextpad=0.2,
    )
    tag_axis(
        axF,
        "F",
        "100% QLever execution (zero WDQS)",
        f"{n['qlever_gallery_queries']} queries in {g['F_min_time']}-{n['qlever_max_s']} s (median {n['qlever_median_s']} s)",
        x_tag=-0.30,
        y_title=1.24,
        y_sub=1.08,
    )

    save_figure(fig, "figure1_gallery")


def build_figure2() -> None:
    """Create Figure 2: Four subtle missing RDF links reconnecting natural products knowledge."""
    apply_style()
    fig = plt.figure(figsize=(18.4 / 2.54, 14.2 / 2.54))
    gs = gridspec.GridSpec(
        2,
        2,
        figure=fig,
        hspace=0.50,
        wspace=0.40,
        left=0.09,
        right=0.985,
        top=0.93,
        bottom=0.07,
    )

    # ------------------------------------------------------------------
    # Panel A: Cross-kingdom biosynthetic convergence & endophytes (19, 19b)
    # ------------------------------------------------------------------
    axA = fig.add_subplot(gs[0, 0])
    ex_rows = read_tsv("data/raw/19b_cross_kingdom_exemplars.tsv")
    counts_by_ex: dict[str, dict[str, int]] = {}
    for r in ex_rows:
        cname = unq(r["?compoundLabel"]).capitalize()
        kg = unq(r["?kingdom"])
        cnt = int(r["?taxa"])
        counts_by_ex.setdefault(cname, {})[kg] = cnt

    exemplar_order = ["Emodin", "Resveratrol", "Hypericin", "Paclitaxel", "Camptothecin", "Ergometrine"][::-1]
    kg_seq = [("Plants", TOL_TEAL), ("Fungi", TOL_AMBER), ("Bacteria", TOL_NAVY), ("Animals", TOL_ROSE)]

    y_a = np.arange(len(exemplar_order))
    lefts = np.zeros(len(exemplar_order), dtype=float)
    for kg, col in kg_seq:
        vals = np.array([counts_by_ex.get(name, {}).get(kg, 0) for name in exemplar_order], dtype=float)
        axA.barh(y_a, vals, left=lefts, height=0.58, color=col, label=kg, edgecolor="none")
        lefts += vals

    notes_a = {
        "Camptothecin": f"P {n['xk_camptothecin_plants']} · F {n['xk_camptothecin_fungi']}",
        "Ergometrine": f"P {n['xk_ergometrine_plants']} · F {n['xk_ergometrine_fungi']}",
        "Paclitaxel": f"P {n['xk_paclitaxel_plants']} · F {n['xk_paclitaxel_fungi']} · A {n['xk_paclitaxel_animals']}",
        "Hypericin": f"P {n['xk_hypericin_plants']} · F {n['xk_hypericin_fungi']}",
        "Resveratrol": f"P {n['xk_resveratrol_plants']} · F {n['xk_resveratrol_fungi']} · B {n['xk_resveratrol_bacteria']}",
        "Emodin": f"P {n['xk_emodin_plants']} · F {n['xk_emodin_fungi']} · A {n['xk_emodin_animals']}",
    }
    for idx, nm in enumerate(exemplar_order):
        tot = int(lefts[idx])
        axA.text(tot + 3.0, idx, notes_a[nm], va="center", ha="left", fontsize=4.55, color=INK)

    axA.set_yticks(y_a)
    axA.set_yticklabels(exemplar_order, fontsize=5.3, fontweight="bold")
    axA.set_xlim(0, 295)
    axA.set_ylim(-0.55, 6.2)
    axA.set_xlabel("Producer taxa via referenced P703 (exact 27-char InChIKey)", fontsize=5.2)
    axA.xaxis.grid(True, color="#E2E8F0", lw=0.45)
    axA.set_axisbelow(True)

    # Top strip showing macro shared totals + camptothecin/ergometrine vector insets
    axA.text(
        0.02,
        5.55,
        f"Shared full InChIKeys: Plant-Fungi {fmt(n['xk_plant_fungi'])} · Plant-Bact. {fmt(n['xk_plant_bacteria'])} · Fungi-Bact. {fmt(n['xk_fungi_bacteria'])}",
        fontsize=4.45,
        fontweight="bold",
        color=TOL_NAVY,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=TINT_NAVY, edgecolor=BORDER, lw=0.45),
        va="center",
        ha="left",
    )
    axA_c = axA.inset_axes([0.52, 0.06, 0.23, 0.36], zorder=4)
    draw_rdkit_svg_on_axes(axA_c, ROOT / "figures" / "structures" / "camptothecin.svg", lw_scale=0.25)
    axA.text(0.635, 0.04, "Camptothecin", transform=axA.transAxes, ha="center", va="bottom", fontsize=4.0, color=SLATE_MUTE)
    axA_e = axA.inset_axes([0.76, 0.06, 0.23, 0.36], zorder=4)
    draw_rdkit_svg_on_axes(axA_e, ROOT / "figures" / "structures" / "ergometrine.svg", lw_scale=0.25)
    axA.text(0.875, 0.04, "Ergometrine", transform=axA.transAxes, ha="center", va="bottom", fontsize=4.0, color=SLATE_MUTE)

    axA.legend(
        loc="upper right",
        bbox_to_anchor=(1.01, 0.78),
        ncol=2,
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        fontsize=4.4,
        handlelength=0.9,
        handletextpad=0.3,
        columnspacing=0.6,
    )
    tag_axis(
        axA,
        "A",
        "Cross-kingdom convergence & endophytes",
        "Joining wdt:P235 across kingdoms reveals shared biosynthesis & symbionts",
        x_tag=-0.24,
        y_title=1.18,
        y_sub=1.06,
    )

    # ------------------------------------------------------------------
    # Panel B: One RDF hop from producer taxa to clinical medicines (20, 20b)
    # ------------------------------------------------------------------
    axB = fig.add_subplot(gs[0, 1])
    kg_b = [
        ("Tracheophyta\n(Vasc. plants)", "Tracheophyta", n["clin_plants_drugs"], 1090, TOL_TEAL),
        ("Fungi", "Fungi", n["clin_fungi_drugs"], 202, TOL_AMBER),
        ("Bacteria", "Bacteria", n["clin_bacteria_drugs"], 130, TOL_NAVY),
        ("Animalia", "Animalia", n["clin_animals_drugs"], 29, TOL_ROSE),
    ][::-1]
    clin_kg_rows = read_tsv("data/raw/20b_clinical_drugs_by_kingdom.tsv")
    taxa_by_kg = {unq(r["?kingdom"]): int(r["?taxa"]) for r in clin_kg_rows}

    y_b = np.arange(len(kg_b))
    vals_b = [int(x[2]) for x in kg_b]
    cols_b = [x[4] for x in kg_b]
    axB.barh(y_b, vals_b, height=0.54, color=cols_b, edgecolor="none")
    for idx, (_lbl, k_key, val, _fallback, _col) in enumerate(kg_b):
        nt = taxa_by_kg.get(k_key, _fallback)
        axB.text(
            val + 2.5, idx, f"{val} drugs · {fmt(nt)} producer taxa", va="center", ha="left", fontsize=4.8, color=INK, fontweight="bold"
        )

    axB.set_yticks(y_b)
    axB.set_yticklabels([x[0] for x in kg_b], fontsize=5.1, fontweight="bold")
    axB.set_xlim(0, 235)
    axB.set_ylim(-0.55, 4.75)
    axB.set_xlabel("Distinct non-human clinical drugs linked in Wikidata", fontsize=5.2)
    axB.xaxis.grid(True, color="#E2E8F0", lw=0.45)
    axB.set_axisbelow(True)

    # Top RDF bridge schematic pill row (Taxon <--P703-- Compound --P10245/P2868--> Clinical Drug)
    axB.add_patch(
        FancyBboxPatch((2, 3.62), 64, 0.92, boxstyle="round,pad=0.0,rounding_size=0.14", facecolor=TINT_GREEN, edgecolor=TOL_TEAL, lw=0.6)
    )
    axB.text(
        34,
        4.08,
        f"Producer Taxa\n{fmt(n['clin_medline_taxa'])} Medline / {fmt(n['clin_who_taxa'])} WHO",
        ha="center",
        va="center",
        fontsize=3.95,
        fontweight="bold",
        color=INK,
        linespacing=1.15,
    )
    axB.add_patch(
        FancyBboxPatch((83, 3.62), 62, 0.92, boxstyle="round,pad=0.0,rounding_size=0.14", facecolor=TINT_NAVY, edgecolor=TOL_NAVY, lw=0.6)
    )
    axB.text(
        114, 4.08, "Molecule\nwdt:P235 (InChIKey)", ha="center", va="center", fontsize=4.4, fontweight="bold", color=INK, linespacing=1.15
    )
    axB.add_patch(
        FancyBboxPatch(
            (162, 3.62), 69, 0.92, boxstyle="round,pad=0.0,rounding_size=0.14", facecolor=TINT_AMBER, edgecolor=TOL_AMBER, lw=0.6
        )
    )
    axB.text(
        196.5,
        4.08,
        f"MedlinePlus: {n['clin_medline_drugs']}\nWHO Essential: {n['clin_who_drugs']}",
        ha="center",
        va="center",
        fontsize=4.35,
        fontweight="bold",
        color=INK,
        linespacing=1.15,
    )
    axB.annotate(
        "", xy=(66, 4.08), xytext=(83, 4.08), arrowprops=dict(arrowstyle="-|>,head_length=0.25,head_width=0.14", color=TOL_TEAL, lw=0.85)
    )
    axB.text(74.5, 4.30, "P703", ha="center", va="bottom", fontsize=4.0, fontweight="bold", color=TOL_TEAL)
    axB.annotate(
        "", xy=(162, 4.08), xytext=(145, 4.08), arrowprops=dict(arrowstyle="-|>,head_length=0.25,head_width=0.14", color=TOL_NAVY, lw=0.85)
    )
    axB.text(153.5, 4.30, "P10245\nP2868", ha="center", va="bottom", fontsize=3.7, fontweight="bold", color=TOL_NAVY, linespacing=1.0)

    tag_axis(
        axB,
        "B",
        "One RDF hop to clinical pharmacology",
        f"Molecule -> P703 -> Taxon & P10245 / WHO Q35456 link {n['clin_medline_drugs']} clinical & {n['clin_who_drugs']} WHO drugs",
        x_tag=-0.24,
        y_title=1.18,
        y_sub=1.06,
    )

    # ------------------------------------------------------------------
    # Panel C: Nomenclatural bridges reconnect split chemistry (15b, 13)
    # ------------------------------------------------------------------
    axC = fig.add_subplot(gs[1, 0])
    ex15b = read_tsv("data/raw/15b_nomenclature_examples.tsv")
    rows13 = read_tsv("data/raw/13_top_basionym_splits.tsv")
    # Build paired bars: 4 species-level exemplars from 15b + 3 high-impact two-sided splits from 13
    items_c: list[tuple[str, int, int, int, str]] = []
    label_15b = {
        "1_edelweiss": ("Leontopodium nivale\n/ L. alpinum", "synonym P1420"),
        "2_magnolia": ("Houpoea officinalis\n/ Magnolia officinalis", "basionym P566"),
        "3_dinoflagellate": ("Alexandrium tamarense\n/ Gonyaulax tamarensis", "protonym P1403"),
        "4_rosemary": ("Salvia rosmarinus\n/ Rosmarinus officinalis", "nomen novum P694"),
    }
    for r in ex15b:
        ek = unq(r["?example"])
        if ek in label_15b:
            qc, lc, uc = int(r["?queried_compounds"]), int(r["?linked_compounds"]), int(r["?unified_compounds"])
            if ek == "3_dinoflagellate":
                qc, lc = lc, qc
            sh = max(0, qc + lc - uc)
            only_acc = max(0, qc - sh)
            only_old = max(0, lc - sh)
            lbl, br = label_15b[ek]
            items_c.append((lbl, only_acc, sh, only_old, br))
    # Add 3 high-impact pairs from 13_top_basionym_splits.tsv
    wanted_13 = {"Feijoa sellowiana", "Oreocome striata", "Prunus amygdalus"}
    for r in rows13:
        t_n = unq(r["?t_name"])
        if t_n in wanted_13:
            o_n = unq(r["?o_name"])
            items_c.append((f"{t_n}\n/ {o_n}", int(r["?only_t"]), int(r["?shared"]), int(r["?only_o"]), "P566/P1420"))

    items_c.sort(key=lambda x: x[1] + x[2] + x[3])
    y_c = np.arange(len(items_c))
    acc_v = np.array([x[1] for x in items_c], dtype=float)
    shr_v = np.array([x[2] for x in items_c], dtype=float)
    old_v = np.array([x[3] for x in items_c], dtype=float)

    axC.barh(y_c, acc_v, height=0.60, color=TOL_CRIMSON, label="Accepted name only")
    axC.barh(y_c, shr_v, left=acc_v, height=0.60, color=TOL_TEAL, label="Under both names")
    axC.barh(y_c, old_v, left=acc_v + shr_v, height=0.60, color=TOL_NAVY, label="Recovered via link")
    for idx, (_lbl, a, sh, o, br) in enumerate(items_c):
        tot = int(a + sh + o)
        axC.text(tot + 4.0, idx, f"{tot} ({br})", va="center", ha="left", fontsize=4.45, color=INK)

    axC.set_yticks(y_c)
    axC.set_yticklabels([x[0] for x in items_c], fontsize=4.35, linespacing=1.0)
    axC.set_xlim(0, max(acc_v + shr_v + old_v) * 1.38)
    axC.set_xlabel("Distinct compounds per taxon pair", fontsize=5.2)
    axC.xaxis.grid(True, color="#E2E8F0", lw=0.45)
    axC.set_axisbelow(True)
    axC.legend(loc="lower right", frameon=True, facecolor="white", edgecolor=BORDER, fontsize=4.25, handlelength=0.9)
    tag_axis(
        axC,
        "C",
        "Four taxonomic switches reunify literature",
        f"P1420 ({fmt(n['sw_syn_occ'])}) & P566 ({fmt(n['sw_bas_occ'])}) bridge missed occurrences",
        x_tag=-0.24,
        y_title=1.18,
        y_sub=1.06,
    )

    # ------------------------------------------------------------------
    # Panel D: Self-auditing provenance - Deprecations (top) + decoupled 5-FU card (bottom)
    # ------------------------------------------------------------------
    gs_d = gridspec.GridSpecFromSubplotSpec(2, 1, subplot_spec=gs[1, 1], height_ratios=[1.32, 0.88], hspace=0.58)
    axD = fig.add_subplot(gs_d[0, 0])
    dep_rows = read_tsv("data/raw/21_provenance_deprecations.tsv")
    dep_items: list[tuple[str, int, str]] = []
    dep_col_map = {
        "retracted scholarly article": TOL_CRIMSON,
        "misreading of source": TOL_AMBER,
        "conflation": TOL_PURPLE,
        "wrong reconciliation of a text string": TOL_BLUE,
    }
    other_cnt = 0
    for r in dep_rows:
        lbl = unq(r["?reasonLabel"]) or "other"
        st = int(r["?statements"])
        if lbl in dep_col_map:
            nice = (
                lbl.replace("retracted scholarly article", "Retracted paper")
                .replace("misreading of source", "Source misread")
                .replace("conflation", "Entity conflation")
                .replace("wrong reconciliation of a text string", "Bad string match")
            )
            dep_items.append((nice, st, dep_col_map[lbl]))
        else:
            other_cnt += st
    if other_cnt:
        dep_items.append(("Unconfirmed / other", other_cnt, TOL_GREY))
    dep_items = dep_items[::-1]

    ys_dep = np.arange(len(dep_items))
    for y_pos, (dlbl, dcnt, dcol) in zip(ys_dep, dep_items, strict=True):
        axD.barh([y_pos], [dcnt], height=0.58, color=dcol, edgecolor="none")
        axD.text(dcnt + 0.45, y_pos, f"{dcnt}", va="center", ha="left", fontsize=4.5, fontweight="bold", color=INK)
        axD.text(-0.5, y_pos, dlbl, va="center", ha="right", fontsize=4.5, color=INK)

    axD.text(
        0.2,
        len(dep_items) - 0.08,
        f"Deprecated P703 (n={n['dep_p703_stmts']}) + {n['uncaught_retracted_stmts']} uncaught retracted links (Q45182324)",
        fontsize=4.2,
        fontweight="bold",
        color=TOL_CRIMSON,
        ha="left",
        va="bottom",
    )
    axD.set_xlim(0, 26)
    axD.set_ylim(-0.55, len(dep_items) + 0.45)
    axD.set_yticks([])
    axD.spines["left"].set_visible(False)
    axD.set_xlabel("Deprecated P703 statements (pq:P2241)", fontsize=4.9, labelpad=1.5)
    axD.set_xticks([0, 5, 10, 15, 20, 25])
    axD.xaxis.grid(True, color="#E2E8F0", lw=0.45)
    axD.set_axisbelow(True)
    axD.tick_params(axis="x", labelsize=4.65)
    tag_axis(
        axD,
        "D",
        "Self-auditing provenance & positive controls",
        "pr:P248 & pq:P2241 expose retractions and text-scraped IC50 controls",
        x_tag=-0.24,
        y_title=1.40,
        y_sub=1.18,
    )

    # Decoupled bottom schematic card: 5-Fluorouracil (wd:Q238512) positive-control audit
    axD_fu = fig.add_subplot(gs_d[1, 0])
    axD_fu.set_xlim(0, 10)
    axD_fu.set_ylim(0, 4)
    axD_fu.axis("off")
    axD_fu.add_patch(
        FancyBboxPatch(
            (0.05, 0.12),
            9.90,
            3.76,
            boxstyle="round,pad=0.0,rounding_size=0.22",
            facecolor=TINT_RED,
            edgecolor=TOL_CRIMSON,
            lw=0.60,
            zorder=1,
        )
    )
    axD_mol = axD_fu.inset_axes([0.02, 0.14, 0.22, 0.72], zorder=3)
    draw_rdkit_svg_on_axes(axD_mol, ROOT / "figures" / "structures" / "fluorouracil.svg", lw_scale=0.26)
    axD_fu.text(
        2.65,
        3.20,
        f"5-Fluorouracil (wd:Q238512 · {n['fu_total_stmts']} stmts / {n['fu_distinct_taxa']} taxa)",
        fontsize=4.55,
        fontweight="bold",
        color=INK,
        va="center",
        ha="left",
    )
    axD_fu.text(
        2.65,
        2.25,
        "Reported marine sponge: Phakellia fusca (1 paper)",
        fontsize=4.25,
        fontweight="bold",
        color=TOL_TEAL,
        va="center",
        ha="left",
    )
    axD_fu.text(
        2.65,
        1.15,
        f"{n['fu_spurious_taxa']} plant, fungal & Streptomyces taxa across {n['fu_spurious_refs']} papers\nscraped from IC50 controls (4 synonym pairs share DOIs)",
        fontsize=3.95,
        color=TOL_CRIMSON,
        va="center",
        ha="left",
        linespacing=1.18,
    )

    save_figure(fig, "figure2_links")


if __name__ == "__main__":
    build_figure1()
    build_figure2()
