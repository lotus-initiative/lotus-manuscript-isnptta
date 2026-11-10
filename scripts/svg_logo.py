#!/usr/bin/env python3
"""Draw a flat SVG logo (filled paths, translate transforms) as vector patches on a matplotlib axis."""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch
from matplotlib.path import Path as MplPath

_TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtZz]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")
_NS = "{http://www.w3.org/2000/svg}"


def parse_path(d: str) -> MplPath:
    """Parse an SVG path string (no arcs) into a matplotlib Path."""
    tokens = _TOKEN.findall(d)
    verts: list[tuple[float, float]] = []
    codes: list[int] = []
    i, cmd = 0, ""
    cur = start = (0.0, 0.0)
    last_ctrl: tuple[float, float] | None = None
    last_cmd = ""

    def num() -> float:
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in "Zz":
                codes.append(MplPath.CLOSEPOLY)
                verts.append(start)
                cur, last_ctrl, last_cmd = start, None, "Z"
                continue
        rel = cmd.islower()
        ox, oy = cur if rel else (0.0, 0.0)
        c = cmd.upper()
        if c == "M":
            cur = start = (ox + num(), oy + num())
            verts.append(cur)
            codes.append(MplPath.MOVETO)
            cmd = "l" if rel else "L"
            last_ctrl = None
        elif c in "LHV":
            if c == "L":
                cur = (ox + num(), oy + num())
            elif c == "H":
                cur = (ox + num() if rel else num(), cur[1])
            else:
                cur = (cur[0], oy + num() if rel else num())
            verts.append(cur)
            codes.append(MplPath.LINETO)
            last_ctrl = None
        elif c in "QT":
            if c == "Q":
                ctrl = (ox + num(), oy + num())
            else:
                ctrl = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl and last_cmd in "QT" else cur
            end = (ox + num(), oy + num())
            verts += [ctrl, end]
            codes += [MplPath.CURVE3] * 2
            cur, last_ctrl = end, ctrl
        elif c in "CS":
            if c == "C":
                c1 = (ox + num(), oy + num())
            else:
                c1 = (2 * cur[0] - last_ctrl[0], 2 * cur[1] - last_ctrl[1]) if last_ctrl and last_cmd in "CS" else cur
            c2 = (ox + num(), oy + num())
            end = (ox + num(), oy + num())
            verts += [c1, c2, end]
            codes += [MplPath.CURVE4] * 3
            cur, last_ctrl = end, c2
        last_cmd = c
    return MplPath(verts, codes)


def _fill(el: ET.Element, inherited: str) -> str:
    style = dict(kv.split(":", 1) for kv in el.get("style", "").split(";") if ":" in kv)
    return style.get("fill", el.get("fill", inherited))


def _translate(el: ET.Element) -> tuple[float, float]:
    m = re.search(r"translate\(\s*([-\d.eE]+)[ ,]+([-\d.eE]+)", el.get("transform", ""))
    return (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)


def draw_svg(ax: plt.Axes, svg: Path) -> None:
    """Draw the logo in its own viewBox coordinates on *ax* (y down, equal aspect, no axis)."""
    root = ET.parse(svg).getroot()
    x0, y0, w, h = (float(v) for v in root.get("viewBox").split())

    def walk(el: ET.Element, fill: str, off: tuple[float, float]) -> None:
        fill = _fill(el, fill)
        dx, dy = _translate(el)
        off = (off[0] + dx, off[1] + dy)
        if el.tag == f"{_NS}path":
            p = parse_path(el.get("d"))
            p = MplPath(p.vertices + off, p.codes)
            ax.add_patch(PathPatch(p, facecolor=fill, edgecolor="none", lw=0))
        for child in el:
            walk(child, fill, off)

    walk(root, "#000", (0.0, 0.0))
    ax.set_xlim(x0, x0 + w)
    ax.set_ylim(y0 + h, y0)
    ax.set_aspect("equal")
    ax.axis("off")
