#!/usr/bin/env python3
"""Execute SPARQL queries against QLever Wikidata and IDSM Sachem.

Replaces scripts/sparql.sh, scripts/sparql_timed.sh, and scripts/similarity_by_taxon.sh.
Run via uv:
    uv run python scripts/fetch_sparql.py [queries/NAME.rq ...]
    uv run python scripts/fetch_sparql.py --gallery
    uv run python scripts/fetch_sparql.py --similarity quillaja data/raw/gallery_quillaja_seeds.tsv 0.9
    uv run python scripts/fetch_sparql.py --all
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import pathlib
import time

import httpx

from http_identity import USER_AGENT

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
QUERIES_DIR = ROOT / "queries"
GALLERY_DIR = QUERIES_DIR / "gallery"

QLEVER_ENDPOINT = "https://qlever.dev/api/wikidata"
IDSM_ENDPOINT = "https://idsm.elixir-czech.cz/sparql/endpoint/wikidata"


def utc_now_iso() -> str:
    return dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_short(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def run_sparql_query(
    rq_path: pathlib.Path,
    endpoint: str = QLEVER_ENDPOINT,
    is_gallery: bool = False,
) -> pathlib.Path:
    """Run a single .rq file against a SPARQL endpoint and record provenance/timing."""
    name = rq_path.stem
    out_path = RAW_DIR / (f"gallery_{name}.tsv" if is_gallery else f"{name}.tsv")
    query_text = rq_path.read_text(encoding="utf-8")

    headers = {
        "Accept": "text/tab-separated-values",
        "User-Agent": USER_AGENT,
    }
    params: dict[str, str] = {"query": query_text}
    if not is_gallery and "qlever" in endpoint:
        params["timeout"] = "30s"

    t0 = time.perf_counter()
    with httpx.Client(timeout=300.0) as client:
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
            fh.write(f"{name}\t{utc_now_iso()}\t{sha256_short(rq_path)}\n")
        print(f"[sparql] {name}: rows={rows}, time={elapsed:.3f}s -> {out_path.relative_to(ROOT)}")

    return out_path


def run_similarity_by_taxon(name: str, seeds_tsv: pathlib.Path, cutoff: float) -> None:
    """Two-step federated similarity search: (1) IDSM Sachem, (2) QLever Wikidata."""
    t0 = time.perf_counter()
    seed_lines = seeds_tsv.read_text(encoding="utf-8").splitlines()[1:]
    smiles_list = []
    for line in seed_lines:
        if not line.strip():
            continue
        smi = line.split("\t")[-1].strip().strip('"')
        if smi:
            smiles_list.append(smi)

    hits: set[str] = set()
    headers = {
        "Accept": "text/tab-separated-values",
        "User-Agent": USER_AGENT,
    }
    with httpx.Client(timeout=120.0) as client:
        for smi in smiles_list:
            q = (
                "PREFIX sachem: <http://bioinfo.uochb.cas.cz/rdf/v1.0/sachem#> "
                "PREFIX xsd: <http://www.w3.org/2001/XMLSchema#> "
                "SELECT ?compound WHERE { "
                f'[ sachem:compound ?compound ] sachem:similaritySearch [ sachem:query "{smi}" ; sachem:cutoff "{cutoff}"^^xsd:double ] . '
                "}"
            )
            resp = client.post(IDSM_ENDPOINT, data={"query": q}, headers=headers)
            resp.raise_for_status()
            for row in resp.text.splitlines()[1:]:
                row_clean = row.strip()
                if row_clean:
                    hits.add(row_clean)

    sorted_hits = sorted(hits)
    n_sim = len(sorted_hits)
    vals = " ".join(sorted_hits)
    rq_out = GALLERY_DIR / f"{name}_by_taxon.rq"
    if name == "piperine":
        rq_out.write_text(
            f"# Compounds similar (IDSM, cutoff {cutoff}) to the seeds of {name}, grouped by parent taxon with pure-SPARQL shared-ancestor taxonomic proximity to Piper (wd:Q159536).\n"
            "PREFIX wd: <http://www.wikidata.org/entity/>\n"
            "PREFIX wdt: <http://www.wikidata.org/prop/direct/>\n"
            "SELECT ?parent_taxon ?parent_taxon_name ?count (COUNT(DISTINCT ?shared_anc) AS ?shared_ancestors) WHERE {\n"
            "  {\n"
            "    SELECT ?parent_taxon ?parent_taxon_name (COUNT(DISTINCT ?compound) AS ?count) WHERE {\n"
            f"      VALUES ?compound {{ {vals} }}\n"
            "      ?compound wdt:P703 ?taxon . ?taxon wdt:P171 ?parent_taxon . ?parent_taxon wdt:P225 ?parent_taxon_name .\n"
            "    }\n"
            "    GROUP BY ?parent_taxon ?parent_taxon_name\n"
            "  }\n"
            "  wd:Q159536 wdt:P171* ?shared_anc .\n"
            "  ?parent_taxon wdt:P171* ?shared_anc .\n"
            "}\n"
            "GROUP BY ?parent_taxon ?parent_taxon_name ?count\n"
            "ORDER BY DESC(?count) ASC(?parent_taxon)\n",
            encoding="utf-8",
        )
    else:
        rq_out.write_text(
            f"# Compounds similar (IDSM, cutoff {cutoff}) to the seeds of {name}, grouped by parent taxon (generated by scripts/fetch_sparql.py).\n"
            "PREFIX wdt: <http://www.wikidata.org/prop/direct/>\n"
            "SELECT ?parent_taxon ?parent_taxon_name (COUNT(DISTINCT ?compound) AS ?count) WHERE {\n"
            f"  VALUES ?compound {{ {vals} }}\n"
            "  ?compound wdt:P703 ?taxon . ?taxon wdt:P171 ?parent_taxon . ?parent_taxon wdt:P225 ?parent_taxon_name .\n"
            "}\n"
            "GROUP BY ?parent_taxon ?parent_taxon_name ORDER BY DESC(?count)\n",
            encoding="utf-8",
        )
    out_tsv = run_sparql_query(rq_out, endpoint=QLEVER_ENDPOINT, is_gallery=True)
    total_time = round(time.perf_counter() - t0, 1)
    sim_log = RAW_DIR / "_gallery_similarity.tsv"
    with sim_log.open("a", encoding="utf-8") as fh:
        fh.write(f"{name}\t{n_sim}\t{cutoff}\t{total_time}\n")
    taxa_rows = max(0, len(out_tsv.read_text(encoding="utf-8").splitlines()) - 1)
    print(f"[similarity] {name}: similar_compounds={n_sim}, parent_taxa={taxa_rows}, total_time={total_time}s")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("queries", nargs="*", help="Specific .rq files to execute")
    parser.add_argument("--endpoint", default=QLEVER_ENDPOINT, help="SPARQL endpoint URL")
    parser.add_argument("--gallery", action="store_true", help="Run all queries/gallery/*.rq queries")
    parser.add_argument(
        "--similarity",
        nargs=3,
        metavar=("NAME", "SEEDS_TSV", "CUTOFF"),
        help="Run two-step IDSM + QLever similarity search",
    )
    parser.add_argument("--all", action="store_true", help="Run all manuscript and gallery queries")
    args = parser.parse_args()

    if args.similarity:
        name, seeds, cutoff = args.similarity
        run_similarity_by_taxon(name, pathlib.Path(seeds), float(cutoff))
        return

    if args.queries:
        for q in args.queries:
            p = pathlib.Path(q).resolve()
            is_gal = GALLERY_DIR in p.parents
            run_sparql_query(p, endpoint=args.endpoint, is_gallery=is_gal)
        return

    if args.gallery or args.all:
        for rq in sorted(GALLERY_DIR.glob("*.rq")):
            # Similarity queries time out on WDQS and are replaced by the IDSM two-step search below,
            # which also regenerates the *_by_taxon.rq files; running the old copies first is wasted work.
            if rq.stem in ("piperine_similarity", "wd_nps_simillarity_to_classes") or rq.stem.endswith("_by_taxon"):
                continue
            run_sparql_query(rq, endpoint=QLEVER_ENDPOINT, is_gallery=True)
        run_similarity_by_taxon("quillaja", RAW_DIR / "gallery_quillaja_seeds.tsv", 0.9)
        run_similarity_by_taxon("piperine", RAW_DIR / "gallery_piperine_seed.tsv", 0.85)

    if args.all or not args.gallery:
        for rq in sorted(QUERIES_DIR.glob("*.rq")):
            run_sparql_query(rq, endpoint=args.endpoint, is_gallery=False)
            time.sleep(1.0)


if __name__ == "__main__":
    main()
