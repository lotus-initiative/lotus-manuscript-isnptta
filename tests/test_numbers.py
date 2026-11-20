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


def test_tree_kingdom_summary_partition():
    """Kingdom partition rows in tree_kingdom_summary.tsv sum cleanly to TOTAL and match headline metrics."""
    rows = compute_numbers.read_tsv_dicts(ROOT / "data" / "processed" / "tree_kingdom_summary.tsv")
    by_kg = {r["kingdom_group"]: r for r in rows}
    parts = [r for r in rows if r["kingdom_group"] != "TOTAL"]
    total = by_kg["TOTAL"]
    for col in ("tree_clades", "tree_taxa", "total_taxa", "tree_pairs", "total_pairs"):
        assert sum(int(r[col]) for r in parts) == int(total[col])
    n = compute_numbers.compute()["n"]
    assert int(total["tree_clades"]) == n["tree_clades"]
    assert int(total["tree_taxa"]) == n["tree_taxa"]
    assert int(total["total_taxa"]) == n["taxa"]
    assert int(total["tree_compounds"]) == n["tree_compounds"]
    assert int(total["total_compounds"]) == n["compounds"]
    assert int(total["tree_connectivities"]) == n["tree_connectivities"]
    assert int(total["total_connectivities"]) == n["connectivities"]
    assert int(total["tree_pairs"]) == n["tree_pairs"]
    assert int(total["total_pairs"]) == n["pairs"]
    assert n["tree_compounds_pct"] == "83.2"
