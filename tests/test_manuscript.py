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


def test_si_cito_counts_match_annotations():
    """The SI summary table hand-lists CiTO counts; keep them equal to the extracted annotations."""
    from collections import Counter

    rows = (ROOT / "data" / "processed" / "cito_annotations.tsv").read_text(encoding="utf-8").splitlines()[1:]
    counts = Counter(r.split("\t")[1] for r in rows if r.strip())
    si = (ROOT / "si" / "supporting_information.qmd").read_text(encoding="utf-8")
    assert f"all {sum(counts.values())} Citation Typing Ontology" in si
    for predicate, k in counts.items():
        assert re.search(rf"\\texttt\{{{re.escape(predicate)}\}} & {k} &", si), predicate


def test_si_literal_counts_match_data():
    """The SI has no inline metrics, so its hand-typed counts are checked against the data here."""
    import json

    si = (ROOT / "si" / "supporting_information.qmd").read_text(encoding="utf-8")
    n = json.loads((ROOT / "data" / "processed" / "numbers.json").read_text(encoding="utf-8"))["n"]
    timeline = (ROOT / "data" / "raw" / "timeline.tsv").read_text(encoding="utf-8").splitlines()[1:]
    words = {15: "Fifteen"}
    assert f"{words[len(timeline)]} historical milestones" in si
    eras = {line.split("\t")[1] for line in timeline}
    assert len(eras) == 3 and "three eras of knowledge transmission" in si
    assert f"Worked {n['si_rows']}-row" in si
    assert f"across {n['rec_n']} recent *Journal of Natural Products* compounds" in si
    n_ms = len(list((ROOT / "queries" / "manuscript").glob("*.ttl")))
    n_gal = len(list((ROOT / "queries" / "gallery").glob("*.ttl")))
    assert n_ms == n["sparql_ttl_manuscript"] == 31
    assert n_gal == n["sparql_ttl_gallery"] == 12
    assert rf"\texttt{{gallery/*.ttl}} & {n_ms + n_gal} &" in si
