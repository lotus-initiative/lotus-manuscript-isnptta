"""Inline metric expressions and citations in the manuscript and SI."""

import re

import pytest

import check_language
from conftest import ROOT

PROSE = [ROOT / "manuscript.qmd", ROOT / "si" / "supporting_information.qmd"]
INLINE = re.compile(r"(?<!``)`\{python\}[ \t]+([^`\n]+)`")


@pytest.mark.parametrize("path", PROSE, ids=lambda p: p.name)
def test_every_inline_expression_evaluates(path):
    exprs = INLINE.findall(path.read_text(encoding="utf-8"))
    check_language.INLINE_ERRORS.clear()
    for expr in exprs:
        check_language.evaluate_inline_python(expr)
    assert not check_language.INLINE_ERRORS


def test_bad_inline_expression_is_reported_not_masked():
    check_language.INLINE_ERRORS.clear()
    check_language.evaluate_inline_python("n['no_such_metric']")
    assert check_language.INLINE_ERRORS
    check_language.INLINE_ERRORS.clear()


def test_unannotated_citation_detection():
    find = check_language.find_unannotated_citations
    assert find("text [@Rutz2022] more") == ["Rutz2022"]
    assert find("[@cito_extends:Rutz2022; @Kim2024]") == ["Kim2024"]
    assert find("[@cito_extends:Rutz2022; @cito_usesDataFrom:Kim2024]") == []
    # SMILES chirality and e-mail addresses are not citations
    assert find(r"\texttt{CC(C)C[C@@H]..}") == []
    assert find("someone@example.org") == []


def test_manuscript_citations_are_all_annotated():
    text = (ROOT / "manuscript.qmd").read_text(encoding="utf-8")
    assert check_language.find_unannotated_citations(text) == []


def test_si_cito_table_is_generated():
    """The SI CiTO table is computed from the annotation file, so its counts cannot drift."""
    si = (ROOT / "si" / "supporting_information.qmd").read_text(encoding="utf-8")
    assert 'rows("data/processed/cito_annotations.tsv")' in si


def test_query_count_matches_files():
    import json

    n = json.loads((ROOT / "data" / "processed" / "numbers.json").read_text(encoding="utf-8"))["n"]
    assert len(list((ROOT / "queries" / "manuscript").glob("*.ttl"))) == n["sparql_ttl_manuscript"]
    assert len(list((ROOT / "queries" / "gallery").glob("*.ttl"))) == n["sparql_ttl_gallery"]


def test_bibliography_files_in_sync():
    """Cited keys, dois.txt, keys.tsv, manual.bib, and references.bib must match 1:1."""
    bib_dir = ROOT / "bib"
    dois_txt = {
        ln.strip()
        for ln in (bib_dir / "dois.txt").read_text(encoding="utf-8").splitlines()
        if ln.strip() and not ln.strip().startswith("#")
    }
    tsv_rows = [
        ln.split("\t") for ln in (bib_dir / "keys.tsv").read_text(encoding="utf-8").splitlines() if ln.strip() and not ln.startswith("#")
    ]
    tsv_dois = {r[0] for r in tsv_rows}
    tsv_keys = {r[1] for r in tsv_rows}
    manual_keys = set(re.findall(r"^@[A-Za-z]+\{([^,\s]+)", (bib_dir / "manual.bib").read_text(encoding="utf-8"), re.M))
    ref_keys = set(re.findall(r"^@[A-Za-z]+\{([^,\s]+)", (bib_dir / "references.bib").read_text(encoding="utf-8"), re.M))
    cited_keys = {key for p in PROSE for key in re.findall(r"@cito_[A-Za-z_]+:([A-Za-z0-9_]+)", p.read_text(encoding="utf-8"))}
    assert tsv_dois == dois_txt
    assert not (tsv_keys & manual_keys)
    assert tsv_keys | manual_keys == ref_keys == cited_keys


def test_manual_bib_matches_references_tail():
    manual = (ROOT / "bib" / "manual.bib").read_text(encoding="utf-8").strip()
    references = (ROOT / "bib" / "references.bib").read_text(encoding="utf-8").strip()
    assert references.endswith(manual)


def test_dois2bib_address_override():
    import dois2bib

    sample = "@inproceedings{Bast2017, publisher={ACM}, year={2017} }"
    updated = dois2bib.apply_address_override(sample, "10.1145/3132847.3132921")
    assert "address={New York, NY}" in updated
    assert dois2bib.apply_address_override(updated, "10.1145/3132847.3132921") == updated


def test_license_files_and_pyproject_harmonized():
    license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert "MIT" in license_text
    assert "CC-BY-4.0" in license_text or "CC BY 4.0" in license_text
    assert 'license = { text = "MIT AND CC-BY-4.0" }' in pyproject


def test_editor_preview_watermark_injection():
    import build_editor_preview

    ms_sample = "---\ntitle: T\nformat:\n  acs-pdf:\n    keep-tex: true\n    include-in-header:\n      text: |\n        \\usepackage{booktabs}\nfilters:\n  - x.lua\n---\n\nBody.\n"
    ms_out = build_editor_preview.inject_watermark(
        ms_sample,
        build_editor_preview.MANUSCRIPT_WATERMARK,
        disable_keep_tex=True,
    )
    assert "keep-tex: false" in ms_out
    assert r"\usepackage{booktabs}" in ms_out
    assert r"\usepackage{eso-pic}" in ms_out
    assert "DRAFT VERSION" in ms_out
    assert "filters:\n" in ms_out

    si_sample = "---\ntitle: S\nformat:\n  pdf:\n    include-in-header:\n      text: |\n        \\usepackage{array}\n---\n\nSI Body.\n"
    si_out = build_editor_preview.inject_watermark(si_sample, build_editor_preview.SI_WATERMARK)
    assert r"\usepackage{array}" in si_out
    assert "DRAFT SI" in si_out
