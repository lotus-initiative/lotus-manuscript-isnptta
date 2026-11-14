#!/usr/bin/env python3
"""Shared Wikidata brand colors, Paul Tol / Fabio Crameri colorblind-safe palettes,
and publication-grade matplotlib helpers for all manuscript figures.

Color rules:
- Exact official Wikidata logo colors whenever green, blue, red, or grey are used:
  - Wikidata Red:   #990000 (RGB 153, 0, 0)
  - Wikidata Green: #339966 (RGB 51, 153, 102)
  - Wikidata Blue:  #006699 (RGB 0, 102, 153)
  - Wikidata Grey:  #484848 (RGB 72, 72, 72)
- Additional discrete colors from Paul Tol's colorblind-safe Bright/Muted schemes:
  - Tol Amber/Sand: #DDAA33 (high-contrast warm gold/amber, deuteranopia/protanopia safe)
  - Tol Purple:     #AA3377
  - Tol Cyan:       #66CCEE
  - Tol Olive:      #999933
- Continuous/sequential colormaps from Fabio Crameri's perceptual scientific color maps
  (`cmcrameri.cm`) or anchored on Wikidata Green/Blue.
"""

from __future__ import annotations

import csv
import pathlib

import cmcrameri.cm as cmc
import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = pathlib.Path(__file__).resolve().parent.parent

# Exact official Wikidata brand palette (https://commons.wikimedia.org/wiki/File:Wikidata-logo-en.svg)
WD_RED = "#990000"  # RGB (153, 0, 0)
WD_GREEN = "#339966"  # RGB (51, 153, 102)
WD_BLUE = "#006699"  # RGB (0, 102, 153)
WD_GREY = "#484848"  # RGB (72, 72, 72)

# Dark text ink & subtle neutral surfaces derived from Wikidata Grey
INK = "#222222"
MUTE = "#686868"
GRID = "#EBEBEB"
BORDER = "#CCCCCC"

# Soft background tints matching Wikidata Red, Green, Blue, Grey, and Tol Amber
TINT_RED = "#FBF2F2"
TINT_GREEN = "#EFF7F3"
TINT_BLUE = "#EFF5F8"
TINT_GREY = "#F5F5F5"
TINT_AMBER = "#FCF8EC"

# Paul Tol colorblind-safe accent colors (when colors beyond red/green/blue/grey are needed)
TOL_AMBER = "#DDAA33"
TOL_PURPLE = "#AA3377"
TOL_CYAN = "#66CCEE"
TOL_OLIVE = "#999933"

# Fabio Crameri scientific colormaps (cmcrameri) + perceptual ramp anchored to Wikidata Green
CMAP_BAMAKO = cmc.bamako_r
CMAP_BATLOW = cmc.batlow
CMAP_DEVON = cmc.devon_r
CMAP_LAJOLLA = cmc.lajolla
CMAP_WD_GREEN = LinearSegmentedColormap.from_list(
    "wd_green_seq",
    ["#F6FAF8", "#D4ECE0", "#8CC6A8", WD_GREEN, "#1F6642"],
)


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
            "xtick.color": WD_GREY,
            "ytick.color": INK,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.major.width": 0.55,
            "ytick.major.width": 0.55,
            "axes.edgecolor": "#888888",
            "axes.linewidth": 0.55,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "grid.color": GRID,
            "grid.linewidth": 0.45,
            "pdf.fonttype": 42,  # TrueType outlines in PDF (editable, crisp)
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
    """Strip surrounding quotes and language tags from SPARQL TSV strings."""
    s = val.strip()
    if "@" in s and s.startswith('"'):
        s = s[: s.rfind("@")]
    return s.strip('"')


def qid_of(uri: str) -> str:
    """Extract QID from a Wikidata URI string."""
    s = uri.strip().strip("<>")
    return s.rsplit("/", 1)[-1]


# Drop the PDF creation timestamp so rebuilding an unchanged figure leaves the file byte-identical.
PDF_METADATA = {"CreationDate": None}


def save_figure(fig: plt.Figure, stem: str, out_dir: pathlib.Path | None = None, dpi: int = 300) -> None:
    """Save figure as both vector PDF and 300 DPI PNG."""
    target_dir = out_dir or (ROOT / "figures")
    target_dir.mkdir(parents=True, exist_ok=True)
    pdf_path = target_dir / f"{stem}.pdf"
    png_path = target_dir / f"{stem}.png"
    fig.savefig(pdf_path, format="pdf", bbox_inches="tight", pad_inches=0.04, metadata=PDF_METADATA)
    fig.savefig(png_path, format="png", dpi=dpi, bbox_inches="tight", pad_inches=0.04)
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
    """Add panel tag, title, and subtitle above an Axes.

    Unifies the former ``tag_axis`` (figures.py) and ``panel_header`` (showcase.py).
    Both used identical font sizes and weights; the only differences were the
    default *y_title*/*y_sub* offsets and the optional *linespacing* for multi-line
    subtitles.  Callers keep their existing keyword overrides.
    """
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
        color=WD_GREY,
        va="top",
        ha="left",
        linespacing=linespacing,
    )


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
    """Render an RDKit MolDraw2DSVG file as 100% native vector PathPatch/Ellipse artists on `ax`,
    preserving exact ACS 1996 bond-to-glyph proportions and disabling path simplification so
    atom labels (O, H, N, subscript 2) never lose horizontal crossbars."""
    import xml.etree.ElementTree as ET

    from matplotlib.patches import Ellipse, PathPatch

    tree = ET.parse(svg_path)
    root = tree.getroot()
    vb = root.attrib.get("viewBox", "0 0 500 400").split()
    x0, y0, w, h = (float(v) for v in vb)
    ax.set_xlim(x0, x0 + w)
    ax.set_ylim(y0 + h, y0)  # Invert Y axis to match SVG top-down coordinates
    ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    if facecolor:
        ax.set_facecolor(facecolor)
    else:
        ax.patch.set_alpha(0.0)

    # Compute exact physical conversion (points per SVG coordinate unit) from the axes box on the figure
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
            # Scale stroke width proportionally to physical inset size, clamped to ACS print range
            sw = min(0.90, max(0.45, sw_svg * pt_per_unit))
            if sw_svg < 1.2:
                # Wedge outline stroke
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
            # Optical-size compensation for scaled-down atom glyphs so stems and H crossbars match bond weight
            if is_atom_glyph:
                ec = fc
                sw = min(0.22, max(0.10, 0.32 * pt_per_unit * 4.0))
            # Highlight bonds/atoms have alpha < 1 or non-black fill; draw below black bonds/glyphs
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
    """Create an inset axes at data/axes `bounds` = (x0, y0, width, height) in parent_ax coordinates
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
