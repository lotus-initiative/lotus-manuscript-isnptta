"""Tests enforcing SIB SHACL SPARQL .ttl conventions, QLever-only endpoints, and clean figures."""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUERIES_DIR = ROOT / "queries"
RAW_DIR = ROOT / "data" / "raw"
FIGURES_DIR = ROOT / "figures"


def test_sparql_ttl_only_and_shacl_compliant():
    rq_files = list(QUERIES_DIR.rglob("*.rq"))
    assert rq_files == [], f"Legacy .rq files still present: {rq_files}"
    assert (QUERIES_DIR / "prefixes.ttl").is_file()
    assert (QUERIES_DIR / "sparql-examples-ontology.ttl").is_file()

    ttl_files = sorted(list((QUERIES_DIR / "manuscript").glob("*.ttl")) + list((QUERIES_DIR / "gallery").glob("*.ttl")))
    assert len(ttl_files) >= 43, f"Expected at least 43 executable .ttl files, found {len(ttl_files)}"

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


def test_figures_exist():
    from PIL import Image

    for stem in (
        "figure1_tree",
        "figure2_statement",
        "figure3_living",
        "figure4_missing",
        "figureS1_provenance",
        "figureS2_recovery",
        "figureS3_recovery_control",
    ):
        assert (FIGURES_DIR / f"{stem}.pdf").is_file(), stem
        assert (FIGURES_DIR / f"{stem}.png").is_file(), stem

    toc_pdf = ROOT / "toc" / "toc.pdf"
    toc_png = ROOT / "toc" / "toc.png"
    assert toc_pdf.is_file()
    assert toc_png.is_file()
    with Image.open(toc_png) as img:
        w, h = img.size
    assert w <= 975 and h <= 525, f"TOC PNG {w}x{h} exceeds 3.25x1.75 in (975x525 px at 300 DPI)"


def test_template_adds_organism_and_status():
    import json

    header = (ROOT / "si" / "structure_organism_template.tsv").read_text(encoding="utf-8").splitlines()[0].split("\t")
    assert header[:6] == ["compound_number", "name", "smiles", "organism", "status", "evidence"]
    example = (ROOT / "si" / "jnp_example_2027_submission.tsv").read_text(encoding="utf-8").splitlines()[0].split("\t")
    assert {"organism", "status", "evidence"} <= set(example)

    numbers = json.loads((ROOT / "data" / "processed" / "numbers.json").read_text(encoding="utf-8"))
    assert numbers["n"]["npc_total"] == numbers["n"]["compounds"]
