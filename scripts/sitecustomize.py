"""Auto-expose manuscript metrics (n, g, s, fmt, approx, pct) in builtins for Quarto YAML and inline Python."""

import builtins

import metrics

for _name in ("n", "g", "s", "fmt", "approx", "pct"):
    setattr(builtins, _name, getattr(metrics, _name))
