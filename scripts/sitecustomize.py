"""Auto-expose manuscript metrics (n, g, s, fmt, pct) in builtins for Quarto YAML and inline Python."""

import builtins

import metrics

for _name in ("n", "g", "s", "fmt", "pct"):
    setattr(builtins, _name, getattr(metrics, _name))
