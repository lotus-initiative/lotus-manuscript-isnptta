#!/usr/bin/env python3
"""Build Figures 3 to 6 for the main manuscript (Paul Tol categorical, Crameri sequential)."""

from __future__ import annotations

from collections import defaultdict

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Patch

from metrics import fmt, g, n, s
from palette import (
    BORDER,
    CMAP_RECOVERY_3,
    INK,
    KINGDOM_COLORS,
    KINGDOM_ORDER,
    ROOT,
    SLATE_BG,
    SLATE_MUTE,
    SLATE_RING,
    TINT_GREEN,
    TINT_NAVY,
    TINT_OCHER,
    TINT_RED,
    TOL_AMBER,
    TOL_BLUE,
    TOL_CRIMSON,
    TOL_NAVY,
    TOL_ROSE,
    TOL_TEAL,
    apply_style,
    draw_rdkit_svg_on_axes,
    read_tsv,
    save_figure,
    tag_axis,
)


def build_figure3() -> None:
    """Create Figure 3: Downstream reach (A), 22 x 6 JNP recovery matrix (B), and aggregate recovery (C)."""
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 12.2 / 2.54))
    gs = gridspec.GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[0.98, 1.32],
        height_ratios=[0.92, 1.08],
        hspace=0.52,
        wspace=0.42,
    )

    # Panel A (top-left): Downstream reach of one curated statement
    axA = fig.add_subplot(gs[0, 0])
    services = [
        "NP graphs & MS/NMR priors",
        "LOTUS Explorer & Scholia",
        "PubChem Sec. 13 Taxonomy",
        "Zenodo & Mastodon daily QC",
        "Executable SPARQL (.ttl)",
    ][::-1]
    pubchem_n = int(s["pubchem_annotations"].replace(",", ""))
    vals_a = [
        int(n["pairs"]),
        int(n["compounds"]),
        pubchem_n,
        int(s["mastodon_posts"]),
        int(n["sparql_ttl_total"]),
    ][::-1]
    lbls_a = [
        f"{fmt(n['pairs'])} pairs (ENPKG, METRIN, TIS)",
        f"{fmt(n['compounds'])} cpds ({fmt(n['connectivities'])} planar)",
        f"{s['pubchem_annotations']} links ({s['pubchem_updated']})",
        f"{s['zenodo_records']} Zenodo releases · {fmt(s['mastodon_posts'])} posts",
        f"{n['sparql_ttl_total']} QLever .ttl ({n['sparql_ttl_manuscript']} + {n['sparql_ttl_gallery']})",
    ][::-1]
    cols_a = [TOL_NAVY, TOL_TEAL, TOL_AMBER, TOL_ROSE, SLATE_MUTE][::-1]

    y_a = np.arange(len(services))
    log_vals = [np.log10(max(1, v)) for v in vals_a]
    for idx, (lv, col, txt) in enumerate(zip(log_vals, cols_a, lbls_a, strict=True)):
        axA.plot([0, lv], [idx, idx], color=col, lw=1.7, solid_capstyle="butt", zorder=2)
        axA.scatter([lv], [idx], color=col, edgecolor="white", linewidth=0.6, s=34, zorder=3)
        axA.text(lv + 0.25, idx, txt, va="center", ha="left", fontsize=4.75, color=INK)

    axA.set_yticks(y_a)
    axA.set_yticklabels(services, fontsize=5.15, fontweight="bold")
    axA.set_xlim(0, 14.5)
    axA.set_ylim(-0.48, len(services) - 0.38)
    axA.set_xticks([2, 4, 6])
    axA.set_xticklabels(["100", "10k", "1M"], fontsize=5.3)
    axA.set_xlabel("Measured records propagated (log10)", fontsize=5.5)
    axA.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axA.set_axisbelow(True)
    tag_axis(
        axA,
        "A",
        "Downstream reach of one statement",
        "Compound (P235) · taxon (P703) · reference (P248)",
        x_tag=-0.46,
        y_title=1.20,
        y_sub=1.07,
    )

    # Panel B (right, full height): 22 x 6 compound-by-tool post-hoc recovery matrix
    axB = fig.add_subplot(gs[:, 1])
    raw_bench_rows = read_tsv("data/raw/structure_recovery_benchmark.tsv")
    order_idx = [0, 1, 2, 14, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 18, 19, 20, 21]
    bench_rows = [raw_bench_rows[i] for i in order_idx]
    arms_cols = [
        ("opsin", "OPSIN"),
        ("cir", "CIR"),
        ("chembl", "ChEMBL"),
        ("pubchem", "PubChem"),
        ("decimer", "DECIMER"),
        ("smiles_2027", "SMILES\n(ctrl)"),
    ]
    mat = np.zeros((len(bench_rows), len(arms_cols)), dtype=int)
    for r_i, row in enumerate(bench_rows):
        for c_i, (prefix, _) in enumerate(arms_cols):
            p_hit = int(row[f"{prefix}_planar"])
            e_hit = int(row[f"{prefix}_exact"])
            mat[r_i, c_i] = 2 if e_hit else (1 if p_hit else 0)

    axB.imshow(mat, aspect="auto", cmap=CMAP_RECOVERY_3, vmin=0, vmax=2, interpolation="nearest")
    axB.set_xticks(np.arange(len(arms_cols)))
    axB.set_xticklabels([lbl for _, lbl in arms_cols], fontsize=4.65, fontweight="bold")
    axB.xaxis.tick_top()
    axB.set_yticks(np.arange(len(bench_rows)))
    row_labels = [row["name"].replace("O-acetyl-", "O-Ac-") for row in bench_rows]
    axB.set_yticklabels(row_labels, fontsize=5.0)
    axB.tick_params(axis="both", length=0, pad=2.2)

    # White cell borders and chemotype group separators
    axB.set_xticks(np.arange(-0.5, len(arms_cols), 1), minor=True)
    axB.set_yticks(np.arange(-0.5, len(bench_rows), 1), minor=True)
    axB.grid(which="minor", color="white", linestyle="-", linewidth=1.1)
    axB.tick_params(which="minor", bottom=False, left=False, top=False)
    for sp in axB.spines.values():
        sp.set_edgecolor(SLATE_RING)
        sp.set_linewidth(0.6)

    # Visual separator before the circular SMILES control column
    axB.axvline(4.5, color=SLATE_MUTE, lw=1.1, ls="--", zorder=5)
    # Group boundary horizontal lines between Terpenoids (0..3), Cyclic peptides (4..16), Alkaloids (17..21)
    for y_sep in (3.5, 16.5):
        axB.axhline(y_sep, color=SLATE_MUTE, lw=0.75, zorder=4)

    group_tags = [
        (1.5, "Terpenoids"),
        (10.0, "Cyclic peptides"),
        (19.0, "Alkaloids"),
    ]
    for y_g, g_lbl in group_tags:
        axB.text(
            5.65,
            y_g,
            g_lbl,
            va="center",
            ha="left",
            fontsize=4.7,
            fontweight="bold",
            color=SLATE_MUTE,
        )
    axB.set_xlim(-0.5, 7.15)

    # Annotate hit quality glyphs cleanly inside non-zero cells
    for r_i in range(len(bench_rows)):
        for c_i in range(len(arms_cols)):
            val = mat[r_i, c_i]
            if val == 2:
                axB.text(c_i, r_i, "27", ha="center", va="center", fontsize=4.3, fontweight="bold", color="white")
            elif val == 1:
                axB.text(c_i, r_i, "14", ha="center", va="center", fontsize=4.3, fontweight="bold", color=INK)

    rec_14_col = CMAP_RECOVERY_3(1)
    rec_27_col = CMAP_RECOVERY_3(2)
    axB.legend(
        handles=[
            Patch(facecolor=CMAP_RECOVERY_3(0), edgecolor=BORDER, label="Miss (0)"),
            Patch(facecolor=rec_14_col, edgecolor="none", label="Planar 14-char (14)"),
            Patch(facecolor=rec_27_col, edgecolor="none", label="Full 27-char InChIKey (27)"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.025),
        ncol=3,
        frameon=False,
        fontsize=4.9,
        handlelength=1.0,
        columnspacing=0.9,
    )
    tag_axis(
        axB,
        "B",
        f"Per-compound recovery matrix (n = {n['rec_n']} JNP compounds)",
        "OPSIN misses all 22 trivial names; bicyclic peptides lose 27-char stereo across all 5 tools",
        x_tag=-0.30,
        y_title=1.14,
        y_sub=1.08,
    )

    # Panel C (bottom-left): Aggregate planar vs exact dumbbell with circular control separated
    axC = fig.add_subplot(gs[1, 0])
    rec_rows = {r["method"]: r for r in read_tsv("data/raw/structure_recovery_summary.tsv")}
    n_rec = int(rec_rows["smiles_2027"]["n_total"])

    def _hits(key: str) -> str:
        r = rec_rows[key]
        if int(r["planar_hits"]) == int(r["exact_hits"]):
            return f"{r['exact_hits']}/{n_rec}"
        return f"{r['exact_hits']}/{n_rec} ({r['planar_hits']})"

    methods_c = [
        ("Author SMILES\n(circular ctrl)", "smiles_2027", f"{n_rec}/{n_rec} circular baseline"),
        ("Combined union\n(name / PDF tools)", "union_posthoc", f"{_hits('union_posthoc')} across 5 tools"),
        ("ChEMBL lookup\n(triv. names)", "chembl", f"{_hits('chembl')} alkaloids/pept."),
        ("DECIMER vision\n(PDF schemes)", "decimer", f"{_hits('decimer')} vector/scheme"),
        ("PubChem PUG\n(triv. names)", "pubchem", f"{_hits('pubchem')} + stereoloss"),
        ("NCI / CIR\n(name resolver)", "cir", f"{_hits('cir')} resolver"),
        ("OPSIN IUPAC\n(name-to-struct)", "opsin", f"0/{n_rec} ({n['opsin_fail_pct']}% fail on WD)"),
    ][::-1]

    ctrl_idx = len(methods_c) - 1
    axC.axhspan(ctrl_idx - 0.48, ctrl_idx + 0.48, color=TINT_NAVY, alpha=0.85, zorder=0)
    axC.axhline(ctrl_idx - 0.48, color=SLATE_MUTE, lw=0.75, ls="--", zorder=1)

    for idx, (_lbl, m_key, note_txt) in enumerate(methods_c):
        r_m = rec_rows[m_key]
        pl = float(r_m["planar_pct"])
        ex = float(r_m["exact_pct"])
        is_ctrl = m_key == "smiles_2027"
        col_ex = SLATE_MUTE if is_ctrl else rec_27_col
        col_pl = rec_14_col
        axC.plot([0, 100], [idx, idx], color="#EDF2F7", lw=2.0, zorder=1)
        if pl > ex:
            axC.plot([ex, pl], [idx, idx], color=col_pl, lw=1.7, zorder=2)
            axC.scatter([pl], [idx], color=col_pl, edgecolor="white", linewidth=0.5, s=30, zorder=3)
        axC.scatter([ex], [idx], color=col_ex, edgecolor="white", linewidth=0.55, s=36, zorder=4)
        axC.text(max(pl, ex) + 3.5, idx, note_txt, va="center", ha="left", fontsize=4.7, color=INK if not is_ctrl else SLATE_MUTE)

    axC.set_yticks(np.arange(len(methods_c)))
    axC.set_yticklabels([m[0] for m in methods_c], fontsize=4.85, fontweight="bold")
    axC.set_xlim(-3, 185)
    axC.set_ylim(-0.52, len(methods_c) - 0.35)
    axC.set_xticks([0, 25, 50, 75, 100])
    axC.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=5.2)
    axC.set_xlabel(f"Recovery rate across {n_rec} JNP natural products (%)", fontsize=5.4)
    axC.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axC.set_axisbelow(True)
    axC.legend(
        handles=[
            Line2D(
                [0], [0], marker="o", color="none", markerfacecolor=rec_27_col, markeredgecolor="white", markersize=5.2, label="Full 27-ch"
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=rec_14_col,
                markeredgecolor="white",
                markersize=5.2,
                label="Planar 14-ch",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=SLATE_MUTE,
                markeredgecolor="white",
                markersize=5.2,
                label="Circular ctrl",
            ),
        ],
        loc="upper center",
        bbox_to_anchor=(0.42, -0.25),
        ncol=3,
        frameon=False,
        fontsize=4.8,
        handletextpad=0.25,
        columnspacing=0.8,
    )
    tag_axis(
        axC,
        "C",
        "Post-hoc aggregate recovery",
        f"Combined 5-tool union reaches {n['rec_union_e_pct']}% full vs {n['rec_union_p_pct']}% planar",
        x_tag=-0.46,
        y_title=1.18,
        y_sub=1.05,
    )

    save_figure(fig, "figure3_generations")


def build_figure4() -> None:
    """Create Figure 4: Coverage gaps, stereoisomer & scaffold-split skew, 4-switch, and vernaculars."""
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 13.6 / 2.54))
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.58, wspace=0.46)

    # Panel A: Taxonomic coverage across clades & medicinal enrichment
    axA = fig.add_subplot(gs[0, 0])
    groups = ["Vascular plants", "Fungi", "Bacteria", "Animals", "Medicinal plants"][::-1]
    pcts = [
        float(n["plant_pct"]),
        float(n["fungi_pct"]),
        float(n["bacteria_pct"]),
        float(n["animals_pct"]),
        float(n["medicinal_inv_pct"]),
    ][::-1]
    obs_counts = [
        int(n["plant_investigated"]),
        int(n["fungi_inv"]),
        int(n["bacteria_inv"]),
        int(n["animals_inv"]),
        int(n["medicinal"]),
    ][::-1]
    exp_counts = [
        int(n["plant_species"]),
        int(n["fungi_species"]),
        int(n["bacteria_species"]),
        int(n["animals_species"]),
        int(n["medicinal_all"]),
    ][::-1]
    cols_a = [TOL_AMBER if gr == "Medicinal plants" else TOL_NAVY for gr in groups]

    y_a = np.arange(len(groups))
    axA.barh(y_a, pcts, height=0.58, color=cols_a, edgecolor="none")
    for idx, (p, o, t_exp) in enumerate(zip(pcts, obs_counts, exp_counts, strict=True)):
        if t_exp >= 1_000_000:
            t_str = f"{t_exp / 1e6:.2f}M"
        elif t_exp >= 1000:
            t_str = f"{t_exp / 1e3:.0f}k"
        else:
            t_str = f"{t_exp:,}"
        pct_str = f"{p:.2f}%" if p < 0.2 else f"{p:.1f}%"
        axA.text(p + 1.0, idx, f"{pct_str} ({o:,} / {t_str})", va="center", ha="left", fontsize=4.85, color=INK)

    axA.set_yticks(y_a)
    axA.set_yticklabels(groups, fontsize=5.5)
    axA.set_xlim(0, 68)
    axA.set_xticks([0, 10, 20, 30, 40, 50])
    axA.set_xticklabels([f"{x}%" for x in [0, 10, 20, 30, 40, 50]], fontsize=5.4)
    axA.set_xlabel("Species chemically investigated in LOTUS", fontsize=5.6)
    axA.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axA.set_axisbelow(True)
    axA.legend(
        handles=[
            Patch(facecolor=TOL_NAVY, label="All species in clade"),
            Patch(facecolor=TOL_AMBER, label=f"Medicinal plants ({n['medicinal_enrichment_fold']}x enriched)"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.22),
        ncol=2,
        frameon=False,
        fontsize=5.0,
        handlelength=1.0,
        columnspacing=0.9,
    )
    tag_axis(
        axA,
        "A",
        "Taxonomic completeness across clades",
        f"{fmt(n['taxa'])} studied taxa · medicinal plants {n['medicinal_enrichment_fold']}x enriched",
        x_tag=-0.34,
        y_title=1.14,
        y_sub=1.05,
    )

    # Panel B: Stereoisomer multiplicity (k=1..24 isomers per 14-char skeleton) + Taxa/skeleton skew inset
    axB = fig.add_subplot(gs[0, 1])
    iso_rows = read_tsv("data/processed/export_isomers_per_skeleton.tsv")
    k_iso = np.array([int(r["n_isomers"]) for r in iso_rows])
    sk_cnt = np.array([int(r["skeletons"]) for r in iso_rows])
    bar_cols = [SLATE_RING if k == 1 else TOL_NAVY for k in k_iso]
    axB.bar(k_iso, sk_cnt, width=0.78, color=bar_cols, edgecolor="none", zorder=2)
    axB.set_yscale("log")
    axB.set_xlim(0.2, 24.8)
    axB.set_ylim(0.7, 2500000)
    axB.set_xticks([1, 4, 8, 12, 16, 20, 24])
    axB.set_xticklabels(["1", "4", "8", "12", "16", "20", "24"], fontsize=5.3)
    axB.set_yticks([1, 10, 100, 1000, 10000, 100000])
    axB.set_yticklabels(["1", "10", "100", "1k", "10k", "100k"], fontsize=5.3)
    axB.set_xlabel("Distinct stereoisomers sharing 14-char planar skeleton", fontsize=5.5)
    axB.set_ylabel("Planar skeletons (log10)", fontsize=5.5)
    axB.yaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axB.set_axisbelow(True)

    # Annotate key stereochemical & ML scaffold skew findings
    axB.text(
        1.0,
        float(sk_cnt[0]) * 1.15,
        f"k=1:\n{fmt(int(sk_cnt[0]))}",
        ha="center",
        va="bottom",
        fontsize=4.2,
        color=SLATE_MUTE,
        linespacing=1.05,
    )
    axB.annotate(
        f"k>=2: {fmt(n['multi_iso_skeletons'])} cores\n({n['multi_iso_pct']}% of cpds)\n+ {n['uhfffaoysa_pct']}% planar.",
        xy=(3.0, int(sk_cnt[k_iso == 3][0])),
        xytext=(2.6, 52000),
        fontsize=4.3,
        fontweight="bold",
        color=TOL_NAVY,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_NAVY, lw=0.6),
    )

    # Compact inset: Scaffold/compound taxonomic locality skew (k taxa per compound)
    axB_in = axB.inset_axes([0.52, 0.42, 0.46, 0.40])
    tpc = read_tsv("data/processed/export_taxa_per_compound.tsv")
    x_tpc = np.array([float(r["n_taxa"]) for r in tpc])
    y_tpc = np.array([float(r["compounds"]) for r in tpc])
    axB_in.scatter(x_tpc, y_tpc, s=5.0, color=TOL_AMBER, alpha=0.82, zorder=3)
    axB_in.scatter([1.0], [float(n["cpd_single"])], s=18, color=TOL_CRIMSON, edgecolor="white", lw=0.45, zorder=4)
    axB_in.set_xscale("log")
    axB_in.set_yscale("log")
    axB_in.set_xlim(0.7, 2500)
    axB_in.set_ylim(0.7, 400000)
    axB_in.set_xticks([1, 10, 100, 1000])
    axB_in.set_xticklabels(["1", "10", "100", "1k"], fontsize=4.2)
    axB_in.set_yticks([1, 100, 10000])
    axB_in.set_yticklabels(["1", "100", "10k"], fontsize=4.2)
    axB_in.tick_params(length=1.8, pad=1.2)
    axB_in.set_facecolor(SLATE_BG)
    for sp in axB_in.spines.values():
        sp.set_edgecolor(BORDER)
        sp.set_linewidth(0.45)
    axB_in.set_title(
        f"Taxa / cpd ({n['cpd_single_pct']}% singleton;\n{n['skel_single_taxon_pct']}% skeletons in 1 taxon)",
        fontsize=4.25,
        color=INK,
        pad=2.0,
        linespacing=1.05,
    )

    tag_axis(
        axB,
        "B",
        "Stereoisomer multiplicity & scaffold skew",
        f"{fmt(n['connectivities'])} skeletons: {n['multi_iso_pct']}% compounds in multi-isomer cores",
        x_tag=-0.16,
        y_title=1.14,
        y_sub=1.05,
    )

    # Panel C: Four orthogonal nomenclatural switches
    axC = fig.add_subplot(gs[1, 0])
    sw_rows = read_tsv("data/raw/15_nomenclature_four_switches.tsv")
    sw_labels = [
        "Taxonomic synonym\n(P1420 / P12763)",
        "Basionym\n(P566 / P12766)",
        "Protonym\n(P1403 / P12765)",
        "Replacement name\n(P694 / P12764)",
    ][::-1]
    sw_ex = [
        f"e.g., Leontopodium nivale (0 -> {n['edelweiss_uni']} cpds)",
        f"e.g., Houpoea officinalis (0 -> {n['magnolia_bas']} cpds)",
        f"e.g., Gonyaulax tamarensis ({n['dino_old']} -> {n['dino_uni']} cpds)",
        f"e.g., Salvia rosmarinus ({g['E_new']} -> {g['E_unified']} cpds)",
    ][::-1]
    sw_occ = [int(r["?occurrences_only_under_linked_name"]) for r in sw_rows][::-1]
    sw_tax = [int(r["?taxa"]) for r in sw_rows][::-1]

    y_c = np.arange(len(sw_labels))
    axC.barh(y_c, sw_occ, height=0.56, color=TOL_TEAL)
    for idx, (occ_v, tax_v, ex_txt) in enumerate(zip(sw_occ, sw_tax, sw_ex, strict=True)):
        axC.text(
            occ_v + 4200,
            idx + 0.11,
            f"{occ_v:,} occ. ({tax_v:,} taxa)",
            va="center",
            ha="left",
            fontsize=5.0,
            fontweight="bold",
            color=INK,
        )
        axC.text(
            occ_v + 4200,
            idx - 0.14,
            ex_txt,
            va="center",
            ha="left",
            fontsize=4.45,
            fontstyle="italic",
            color=SLATE_MUTE,
        )

    axC.set_yticks(y_c)
    axC.set_yticklabels(sw_labels, fontsize=5.3)
    axC.set_xlim(0, 395000)
    axC.set_xticks([0, 50000, 100000, 150000, 200000])
    axC.set_xticklabels(["0", "50k", "100k", "150k", "200k"], fontsize=5.3)
    axC.set_xlabel("Occurrences missed under accepted name alone", fontsize=5.5)
    axC.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axC.set_axisbelow(True)
    tag_axis(
        axC,
        "C",
        "Nomenclatural split rescued by graph traversal",
        "Four orthogonal properties reunite literature split across name changes",
        x_tag=-0.34,
        y_title=1.14,
        y_sub=1.05,
    )

    # Panel D: Vernacular language reach + statement vs truthy graph fidelity
    axD = fig.add_subplot(gs[1, 1])
    lang_rows = read_tsv("data/raw/03_vernacular_languages.tsv")[:10]
    lang_map = {
        "zh": "Chinese (zh)",
        "en": "English (en)",
        "zh-hans": "Simplified Chinese",
        "fi": "Finnish (fi)",
        "fr": "French (fr)",
        "de": "German (de)",
        "sv": "Swedish (sv)",
        "nl": "Dutch (nl)",
        "ru": "Russian (ru)",
        "es": "Spanish (es)",
        "cs": "Czech (cs)",
        "sl": "Slovenian (sl)",
        "cy": "Welsh (cy)",
    }
    l_keys = list(lang_rows[0].keys())
    l_names = [lang_map.get(r[l_keys[0]].strip('"'), r[l_keys[0]].strip('"')) for r in lang_rows][::-1]
    l_vals = [int(r[l_keys[1]]) for r in lang_rows][::-1]
    l_cols = [TOL_NAVY if idx >= 7 else TOL_TEAL for idx in range(len(l_names))]

    y_d = np.arange(len(l_names))
    axD.barh(y_d, l_vals, height=0.60, color=l_cols)
    for idx, lv in enumerate(l_vals):
        axD.text(lv + 200, idx, f"{lv:,}", va="center", ha="left", fontsize=4.85, color=INK)
    axD.set_yticks(y_d)
    axD.set_yticklabels(l_names, fontsize=5.15)
    axD.set_xlim(0, 13800)
    axD.set_xticks([0, 3000, 6000, 9000, 12000])
    axD.set_xticklabels(["0", "3k", "6k", "9k", "12k"], fontsize=5.3)
    axD.set_xlabel("Studied taxa with vernacular name (P1843)", fontsize=5.5)
    axD.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axD.set_axisbelow(True)

    axD.text(
        0.98,
        0.06,
        f"p:P1843 vs wdt:P1843\n"
        f"{fmt(n['vern_statement_names'])} names vs {fmt(n['vern_truthy_names'])} truthy\n"
        f"Rescues {fmt(n['vern_hidden_names'])} rank-masked\n"
        f"(Gentiana lutea: {n['gentiana_statements']} vs {n['gentiana_truthy']})",
        transform=axD.transAxes,
        ha="right",
        va="bottom",
        fontsize=4.65,
        color=TOL_NAVY,
        bbox=dict(boxstyle="round,pad=0.30", facecolor=TINT_OCHER, edgecolor=TOL_AMBER, linewidth=0.55),
        linespacing=1.18,
    )
    tag_axis(
        axD,
        "D",
        f"Vernacular reach across {n['vern_langs']} languages (top 10)",
        f"{fmt(n['vern_taxa'])} studied taxa ({n['vern_pct']}%) carry vernacular names (P1843)",
        x_tag=-0.30,
        y_title=1.14,
        y_sub=1.05,
    )

    save_figure(fig, "figure4_known")


def build_figure5() -> None:
    """Create Figure 5: Kingdom-stacked literature waves (A), JNP coverage without clipping (B), and top journals (C)."""
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 7.6 / 2.54))
    gs = gridspec.GridSpec(1, 3, figure=fig, width_ratios=[1.02, 1.02, 1.15], wspace=0.72)

    # Panel A: Kingdom-stacked annual new pairs (1950-2026) from export_pairs_by_year_kingdom.tsv
    axA = fig.add_subplot(gs[0, 0])
    yr_kg_rows = read_tsv("data/processed/export_pairs_by_year_kingdom.tsv")
    by_year: dict[int, dict[str, int]] = defaultdict(dict)
    for r in yr_kg_rows:
        y = int(r["year"])
        if y >= 1950:
            by_year[y][r["kingdom_group"]] = int(r["new_pairs"])
    years_a = sorted(by_year.keys())
    axA.axvspan(2022.0, 2026.8, color=TINT_RED, alpha=0.75, zorder=0)

    stack_series = [np.array([by_year[y].get(kg, 0) for y in years_a], dtype=float) for kg, _ in KINGDOM_ORDER]
    stack_cols = [KINGDOM_COLORS[kg] for kg, _ in KINGDOM_ORDER]
    stack_lbls = [kg if kg != "Algae, Protists & Other" else "Algae/Prot./Other" for kg, _ in KINGDOM_ORDER]
    axA.stackplot(years_a, stack_series, labels=stack_lbls, colors=stack_cols, edgecolor="white", linewidth=0.2, zorder=2)

    tot_series = np.sum(stack_series, axis=0)
    peak_val = float(n["pairs_peak_val"])
    peak_yr = int(n["pairs_peak_year"])
    axA.annotate(
        f"{peak_yr}: {fmt(n['pairs_peak_val'])}\n({n['yr_2002_plantae_pct']}% Plantae)",
        xy=(peak_yr, peak_val),
        xytext=(2009.5, 38200),
        ha="center",
        fontsize=4.35,
        fontweight="bold",
        color=TOL_TEAL,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_TEAL, lw=0.6),
    )

    yr_2019_idx = years_a.index(2019) if 2019 in years_a else -8
    v2019 = float(tot_series[yr_2019_idx])
    axA.annotate(
        f"2014-20 microbial\n({n['yr_2019_microbial_pct']}% in 2019)",
        xy=(2019, v2019),
        xytext=(1991, 21500),
        ha="right",
        fontsize=4.3,
        fontweight="bold",
        color=TOL_NAVY,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_NAVY, lw=0.6),
    )
    axA.annotate(
        f"2023-26 drought:\n{n['pairs_2023_2026']} pairs",
        xy=(2024.5, 400),
        xytext=(2014, 24000),
        ha="center",
        fontsize=4.3,
        fontweight="bold",
        color=TOL_CRIMSON,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_CRIMSON, lw=0.6),
    )

    axA.set_xlim(1950, 2027)
    axA.set_ylim(0, 44500)
    axA.set_yticks([0, 10000, 20000, 30000, 40000])
    axA.set_yticklabels(["0", "10k", "20k", "30k", "40k"], fontsize=5.1)
    axA.set_xticks([1950, 1970, 1990, 2010, 2026])
    axA.set_xticklabels(["1950", "1970", "1990", "2010", "2026"], fontsize=5.1)
    axA.set_xlabel("Publication year", fontsize=5.4)
    axA.set_ylabel("New organism-structure pairs / yr", fontsize=5.4)
    axA.yaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axA.set_axisbelow(True)
    axA.legend(
        loc="upper left",
        bbox_to_anchor=(0.01, 0.99),
        frameon=True,
        facecolor="white",
        edgecolor=BORDER,
        fontsize=3.9,
        handlelength=0.80,
        borderpad=0.20,
    )
    tag_axis(
        axA,
        "A",
        "Discovery waves by kingdom",
        f"{fmt(n['pairs'])} pairs across {fmt(n['taxa'])} taxa",
        x_tag=-0.28,
        y_title=1.16,
        y_sub=1.06,
    )

    # Panel B: JNP coverage (1979-2026) WITHOUT silent clipping; explicit 2005 break marker
    axB = fig.add_subplot(gs[0, 1])
    cr_map = {int(r["year"]): int(r["articles"]) for r in read_tsv("data/raw/crossref_jnp_articles_by_year.tsv") if r["year"].strip()}
    lt_map = {int(r["year"]): int(r["jnp_references"]) for r in read_tsv("data/processed/export_jnp_refs_by_year.tsv") if r["year"].strip()}
    yrs_b = sorted(y for y in cr_map if y >= 1979 and cr_map[y] > 0)
    cov_raw = [100.0 * lt_map.get(y, 0) / cr_map[y] for y in yrs_b]

    axB.axvspan(1998, 2004.5, color=TINT_GREEN, alpha=0.80, zorder=0)
    axB.axvspan(2022.0, 2026.8, color=TINT_RED, alpha=0.80, zorder=0)

    # Split series cleanly around 2005 (>100% archive-date spike) so no segment silently saturates at y=105
    yrs_pre = [y for y in yrs_b if y < 2005]
    cov_pre = [c for y, c in zip(yrs_b, cov_raw, strict=True) if y < 2005]
    yrs_post = [y for y in yrs_b if y > 2005]
    cov_post = [c for y, c in zip(yrs_b, cov_raw, strict=True) if y > 2005]

    axB.plot(yrs_pre, cov_pre, color=TOL_NAVY, lw=1.25, zorder=3)
    axB.plot(yrs_post, cov_post, color=TOL_NAVY, lw=1.25, zorder=3)

    # Draw dashed vertical connector from neighboring years to explicit open break marker at 2005
    idx_2004 = yrs_b.index(2004)
    idx_2006 = yrs_b.index(2006)
    axB.plot([2004, 2005, 2006], [cov_raw[idx_2004], 103.5, cov_raw[idx_2006]], color=TOL_NAVY, lw=0.85, ls=":", zorder=3)
    axB.scatter([2005], [103.5], s=24, facecolor="white", edgecolor=TOL_CRIMSON, lw=1.1, zorder=5)
    axB.scatter([2026], [cov_raw[-1]], color=TOL_CRIMSON, edgecolor="white", linewidth=0.5, s=22, zorder=5)

    axB.annotate(
        f"2005: {n['jnp_2005_pct']}%\n(archive-date spike)",
        xy=(2005.0, 103.5),
        xytext=(2016.5, 102.5),
        ha="center",
        va="center",
        fontsize=4.2,
        fontweight="bold",
        color=TOL_CRIMSON,
        linespacing=1.05,
        arrowprops=dict(arrowstyle="->", color=TOL_CRIMSON, lw=0.55),
    )
    axB.text(
        1989.5,
        89.0,
        f"1998-2004:\n{n['jnp_cov_9804']}% cited",
        ha="center",
        va="center",
        fontsize=4.5,
        fontweight="bold",
        color=TOL_TEAL,
        linespacing=1.1,
    )
    axB.annotate(
        f"2016-20: {n['jnp_cov_1620']}%\n(DB lag)",
        xy=(2017.5, 25.0),
        xytext=(2017.5, 76.0),
        ha="center",
        fontsize=4.2,
        color=SLATE_MUTE,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=SLATE_MUTE, lw=0.55),
    )
    axB.annotate(
        f"2023-26:\n{n['jnp_cov_2326']}%\n({n['jnp_refs_2326']}/{fmt(n['jnp_articles_2326'])})",
        xy=(2025.0, 1.5),
        xytext=(2022.8, 37.0),
        ha="center",
        fontsize=4.25,
        fontweight="bold",
        color=TOL_CRIMSON,
        linespacing=1.08,
        arrowprops=dict(arrowstyle="->", color=TOL_CRIMSON, lw=0.6),
    )

    pad_s = FancyBboxPatch(
        (0.35, 0.04),
        0.36,
        0.40,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        transform=axB.transAxes,
        facecolor="white",
        edgecolor=BORDER,
        linewidth=0.50,
        alpha=0.95,
        zorder=4,
    )
    axB.add_patch(pad_s)
    axB_mol = axB.inset_axes([0.36, 0.14, 0.34, 0.28], zorder=5)
    draw_rdkit_svg_on_axes(axB_mol, ROOT / "figures" / "structures" / "subtortin_a.svg", lw_scale=0.30)
    axB.text(
        0.53,
        0.055,
        "Subtortin A\n(JNP 2026)",
        transform=axB.transAxes,
        ha="center",
        va="bottom",
        fontsize=4.2,
        color=SLATE_MUTE,
        linespacing=1.05,
        zorder=6,
    )

    axB.set_xlim(1979, 2027)
    axB.set_ylim(0, 115)
    axB.set_yticks([0, 25, 50, 75, 100])
    axB.set_yticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=5.1)
    axB.set_xticks([1980, 1995, 2010, 2026])
    axB.set_xticklabels(["1980", "1995", "2010", "2026"], fontsize=5.1)
    axB.set_xlabel("Publication year", fontsize=5.4)
    axB.set_ylabel("JNP refs in LOTUS / Crossref (%)", fontsize=5.2)
    axB.yaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axB.set_axisbelow(True)
    tag_axis(
        axB,
        "B",
        "J. Nat. Prod. coverage",
        f"{fmt(n['jnp_pairs'])} pairs in {fmt(n['jnp_refs'])} refs ({n['jnp_pct']}%)",
        x_tag=-0.26,
        y_title=1.16,
        y_sub=1.06,
    )

    # Panel C: Top 10 journals
    axC = fig.add_subplot(gs[0, 2])
    j_rows = read_tsv("data/processed/export_journals.tsv")[:10][::-1]
    j_short = {
        "Phytochemistry": "Phytochemistry",
        "Journal of Natural Products": "J. Nat. Prod.",
        "Chemical & Pharmaceutical Bulletin": "Chem. Pharm. Bull.",
        "Planta Medica": "Planta Medica",
        "Chemistry of Natural Compounds": "Chem. Nat. Compd.",
        "Journal of Asian Natural Products Research": "J. Asian Nat. Prod.",
        "Natural Product Research": "Nat. Prod. Res.",
        "Tetrahedron Letters": "Tetrahedron Lett.",
        "Tetrahedron": "Tetrahedron",
        "Journal of Agricultural and Food Chemistry": "J. Agric. Food Chem.",
        "Biochemical Systematics and Ecology": "Biochem. Syst. Ecol.",
        "The Journal of essential oil research": "J. Essent. Oil Res.",
        "The Journal of Antibiotics": "J. Antibiot.",
    }
    j_lbls = [j_short.get(r["journal"], r["journal"]) for r in j_rows]
    j_vals = [int(r["pairs"]) for r in j_rows]
    j_refs = [int(r["references_"]) for r in j_rows]
    j_cols = [TOL_AMBER if r["journal"] == "Journal of Natural Products" else TOL_NAVY for r in j_rows]

    y_j = np.arange(len(j_lbls))
    axC.barh(y_j, j_vals, height=0.60, color=j_cols)
    for idx, (pv, rv) in enumerate(zip(j_vals, j_refs, strict=True)):
        axC.text(pv + 2500, idx, f"{pv:,} ({rv:,})", va="center", ha="left", fontsize=4.55, color=INK)
    axC.set_yticks(y_j)
    axC.set_yticklabels(j_lbls, fontsize=4.85, fontstyle="italic")
    axC.set_xlim(0, 270000)
    axC.set_xticks([0, 75000, 150000])
    axC.set_xticklabels(["0", "75k", "150k"], fontsize=5.1)
    axC.set_xlabel("Referenced pairs (articles in parentheses)", fontsize=5.4)
    axC.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axC.set_axisbelow(True)
    tag_axis(
        axC,
        "C",
        "Top 10 journals in LOTUS",
        f"Phytochemistry & JNP supply {n['top2_journal_pct']}% of pairs",
        x_tag=-0.42,
        y_title=1.16,
        y_sub=1.06,
    )

    save_figure(fig, "figure5_flow")


def build_figure6() -> None:
    """Create Figure 6: Closing the circle at publication time (A) and Paul Tol baseline-vs-target dumbbell (B)."""
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 9.2 / 2.54))
    gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.16, 1.0], wspace=0.70)

    # Panel A: Updated 3-tier pre-publication curation diagram
    axA = fig.add_subplot(gs[0, 0])
    axA.set_xlim(0, 10)
    axA.set_ylim(0, 10)
    axA.axis("off")

    # Tier 1: Manuscript Table & Biological/ABS Metadata
    axA.plot([0.05, 9.95], [9.68, 9.68], color=TOL_CRIMSON, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.10,
        9.44,
        "1 · MANUSCRIPT TABLE & METADATA (+1 ORGANISM COLUMN)",
        fontsize=5.0,
        fontweight="bold",
        color=TOL_CRIMSON,
        va="top",
    )
    row_fields = [
        ("name / smiles:", "1 (Subtortin A) · CC(=O)O[C@@H]1... (JNP 2027 req.)", TOL_NAVY),
        ("organism:", "+1 col · Cortinarius subtortus -> wd:Q10475342 (auth norm.)", TOL_CRIMSON),
        ("doi:", "10.1021/acs.jnatprod.6c00850 (pr:P248)", TOL_NAVY),
        ("context & ABS:", "collection_place · RO:0002454 host · PO / FAO · ABS permit", SLATE_MUTE),
    ]
    for idx, (col_k, col_v, col_c) in enumerate(row_fields):
        yy = 8.70 - idx * 0.45
        axA.text(0.14, yy, col_k, fontsize=4.15, family="monospace", fontweight="bold", color=col_c, va="center")
        axA.text(2.40, yy, col_v, fontsize=3.85, color=SLATE_MUTE, va="center")
    axA.plot([0.05, 9.95], [6.88, 6.88], color="#E2E8F0", lw=0.5)

    axA.annotate(
        "",
        xy=(5.0, 6.26),
        xytext=(5.0, 6.84),
        arrowprops=dict(arrowstyle="-|>,head_length=0.24,head_width=0.15", color=TOL_AMBER, lw=0.95),
    )

    # Tier 2: Pre-Submission Validation via lotus curate
    axA.plot([0.05, 9.95], [6.18, 6.18], color=TOL_AMBER, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.10,
        5.94,
        "2 · PRE-SUBMISSION CHECK (lotus curate CLI & web)",
        fontsize=5.0,
        fontweight="bold",
        color=TOL_AMBER,
        va="top",
    )
    axA.text(
        0.14,
        5.32,
        "Strips authorities & ranks; resolves via QLever / Wikidata & RDKit",
        fontsize=4.15,
        color=SLATE_MUTE,
        va="center",
    )
    states = [
        ("existing_complete", f"{n['curate_complete']}/{n['curate_rows']} JNP pilot", TOL_TEAL),
        ("existing_updates", "add P703 / P248", TOL_NAVY),
        ("new_compound", "QuickStatements V1", TOL_AMBER),
        ("pending_dependencies", "await taxon QID", SLATE_MUTE),
        ("not_checked", "offline (--offline)", SLATE_MUTE),
        ("error", "halted safely", TOL_CRIMSON),
    ]
    for idx, (st_code, st_desc, st_col) in enumerate(states):
        col_idx = idx % 3
        row_idx = idx // 3
        xx = 0.16 + col_idx * 3.32
        yy = 4.55 - row_idx * 0.68
        axA.scatter([xx], [yy], color=st_col, s=11, zorder=3)
        axA.text(xx + 0.18, yy + 0.08, st_code, fontsize=3.5, family="monospace", fontweight="bold", color=st_col, va="center")
        axA.text(xx + 0.18, yy - 0.18, st_desc, fontsize=3.7, color=SLATE_MUTE, va="center")

    axA.annotate(
        "",
        xy=(5.0, 2.76),
        xytext=(5.0, 3.32),
        arrowprops=dict(arrowstyle="-|>,head_length=0.24,head_width=0.15", color=TOL_TEAL, lw=0.95),
    )

    # Tier 3: Day-One Linked Reuse
    axA.plot([0.05, 9.95], [2.68, 2.68], color=TOL_TEAL, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.10,
        2.44,
        "3 · DAY-ONE LINKED REUSE (zero manual literature re-keying)",
        fontsize=5.0,
        fontweight="bold",
        color=TOL_TEAL,
        va="top",
    )
    dests = [
        ("LOTUS Explorer", "Taxon, structure & RDF", TOL_TEAL, 0.05, 1.58),
        ("PubChem Sec. 13", f"{s['pubchem_annotations']} synced links", TOL_NAVY, 3.45, 1.58),
        ("NP Graphs & MS", "ENPKG, METRIN, TIS", TOL_TEAL, 6.85, 1.58),
        ("QLever SPARQL", f"{n['sparql_ttl_total']} executable .ttl", TOL_CRIMSON, 0.05, 0.82),
        ("Clinical & Ethno", f"{n['clin_who_drugs']} WHO · {fmt(n['ethno_taxa_total'])} ethno", TOL_BLUE, 3.45, 0.82),
        ("Living Curation", "P2241 & P1843 history", TOL_AMBER, 6.85, 0.82),
    ]
    for d_title, d_sub, d_col, xx, yy in dests:
        axA.plot([xx, xx], [yy - 0.22, yy + 0.24], color=d_col, lw=1.6, solid_capstyle="butt")
        axA.text(xx + 0.16, yy + 0.12, d_title, fontsize=4.2, fontweight="bold", color=INK, va="center")
        axA.text(xx + 0.16, yy - 0.15, d_sub, fontsize=3.7, color=SLATE_MUTE, va="center")

    axA.text(
        5.0,
        0.18,
        "SI tables and checklists validate via public APIs before publication",
        ha="center",
        va="center",
        fontsize=4.2,
        fontweight="bold",
        color=TOL_NAVY,
        bbox=dict(boxstyle="round,pad=0.22", facecolor=TINT_NAVY, edgecolor=TOL_NAVY, linewidth=0.5),
    )
    tag_axis(
        axA,
        "A",
        "Closing the circle at publication time",
        "Submission-time verification replaces post-hoc text & PDF extraction",
        x_tag=-0.08,
        y_title=1.12,
        y_sub=1.04,
    )

    # Panel B: Baseline vs 2030 targets (Paul Tol Rose -> Paul Tol Navy dumbbell, zero red-green)
    axB = fig.add_subplot(gs[0, 1])
    metrics_lbl = [
        "Recent JNP articles\nin commons (2023-26)",
        "Biological qualifiers\n(excl. P2241 depr.)",
        "Vascular plant species\nchemically represented",
        "Fungi & bacteria spp.\nchemically represented",
        "Defined P235 stereo\nlayers (non-UHFF)",
    ][::-1]
    base_pct = [
        float(x)
        for x in (
            n["jnp_cov_2326"],
            n["qual_non_deprecation_pct"],
            n["plant_pct"],
            n["fungi_bacteria_pct"],
            n["iso_pct"],
        )
    ][::-1]
    targ_pct = [90.0, 50.0, 15.0, 10.0, 95.0][::-1]
    base_short = [
        f"{n['jnp_cov_2326']}% ({n['jnp_refs_2326']}/{fmt(n['jnp_articles_2326'])})",
        f"{n['qual_non_deprecation_pct']}% ({n['qual_non_deprecation']} ctx; +{n['qual_deprecation']} depr.)",
        f"{n['plant_pct']}% ({fmt(n['plant_investigated'])} spp.)",
        f"{n['fungi_bacteria_pct']}% ({fmt(int(n['fungi_inv']) + int(n['bacteria_inv']))} spp.)",
        f"{n['iso_pct']}% ({n['uhfffaoysa_pct']}% planar)",
    ][::-1]
    targ_short = [
        ">90% (automated SI)",
        ">50% (organ / host / ABS)",
        ">15% (+known cpds)",
        ">10% (+NP Atlas/GNPS)",
        ">95% (non-UHFF stereo)",
    ][::-1]

    y_pos = np.arange(len(metrics_lbl))
    for idx in range(len(metrics_lbl)):
        b_val = base_pct[idx]
        t_val = targ_pct[idx]
        axB.plot([0, 100], [idx, idx], color="#EDF2F7", lw=2.5, solid_capstyle="round", zorder=1)
        if t_val - b_val > 12.0:
            axB.annotate(
                "",
                xy=(t_val - 2.0, idx),
                xytext=(b_val + 2.0, idx),
                arrowprops=dict(arrowstyle="-|>,head_length=0.22,head_width=0.13", color=TOL_TEAL, lw=1.25),
                zorder=2,
            )
        else:
            axB.plot([b_val, t_val], [idx, idx], color=TOL_TEAL, lw=1.25, zorder=2)
        axB.scatter([b_val], [idx], color=TOL_ROSE, edgecolor=INK, linewidth=0.45, s=32, zorder=4)
        axB.scatter([t_val], [idx], color=TOL_NAVY, edgecolor="white", linewidth=0.55, s=36, zorder=4)

        b_ha = "left" if b_val < 50 else "right"
        b_dx = 3.0 if b_val < 50 else -3.0
        b_dy = 0.25
        axB.text(
            b_val + b_dx,
            idx + b_dy,
            base_short[idx],
            ha=b_ha,
            va="center",
            fontsize=4.4,
            fontweight="bold",
            color=TOL_CRIMSON,
        )
        t_ha = "left"
        t_dx = 3.2
        t_dy = -0.22
        axB.text(
            t_val + t_dx,
            idx + t_dy,
            targ_short[idx],
            ha=t_ha,
            va="center",
            fontsize=4.5,
            fontweight="bold",
            color=TOL_NAVY,
        )

    axB.set_yticks(y_pos)
    axB.set_yticklabels(metrics_lbl, fontsize=5.0, fontweight="bold")
    axB.set_xlim(-4, 172)
    axB.set_ylim(-0.48, len(metrics_lbl) - 0.32)
    axB.set_xticks([0, 25, 50, 75, 100])
    axB.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=5.2)
    axB.set_xlabel("Coverage / completeness (%)", fontsize=5.5)
    axB.xaxis.grid(True, color="#E2E8F0", linewidth=0.45)
    axB.set_axisbelow(True)
    axB.legend(
        handles=[
            Line2D(
                [0], [0], marker="o", color="none", markerfacecolor=TOL_ROSE, markeredgecolor=INK, markersize=5.2, label="2026 baseline"
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=TOL_NAVY,
                markeredgecolor="white",
                markersize=5.2,
                label="2030 community target",
            ),
        ],
        loc="upper center",
        bbox_to_anchor=(0.40, -0.14),
        ncol=2,
        frameon=False,
        fontsize=5.0,
        handletextpad=0.3,
        columnspacing=1.0,
    )
    tag_axis(
        axB,
        "B",
        "Measured 2026 baseline vs. 2030 targets",
        "Five bottlenecks resolved by publication-time SI deposition",
        x_tag=-0.52,
        y_title=1.12,
        y_sub=1.04,
    )

    save_figure(fig, "figure6_circle")


if __name__ == "__main__":
    build_figure3()
    build_figure4()
    build_figure5()
    build_figure6()
