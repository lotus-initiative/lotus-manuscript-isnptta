#!/usr/bin/env python3
"""Generate Figures 3, 4, 5, and 6 in pure Python using matplotlib, exact Wikidata
brand colors (#990000, #339966, #006699, #484848), and Paul Tol / Fabio Crameri
colorblind-safe palettes.

Designed with Tufte/Wilke restraint: zero colored-card clutter, direct leader-line
annotations on data points, native vector chemical structures, and Cleveland
lollipop / dumbbell plots.

Run via uv:
    uv run python scripts/figures.py
"""

from __future__ import annotations

import matplotlib.gridspec as gridspec
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from metrics import fmt, g, n, s
from palette import (
    INK,
    TINT_GREEN,
    TINT_GREY,
    TINT_RED,
    TOL_AMBER,
    WD_BLUE,
    WD_GREEN,
    WD_GREY,
    WD_RED,
    add_rdkit_svg_inset,
    apply_style,
    read_tsv,
    save_figure,
    tag_axis,
    unq,
)


# ---------------------------------------------------------------------------
# Figure 3: Four generations of pharmacognosy, downstream reach, and multi-tool recovery benchmark
# ---------------------------------------------------------------------------
def build_figure3() -> None:
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 11.6 / 2.54))
    gs = gridspec.GridSpec(
        2,
        2,
        figure=fig,
        width_ratios=[1.05, 1.09],
        height_ratios=[1.05, 1.35],
        hspace=0.58,
        wspace=0.88,
    )

    # Panel A: Timeline of 15 milestones across 4 epistemological approaches (clean bracketed spine on white)
    axA = fig.add_subplot(gs[:, 0])
    axA.set_xlim(-2.22, 3.12)
    axA.set_ylim(0.4, 15.6)
    axA.axis("off")

    brackets = [
        (12.65, 15.35, "Empirical &\nHolistic\nHerbals & taxa", TOL_AMBER),
        (8.65, 12.35, "Empirical &\nReductionist\nIsolation & MS²", WD_GREY),
        (4.65, 8.35, "Computational &\nReductionist\nIn silico & DBs", WD_BLUE),
        (0.65, 4.35, "Computational &\nHolistic\nLinked open KGs", WD_GREEN),
    ]
    for ymin, ymax, label, col in brackets:
        # Clean vertical generation bar on the left margin
        axA.plot([-2.16, -2.16], [ymin, ymax], color=col, lw=2.4, solid_capstyle="butt")
        axA.plot([-2.16, -2.04], [ymin, ymin], color=col, lw=0.8)
        axA.plot([-2.16, -2.04], [ymax, ymax], color=col, lw=0.8)
        axA.text(
            -2.00,
            0.5 * (ymin + ymax),
            label,
            ha="left",
            va="center",
            fontsize=4.85,
            fontweight="bold",
            color=col,
            linespacing=1.15,
        )
    for y_sep in (4.5, 8.5, 12.5):
        axA.plot([-2.16, 3.06], [y_sep, y_sep], color="#E0E0E0", lw=0.5, ls=":")

    milestones = [
        ("ca. 60", "Dioscorides, De materia medica", TOL_AMBER),
        ("1544", "Mattioli's annotated Dioscorides", TOL_AMBER),
        ("1753", "Linnaeus, Species Plantarum (binomials)", TOL_AMBER),
        ("1804", "Sertürner isolates morphine", WD_GREY),
        ("1813", "de Candolle: chemotaxonomic guide", WD_GREY),
        ("1938", "Lloydia (J. Nat. Prod. from 1979)", WD_GREY),
        ("1971", "Protein Data Bank (PDB) opens", WD_GREEN),
        ("1975", "NAPRALERT relational compilation", WD_GREY),
        ("2004", "PubChem open chemical repository", WD_BLUE),
        ("2012", "Wikidata collaborative knowledge graph", WD_GREEN),
        ("2016", "FAIR principles & GNPS networking", WD_BLUE),
        ("2020", "CARE Indigenous governance principles", WD_GREEN),
        ("2021", "AlphaFold (built on 50 years of PDB)", WD_GREEN),
        ("2022", "LOTUS on Wikidata (>500,000 pairs)", WD_GREEN),
        ("2026", "JNP: 2027 SMILES + SI data mandate", WD_RED),
    ]
    axA.plot([0.22, 0.22], [0.9, 15.1], color="#BBBBBB", lw=0.8, zorder=1)
    for idx, (yr_lbl, event_lbl, col) in enumerate(milestones):
        y = 15 - idx
        axA.scatter([0.22], [y], color=col, edgecolor="white", linewidth=0.5, s=28, zorder=3)
        axA.text(0.06, y, yr_lbl, ha="right", va="center", fontsize=5.2, fontweight="bold", color=INK)
        axA.text(
            0.36,
            y,
            event_lbl,
            ha="left",
            va="center",
            fontsize=5.2,
            fontweight="bold" if idx in (13, 14) else "normal",
            color=WD_RED if idx == 14 else INK,
        )

    axA.legend(
        handles=[
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=TOL_AMBER,
                markeredgecolor="none",
                markersize=5.2,
                label="Shared by copying",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_GREY,
                markeredgecolor="none",
                markersize=5.2,
                label="Enclosed by volume",
            ),
            Line2D(
                [0], [0], marker="o", markerfacecolor=WD_BLUE, markeredgecolor="none", color="none", markersize=5.2, label="Open repository"
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                markerfacecolor=WD_GREEN,
                markeredgecolor="none",
                color="none",
                markersize=5.2,
                label="Linked open commons",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                markerfacecolor=WD_RED,
                markeredgecolor="none",
                color="none",
                markersize=5.2,
                label="2027 JNP SI mandate",
            ),
        ],
        loc="upper center",
        bbox_to_anchor=(0.48, -0.01),
        ncol=2,
        frameon=False,
        fontsize=4.9,
        handletextpad=0.3,
        columnspacing=0.85,
    )
    tag_axis(
        axA,
        "A",
        "Complementary epistemological approaches",
        "15 milestones from Dioscorides (ca. 60 CE) to 2027 JNP SI deposition",
        x_tag=-0.06,
        y_title=1.07,
        y_sub=1.02,
    )

    # Panel B: Scale of the open commons in Wikidata and PubChem (clean horizontal bar / lollipop chart on linear scale)
    axB = fig.add_subplot(gs[0, 1])
    metrics_b = [
        ("Referenced triplets (Wikidata)", int(n["triplets"]), WD_GREEN, f"{fmt(n['triplets'])} (cpd–taxon–DOI)"),
        ("Structure–organism pairs (P703)", int(n["pairs"]), WD_GREEN, f"{fmt(n['pairs'])} distinct pairs"),
        (
            "Synced in PubChem (Sec. 13)",
            int(str(s["pubchem_annotations"]).replace(",", "")),
            WD_BLUE,
            f"{s['pubchem_annotations']} records ({s['pubchem_updated']})",
        ),
        (
            "Chemical structures (P235)",
            int(n["compounds"]),
            WD_GREEN,
            f"{fmt(n['compounds'])} structures · {fmt(n['connectivities'])} planar",
        ),
        ("Primary references & taxa", int(n["references"]), WD_GREY, f"{fmt(n['references'])} refs · {fmt(n['taxa'])} taxa"),
    ][::-1]

    y_b = np.arange(len(metrics_b))
    for idx, (_m_lbl, val, col, txt) in enumerate(metrics_b):
        v_k = val / 1000.0
        axB.barh(idx, v_k, height=0.56, color=col, edgecolor="none", zorder=2)
        axB.text(v_k + 18.0, idx, txt, va="center", ha="left", fontsize=4.85, color=INK)
    axB.set_yticks(y_b)
    axB.set_yticklabels([m[0] for m in metrics_b], fontsize=5.2, fontweight="bold")
    axB.set_xlim(0, 1380)
    axB.set_ylim(-0.50, len(metrics_b) - 0.35)
    axB.set_xticks([0, 200, 400, 600, 800])
    axB.set_xticklabels(["0", "200k", "400k", "600k", "800k"], fontsize=5.3)
    axB.set_xlabel("Curated records in the open commons", fontsize=5.5)
    axB.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axB.set_axisbelow(True)
    tag_axis(
        axB,
        "B",
        "Scale of the open commons & PubChem sync",
        f"Snapshot {n['snapshot']} · {s['zenodo_records']} CC0 Zenodo archival releases",
        x_tag=-0.52,
        y_title=1.22,
        y_sub=1.09,
    )

    # Panel C: Multi-tool post-hoc structure recovery vs. prototype 2027 SI SMILES on 22 recent JNP compounds
    axC = fig.add_subplot(gs[1, 1])
    rec_rows = {r["method"]: r for r in read_tsv("data/raw/structure_recovery_summary.tsv")}

    def _hits(key: str) -> str:
        r = rec_rows[key]
        return f"{r['exact_hits']}/{r['n_total']} full · {r['planar_hits']}/{r['n_total']} planar"

    n_rec = rec_rows["smiles_2027"]["n_total"]
    methods_c = [
        ("Prototype 2027 SI SMILES (control)", "smiles_2027", WD_GREEN, f"{n_rec}/{n_rec} by construction"),
        ("All 5 post-hoc tools combined", "union_posthoc", WD_BLUE, _hits("union_posthoc")),
        ("ChEMBL 37 bioactivity lookup", "chembl", WD_BLUE, _hits("chembl")),
        ("DECIMER OCSR (2D drawings)", "decimer", TOL_AMBER, _hits("decimer")),
        ("PubChem PUG REST name lookup", "pubchem", WD_BLUE, _hits("pubchem")),
        (
            "NCI CIR & OPSIN name parsers",
            "cir",
            WD_RED,
            f"{rec_rows['cir']['exact_hits']}/{n_rec} CIR · {rec_rows['opsin']['exact_hits']}/{n_rec} OPSIN "
            f"({n['opsin_fail_pct']}% fail on {n['opsin_total'] / 1e6:.2f}M)",
        ),
    ][::-1]

    y_c = np.arange(len(methods_c))
    for idx, (_m_lbl, m_key, m_col, m_note) in enumerate(methods_c):
        r_m = rec_rows[m_key]
        p_pct = float(r_m["planar_pct"])
        e_pct = float(r_m["exact_pct"])
        # Light track to planar recovery, solid stem to full-InChIKey recovery
        if p_pct > e_pct:
            axC.plot([e_pct, p_pct], [idx, idx], color=m_col, lw=1.1, ls="--", alpha=0.65, zorder=2)
            axC.scatter(
                [p_pct],
                [idx],
                facecolor="white",
                edgecolor=m_col,
                linewidth=1.1,
                s=26,
                zorder=3,
            )
        axC.plot([0, e_pct], [idx, idx], color=m_col, lw=1.7, zorder=2)
        axC.scatter([e_pct], [idx], color=m_col, edgecolor="white", linewidth=0.5, s=34, zorder=4)

        x_txt = max(p_pct, e_pct) + 6.5
        axC.text(
            x_txt,
            idx,
            m_note,
            va="center",
            ha="left",
            fontsize=4.75,
            fontweight="bold" if m_key in ("smiles_2027", "union_posthoc") else "normal",
            color=WD_GREEN if m_key == "smiles_2027" else (WD_RED if m_key == "cir" else INK),
        )

    axC.set_yticks(y_c)
    axC.set_yticklabels([m[0] for m in methods_c], fontsize=5.05, fontweight="bold")
    axC.set_xlim(-2, 202)
    axC.set_ylim(-0.55, len(methods_c) - 0.35)
    axC.set_xticks([0, 25, 50, 75, 100])
    axC.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=5.4)
    axC.set_xlabel("Recovery across 22 recent JNP compounds (2023–2026)", fontsize=5.5)
    axC.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axC.set_axisbelow(True)
    axC.legend(
        handles=[
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_BLUE,
                markeredgecolor="white",
                markersize=5.2,
                label="Full InChIKey (27-char)",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor="white",
                markeredgecolor=WD_BLUE,
                markeredgewidth=1.1,
                markersize=5.0,
                label="Planar constitution only (1st block)",
            ),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.22),
        ncol=2,
        frameon=False,
        fontsize=4.9,
        handletextpad=0.3,
        columnspacing=0.8,
    )
    tag_axis(
        axC,
        "C",
        "Post-hoc recovery vs. prototype 2027 SI SMILES",
        f"{n['rec_n']} recent JNP natural products (plus {n['opsin_total'] / 1e6:.2f}M Wikidata labels in OPSIN)",
        x_tag=-0.52,
        y_title=1.18,
        y_sub=1.06,
    )

    save_figure(fig, "figure3_generations")


# ---------------------------------------------------------------------------
# Figure 4: What is known and what is missing (4 panels)
# ---------------------------------------------------------------------------
def build_figure4() -> None:
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 13.4 / 2.54))
    gs = gridspec.GridSpec(2, 2, figure=fig, hspace=0.56, wspace=0.46)

    # Panel A: Clade coverage vs medicinal plants
    axA = fig.add_subplot(gs[0, 0])
    groups = ["Vascular plants", "Fungi", "Bacteria", "Animals", "Medicinal plants"][::-1]
    pcts = [
        float(n["plant_pct"]),
        float(n["fungi_pct"]),
        float(n["bacteria_pct"]),
        float(n["animals_pct"]),
        float(n["medicinal_inv_pct"]),
    ][::-1]
    invs = [
        int(n["plant_investigated"]),
        int(n["fungi_inv"]),
        int(n["bacteria_inv"]),
        int(n["animals_inv"]),
        int(n["medicinal"]),
    ][::-1]
    tots = [
        int(n["plant_species"]),
        155600,
        43800,
        1580000,
        int(n["medicinal_all"]),
    ][::-1]
    cols_a = [TOL_AMBER if g_lbl == "Medicinal plants" else WD_GREEN for g_lbl in groups]
    y_a = np.arange(len(groups))
    axA.barh(y_a, pcts, height=0.58, color=cols_a)
    for idx, (p_val, inv_val, tot_val) in enumerate(zip(pcts, invs, tots)):
        axA.text(
            p_val + 0.9,
            idx,
            f"{p_val}% ({inv_val:,} / {tot_val:,} spp.)",
            va="center",
            ha="left",
            fontsize=5.1,
            color=INK,
        )
    axA.set_yticks(y_a)
    axA.set_yticklabels(groups, fontsize=5.6)
    axA.set_xlim(0, 66)
    axA.set_xticks([0, 10, 20, 30, 40, 50])
    axA.set_xticklabels([f"{x}%" for x in [0, 10, 20, 30, 40, 50]], fontsize=5.5)
    axA.set_xlabel("Species chemically investigated in the commons", fontsize=5.8)
    axA.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axA.set_axisbelow(True)
    axA.legend(
        handles=[
            Patch(facecolor=WD_GREEN, label="All species in clade"),
            Patch(facecolor=TOL_AMBER, label="Documented medicinal plants (10.9\u00d7 enriched)"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.22),
        ncol=2,
        frameon=False,
        fontsize=5.1,
        handlelength=1.0,
    )
    tag_axis(
        axA,
        "A",
        "Taxonomic coverage across clades",
        f"{fmt(n['taxa'])} studied taxa · {n['iso_pct']}% stereodefined · {n['qual_pct']}% with a context qualifier",
        x_tag=-0.24,
    )

    # Panel B: Two power-law tails (log-log) with direct leader-line pointers to k=1 singletons
    axB = fig.add_subplot(gs[0, 1])
    cpt = read_tsv("data/processed/export_compounds_per_taxon.tsv")
    tpc = read_tsv("data/processed/export_taxa_per_compound.tsv")
    x_cpt = np.array([float(r["n_compounds"]) for r in cpt])
    y_cpt = np.array([float(r["taxa"]) for r in cpt])
    x_tpc = np.array([float(r["n_taxa"]) for r in tpc])
    y_tpc = np.array([float(r["compounds"]) for r in tpc])

    axB.scatter(x_cpt, y_cpt, s=9, color=WD_BLUE, alpha=0.72, label="Compounds/taxon (48% \u2264 5)")
    axB.scatter(x_tpc, y_tpc, s=9, color=WD_RED, alpha=0.72, label="Taxa/compound (73% in 1 taxon)")

    # Highlight the two k=1 singleton points with larger ringed markers
    axB.scatter([1.0], [float(n["cpd_single"])], s=28, facecolor=WD_RED, edgecolor="white", linewidth=0.6, zorder=5)
    axB.scatter([1.0], [float(n["taxa_single"])], s=28, facecolor=WD_BLUE, edgecolor="white", linewidth=0.6, zorder=5)

    # Log-log linear fits
    for xv, yv, col in [(x_cpt, y_cpt, WD_BLUE), (x_tpc, y_tpc, WD_RED)]:
        m, b = np.polyfit(np.log10(xv), np.log10(yv), 1)
        x_line = np.logspace(np.log10(xv.min()), np.log10(xv.max()), 50)
        y_line = (10**b) * (x_line**m)
        axB.plot(x_line, y_line, color=col, ls="--", lw=0.85)

    axB.set_xscale("log")
    axB.set_yscale("log")
    axB.set_xticks([1, 10, 100, 1000, 5000])
    axB.set_xticklabels(["1", "10", "100", "1,000", "5,000"], fontsize=5.5)
    axB.set_yticks([1, 10, 100, 1000, 10000, 100000])
    axB.set_yticklabels(["1", "10", "100", "1,000", "10,000", "100,000"], fontsize=5.5)
    axB.set_xlabel("Degree k (compounds/taxon or taxa/compound, log10)", fontsize=5.8)
    axB.set_ylabel("Count (log10)", fontsize=5.8)
    axB.grid(True, which="major", color="#EBEBEB", linewidth=0.45)
    axB.set_axisbelow(True)

    # Direct leader-line pointers to the exact k=1 points
    axB.annotate(
        f"k = 1: {fmt(n['cpd_single'])} compounds ({n['cpd_single_pct']}%)\nreported in only 1 organism",
        xy=(1.08, float(n["cpd_single"])),
        xytext=(3.8, 52000),
        fontsize=5.1,
        fontweight="bold",
        color=WD_RED,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_RED, lw=0.65),
    )
    axB.annotate(
        f"k = 1: {fmt(n['taxa_single'])} taxa ({n['taxa_single_pct']}%) have 1 cpd;\n{n['taxa_le5_pct']}% have \u2264 5 compounds",
        xy=(1.08, float(n["taxa_single"])),
        xytext=(12.0, 1100),
        fontsize=5.0,
        fontweight="bold",
        color=WD_BLUE,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_BLUE, lw=0.65),
    )
    axB.legend(
        loc="upper center",
        bbox_to_anchor=(0.48, -0.22),
        ncol=2,
        frameon=False,
        fontsize=5.1,
        handletextpad=0.3,
    )
    tag_axis(
        axB,
        "B",
        "Two power-law tails of natural products knowledge",
        "Why reporting known compounds alongside new ones matters",
        x_tag=-0.20,
    )

    # Panel C: Four bidirectional nomenclatural switches
    axC = fig.add_subplot(gs[1, 0])
    sw_rows = read_tsv("data/raw/15_nomenclature_four_switches.tsv")
    sw_labels = [
        "Taxonomic synonym\n(P1420 / P12763)",
        "Basionym\n(P566 / P12766)",
        "Protonym\n(P1403 / P12765)",
        "Replacement name\n(P694 / P12764)",
    ][::-1]
    sw_ex = [
        f"e.g., Leontopodium nivale (0 \u2192 {n['edelweiss_uni']} cpds)",
        f"e.g., Houpoea officinalis (0 \u2192 {n['magnolia_bas']} cpds)",
        f"e.g., Gonyaulax tamarensis ({n['dino_old']} \u2192 {n['dino_uni']} cpds)",
        f"e.g., Salvia rosmarinus ({g['E_new']} \u2192 {g['E_unified']} cpds)",
    ][::-1]
    sw_occ = [int(r["?occurrences_only_under_linked_name"]) for r in sw_rows][::-1]
    sw_tax = [int(r["?taxa"]) for r in sw_rows][::-1]
    y_c = np.arange(len(sw_labels))
    axC.barh(y_c, sw_occ, height=0.56, color=WD_BLUE)
    for idx, (occ_v, tax_v, ex_txt) in enumerate(zip(sw_occ, sw_tax, sw_ex)):
        axC.text(
            occ_v + 4200,
            idx + 0.11,
            f"{occ_v:,} occ. ({tax_v:,} taxa)",
            va="center",
            ha="left",
            fontsize=5.2,
            fontweight="bold",
            color=INK,
        )
        axC.text(
            occ_v + 4200,
            idx - 0.15,
            ex_txt,
            va="center",
            ha="left",
            fontsize=4.7,
            fontstyle="italic",
            color=WD_GREY,
        )
    axC.set_yticks(y_c)
    axC.set_yticklabels(sw_labels, fontsize=5.4)
    axC.set_xlim(0, 385000)
    axC.set_xticks([0, 100000, 200000])
    axC.set_xticklabels(["0", "100,000", "200,000"], fontsize=5.5)
    axC.set_xlabel("Compound occurrences stored only under linked name", fontsize=5.8)
    axC.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axC.set_axisbelow(True)
    tag_axis(
        axC,
        "C",
        "Four bidirectional nomenclatural switches",
        "Occurrences missed without 8-predicate synonym closure",
        x_tag=-0.24,
    )

    # Panel D: Vernacular reach across 330 languages (clean unboxed annotation)
    axD = fig.add_subplot(gs[1, 1])
    lang_rows = read_tsv("data/raw/03_vernacular_languages.tsv")[:10]
    lang_map = {
        "en": "English",
        "zh": "Chinese",
        "zh-hans": "Chinese (Simplified)",
        "de": "German",
        "fr": "French",
        "sv": "Swedish",
        "nl": "Dutch",
        "fi": "Finnish",
        "ru": "Russian",
        "pl": "Polish",
        "es": "Spanish",
        "ja": "Japanese",
        "pt": "Portuguese",
        "cs": "Czech",
        "sl": "Slovene",
        "cy": "Welsh",
    }
    l_keys = list(lang_rows[0].keys())
    l_names = [lang_map.get(unq(r[l_keys[0]]), unq(r[l_keys[0]])) for r in lang_rows][::-1]
    l_vals = [int(r[l_keys[1]]) for r in lang_rows][::-1]
    y_d = np.arange(len(l_names))
    axD.barh(y_d, l_vals, height=0.58, color=WD_GREEN)
    for idx, v in enumerate(l_vals):
        axD.text(v + 280, idx, f"{v:,}", va="center", ha="left", fontsize=5.2, color=INK)
    axD.set_yticks(y_d)
    axD.set_yticklabels(l_names, fontsize=5.4)
    axD.set_xlim(0, 23000)
    axD.set_xticks([0, 5000, 10000, 15000, 20000])
    axD.set_xticklabels(["0", "5,000", "10,000", "15,000", "20,000"], fontsize=5.5)
    axD.set_xlabel("Chemically investigated taxa with vernacular names", fontsize=5.8)
    axD.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axD.set_axisbelow(True)

    # Clean, unboxed quantitative comparison in the lower-right open canvas of Panel D
    axD.plot([7600, 7600], [0.15, 3.35], color=WD_RED, lw=1.6, solid_capstyle="butt")
    axD.text(
        8050,
        2.95,
        "Statement query (p:P1843/ps:P1843):",
        ha="left",
        va="center",
        fontsize=4.9,
        fontweight="bold",
        color=WD_RED,
    )
    axD.text(
        8050,
        1.55,
        f"{fmt(n['vern_statement_names'])} names vs. {fmt(n['vern_truthy_names'])} truthy\n"
        f"Rescues {fmt(n['vern_hidden_names'])} rank-masked names\n"
        f"(e.g., Gentiana lutea: {n['gentiana_statements']} names vs. {n['gentiana_truthy']})",
        ha="left",
        va="center",
        fontsize=4.7,
        color=INK,
        linespacing=1.18,
    )
    tag_axis(
        axD,
        "D",
        f"Vernacular reach across {n['vern_langs']} languages (top 10)",
        f"{fmt(n['vern_taxa'])} studied taxa ({n['vern_pct']}%) carry vernacular names (P1843)",
        x_tag=-0.20,
    )

    save_figure(fig, "figure4_known")


# ---------------------------------------------------------------------------
# Figure 5: The flow stops, JNP coverage & recovery, and Top 10 journals
# ---------------------------------------------------------------------------
def build_figure5() -> None:
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 7.0 / 2.54))
    gs = gridspec.GridSpec(1, 3, figure=fig, width_ratios=[0.96, 1.02, 1.22], wspace=0.72)

    # Panel A: New pairs by year of first report (clean leader lines, zero boxed text)
    axA = fig.add_subplot(gs[0, 0])
    yr_rows = [r for r in read_tsv("data/processed/export_pairs_by_year.tsv") if int(r["year"]) >= 1950]
    years_a = [int(r["year"]) for r in yr_rows]
    pairs_a = [int(r["new_pairs"]) for r in yr_rows]
    peak_idx = int(np.argmax(pairs_a))
    peak_yr = years_a[peak_idx]
    peak_val = pairs_a[peak_idx]

    axA.axvspan(2002.5, 2022.0, color=TINT_GREY, alpha=0.65, zorder=0)
    axA.axvspan(2022.0, 2026.8, color=TINT_RED, alpha=0.85, zorder=0)
    axA.bar(years_a, pairs_a, width=0.82, color=WD_GREEN, zorder=2)
    axA.axvline(2002.0, color=WD_GREY, ls=":", lw=0.70, zorder=3)
    axA.axvline(2022.0, color=WD_RED, ls="--", lw=0.75, zorder=3)

    axA.annotate(
        f"{peak_yr} peak\n({peak_val:,} pairs)",
        xy=(peak_yr, peak_val),
        xytext=(1952.5, peak_val * 0.90),
        ha="left",
        va="center",
        fontsize=4.6,
        fontweight="bold",
        color=INK,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_GREY, lw=0.55),
    )
    axA.annotate(
        "20-yr curation lag\n(after 2002/2012)",
        xy=(2014.0, 7500),
        xytext=(1952.5, peak_val * 0.62),
        ha="left",
        va="center",
        fontsize=4.5,
        fontweight="bold",
        color=WD_GREY,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_GREY, lw=0.55),
    )
    axA.annotate(
        f"Post-2022 halt:\n{n['pairs_2023_2026']} pairs (2023–26)",
        xy=(2024.0, 500),
        xytext=(1952.5, peak_val * 0.34),
        ha="left",
        va="center",
        fontsize=4.5,
        fontweight="bold",
        color=WD_RED,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_RED, lw=0.6),
    )

    axA.set_xlim(1949, 2028)
    axA.set_ylim(0, peak_val * 1.10)
    axA.set_xticks([1950, 1965, 1980, 1995, 2010, 2025])
    axA.set_xticklabels(["1950", "1965", "1980", "1995", "2010", "2025"], fontsize=5.2)
    axA.set_yticks([0, 10000, 20000, 30000])
    axA.set_yticklabels(["0", "10,000", "20,000", "30,000"], fontsize=5.2)
    axA.set_xlabel("Year of first report", fontsize=5.6)
    axA.set_ylabel("New referenced pairs", fontsize=5.6)
    axA.yaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axA.set_axisbelow(True)
    tag_axis(
        axA,
        "A",
        "New organism–structure pairs",
        f"{fmt(n['pairs'])} pairs across {fmt(n['taxa'])} taxa",
        x_tag=-0.28,
        y_title=1.16,
        y_sub=1.06,
    )

    # Panel B: JNP coverage in the commons (empirical data only, no projection)
    axB = fig.add_subplot(gs[0, 1])
    cr_map = {int(r["year"]): int(r["articles"]) for r in read_tsv("data/raw/crossref_jnp_articles_by_year.tsv") if r["year"].strip()}
    lt_map = {int(r["year"]): int(r["jnp_references"]) for r in read_tsv("data/processed/export_jnp_refs_by_year.tsv") if r["year"].strip()}
    j_years = sorted(y for y, art in cr_map.items() if y >= 1979 and art > 0)
    j_cov = [min(1.05, lt_map.get(y, 0) / cr_map[y]) * 100.0 for y in j_years]

    axB.axvspan(1998, 2010, color=TINT_GREEN, alpha=0.85, zorder=0)
    axB.axvspan(2010, 2022.0, color=TINT_GREY, alpha=0.65, zorder=0)
    axB.axvspan(2022.0, 2026.8, color=TINT_RED, alpha=0.85, zorder=0)

    axB.plot(j_years, j_cov, color=INK, lw=0.9, zorder=2)
    for y_val, c_val in zip(j_years, j_cov):
        axB.scatter([y_val], [c_val], color=WD_RED if y_val in (2005, 2026) else INK, s=6.5, zorder=3)

    # Unboxed Subtortin A structure inset sitting cleanly on white canvas above the 1990 curve
    add_rdkit_svg_inset(
        axB,
        "subtortin_a",
        bounds=(0.01, 0.58, 0.35, 0.24),
        lw_scale=0.19,
        box_facecolor=None,
        box_edgecolor=None,
        box_alpha=0.0,
        caption="Subtortin A (JNP 2026)",
        caption_color=WD_GREY,
        caption_size=3.7,
    )

    axB.text(
        1997.0,
        93.5,
        f"1998–2010:\n{n['jnp_cov_9804']}–{n['jnp_cov_0610']}% cited",
        ha="right",
        va="center",
        fontsize=4.5,
        fontweight="bold",
        color=WD_GREEN,
        linespacing=1.15,
    )
    axB.text(2014.5, 97, "2005 (>100%:\narchive dates)", ha="center", va="center", fontsize=4.3, color=WD_GREY)
    axB.annotate(
        f"2016–20: {n['jnp_cov_1620']}%\n(DB lag)",
        xy=(2018.0, 24.0),
        xytext=(2001.0, 31.0),
        ha="center",
        va="center",
        fontsize=4.5,
        fontweight="bold",
        color=WD_GREY,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_GREY, lw=0.55),
    )
    axB.annotate(
        f"2023–2026: {n['jnp_cov_2326']}%\n({n['jnp_refs_2326']}/{fmt(n['jnp_articles_2326'])} articles)",
        xy=(2024.5, 1.2),
        xytext=(2002.0, 11.0),
        ha="center",
        va="center",
        fontsize=4.6,
        fontweight="bold",
        color=WD_RED,
        linespacing=1.12,
        arrowprops=dict(arrowstyle="->", color=WD_RED, lw=0.6),
    )

    axB.set_xlim(1978, 2027.5)
    axB.set_ylim(0, 108)
    axB.set_xticks([1980, 1995, 2010, 2025])
    axB.set_xticklabels(["1980", "1995", "2010", "2025"], fontsize=5.2)
    axB.set_yticks([0, 25, 50, 75, 100])
    axB.set_yticklabels([f"{x}%" for x in [0, 25, 50, 75, 100]], fontsize=5.2)
    axB.set_xlabel("Publication year", fontsize=5.6)
    axB.set_ylabel("JNP articles cited (%)", fontsize=5.6)
    axB.yaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axB.set_axisbelow(True)
    tag_axis(
        axB,
        "B",
        "JNP coverage in the commons",
        f"{fmt(n['jnp_pairs'])} pairs in {fmt(n['jnp_refs'])} JNP articles ({n['jnp_pct']}%)",
        x_tag=-0.22,
        y_title=1.16,
        y_sub=1.06,
    )

    # Panel C: Top 10 journals in the commons
    axC = fig.add_subplot(gs[0, 2])
    j_rows = read_tsv("data/processed/export_journals.tsv")[:10][::-1]
    j_short = {
        "Phytochemistry": "Phytochemistry",
        "Journal of Natural Products": "J. Nat. Prod.",
        "Chemical & Pharmaceutical Bulletin": "Chem. Pharm. Bull.",
        "Planta Medica": "Planta Med.",
        "Chemistry of Natural Compounds": "Chem. Nat. Compd.",
        "Journal of Agricultural and Food Chemistry": "J. Agric. Food Chem.",
        "Biochemical Systematics and Ecology": "Biochem. Syst. Ecol.",
        "The Journal of essential oil research": "J. Essent. Oil Res.",
        "Tetrahedron": "Tetrahedron",
        "The Journal of Antibiotics": "J. Antibiot.",
    }
    j_lbls = [j_short.get(r["journal"], r["journal"]) for r in j_rows]
    j_pairs = [int(r["pairs"]) for r in j_rows]
    j_refs = [int(r["references_"]) for r in j_rows]
    j_cols = [WD_RED if r["journal"] == "Journal of Natural Products" else WD_BLUE for r in j_rows]

    y_c = np.arange(len(j_lbls))
    axC.barh(y_c, j_pairs, height=0.60, color=j_cols)
    for idx, (p_v, r_v) in enumerate(zip(j_pairs, j_refs)):
        axC.text(p_v + 3500, idx, f"{p_v:,} ({r_v:,} refs)", va="center", ha="left", fontsize=4.9, color=INK)
    axC.set_yticks(y_c)
    axC.set_yticklabels(j_lbls, fontsize=5.2, fontstyle="italic")
    axC.set_xlim(0, 285000)
    axC.set_xticks([0, 75000, 150000])
    axC.set_xticklabels(["0", "75,000", "150,000"], fontsize=5.2)
    axC.set_xlabel("Referenced organism–structure pairs", fontsize=5.6)
    axC.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axC.set_axisbelow(True)
    tag_axis(
        axC,
        "C",
        "Top 10 journals in the commons",
        f"Phytochemistry & JNP supply {n['top2_journal_pct']}% of pairs",
        x_tag=-0.30,
        y_title=1.16,
        y_sub=1.06,
    )

    save_figure(fig, "figure5_flow")


# ---------------------------------------------------------------------------
# Figure 6: Publication-time curation architecture & Cleveland dumbbell targets
# ---------------------------------------------------------------------------
def build_figure6() -> None:
    apply_style()
    fig = plt.figure(figsize=(18.0 / 2.54, 8.8 / 2.54))
    gs = gridspec.GridSpec(1, 2, figure=fig, width_ratios=[1.16, 1.0], wspace=0.66)

    # ------------------------------------------------------------------
    # Panel A: Clean 3-tier vertical architecture on white canvas
    # (Full horizontal width for each stage -> zero text collisions)
    # ------------------------------------------------------------------
    axA = fig.add_subplot(gs[0, 0])
    axA.set_xlim(0, 10)
    axA.set_ylim(0, 10)
    axA.axis("off")

    # Tier 1 (y = 6.95 .. 9.75): 2027 Author SI Spreadsheet
    axA.plot([0.05, 9.95], [9.68, 9.68], color=WD_RED, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.05,
        9.22,
        "1. AUTHOR 2027 SI SPREADSHEET (SMILES + SOURCE ORGANISM)",
        fontsize=4.8,
        fontweight="bold",
        color=WD_RED,
        va="center",
    )

    si_fields = [
        ("name/smiles:", "1 (Subtortin A) \u00b7 CC(=O)O[C@@H]1...", WD_RED),
        ("organism:", "Cortinarius subtortus \u2192 wd:Q10475342", WD_BLUE),
        ("doi:", "10.1021/acs.jnatprod.6c00850 (pr:P248)", WD_BLUE),
        ("context:", "dwc:PreservedSpecimen \u00b7 FAO:0000012 \u00b7 CHMO:0000591", WD_GREY),
    ]
    for idx, (col_k, col_v, dot_c) in enumerate(si_fields):
        yy = 8.58 - idx * 0.46
        axA.scatter([0.16], [yy], color=dot_c, s=11, zorder=3)
        axA.text(0.34, yy, col_k, fontsize=4.0, family="monospace", fontweight="bold", color=INK, va="center")
        axA.text(2.24, yy, col_v, fontsize=3.95, color=WD_GREY, va="center")

    add_rdkit_svg_inset(
        axA,
        "subtortin_a",
        bounds=(0.70, 0.70, 0.30, 0.24),
        lw_scale=0.19,
        box_facecolor=None,
        box_edgecolor=None,
    )

    # Downward arrow Tier 1 -> Tier 2
    axA.annotate(
        "",
        xy=(5.0, 6.26),
        xytext=(5.0, 6.82),
        arrowprops=dict(arrowstyle="-|>,head_length=0.24,head_width=0.15", color=TOL_AMBER, lw=0.95),
    )

    # Tier 2 (y = 3.35 .. 6.22): Pre-submission audit (`lotus curate`)
    axA.plot([0.05, 9.95], [6.18, 6.18], color=TOL_AMBER, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.05,
        5.74,
        "2. PRE-SUBMISSION AUDIT \u00b7 lotus curate (WASM & CLI, NO --apply)",
        fontsize=4.8,
        fontweight="bold",
        color=INK,
        va="center",
    )
    axA.text(
        0.05,
        5.26,
        "SMILES \u2192 InChIKey (P235) \u00b7 4-switch taxon (P225/P1843) \u00b7 ORCID QuickStatements (P496)",
        fontsize=3.95,
        color=WD_GREY,
        va="center",
    )

    states = [
        ("existing_complete", f"{n['curate_complete']}/{n['curate_rows']} JNP demo", WD_GREEN),
        ("existing_updates", "add P703 / P248", WD_BLUE),
        ("new_compound", "mint item + P235", "#996600"),
        ("pending_deps", "await taxon QID", WD_GREY),
        ("not_checked", "offline (--offline)", WD_GREY),
        ("error", "halted safely", WD_RED),
    ]
    for idx, (st_code, st_desc, st_col) in enumerate(states):
        col_idx = idx % 3
        row_idx = idx // 3
        xx = 0.16 + col_idx * 3.32
        yy = 4.55 - row_idx * 0.68
        axA.scatter([xx], [yy], color=st_col, s=11, zorder=3)
        axA.text(xx + 0.18, yy + 0.08, st_code, fontsize=3.9, family="monospace", fontweight="bold", color=st_col, va="center")
        axA.text(xx + 0.18, yy - 0.18, st_desc, fontsize=3.7, color=WD_GREY, va="center")

    # Downward arrow Tier 2 -> Tier 3
    axA.annotate(
        "",
        xy=(5.0, 2.76),
        xytext=(5.0, 3.32),
        arrowprops=dict(arrowstyle="-|>,head_length=0.24,head_width=0.15", color=WD_GREEN, lw=0.95),
    )

    # Tier 3 (y = 0.05 .. 2.72): Day-One Linked Reuse across 5 Doors
    axA.plot([0.05, 9.95], [2.68, 2.68], color=WD_GREEN, lw=1.5, solid_capstyle="butt")
    axA.text(
        0.05,
        2.24,
        "3. DAY-ONE LINKED COMMONS \u00b7 Compound (P235) \u2192 P703 \u2192 Taxon \u2192 P248 \u2192 DOI",
        fontsize=4.65,
        fontweight="bold",
        color=WD_GREEN,
        va="center",
    )

    doors_out = [
        ("LOTUS Explorer", "4-switch search & RDF", WD_GREEN, 0.05, 1.58),
        ("PubChem Sec. 13", f"{s['pubchem_annotations']} synced links", WD_BLUE, 3.45, 1.58),
        ("NP Graphs & MS", "ENPKG, METRIN, TIS", WD_GREEN, 6.85, 1.58),
        ("Direct SPARQL", "QLever & WDQS endpoints", WD_GREY, 0.05, 0.82),
        ("SPARQL Catalogue", f"{n['catalogue_total']} SHACL templates", WD_RED, 3.45, 0.82),
        ("Living Curation", "revisions P2241 & P1843", TOL_AMBER, 6.85, 0.82),
    ]
    for d_title, d_sub, d_col, xx, yy in doors_out:
        axA.plot([xx, xx], [yy - 0.24, yy + 0.24], color=d_col, lw=1.4)
        axA.text(xx + 0.16, yy + 0.10, d_title, fontsize=4.1, fontweight="bold", color=INK, va="center")
        axA.text(xx + 0.16, yy - 0.15, d_sub, fontsize=3.7, color=WD_GREY, va="center")

    axA.text(
        0.05,
        0.15,
        "Iterative reuse: powers next isolation & dereplication campaign across the tree of life",
        ha="left",
        va="center",
        fontsize=4.0,
        fontweight="bold",
        color=WD_BLUE,
    )

    tag_axis(
        axA,
        "A",
        "From 2027 Supporting Information to the commons",
        "Pre-submission validation (lotus curate) and day-one linked open data propagation",
        x_tag=-0.06,
        y_title=1.12,
        y_sub=1.04,
    )

    # ------------------------------------------------------------------
    # Panel B: 2026 Empirical Baseline vs. 2030 Target (Cleveland dumbbell plot)
    # ------------------------------------------------------------------
    axB = fig.add_subplot(gs[0, 1])
    metrics_lbl = [
        "Recent JNP articles\nin commons (2023–2026)",
        "Occurrences with any\ncontext qualifier",
        "Vascular plant species\nchemically represented",
        "Fungi & bacteria species\nchemically represented",
        "Compounds with full\n3D stereochemistry",
    ][::-1]
    base_pct = [float(x) for x in (n["jnp_cov_2326"], n["qual_pct"], n["plant_pct"], n["fungi_bacteria_pct"], n["iso_pct"])][::-1]
    targ_pct = [90.0, 50.0, 15.0, 10.0, 95.0][::-1]
    base_short = [
        f"{n['jnp_cov_2326']}% ({n['jnp_refs_2326']}/{fmt(n['jnp_articles_2326'])})",
        f"{n['qual_pct']}% ({n['qual_statements']} pairs)",
        f"{n['plant_pct']}% ({fmt(n['plant_investigated'])} spp.)",
        f"{n['fungi_bacteria_pct']}% ({fmt(int(n['fungi_inv']) + int(n['bacteria_inv']))} spp.)",
        f"{n['iso_pct']}% ({fmt(n['iso_compounds'])} cpds)",
    ][::-1]
    targ_short = [
        ">90% (automated SI)",
        ">50% (organ column)",
        ">15% (+known cpds)",
        ">10% (+NP Atlas/GNPS)",
        ">95% (isomeric SMILES)",
    ][::-1]

    y_pos = np.arange(len(metrics_lbl))
    for idx in range(len(metrics_lbl)):
        b_val = base_pct[idx]
        t_val = targ_pct[idx]
        # Full 0-100% subtle background track
        axB.plot([0, 100], [idx, idx], color="#F0F0F0", lw=2.5, solid_capstyle="round", zorder=1)
        # Active connecting segment / arrow from 2026 baseline to 2030 target
        if t_val - b_val > 12.0:
            axB.annotate(
                "",
                xy=(t_val - 2.0, idx),
                xytext=(b_val + 2.0, idx),
                arrowprops=dict(arrowstyle="-|>,head_length=0.22,head_width=0.13", color=WD_GREEN, lw=1.25),
                zorder=2,
            )
        else:
            axB.plot([b_val, t_val], [idx, idx], color=WD_GREEN, lw=1.25, zorder=2)
        axB.scatter([b_val], [idx], color=WD_RED, edgecolor="white", linewidth=0.55, s=30, zorder=4)
        axB.scatter([t_val], [idx], color=WD_GREEN, edgecolor="white", linewidth=0.55, s=34, zorder=4)

        # Clean label placement above/beside the dots
        axB.text(
            b_val,
            idx + 0.24,
            base_short[idx],
            ha="left" if b_val < 50 else "right",
            va="bottom",
            fontsize=4.65,
            fontweight="bold",
            color=WD_RED,
        )
        axB.text(
            t_val + 3.0,
            idx - 0.02,
            targ_short[idx],
            ha="left",
            va="center",
            fontsize=4.75,
            fontweight="bold",
            color=WD_GREEN,
        )

    axB.set_yticks(y_pos)
    axB.set_yticklabels(metrics_lbl, fontsize=5.2, fontweight="bold")
    axB.set_xlim(-4, 168)
    axB.set_ylim(-0.45, len(metrics_lbl) - 0.35)
    axB.set_xticks([0, 25, 50, 75, 100])
    axB.set_xticklabels(["0%", "25%", "50%", "75%", "100%"], fontsize=5.4)
    axB.set_xlabel("Coverage / completeness (%)", fontsize=5.6)
    axB.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axB.set_axisbelow(True)
    axB.legend(
        handles=[
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_RED,
                markeredgecolor="none",
                markersize=5.5,
                label="2026 empirical baseline",
            ),
            Line2D(
                [0],
                [0],
                marker="o",
                color="none",
                markerfacecolor=WD_GREEN,
                markeredgecolor="none",
                markersize=5.5,
                label="2030 target with SI deposition",
            ),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.18),
        ncol=2,
        frameon=False,
        fontsize=5.2,
        handletextpad=0.3,
    )
    tag_axis(
        axB,
        "B",
        "Measured 2026 baseline vs. 2030 targets",
        "Five bottlenecks resolved by publication-time SI deposition",
        x_tag=-0.48,
        y_title=1.12,
        y_sub=1.04,
    )

    save_figure(fig, "figure6_circle")


if __name__ == "__main__":
    build_figure3()
    build_figure4()
    build_figure5()
    build_figure6()
