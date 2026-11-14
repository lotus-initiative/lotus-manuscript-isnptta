"""The committed metrics must be exactly what the committed inputs produce."""

import json

import compute_numbers
from conftest import ROOT


def test_compute_matches_committed_numbers_json():
    committed = json.loads((ROOT / "data" / "processed" / "numbers.json").read_text(encoding="utf-8"))
    assert compute_numbers.compute() == committed


def test_journal_metrics_are_looked_up_by_name():
    n = compute_numbers.compute()["n"]
    journals = {}
    for line in (ROOT / "data" / "processed" / "export_journals.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        name, refs, pairs = line.split("\t")
        journals[name] = (int(refs), int(pairs))
    assert n["phytochem_pairs"] == journals["Phytochemistry"][1]
    assert n["cpb_pairs"] == journals["Chemical & Pharmaceutical Bulletin"][1]
    assert n["planta_med_pairs"] == journals["Planta Medica"][1]
    assert n["cnc_pairs"] == journals["Chemistry of Natural Compounds"][1]
    assert n["jnp_pairs"] == journals["Journal of Natural Products"][1]


def test_formatters():
    assert compute_numbers.fmt(925759) == "925,759"
    assert compute_numbers.pct(1, 3) == "33.3"
    assert compute_numbers.pct(1, 3, 0) == "33"


def test_metrics_fmt_accepts_strings():
    import metrics

    assert metrics.fmt("1,234") == "1,234"
    assert metrics.fmt(12.0) == "12"
