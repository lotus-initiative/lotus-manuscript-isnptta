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


def pct(a: float, b: float, d: int = 1) -> str:
    """Format a percentage with `d` decimal places."""
    return f"{100.0 * float(a) / float(b):.{d}f}"
