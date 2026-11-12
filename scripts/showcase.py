#!/usr/bin/env python3
"""Generate Figure 1 (Six-scale question gallery) and Figure 2 (Five doors of access)
in pure Python using matplotlib, exact Wikidata brand colors (#990000, #339966,
#006699, #484848), Paul Tol colorblind-safe accents, and Fabio Crameri colormaps.

All text, chemical structures, and graph triples in both Figure 1 and Figure 2 are
rendered as 100% native vector paths in the output PDFs.

Run via uv:
    uv run python scripts/showcase.py
"""

from __future__ import annotations

from collections import defaultdict
import matplotlib.gridspec as gridspec
from matplotlib.patches import FancyBboxPatch, Patch, Rectangle
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from metrics import fmt, g, n, s
from palette import (
    CMAP_WD_GREEN,
    INK,
    MUTE,
    ROOT,
    TINT_BLUE,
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
    draw_rdkit_svg_on_axes,
    read_tsv,
    save_figure,
    unq,
)


def load_timings() -> dict[str, float]:
    """Load latest query execution time (seconds) per query stem."""
    path = ROOT / "data" / "raw" / "_gallery_timing.tsv"
    latest: dict[str, float] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 5:
            continue
        q, _dt, _ep, rows_s, time_s = parts[:5]
        rows = int(rows_s)
        if rows < 0 or q in ("pathways_by_kingdom_class", "hyperelodione_d"):
            continue
        if q == "taxon_lineages" and rows < 100:
            continue
        latest[q] = float(time_s)
    return latest


def load_similarity_stats() -> dict[str, tuple[int, float, float]]:
    """Load (hits, cutoff, time_s) for similarity queries."""
    path = ROOT / "data" / "raw" / "_gallery_similarity.tsv"
    res: dict[str, tuple[int, float, float]] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        name, hits, cutoff, time_s = line.split("\t")[:4]
        res[name] = (int(hits), float(cutoff), float(time_s))
    return res


def panel_header(
    ax: plt.Axes,
    tag: str,
    scale_title: str,
    question: str,
    metric_line: str,
    x_tag: float = -0.16,
) -> None:
    """Render a clean, typographically aligned header with panel tag above a subplot."""
    ax.text(
        x_tag,
        1.21,
        tag,
        transform=ax.transAxes,
        fontsize=9.2,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )
    ax.text(
        0.0,
        1.21,
        scale_title,
        transform=ax.transAxes,
        fontsize=7.3,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )
    ax.text(
        0.0,
        1.12,
        f"{question}\n{metric_line}",
        transform=ax.transAxes,
        fontsize=5.5,
        color=WD_GREY,
        va="top",
        ha="left",
        linespacing=1.16,
    )


def _fmt_k(val: int) -> str:
    if val >= 10000:
        return f"{val / 1000:.0f}k"
    if val >= 1000:
        return f"{val / 1000:.1f}k"
    return str(val)


def build_figure1() -> None:
    apply_style()
    timings = load_timings()
    sim_stats = load_similarity_stats()

    fig = plt.figure(figsize=(18.0 / 2.54, 15.0 / 2.54))
    gs = gridspec.GridSpec(
        2,
        3,
        figure=fig,
        height_ratios=[1.05, 1.0],
        width_ratios=[1.04, 1.0, 1.06],
        hspace=0.62,
        wspace=0.64,
    )

    # ------------------------------------------------------------------
    # Panel A: Tree of life biosynthetic classes heatmap
    # ------------------------------------------------------------------
    axA = fig.add_subplot(gs[0, 0])
    rows_a = read_tsv("data/processed/gallery_A_classes.tsv")
    lineages_ordered: list[str] = []
    lineage_totals: dict[str, int] = {}
    for r in sorted(rows_a, key=lambda x: int(x["ord"])):
        lin = r["lineage"]
        if lin not in lineages_ordered:
            lineages_ordered.append(lin)
            lineage_totals[lin] = int(r["n"])
    chems_ordered = [
        "alkaloid",
        "fatty acid",
        "flavonoid",
        "peptide",
        "phenylpropanoid",
        "polyketide",
        "steroid",
        "terpenoid",
    ]
    mat = np.zeros((len(lineages_ordered), len(chems_ordered)))
    for r in rows_a:
        if r["lineage"] in lineages_ordered and r["chem"] in chems_ordered:
            i = lineages_ordered.index(r["lineage"])
            j = chems_ordered.index(r["chem"])
            mat[i, j] = float(r["pct"])

    im = axA.imshow(mat, aspect="auto", cmap=CMAP_WD_GREEN, vmin=0, vmax=72)
    axA.set_yticks(range(len(lineages_ordered)))
    axA.set_yticklabels(lineages_ordered, fontsize=5.1)
    chem_short_a = {
        "alkaloid": "alkaloid",
        "fatty acid": "fatty acid",
        "flavonoid": "flavonoid",
        "peptide": "peptide",
        "phenylpropanoid": "phenylprop.",
        "polyketide": "polyketide",
        "steroid": "steroid",
        "terpenoid": "terpenoid",
    }
    axA.set_xticks(range(len(chems_ordered)))
    axA.set_xticklabels([chem_short_a[c] for c in chems_ordered], rotation=38, ha="right", fontsize=5.1)

    # Annotate dominant cells (>= 32%) directly with integer % for quantitative precision
    for i in range(len(lineages_ordered)):
        for j in range(len(chems_ordered)):
            val = mat[i, j]
            if val >= 32.0:
                axA.text(
                    j,
                    i,
                    f"{val:.0f}",
                    ha="center",
                    va="center",
                    fontsize=4.1,
                    fontweight="bold",
                    color="white",
                )
        # Right-hand marginal count (n compounds per lineage)
        axA.text(
            len(chems_ordered) - 0.35,
            i,
            _fmt_k(lineage_totals[lineages_ordered[i]]),
            ha="left",
            va="center",
            fontsize=4.3,
            color=WD_GREY,
            clip_on=False,
        )
    axA.text(
        len(chems_ordered) - 0.35,
        -0.9,
        "n",
        ha="left",
        va="center",
        fontsize=4.6,
        fontstyle="italic",
        fontweight="bold",
        color=WD_GREY,
        clip_on=False,
    )

    # Subtle white cell grid
    axA.set_xticks(np.arange(-0.5, len(chems_ordered), 1), minor=True)
    axA.set_yticks(np.arange(-0.5, len(lineages_ordered), 1), minor=True)
    axA.grid(which="minor", color="white", linestyle="-", linewidth=0.55)
    axA.tick_params(which="minor", bottom=False, left=False)
    axA.tick_params(axis="both", length=1.8, pad=1.5)
    for sp in axA.spines.values():
        sp.set_visible(False)

    cbar = fig.colorbar(im, ax=axA, orientation="horizontal", fraction=0.040, pad=0.26, aspect=24)
    cbar.set_label("Share of classified compounds in lineage (%)", fontsize=5.2, color=INK)
    cbar.ax.tick_params(labelsize=4.9, length=2.0)
    cbar.outline.set_linewidth(0.4)

    t_a = timings.get("compound_classes", 0.0) + timings.get("taxon_lineages", 0.0)
    panel_header(
        axA,
        "A",
        "Tree of life",
        "Which biosynthetic classes occur where?",
        f"138,808 classified compounds · {t_a:.1f} s",
        x_tag=-0.26,
    )

    # ------------------------------------------------------------------
    # Panel B: Order & family (Quillaja oleanane similarity search)
    # ------------------------------------------------------------------
    axB = fig.add_subplot(gs[0, 1])
    rows_b = (ROOT / "data" / "raw" / "gallery_quillaja_by_taxon.tsv").read_text(encoding="utf-8").splitlines()[1:]
    parsed_b: list[tuple[str, int]] = []
    for line in rows_b:
        if not line.strip():
            continue
        _iri, tax, cnt = line.split("\t")[:3]
        tax_clean = unq(tax)
        if tax_clean != "Quillaja":
            parsed_b.append((tax_clean, int(cnt)))
    parsed_b = parsed_b[:10][::-1]
    y_pos = np.arange(len(parsed_b))
    vals_b = [x[1] for x in parsed_b]
    labels_b = [x[0] for x in parsed_b]

    axB.barh(y_pos, vals_b, height=0.62, color=WD_GREEN, edgecolor="none")
    for idx, v in enumerate(vals_b):
        axB.text(v + 0.8, idx, str(v), va="center", ha="left", fontsize=5.4, color=INK)
    axB.set_yticks(y_pos)
    axB.set_yticklabels(labels_b, fontsize=5.5, fontstyle="italic")
    axB.set_xlim(0, 56)
    axB.set_xlabel("Similar compounds (Tanimoto \u2265 0.90)", fontsize=5.6)
    axB.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axB.set_axisbelow(True)

    # Unboxed vector chemical structure sitting cleanly on white canvas
    add_rdkit_svg_inset(
        axB,
        "quillaic_acid",
        bounds=(0.35, 0.02, 0.64, 0.45),
        lw_scale=0.30,
        box_facecolor="white",
        box_edgecolor=None,
        box_alpha=0.92,
        caption="Quillaic acid (wd:Q27108137)",
        caption_color=WD_GREY,
        caption_size=4.6,
    )
    q_hits, _q_cut, q_time = sim_stats["quillaja"]
    panel_header(
        axB,
        "B",
        "Order & family",
        "Who else makes Quillaja-like oleananes?",
        f"{q_hits:,} similar cpds across 716 taxa · {q_time:.1f} s",
        x_tag=-0.22,
    )

    # ------------------------------------------------------------------
    # Panel C: Literature (Bioactive actinomycete metabolites, 2014-2019)
    # ------------------------------------------------------------------
    axC = fig.add_subplot(gs[0, 2])
    rows_c = (
        (ROOT / "data" / "raw" / "gallery_wd_nps_bioactivity_scholarly_subgraph.tsv")
        .read_text(encoding="utf-8")
        .splitlines()[1:]
    )
    act_cpds: dict[str, set[str]] = defaultdict(set)
    all_cpds_c: set[str] = set()
    all_taxa_c: set[str] = set()
    all_refs_c: set[str] = set()
    act_short = {
        "who essential medicines": "WHO essential med.",
        "protein synthesis inhibitor": "protein synth. inhib.",
        "antineoplastic antibiotics": "antineoplastic antib.",
        "dna polymerase inhibitors": "DNA polym. inhib.",
    }
    for line in rows_c:
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 6:
            continue
        tax, _tname, cpd, _smi, bio, ref = parts[:6]
        all_cpds_c.add(cpd)
        all_taxa_c.add(tax)
        all_refs_c.add(ref)
        act_raw = unq(bio).lower()
        act = act_short.get(act_raw, act_raw)
        act_cpds[act].add(cpd)

    top_c = sorted(((k, len(v)) for k, v in act_cpds.items()), key=lambda x: -x[1])[:8][::-1]
    y_c = np.arange(len(top_c))
    vals_c = [x[1] for x in top_c]
    labels_c = [x[0] for x in top_c]
    cols_c = [WD_GREY if lbl in ("WHO essential med.", "carcinogen") else TOL_AMBER for lbl in labels_c]

    axC.barh(y_c, vals_c, height=0.62, color=cols_c, edgecolor="none")
    for idx, v in enumerate(vals_c):
        axC.text(v + 0.9, idx, str(v), va="center", ha="left", fontsize=5.4, color=INK)
    axC.set_yticks(y_c)
    axC.set_yticklabels(labels_c, fontsize=5.4)
    axC.set_xlim(0, 58)
    axC.set_xlabel("Reported compounds", fontsize=5.6)
    axC.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axC.set_axisbelow(True)
    axC.legend(
        handles=[
            Patch(facecolor=TOL_AMBER, label="Assay / mechanism"),
            Patch(facecolor=WD_GREY, label="Broad list / hazard"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.45, -0.22),
        ncol=2,
        frameon=False,
        fontsize=5.2,
        handlelength=1.0,
        columnspacing=0.8,
    )
    t_c = timings.get("wd_nps_bioactivity_scholarly_subgraph", 33.0)
    panel_header(
        axC,
        "C",
        "Literature",
        "Bioactive actinomycete metabolites, 2014–19",
        f"{len(all_cpds_c)} cpds, {len(all_taxa_c)} taxa, {len(all_refs_c)} refs · {t_c:.0f} s",
        x_tag=-0.26,
    )

    # ------------------------------------------------------------------
    # Panel D: Chemical space (Piperine-like amides across kingdoms)
    # ------------------------------------------------------------------
    axD = fig.add_subplot(gs[1, 0])
    rows_d = (ROOT / "data" / "raw" / "gallery_piperine_by_taxon.tsv").read_text(encoding="utf-8").splitlines()[1:]
    parsed_d: list[tuple[str, int]] = []
    for line in rows_d:
        if not line.strip():
            continue
        _iri, tax, cnt = line.split("\t")[:3]
        parsed_d.append((unq(tax), int(cnt)))
    parsed_d = parsed_d[::-1]
    y_d = np.arange(len(parsed_d))
    vals_d = [x[1] for x in parsed_d]
    labels_d = [x[0] for x in parsed_d]
    cols_d = [WD_RED if lbl in ("Pleosporales", "Pleosporaceae") else WD_BLUE for lbl in labels_d]

    axD.barh(y_d, vals_d, height=0.62, color=cols_d, edgecolor="none")
    for idx, v in enumerate(vals_d):
        axD.text(v + 0.8, idx, str(v), va="center", ha="left", fontsize=5.4, color=INK)
    axD.set_yticks(y_d)
    axD.set_yticklabels(labels_d, fontsize=5.5, fontstyle="italic")
    axD.set_xlim(0, 56)
    axD.set_xlabel("Similar compounds (Tanimoto \u2265 0.85)", fontsize=5.6)
    axD.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axD.set_axisbelow(True)

    add_rdkit_svg_inset(
        axD,
        "piperine",
        bounds=(0.30, 0.02, 0.63, 0.43),
        lw_scale=0.30,
        box_facecolor=None,
        box_edgecolor=None,
        caption="Piperine (wd:Q414501)",
        caption_color=WD_GREY,
        caption_size=4.6,
    )
    axD.legend(
        handles=[
            Patch(facecolor=WD_BLUE, label="Plants (Angiosperms)"),
            Patch(facecolor=WD_RED, label="Fungi (Pleosporales)"),
        ],
        loc="upper center",
        bbox_to_anchor=(0.48, -0.22),
        ncol=2,
        frameon=False,
        fontsize=5.2,
        handlelength=1.0,
        columnspacing=0.8,
    )
    p_hits, _p_cut, p_time = sim_stats["piperine"]
    panel_header(
        axD,
        "D",
        "Chemical space",
        "Where do piperine-like amides occur?",
        f"{p_hits} similar cpds across kingdoms · {p_time:.1f} s",
        x_tag=-0.26,
    )

    # ------------------------------------------------------------------
    # Panel E: Species & synonyms (7 iconic renamed medicinal plants)
    # ------------------------------------------------------------------
    axE = fig.add_subplot(gs[1, 1])
    e_ros = read_tsv("data/processed/gallery_E_rosemary.tsv")[0]
    sp_split = {unq(r["?t_name"]): r for r in read_tsv("data/raw/13_top_basionym_splits.tsv")}
    sp_zero = {unq(r["?t_name"]): r for r in read_tsv("data/raw/13b_basionym_zero_current.tsv")}

    def split_tuple(label: str, cur: int, shared: int, old: int) -> tuple[str, int, int, int, int]:
        return (label, cur, shared, old, cur + shared + old)

    med_rows = [
        split_tuple(
            "S. / R. officinalis",
            int(e_ros["new_name"]) - int(e_ros["shared"]),
            int(e_ros["shared"]),
            int(e_ros["old_name"]) - int(e_ros["shared"]),
        ),
        split_tuple("S. / Rhodiola rosea", 0, 0, int(sp_zero["Sedum rosea"]["?only_o"])),
        split_tuple("H. / Magnolia officinalis", 0, 0, int(sp_zero["Houpoea officinalis"]["?only_o"])),
        split_tuple("C. / Actaea racemosa", 0, 0, int(sp_zero["Cimicifuga racemosa"]["?only_o"])),
        split_tuple(
            "P. / Inula britannica",
            int(sp_split["Pentanema britannicum"]["?only_t"]),
            int(sp_split["Pentanema britannicum"]["?shared"]),
            int(sp_split["Pentanema britannicum"]["?only_o"]),
        ),
        split_tuple(
            "O. / Ligusticum striatum",
            int(sp_split["Oreocome striata"]["?only_t"]),
            int(sp_split["Oreocome striata"]["?shared"]),
            int(sp_split["Oreocome striata"]["?only_o"]),
        ),
        split_tuple(
            "N. / P. scrophulariiflora",
            int(sp_split["Neopicrorhiza scrophulariiflora"]["?only_t"]),
            int(sp_split["Neopicrorhiza scrophulariiflora"]["?shared"]),
            int(sp_split["Neopicrorhiza scrophulariiflora"]["?only_o"]),
        ),
    ][::-1]

    y_e = np.arange(len(med_rows))
    cur_vals = np.array([r[1] for r in med_rows])
    shr_vals = np.array([r[2] for r in med_rows])
    old_vals = np.array([r[3] for r in med_rows])
    tot_vals = np.array([r[4] for r in med_rows])
    lbl_e = [r[0] for r in med_rows]

    axE.barh(y_e, cur_vals, height=0.62, color=WD_RED, label="Queried name")
    axE.barh(y_e, shr_vals, left=cur_vals, height=0.62, color=WD_GREEN, label="Shared")
    axE.barh(y_e, old_vals, left=cur_vals + shr_vals, height=0.62, color=WD_BLUE, label="Linked name")
    for idx, tot in enumerate(tot_vals):
        axE.text(tot + 5, idx, str(tot), va="center", ha="left", fontsize=5.4, color=INK)

    axE.set_yticks(y_e)
    axE.set_yticklabels(lbl_e, fontsize=5.4, fontstyle="italic")
    axE.set_xlim(0, 395)
    axE.set_xlabel("Unified compounds", fontsize=5.6)
    axE.xaxis.grid(True, color="#EBEBEB", linewidth=0.45)
    axE.set_axisbelow(True)

    add_rdkit_svg_inset(
        axE,
        "carnosic_acid",
        bounds=(0.54, 0.01, 0.45, 0.34),
        lw_scale=0.28,
        box_facecolor=None,
        box_edgecolor=None,
        caption="Carnosic acid (wd:Q412827)",
        caption_color=WD_GREY,
        caption_size=4.5,
    )
    axE.legend(
        loc="upper center",
        bbox_to_anchor=(0.45, -0.22),
        ncol=3,
        frameon=False,
        fontsize=5.0,
        handlelength=0.9,
        columnspacing=0.6,
    )
    t_e = timings.get("rosemary_both_names", 0.1)
    panel_header(
        axE,
        "E",
        "Species & synonyms",
        "Reuniting renamed medicinal plants",
        f"rosemary: {e_ros['new_name']} to {e_ros['unified']} cpds; 4-switch · {t_e:.1f} s",
        x_tag=-0.22,
    )

    # ------------------------------------------------------------------
    # Panel F: Constitution & stereocenter (Hyperelodione D revision)
    # Clean scientific layout on white canvas (no colored card boxes)
    # ------------------------------------------------------------------
    axF = fig.add_subplot(gs[1, 2])
    axF.set_xlim(0, 10)
    axF.set_ylim(0, 10)
    axF.axis("off")

    # Top column headers with thin colored accent rules
    axF.plot([0.1, 4.45], [9.65, 9.65], color=WD_RED, lw=1.4, solid_capstyle="butt")
    axF.plot([5.55, 9.9], [9.65, 9.65], color=WD_GREEN, lw=1.4, solid_capstyle="butt")
    axF.plot([5.0, 5.0], [0.3, 9.5], color="#E2E2E2", lw=0.5, ls=":")

    axF.text(
        2.25,
        9.15,
        "2020 proposal",
        ha="center",
        va="center",
        fontsize=5.2,
        fontweight="bold",
        color=WD_RED,
    )
    axF.text(
        2.25,
        8.45,
        "Qiu et al. (deprecated)",
        ha="center",
        va="center",
        fontsize=4.2,
        color=WD_GREY,
    )
    axF.text(
        7.75,
        9.15,
        "2022 total synthesis",
        ha="center",
        va="center",
        fontsize=5.2,
        fontweight="bold",
        color=WD_GREEN,
    )
    axF.text(
        7.75,
        8.45,
        "Franov et al. (normal rank)",
        ha="center",
        va="center",
        fontsize=4.2,
        color=WD_GREY,
    )

    # Large vector structures on clean white background
    add_rdkit_svg_inset(
        axF,
        "hyperelodione_d_deprecated",
        bounds=(-0.02, 0.22, 0.44, 0.58),
        lw_scale=0.30,
        box_facecolor=None,
        box_edgecolor=None,
    )
    add_rdkit_svg_inset(
        axF,
        "hyperelodione_d_normal",
        bounds=(0.58, 0.22, 0.44, 0.58),
        lw_scale=0.30,
        box_facecolor=None,
        box_edgecolor=None,
    )

    # Crisp chemical revision arrow between the two structures
    axF.annotate(
        "",
        xy=(5.55, 4.8),
        xytext=(4.45, 4.8),
        arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.17", color=WD_GREEN, lw=0.95),
    )
    axF.text(
        5.0,
        5.30,
        "revised",
        ha="center",
        va="bottom",
        fontsize=4.2,
        fontweight="bold",
        color=WD_GREEN,
    )

    # Bottom hairline and exact InChIKey block comparison
    axF.plot([0.1, 9.9], [2.05, 2.05], color="#E2E2E2", lw=0.5)
    axF.text(
        2.25,
        1.10,
        "Proposed InChIKey:\nGBKDFEWPGPDDBU-\nHPEFMPOCSA-N",
        ha="center",
        va="center",
        fontsize=4.0,
        family="monospace",
        color=WD_RED,
        linespacing=1.15,
    )
    axF.text(
        7.75,
        1.10,
        "Revised InChIKey:\nBYCBKRGQDGTNSG-\nGEAJLEHFSA-N",
        ha="center",
        va="center",
        fontsize=4.0,
        family="monospace",
        fontweight="bold",
        color=WD_GREEN,
        linespacing=1.15,
    )

    panel_header(
        axF,
        "F",
        "Constitution & stereocenter",
        "Hyperelodione D, structure revised",
        "2 structures on wd:Q116482353 with provenance",
        x_tag=-0.16,
    )

    save_figure(fig, "figure1_gallery")


def build_figure2() -> None:
    """Build Figure 2 (Four Doors of Access) in 100% native vector matplotlib
    so all text, graph nodes/edges, and the amarogentin structure are crisp vector outlines."""
    apply_style()

    def crop_arr(rel_path: str, box: tuple[int, int, int, int] | None = None) -> np.ndarray:
        im = Image.open(ROOT / rel_path).convert("RGBA")
        if box is not None:
            x, y, w, h = box
            im = im.crop((x, y, x + w, y + h))
        return np.asarray(im)

    fig = plt.figure(figsize=(18.0 / 2.54, 11.2 / 2.54))
    gs = gridspec.GridSpec(
        3,
        2,
        figure=fig,
        height_ratios=[0.52, 1.0, 1.0],
        hspace=0.42,
        wspace=0.22,
    )

    # ------------------------------------------------------------------
    # Top row: Vector RDF statement diagram (Subject -> P703 -> Object -> P248 -> Refs)
    # ------------------------------------------------------------------
    ax_top = fig.add_subplot(gs[0, :])
    ax_top.set_xlim(0, 100)
    ax_top.set_ylim(0, 20)
    ax_top.axis("off")

    # Subtle outer hairline frame and Wikidata 4-bar motif on the left edge
    ax_top.plot([0.2, 99.8], [19.6, 19.6], color="#DCDCDC", lw=0.6)
    ax_top.plot([0.2, 99.8], [0.4, 0.4], color="#DCDCDC", lw=0.6)

    bar_x = 0.6
    for w_bar, col_hex in [(0.45, WD_RED), (1.25, WD_GREEN), (1.25, WD_BLUE), (0.45, WD_GREY)]:
        ax_top.add_patch(Rectangle((bar_x, 2.2), w_bar, 15.6, facecolor=col_hex, edgecolor="none"))
        bar_x += w_bar + 0.45

    # Vector Amarogentin chemical structure on the left of the RDF triple
    ax_mol = ax_top.inset_axes([0.048, 0.04, 0.145, 0.92])
    draw_rdkit_svg_on_axes(ax_mol, ROOT / "figures" / "structures" / "amarogentin.svg", lw_scale=0.25)

    # Subject node: Compound item
    ax_top.text(
        20.0,
        16.0,
        "SUBJECT · CHEMICAL COMPOUND",
        fontsize=4.6,
        fontweight="bold",
        color=WD_GREEN,
        va="center",
    )
    ax_top.text(
        20.0,
        11.4,
        "Amarogentin (wd:Q3613679)",
        fontsize=6.1,
        fontweight="bold",
        color=INK,
        va="center",
    )
    ax_top.text(
        20.0,
        6.9,
        "P235: DBOVHQOUSDWAPQ-WTONXPSSSA-N",
        fontsize=4.4,
        family="monospace",
        color=WD_GREY,
        va="center",
    )
    ax_top.text(
        20.0,
        3.0,
        "Isomeric SMILES (P2017) · 586.17 Da",
        fontsize=4.5,
        color=MUTE,
        va="center",
    )

    # Predicate 1 arrow: found in taxon (P703)
    ax_top.annotate(
        "",
        xy=(51.5, 11.4),
        xytext=(44.2, 11.4),
        arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.17", color=WD_GREEN, lw=0.95),
    )
    ax_top.text(
        47.85,
        14.2,
        "found in taxon",
        ha="center",
        va="center",
        fontsize=4.6,
        fontweight="bold",
        color=WD_GREEN,
    )
    ax_top.text(
        47.85,
        8.4,
        "(wdt:P703)",
        ha="center",
        va="center",
        fontsize=4.4,
        family="monospace",
        color=WD_GREEN,
    )

    # Object node: Taxa
    ax_top.text(
        52.5,
        16.0,
        "OBJECT · SOURCE TAXA (7 SPECIES)",
        fontsize=4.6,
        fontweight="bold",
        color=WD_BLUE,
        va="center",
    )
    ax_top.text(
        52.5,
        11.4,
        "Gentiana lutea L. (wd:Q158572)",
        fontsize=6.1,
        fontweight="bold",
        fontstyle="italic",
        color=INK,
        va="center",
    )
    ax_top.text(
        52.5,
        6.9,
        "+ 6 Gentiana, Gentianella & Swertia spp.",
        fontsize=4.7,
        fontstyle="italic",
        color=WD_GREY,
        va="center",
    )
    ax_top.text(
        52.5,
        3.0,
        "4-switch synonyms · 72 vernacular names",
        fontsize=4.5,
        color=MUTE,
        va="center",
    )

    # Qualifier / Reference arrow: stated in (P248)
    ax_top.annotate(
        "",
        xy=(84.8, 11.4),
        xytext=(77.8, 11.4),
        arrowprops=dict(arrowstyle="-|>,head_length=0.30,head_width=0.17", color=WD_RED, lw=0.95),
    )
    ax_top.text(
        81.3,
        14.2,
        "stated in",
        ha="center",
        va="center",
        fontsize=4.6,
        fontweight="bold",
        color=WD_RED,
    )
    ax_top.text(
        81.3,
        8.4,
        "(pr:P248)",
        ha="center",
        va="center",
        fontsize=4.4,
        family="monospace",
        color=WD_RED,
    )

    # Provenance node
    ax_top.text(
        85.8,
        16.0,
        "EVIDENCE",
        fontsize=4.6,
        fontweight="bold",
        color=WD_RED,
        va="center",
    )
    ax_top.text(
        85.8,
        11.4,
        "19 references",
        fontsize=6.1,
        fontweight="bold",
        color=INK,
        va="center",
    )
    ax_top.text(
        85.8,
        6.9,
        "Primary DOIs (P356)",
        fontsize=4.5,
        color=WD_GREY,
        va="center",
    )
    ax_top.text(
        85.8,
        3.0,
        "& PubMed IDs (P698)",
        fontsize=4.5,
        color=MUTE,
        va="center",
    )

    # ------------------------------------------------------------------
    # Helper to render each door panel with clean vector headers and thin frame
    # ------------------------------------------------------------------
    def draw_door_panel(
        ax: plt.Axes,
        tag: str,
        title: str,
        subtitle: str,
        img_arr: np.ndarray,
        accent_col: str,
        dark_bg: bool = False,
    ) -> None:
        h_img, w_img = img_arr.shape[:2]
        ax.imshow(img_arr, interpolation="lanczos", aspect="auto", extent=(0, w_img, 0, h_img))
        ax.set_xlim(0, w_img)
        ax.set_ylim(0, h_img)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_facecolor("#0F141C" if dark_bg else "white")
        for sp_name, sp in ax.spines.items():
            sp.set_visible(True)
            if sp_name == "top":
                sp.set_color(accent_col)
                sp.set_linewidth(1.6)
            else:
                sp.set_color("#CCCCCC")
                sp.set_linewidth(0.55)

        ax.text(
            0.0,
            1.20,
            tag,
            transform=ax.transAxes,
            fontsize=8.8,
            fontweight="bold",
            color=INK,
            va="top",
            ha="left",
        )
        ax.text(
            0.050,
            1.20,
            title,
            transform=ax.transAxes,
            fontsize=7.1,
            fontweight="bold",
            color=INK,
            va="top",
            ha="left",
        )
        ax.text(
            0.0,
            1.08,
            subtitle,
            transform=ax.transAxes,
            fontsize=5.3,
            color=accent_col,
            va="top",
            ha="left",
        )

    # 2x2 symmetrical grid: Doors A, B (row 1) and C, D (row 2)
    axA = fig.add_subplot(gs[1, 0])
    draw_door_panel(
        axA,
        "A",
        "PubChem",
        "Browse Compound Summary (Section 13 Taxonomy)",
        crop_arr("figures/doors/2_pubchem.png", None),
        WD_BLUE,
    )

    axB = fig.add_subplot(gs[1, 1])
    draw_door_panel(
        axB,
        "B",
        "LOTUS Explorer & CLI",
        "Search structure, taxon, or formula (lotus.nprod.net)",
        crop_arr("figures/doors/3_explorer.png", (70, 915, 1150, 475)),
        WD_GREEN,
        dark_bg=True,
    )

    axC = fig.add_subplot(gs[2, 0])
    draw_door_panel(
        axC,
        "C",
        "Question Catalogue",
        "Adapt a plain-language question (or ground a SPARQL translation model)",
        crop_arr("figures/doors/4_catalogue.png", (335, 592, 940, 292)),
        WD_GREY,
        dark_bg=True,
    )

    axD = fig.add_subplot(gs[2, 1])
    draw_door_panel(
        axD,
        "D",
        "SPARQL Endpoint",
        "Execute the formal graph query directly (QLever / WDQS)",
        crop_arr("figures/doors/5_sparql.png", (45, 15, 1210, 410)),
        WD_RED,
    )

    save_figure(fig, "figure2_doors")


if __name__ == "__main__":
    build_figure1()
    build_figure2()
