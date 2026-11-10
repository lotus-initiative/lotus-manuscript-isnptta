#!/usr/bin/env bash
# Unified build entry point: ./mk data | external | summarise | structures | numbers | figs | bib | check | pdf | all
# Environments:
#   - Rust (cargo / lotus-cli): `lotus export` and `lotus curate`
#   - Python (uv, pyproject.toml + uv.lock): SPARQL queries, external APIs, DuckDB summaries, RDKit depictions, manuscript numbers, and all vector figures
#   - Language & Grammar Quality Gate (Vale + LanguageTool + Typos): `./mk check` (or `./mk lint`)
#   - Quarto + LaTeX (using uv's .venv/bin/python): ACS PDF rendering with CiTO extraction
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
              uv run python scripts/summarise_export.py ;;
  external)   uv run python scripts/fetch_external.py --all
              uv run python scripts/benchmark_structure_recovery.py ;;
  summarise)  uv run python scripts/summarise_export.py ;;
  structures) uv run python scripts/depict_structures.py ;;
  numbers)    uv run python scripts/compute_numbers.py
              uv run python -c 'import sys; sys.path.insert(0, "scripts"); from metrics import n, g, s; print(f"Loaded {len(n)} n, {len(g)} g, {len(s)} s metrics")' ;;
  figs)       uv run python scripts/compute_numbers.py
              uv run python scripts/depict_structures.py
              uv run python scripts/showcase.py
              uv run python scripts/figures.py
              uv run python scripts/toc.py
              uv run python scripts/si_figure_timeline.py ;;
  bib)        uv run python scripts/dois2bib.py ;;
  check|lint) uv run python scripts/check_language.py ;;
  pdf)        uv run python scripts/compute_numbers.py
              python_site=$(uv run python -c "import site; print(site.getsitepackages()[0])")
              printf "%s/scripts\nimport sitecustomize\n" "$PWD" > "$python_site/lotus-manuscript-isnptta.pth"
              quarto render manuscript.qmd --to acs-pdf --execute-daemon-restart
              quarto render si/supporting_information.qmd --to pdf ;;
  all)        "$0" check && "$0" figs && "$0" pdf ;;
  *)          echo "usage: ./mk data|external|summarise|structures|numbers|figs|bib|check|pdf|all" >&2; exit 2 ;;
esac
