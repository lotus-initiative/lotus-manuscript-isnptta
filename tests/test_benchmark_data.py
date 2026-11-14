"""The structure-recovery summary must agree with the per-compound detail table."""

import csv

from conftest import ROOT

RAW = ROOT / "data" / "raw"
TOOLS = ["opsin", "cir", "chembl", "pubchem", "decimer"]


def _read(name):
    with (RAW / name).open(encoding="utf-8") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def test_summary_matches_detail():
    detail = _read("structure_recovery_benchmark.tsv")
    summary = {r["method"]: r for r in _read("structure_recovery_summary.tsv")}
    n = len(detail)
    for tool in [*TOOLS, "smiles_2027"]:
        assert int(summary[tool]["n_total"]) == n
        assert int(summary[tool]["planar_hits"]) == sum(int(r[f"{tool}_planar"]) for r in detail)
        assert int(summary[tool]["exact_hits"]) == sum(int(r[f"{tool}_exact"]) for r in detail)
    union_p = sum(any(int(r[f"{t}_planar"]) for t in TOOLS) for r in detail)
    union_e = sum(any(int(r[f"{t}_exact"]) for t in TOOLS) for r in detail)
    assert int(summary["union_posthoc"]["planar_hits"]) == union_p
    assert int(summary["union_posthoc"]["exact_hits"]) == union_e


def test_percentages_match_counts():
    for r in _read("structure_recovery_summary.tsv"):
        n = int(r["n_total"])
        assert r["planar_pct"] == f"{100.0 * int(r['planar_hits']) / n:.1f}"
        assert r["exact_pct"] == f"{100.0 * int(r['exact_hits']) / n:.1f}"


def test_exact_hit_implies_planar_hit():
    for r in _read("structure_recovery_benchmark.tsv"):
        for t in TOOLS:
            assert int(r[f"{t}_exact"]) <= int(r[f"{t}_planar"]), (r["name"], t)


def test_cir_http_500_counts_as_miss_not_transport_error(monkeypatch):
    import io
    import urllib.error

    import benchmark_structure_recovery as bench

    def fake_urlopen_500(req, timeout=8):
        raise urllib.error.HTTPError(req.full_url, 500, "Page not found (500)", {}, io.BytesIO(b"Page not found"))

    def fake_urlopen_503(req, timeout=8):
        raise urllib.error.HTTPError(req.full_url, 503, "Service Unavailable", {}, io.BytesIO(b""))

    monkeypatch.setattr(bench.time, "sleep", lambda _secs: None)
    monkeypatch.setattr(bench.urllib.request, "urlopen", fake_urlopen_500)
    assert bench.run_query(bench.query_cir, "Stachyline B", attempts=2) == ([], False)

    monkeypatch.setattr(bench.urllib.request, "urlopen", fake_urlopen_503)
    assert bench.run_query(bench.query_cir, "Stachyline B", attempts=2) == ([], True)
