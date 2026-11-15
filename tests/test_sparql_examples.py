"""Tests enforcing SIB SHACL SPARQL .ttl conventions, QLever-only endpoints, and clean figures."""

from __future__ import annotations

import csv
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIR = ROOT / "queries"
RAW_DIR = ROOT / "data" / "raw"
FIGURES_DIR = ROOT / "figures"
SCRIPTS_DIR = ROOT / "scripts"


def _load_palette():
    spec = importlib.util.spec_from_file_location("palette", SCRIPTS_DIR / "palette.py")
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_sparql_ttl_only_and_shacl_compliant():
    rq_files = list(QUERIES_DIR.rglob("*.rq"))
    assert rq_files == [], f"Legacy .rq files still present: {rq_files}"
    assert (QUERIES_DIR / "prefixes.ttl").is_file()
    assert (QUERIES_DIR / "sparql-examples-ontology.ttl").is_file()

    ttl_files = sorted(list((QUERIES_DIR / "manuscript").glob("*.ttl")) + list((QUERIES_DIR / "gallery").glob("*.ttl")))
    assert len(ttl_files) == 43, f"Expected 43 executable .ttl files, found {len(ttl_files)}"

    for path in ttl_files:
        text = path.read_text(encoding="utf-8")
        assert "a sh:SPARQLExecutable" in text, f"Missing sh:SPARQLExecutable in {path}"
        assert "sh:select" in text or "sh:ask" in text, f"Missing sh:select or sh:ask in {path}"
        assert "schema:target <https://qlever.dev/api/wikidata>" in text, f"Expected QLever target in {path}"
        lowered = text.lower()
        assert "query.wikidata.org" not in lowered, f"Forbidden WDQS URL in {path}"
        assert "wdqs" not in lowered, f"Forbidden WDQS reference in {path}"


def test_gallery_timing_all_qlever_and_nonzero():
    timing_path = RAW_DIR / "_gallery_timing.tsv"
    with timing_path.open(encoding="utf-8") as fh:
        rows = list(csv.reader(fh, delimiter="\t"))

    assert len(rows) == 12, f"Expected 12 rows in _gallery_timing.tsv, got {len(rows)}"
    for row in rows:
        name, _ts, endpoint, count_str, _elapsed = row
        assert endpoint == "https://qlever.dev/api/wikidata", f"Unexpected endpoint for {name}: {endpoint}"
        assert int(count_str) != -1 and int(count_str) > 0, f"Invalid row count for {name}: {count_str}"


def test_figure2_links_replaces_doors_and_palette_clean():
    assert (FIGURES_DIR / "figure2_links.pdf").is_file()
    assert (FIGURES_DIR / "figure2_links.png").is_file()
    assert not (FIGURES_DIR / "doors").exists()
    assert not (FIGURES_DIR / "figure2_doors.pdf").exists()

    palette = _load_palette()
    cram_exports = [name for name in dir(palette) if name.startswith("CRAM_")]
    assert cram_exports == [], f"Categorical CRAM_ symbols still exported: {cram_exports}"


def test_plus_one_organism_column_and_data_consistency():
    import json

    fig_src = (SCRIPTS_DIR / "figures.py").read_text(encoding="utf-8")
    assert "(+1 ORGANISM COLUMN)" in fig_src
    assert "(+1 SMILES COLUMN)" not in fig_src

    toc_src = (SCRIPTS_DIR / "toc.py").read_text(encoding="utf-8")
    assert "+1 organism col." in toc_src
    assert "Add 1 organism column at submission" in toc_src
    assert "1 SMILES column" not in toc_src

    numbers = json.loads((ROOT / "data" / "processed" / "numbers.json").read_text(encoding="utf-8"))
    assert numbers["n"]["npc_total"] == numbers["n"]["compounds"]

    with (ROOT / "data" / "processed" / "tree_of_life_clades.tsv").open(encoding="utf-8", newline="") as fh:
        tol_rows = {row["clade_label"]: row for row in csv.DictReader(fh, delimiter="\t")}
    assert tol_rows["Mammalia"]["ethno_enriched"] == "0"

    q17 = (QUERIES_DIR / "manuscript" / "17_taxon_ethnobotanical_uses.ttl").read_text(encoding="utf-8")
    assert "wikibase:DeprecatedRank" in q17
    assert "pr:P248" in q17
