#!/usr/bin/env python3
"""Load pre-computed manuscript metrics from data/processed/numbers.json.

Provides `n`, `g`, `s`, `fmt`, and `pct` for Quarto inline `{python}` expressions
and pure-Python figure scripts (`scripts/showcase.py`, `scripts/figures.py`, `scripts/toc.py`).
"""

from __future__ import annotations

import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
NUMBERS_JSON = ROOT / "data" / "processed" / "numbers.json"

if not NUMBERS_JSON.exists():
    subprocess.run(["uv", "run", "python", str(ROOT / "scripts" / "compute_numbers.py")], check=True)

_payload = json.loads(NUMBERS_JSON.read_text(encoding="utf-8"))
n: dict = _payload["n"]
g: dict = _payload["g"]
s: dict = _payload["s"]


def fmt(x: int | float | str) -> str:
    """Format an integer with thousands separators."""
    if isinstance(x, str):
        x = x.replace(",", "").strip()
    return f"{int(float(x)):,}"


def approx(x: int | float | str) -> str:
    """Format a count as a human-readable prose approximation (e.g., 'over 100,000')."""
    if isinstance(x, str):
        x = x.replace(",", "").strip()
    v = int(float(x))
    if v >= 1_000_000:
        m = v / 1_000_000.0
        if m < 1.05:
            return "over one million"
        return f"over {int(m * 10) / 10:.1f} million"
    if v >= 500_000:
        step = 50_000 if (v % 100_000) >= 40_000 else 100_000
    elif v >= 100_000:
        if 0 < (round(v / 100_000) * 100_000 - v) <= 10_000:
            return f"nearly {int(round(v / 100_000) * 100_000):,}"
        step = 10_000
    elif v >= 10_000:
        if 0 < (round(v / 10_000) * 10_000 - v) <= 1_000:
            return f"nearly {int(round(v / 10_000) * 10_000):,}"
        step = 1_000
    elif v >= 1_000:
        step = 100
    elif v >= 100:
        step = 50
    else:
        return f"{v:,}"
    ceil_val = ((v + step - 1) // step) * step
    if 0 < (ceil_val - v) <= 0.15 * step:
        return f"nearly {ceil_val:,}"
    floor_val = (v // step) * step
    return f"over {floor_val:,}"


def pct(a: float, b: float, d: int = 1) -> str:
    """Format a percentage with `d` decimal places."""
    return f"{100.0 * float(a) / float(b):.{d}f}"
