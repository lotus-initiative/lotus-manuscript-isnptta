#!/usr/bin/env python3
"""Execute QLever-targeted SPARQL examples stored in SIB SHACL Turtle (.ttl) format.

All queries live under ``queries/manuscript/*.ttl`` and ``queries/gallery/*.ttl``
following the LOTUS SPARQL examples convention (``../lotus-sparql-examples``) and
target QLever (``https://qlever.dev/api/wikidata``) with optional federation to
IDSM Sachem (``https://idsm.elixir-czech.cz/sparql/endpoint/wikidata``).

Usage:
    uv run python scripts/fetch_sparql.py queries/manuscript/17_taxon_ethnobotanical_uses.ttl ...
    uv run python scripts/fetch_sparql.py --manuscript
    uv run python scripts/fetch_sparql.py --gallery [--reset-gallery-logs]
    uv run python scripts/fetch_sparql.py --all
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import pathlib
import re
import time

import httpx

from http_identity import USER_AGENT

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
QUERIES_DIR = ROOT / "queries"
MANUSCRIPT_DIR = QUERIES_DIR / "manuscript"
GALLERY_DIR = QUERIES_DIR / "gallery"

QLEVER_ENDPOINT = "https://qlever.dev/api/wikidata"

_TARGET_RE = re.compile(r"schema:target\s+<([^>]+)>")
_SELECT_RE = re.compile(r'sh:select\s+"""\n?(.*?)\n?"""', re.DOTALL)


def utc_now_iso() -> str:
    """Return an ISO-8601 UTC timestamp with Z suffix."""
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_short(path: pathlib.Path) -> str:
    """Return the first 12 hex characters of the file SHA-256 digest."""
    return hashlib.sha256(path.read_bytes()).hexdigest()[:12]


def parse_ttl_query(ttl_path: pathlib.Path) -> tuple[str, str]:
    """Extract the SPARQL SELECT body and schema:target endpoint from a .ttl file."""
    text = ttl_path.read_text(encoding="utf-8")
    target_match = _TARGET_RE.search(text)
    if not target_match:
        raise ValueError(f"{ttl_path}: missing schema:target <...> triple")
    endpoint = target_match.group(1).strip()
    if endpoint != QLEVER_ENDPOINT:
        raise ValueError(f"{ttl_path}: expected target {QLEVER_ENDPOINT}, got {endpoint}")
    select_match = _SELECT_RE.search(text)
    if not select_match:
        raise ValueError(f'{ttl_path}: missing sh:select """...""" block')
    return select_match.group(1).strip(), endpoint


def run_sparql_query(ttl_path: pathlib.Path, *, is_gallery: bool | None = None) -> tuple[int, float]:
    """Execute one .ttl SPARQL query against QLever and store its TSV output."""
    if is_gallery is None:
        is_gallery = "gallery" in ttl_path.parts
    query_text, endpoint = parse_ttl_query(ttl_path)
    name = ttl_path.stem
    out_path = RAW_DIR / (f"gallery_{name}.tsv" if is_gallery else f"{name}.tsv")

    headers = {
        "Accept": "text/tab-separated-values",
        "User-Agent": USER_AGENT,
    }
    params = {"query": query_text}

    t0 = time.perf_counter()
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(endpoint, data=params, headers=headers)
        resp.raise_for_status()
        out_path.write_text(resp.text, encoding="utf-8")
    elapsed = time.perf_counter() - t0

    lines = out_path.read_text(encoding="utf-8").splitlines()
    rows = max(0, len(lines) - 1)

    if is_gallery:
        timing_path = RAW_DIR / "_gallery_timing.tsv"
        with timing_path.open("a", encoding="utf-8") as fh:
            fh.write(f"{name}\t{utc_now_iso()}\t{endpoint}\t{rows}\t{elapsed:.6f}\n")
        print(f"[gallery] {name}: rows={rows}, time={elapsed:.3f}s -> {out_path.relative_to(ROOT)}")
    else:
        prov_path = RAW_DIR / "_provenance.tsv"
        with prov_path.open("a", encoding="utf-8") as fh:
            fh.write(f"{name}\t{utc_now_iso()}\t{sha256_short(ttl_path)}\n")
        print(f"[sparql] {name}: rows={rows}, time={elapsed:.3f}s -> {out_path.relative_to(ROOT)}")

    return rows, elapsed


def write_gallery_similarity_summary(timings: dict[str, tuple[int, float]]) -> None:
    """Recompute data/raw/_gallery_similarity.tsv from federated QLever+IDSM hit outputs."""
    configs = [
        ("piperine", 0.85, RAW_DIR / "gallery_piperine_similarity_hits.tsv", "piperine_similarity_by_taxon"),
        ("quillaja", 0.9, RAW_DIR / "gallery_quillaja_similarity_hits.tsv", "quillaja_similarity_by_taxon"),
    ]
    lines: list[str] = []
    for name, cutoff, hits_path, by_taxon_key in configs:
        if not hits_path.exists():
            continue
        hits = {ln.strip() for ln in hits_path.read_text(encoding="utf-8").splitlines()[1:] if ln.strip()}
        elapsed = timings.get(by_taxon_key, (0, 0.0))[1]
        lines.append(f"{name}\t{len(hits)}\t{cutoff}\t{elapsed:.1f}\n")
    if lines:
        (RAW_DIR / "_gallery_similarity.tsv").write_text("".join(lines), encoding="utf-8")
        print(f"[similarity] Updated data/raw/_gallery_similarity.tsv ({len(lines)} rows)")


def run_gallery(*, reset_logs: bool = False) -> None:
    """Run all gallery SPARQL queries in QLever-only mode."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if reset_logs:
        (RAW_DIR / "_gallery_timing.tsv").write_text("", encoding="utf-8")
    timings: dict[str, tuple[int, float]] = {}
    for ttl in sorted(GALLERY_DIR.glob("*.ttl")):
        timings[ttl.stem] = run_sparql_query(ttl, is_gallery=True)
    write_gallery_similarity_summary(timings)


def run_manuscript() -> None:
    """Run all manuscript SPARQL queries against QLever."""
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    for ttl in sorted(MANUSCRIPT_DIR.glob("*.ttl")):
        run_sparql_query(ttl, is_gallery=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Execute QLever SPARQL (.ttl) queries.")
    parser.add_argument("queries", nargs="*", type=pathlib.Path, help="Specific .ttl query files to run.")
    parser.add_argument("--manuscript", action="store_true", help="Run all queries/manuscript/*.ttl queries.")
    parser.add_argument("--gallery", action="store_true", help="Run all queries/gallery/*.ttl queries.")
    parser.add_argument("--reset-gallery-logs", action="store_true", help="Clear _gallery_timing.tsv before running gallery.")
    parser.add_argument("--all", action="store_true", help="Run both manuscript and gallery queries.")
    args = parser.parse_args()

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    if args.all:
        run_manuscript()
        run_gallery(reset_logs=args.reset_gallery_logs)
        return
    if args.manuscript:
        run_manuscript()
    if args.gallery:
        run_gallery(reset_logs=args.reset_gallery_logs)
    for qpath in args.queries:
        run_sparql_query(qpath)


if __name__ == "__main__":
    main()
