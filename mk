#!/usr/bin/env bash
# Build entry point. Run `./mk` with no argument for check + figs + pdf.
# Targets that need the network: data (also needs the `lotus` CLI), external, bib.
set -euo pipefail
cd "$(dirname "$0")"
if [ -d "$HOME/Library/TinyTeX/bin/universal-darwin" ]; then
  export PATH="$HOME/Library/TinyTeX/bin/universal-darwin:$PATH"
fi
export QUARTO_PYTHON="$PWD/.venv/bin/python"
export PYTHONPATH="$PWD/scripts${PYTHONPATH:+:$PYTHONPATH}"
case "${1:-all}" in
  data)       uv run python scripts/fetch_sparql.py --all
              lotus export --output data/raw/lotus-export
              uv run python scripts/summarise_export.py
              uv run python scripts/audit_export.py ;;
  external)   uv run python scripts/fetch_external.py --all
              uv run python scripts/benchmark_structure_recovery.py ;;
  summarise)  uv run python scripts/summarise_export.py
              uv run python scripts/audit_export.py ;;
  structures) uv run python scripts/depict_structures.py ;;
  numbers)    uv run python scripts/compute_numbers.py
              uv run python -c 'import sys; sys.path.insert(0, "scripts"); from metrics import n, g, s; print(f"Loaded {len(n)} n, {len(g)} g, {len(s)} s metrics")' ;;
  figs)       uv run python scripts/compute_numbers.py
              uv run python scripts/depict_structures.py
              uv run python scripts/showcase.py
              uv run python scripts/figures.py
              uv run python scripts/toc.py ;;
  bib)        uv run python scripts/dois2bib.py ;;
  check|lint) uv run python scripts/check_language.py ;;
  test)       uv run ruff check scripts tests
              uv run ruff format --check scripts tests
              uv run pytest ;;
  pdf)        uv run python scripts/compute_numbers.py
              # PYTHONPATH (above) puts scripts/ on the kernel's path, so Python imports
              # scripts/sitecustomize.py at startup and n/g/s/fmt/pct become builtins.
              quarto render manuscript.qmd --to acs-pdf --execute-daemon-restart
              quarto render si/supporting_information.qmd --to pdf ;;
  preview)    uv run python scripts/compute_numbers.py
              uv run python scripts/build_editor_preview.py ;;
  all)        "$0" check && "$0" figs && "$0" pdf ;;
  *)          echo "usage: ./mk data|external|summarise|structures|numbers|figs|bib|check|test|pdf|preview|all" >&2; exit 2 ;;
esac
