#!/usr/bin/env python3
"""Three-tier visualization palettes, slate typographic neutrals, and
publication-grade matplotlib helpers for all manuscript and SI figures.

Strict palette discipline across every figure:
1. Fabio Crameri (`cmcrameri.cm`) ONLY for sequential or diverging continuous/ordered data.
2. Paul Tol (`Tol2021`) ONLY for categorical / qualitative groups.
3. Microshades-adapted CVD-safe cascade palettes (`../ethnobotaphywr`) ONLY for 2-level NPClassifier data.
"""

from __future__ import annotations

import csv
import pathlib
import re

import cmcrameri.cm as cmc
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, ListedColormap, to_hex

ROOT = pathlib.Path(__file__).resolve().parent.parent


def crameri_hex(cmap: mpl.colors.Colormap, pos: float) -> str:
    """Return an uppercase hex color sampled at *pos* in [0, 1] from a Crameri map."""
    return to_hex(cmap(float(pos)), keep_alpha=False).upper()


# Slate neutral inks and subtle architectural rings
SLATE_DARK = "#1E293B"
SLATE_BODY = "#334155"
SLATE_MUTE = "#475569"
SLATE_SUB = "#64748B"
SLATE_RING = "#CBD5E1"
SLATE_GRID = "#E2E8F0"
SLATE_BG = "#F8FAFC"

INK = SLATE_DARK
MUTE = SLATE_SUB
GRID = SLATE_GRID
BORDER = SLATE_RING

# ---------------------------------------------------------------------------
# Tier 1: Fabio Crameri scientific colormaps - SEQUENTIAL / DIVERGING ONLY
# ---------------------------------------------------------------------------
ETHNO_ZERO_SLATE = "#CBD5E1"
CMAP_BATLOW = cmc.batlow
CMAP_BATLOW_0_80 = LinearSegmentedColormap.from_list(
    "batlow_0_80",
    [cmc.batlow(x) for x in np.linspace(0.08, 0.72, 256)],
)
CMAP_BAMAKO = cmc.bamako_r
CMAP_DEVON = cmc.devon_r
CMAP_DAVOS_R = LinearSegmentedColormap.from_list(
    "crameri_davos_r",
    [cmc.davos(x) for x in np.linspace(0.96, 0.14, 256)],
)
CMAP_WD_GREEN = CMAP_DAVOS_R
CMAP_LAJOLLA = cmc.lajolla
CMAP_LAPAZ_R = cmc.lapaz_r
CMAP_VIK = cmc.vik
CMAP_RECOVERY_3 = ListedColormap(
    [
        SLATE_BG,
        crameri_hex(cmc.batlow, 0.68),
        crameri_hex(cmc.batlow, 0.12),
    ]
)


def ethno_branch_color(ethno_pct: float, max_pct: float) -> str | tuple[float, ...]:
    """Map continuous ethnobotanical taxon fraction onto batlow [0, 0.80] with slate at 0%."""
    if ethno_pct <= 0.0 or max_pct <= 0.0:
        return ETHNO_ZERO_SLATE
    pos = min(1.0, max(0.0, float(ethno_pct) / float(max_pct)))
    return CMAP_BATLOW_0_80(pos)


# ---------------------------------------------------------------------------
# Tier 2: Paul Tol qualitative palettes - CATEGORICAL DATA ONLY
# ---------------------------------------------------------------------------
TOL_BLUE = "#4477AA"
TOL_CYAN = "#66CCEE"
TOL_GREEN = "#228833"
TOL_YELLOW = "#CCBB44"
TOL_RED = "#EE6677"
TOL_PURPLE = "#AA3377"
TOL_GREY = "#BBBBBB"

TOL_INDIGO = "#332288"
TOL_TEAL = "#44AA99"
TOL_FOREST = "#117733"
TOL_OLIVE = "#999933"
TOL_SAND = "#DDCC77"
TOL_ROSE = "#CC6677"
TOL_WINE = "#882255"

TOL_NAVY = "#004488"
TOL_AMBER = "#DDAA33"
TOL_CRIMSON = "#BB5566"

# Semantic categorical defaults (Paul Tol)
WD_BLUE = TOL_NAVY
WD_GREEN = TOL_TEAL
WD_GREY = SLATE_MUTE
WD_RED = TOL_CRIMSON

# Soft Paul Tol background tints
TINT_BLUE = "#EEF4FA"
TINT_GREEN = "#EDF7F5"
TINT_GREY = SLATE_BG
TINT_AMBER = "#FCF7E8"
TINT_RED = "#FBEEF0"
TINT_NAVY = "#EBF0F7"
TINT_OCHER = TINT_AMBER
TINT_CORAL = TINT_RED
TINT_PURPLE = "#F6EDF3"

KINGDOM_ORDER: list[tuple[str, str]] = [
    ("Plantae", TOL_TEAL),
    ("Fungi", TOL_AMBER),
    ("Bacteria & Archaea", TOL_NAVY),
    ("Animalia", TOL_ROSE),
    ("Algae, Protists & Other", TOL_PURPLE),
]
KINGDOM_COLORS: dict[str, str] = {
    **dict(KINGDOM_ORDER),
    "Algae & Protists": TOL_PURPLE,
    "Plants": TOL_TEAL,
    "Tracheophyta": TOL_TEAL,
    "Bacteria": TOL_NAVY,
    "Animals": TOL_ROSE,
}

# ---------------------------------------------------------------------------
# Tier 3: Microshades CVD-safe palettes (../ethnobotaphywr) - NPCLASSIFIER ONLY
# ---------------------------------------------------------------------------
MICROSHADES_PALETTES: dict[str, list[str]] = {
    "cvd_green": ["#4E7705", "#6D9F06", "#97CE2F", "#BDEC6F", "#DDFFA0"],
    "cvd_orange": ["#9D654C", "#C17754", "#F09163", "#FCB076", "#FFD5AF"],
    "cvd_blue": ["#098BD9", "#56B4E9", "#7DCCFF", "#BCE1FF", "#E7F4FF"],
    "cvd_turquoise": ["#148F77", "#009E73", "#43BA8F", "#48C9B0", "#A3E4D7"],
    "cvd_purple": ["#7D3560", "#A1527F", "#CC79A7", "#E794C1", "#EFB6D6"],
    "purple": ["#6A51A3", "#807DBA", "#9E9AC8", "#BCBDDC", "#DADAEB"],
    "orange": ["#FF7F00", "#FE9929", "#FDAE6B", "#FEC44F", "#FEEDA0"],
    "cvd_gray": ["#616161", "#8B8B8B", "#B7B7B7", "#D6D6D6", "#F5F5F5"],
}
NP_PATHWAY_PALETTE_KEYS: dict[str, str] = {
    "Terpenoids": "cvd_green",
    "Alkaloids": "cvd_blue",
    "Shikimates and Phenylpropanoids": "cvd_purple",
    "Polyketides": "cvd_orange",
    "Fatty acids": "orange",
    "Amino acids and Peptides": "cvd_turquoise",
    "Carbohydrates": "purple",
    "Unclassified": "cvd_gray",
}


def microshade_hex(palette_key: str, shade_idx: int = 0) -> str:
    """Return one hex color from the 5-shade ethnobotaphywr microshades cascade."""
    shades = MICROSHADES_PALETTES[palette_key]
    idx = max(0, min(len(shades) - 1, int(shade_idx)))
    return shades[idx]


def apply_style() -> None:
    """Configure matplotlib for clean ACS / JNP vector PDFs and 300 DPI PNGs."""
    mpl.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
            "font.size": 7.5,
            "axes.titlesize": 8.2,
            "axes.titleweight": "bold",
            "axes.labelsize": 7.4,
            "xtick.labelsize": 6.8,
            "ytick.labelsize": 6.8,
            "legend.fontsize": 6.8,
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": SLATE_MUTE,
            "ytick.color": INK,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "axes.edgecolor": SLATE_SUB,
            "axes.linewidth": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID,
            "grid.linewidth": 0.45,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
        }
    )


def read_tsv(rel_path: str) -> list[dict[str, str]]:
    """Read a TSV file relative to the repo root into a list of dicts."""
    path = ROOT / rel_path
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        return list(reader)


def unq(val: str) -> str:
    """Strip surrounding quotes and RDF language tags from SPARQL TSV strings."""
    s = val.strip()
    s = re.sub(r'"?@[a-z]{2,3}(?:-[a-z0-9]+)*$', "", s, flags=re.IGNORECASE)
    return s.strip('"')


def qid_of(uri: str) -> str:
    """Extract QID from a Wikidata URI string."""
    s = uri.strip().strip("<>")
    return s.rsplit("/", 1)[-1]


# Drop the PDF creation timestamp so rebuilding an unchanged figure leaves the file byte-identical.
PDF_METADATA = {"CreationDate": None}


def save_figure(
    fig: plt.Figure,
    stem: str,
    out_dir: pathlib.Path | None = None,
    dpi: int = 300,
    bbox_inches: str | None = "tight",
    pad_inches: float = 0.04,
) -> None:
    """Save figure as both vector PDF and 300 DPI PNG."""
    target_dir = out_dir or (ROOT / "figures")
    target_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = target_dir / f"{stem}.pdf"
    png_path = target_dir / f"{stem}.png"
    fig.savefig(pdf_path, format="pdf", bbox_inches=bbox_inches, pad_inches=pad_inches, metadata=PDF_METADATA)
    fig.savefig(png_path, format="png", dpi=dpi, bbox_inches=bbox_inches, pad_inches=pad_inches)
    plt.close(fig)
    print(f"[fig] Wrote {pdf_path.relative_to(ROOT)} and {png_path.relative_to(ROOT)}")


def tag_axis(
    ax: plt.Axes,
    tag: str,
    title: str,
    subtitle: str,
    x_tag: float = -0.14,
    y_title: float = 1.14,
    y_sub: float = 1.05,
    linespacing: float = 1.0,
) -> None:
    """Add panel tag, title, and subtitle above an Axes."""
    ax.text(
        x_tag,
        y_title,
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
        y_title,
        title,
        transform=ax.transAxes,
        fontsize=7.3,
        fontweight="bold",
        color=INK,
        va="top",
        ha="left",
    )
    ax.text(
        0.0,
        y_sub,
        subtitle,
        transform=ax.transAxes,
        fontsize=5.5,
        color=SLATE_MUTE,
        va="top",
        ha="left",
        linespacing=linespacing,
    )


def draw_polar_branch(
    ax: plt.Axes,
    r0: float,
    r1: float,
    theta0: float,
    theta1: float,
    color: str | tuple[float, ...],
    lw: float = 0.75,
    zorder: int = 3,
) -> None:
    """Draw an orthogonal cladogram arc at radius *r0* from *theta0* to *theta1*, then radial stem to *r1*."""
    n_arc = max(4, int(abs(theta1 - theta0) * 40))
    arc_t = np.linspace(theta0, theta1, n_arc)
    arc_r = np.full(n_arc, r0)
    thetas = np.append(arc_t, theta1)
    radii = np.append(arc_r, r1)
    ax.plot(thetas, radii, color=color, lw=lw, solid_capstyle="round", zorder=zorder)


def _parse_svg_style(style_str: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for part in style_str.split(";"):
        if ":" in part:
            k, v = part.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def _parse_svg_path_d(d_str: str) -> mpl.path.Path:
    import re

    from matplotlib.path import Path

    tokens = re.findall(r"[MLQZ]|[-+]?\d*\.?\d+", d_str)
    verts: list[tuple[float, float]] = []
    codes: list[int] = []
    sub_start: tuple[float, float] = (0.0, 0.0)
    has_multi_m = tokens.count("M") > 1
    i = 0
    cmd = ""
    while i < len(tokens):
        t = tokens[i]
        if t in ("M", "L", "Q", "Z"):
            cmd = t
            i += 1
            if cmd == "Z":
                verts.append(sub_start)
                codes.append(Path.CLOSEPOLY)
            continue
        if cmd == "M":
            if has_multi_m and codes and codes[-1] != Path.CLOSEPOLY:
                verts.append(sub_start)
                codes.append(Path.CLOSEPOLY)
            x, y = float(tokens[i]), float(tokens[i + 1])
            sub_start = (x, y)
            verts.append((x, y))
            codes.append(Path.MOVETO)
            i += 2
            cmd = "L"
        elif cmd == "L":
            x, y = float(tokens[i]), float(tokens[i + 1])
            if has_multi_m and verts and (x, y) == sub_start:
                verts.append(sub_start)
                codes.append(Path.CLOSEPOLY)
            else:
                verts.append((x, y))
                codes.append(Path.LINETO)
            i += 2
        elif cmd == "Q":
            cx, cy = float(tokens[i]), float(tokens[i + 1])
            x, y = float(tokens[i + 2]), float(tokens[i + 3])
            verts.append((cx, cy))
            codes.append(Path.CURVE3)
            verts.append((x, y))
            codes.append(Path.CURVE3)
            i += 4
        else:
            i += 1
    if has_multi_m and codes and codes[-1] != Path.CLOSEPOLY:
        verts.append(sub_start)
        codes.append(Path.CLOSEPOLY)
    path_obj = Path(verts, codes)
    path_obj.should_simplify = False
    return path_obj


def draw_rdkit_svg_on_axes(
    ax: plt.Axes,
    svg_path: pathlib.Path,
    lw_scale: float | None = None,
    facecolor: str | None = None,
) -> None:
    """Render an RDKit MolDraw2DSVG file as 100% native vector PathPatch/Ellipse artists on *ax*,
    preserving exact ACS 1996 bond-to-glyph proportions and disabling path simplification so
    atom labels (O, H, N, subscript 2) never lose horizontal crossbars."""
    import xml.etree.ElementTree as ET

    from matplotlib.patches import Ellipse, PathPatch

    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "0 0 500 400").split()
    x0, y0, w, h = (float(v) for v in vb)
    ax.set_xlim(x0, x0 + w)
    ax.set_ylim(y0 + h, y0)
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    if facecolor:
        ax.set_facecolor(facecolor)
    else:
        ax.patch.set_alpha(0.0)

    pos = ax.get_position()
    fig_w_pt = float(ax.figure.get_size_inches()[0]) * 72.0
    fig_h_pt = float(ax.figure.get_size_inches()[1]) * 72.0
    box_w_pt = pos.width * fig_w_pt
    box_h_pt = pos.height * fig_h_pt
    pt_per_unit = min(box_w_pt / max(1.0, w), box_h_pt / max(1.0, h))

    for el in root.iter():
        tag = el.tag.split("}")[-1]
        style = _parse_svg_style(el.attrib.get("style", ""))
        fill = style.get("fill", el.attrib.get("fill", "none"))
        fill_op = float(style.get("fill-opacity", el.attrib.get("fill-opacity", "1.0")))
        stroke = style.get("stroke", el.attrib.get("stroke", "none"))
        stroke_op = float(style.get("stroke-opacity", el.attrib.get("stroke-opacity", "1.0")))
        sw_raw = style.get("stroke-width", el.attrib.get("stroke-width", "0"))
        sw_svg = float(sw_raw.replace("px", "")) if sw_raw else 0.0
        if sw_svg > 0:
            sw = min(0.90, max(0.45, sw_svg * pt_per_unit))
            if sw_svg < 1.2:
                sw = min(0.35, max(0.18, sw_svg * pt_per_unit))
        else:
            sw = 0.0

        fc = "none" if fill == "none" else mpl.colors.to_rgba(fill, alpha=fill_op)
        ec = "none" if (stroke == "none" or sw <= 0) else mpl.colors.to_rgba(stroke, alpha=stroke_op)

        if tag == "ellipse":
            cx = float(el.attrib["cx"])
            cy = float(el.attrib["cy"])
            rx = float(el.attrib["rx"])
            ry = float(el.attrib["ry"])
            patch = Ellipse(
                (cx, cy),
                width=2.0 * rx,
                height=2.0 * ry,
                facecolor=fc,
                edgecolor=ec,
                linewidth=sw,
                zorder=2,
            )
            ax.add_patch(patch)
        elif tag == "path" and "d" in el.attrib:
            path_obj = _parse_svg_path_d(el.attrib["d"])
            cls_attr = el.attrib.get("class", "")
            is_atom_glyph = cls_attr.startswith("atom-") and fill != "none" and stroke == "none"
            if is_atom_glyph:
                ec = fc
                sw = min(0.22, max(0.10, 0.32 * pt_per_unit * 4.0))
            is_hl = (fill != "none" and fill != "#000000") or (stroke != "none" and stroke != "#000000")
            cap = style.get("stroke-linecap", "butt")
            if cap not in ("butt", "round", "projecting"):
                cap = "round"
            join = style.get("stroke-linejoin", "miter")
            if join not in ("miter", "round", "bevel"):
                join = "round"
            patch = PathPatch(
                path_obj,
                facecolor=fc,
                edgecolor=ec,
                linewidth=sw,
                capstyle=cap,
                joinstyle=join,
                antialiased=True,
                zorder=2 if is_hl else (5 if is_atom_glyph else 4),
            )
            ax.add_patch(patch)


def add_rdkit_svg_inset(
    parent_ax: plt.Axes,
    svg_stem: str,
    bounds: tuple[float, float, float, float],
    lw_scale: float = 0.34,
    box_facecolor: str | None = "white",
    box_edgecolor: str | None = BORDER,
    box_alpha: float = 0.94,
    caption: str | None = None,
    caption_color: str = INK,
    caption_size: float = 5.9,
) -> plt.Axes:
    """Create an inset axes at axes *bounds* = (x0, y0, width, height) in parent_ax coordinates
    and render `figures/structures/{svg_stem}.svg` as 100% crisp vector paths."""
    from matplotlib.patches import FancyBboxPatch

    x0, y0, w, h = bounds
    if box_facecolor is not None or box_edgecolor is not None:
        pad_b = FancyBboxPatch(
            (x0, y0),
            w,
            h,
            boxstyle="round,pad=0.0,rounding_size=0.015",
            transform=parent_ax.transAxes,
            facecolor=box_facecolor or "none",
            edgecolor=box_edgecolor or "none",
            linewidth=0.55 if box_edgecolor else 0.0,
            alpha=box_alpha,
            zorder=4,
        )
        parent_ax.add_patch(pad_b)

    pad_in = 0.008
    sub_h = h - (0.045 if caption else 2 * pad_in)
    sub_y = y0 + (0.038 if caption else pad_in)
    ax_in = parent_ax.inset_axes(
        [x0 + pad_in, sub_y, max(0.01, w - 2 * pad_in), max(0.01, sub_h)],
        transform=parent_ax.transAxes,
        zorder=5,
    )
    svg_path = ROOT / "figures" / "structures" / f"{svg_stem}.svg"
    draw_rdkit_svg_on_axes(ax_in, svg_path, lw_scale=lw_scale, facecolor=None)
    if caption:
        parent_ax.text(
            x0 + w / 2.0,
            y0 + 0.012,
            caption,
            transform=parent_ax.transAxes,
            ha="center",
            va="bottom",
            fontsize=caption_size,
            color=caption_color,
            linespacing=1.05,
            zorder=6,
        )
    return ax_in


# One color per NPClassifier pathway (Figure 1 ring and legend), unclassified in grey.
PATHWAY_COLORS: dict[str, str] = {
    "Terpenoids": "#3A8F5C",
    "Alkaloids": "#2F6DB5",
    "Shikimates and Phenylpropanoids": "#C04A7E",
    "Polyketides": "#E0872F",
    "Fatty acids": "#E6C34A",
    "Amino acids and Peptides": "#35A9A3",
    "Carbohydrates": "#8A70B9",
    "Unclassified": "#C9CED6",
}
