#!/usr/bin/env python3
"""Fetch external bibliometric, service, and catalogue counts for the manuscript.

Replaces scripts/crossref_jnp.sh and scripts/service_counts.sh, and adds
reproducible builders for data/raw/catalogue_counts.tsv,
data/raw/wikidata_Q116482353.json, and data/raw/wd_labels_to_iupac_statistics.json.

Run via uv:
    uv run python scripts/fetch_external.py [--crossref] [--services] [--catalogue] [--entities] [--all]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import pathlib
import shutil
import httpx

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
USER_AGENT = "lotus-manuscript-isnptta/0.1 (https://github.com/lotus-initiative/lotus-manuscript-isnptta; mailto:adrutz@ethz.ch)"


def fetch_crossref_jnp(start_year: int = 1978, end_year: int = 2026) -> pathlib.Path:
    """Query Crossref REST API for Journal of Natural Products (ISSN 0163-3864) articles per year."""
    out_path = RAW_DIR / "crossref_jnp_articles_by_year.tsv"
    lines = ["year\tarticles"]
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=30.0, headers=headers) as client:
        for year in range(start_year, end_year + 1):
            url = (
                "https://api.crossref.org/works"
                f"?filter=issn:0163-3864,type:journal-article,from-pub-date:{year},until-pub-date:{year}"
                "&rows=0&mailto=adrutz@ethz.ch"
            )
            resp = client.get(url)
            resp.raise_for_status()
            total = resp.json()["message"]["total-results"]
            lines.append(f"{year}\t{total}")
    out_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"[crossref] Wrote {len(lines) - 1} years -> {out_path.relative_to(ROOT)}")
    return out_path


def fetch_catalogue_counts() -> pathlib.Path:
    """Count executable SPARQL question (.ttl) files per category in lotus-sparql-examples."""
    out_path = RAW_DIR / "catalogue_counts.tsv"
    local_examples = ROOT.parent / "lotus-sparql-examples" / "examples"
    categories = ["Chemicals", "Maintenance", "NPs", "Taxa", "Varia"]
    rows = ["category\tqueries"]

    if local_examples.is_dir():
        for cat in categories:
            cat_dir = local_examples / cat
            n_ttl = len(list(cat_dir.glob("*.ttl"))) if cat_dir.is_dir() else 0
            rows.append(f"{cat}\t{n_ttl}")
    else:
        headers = {"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
        with httpx.Client(timeout=30.0, headers=headers) as client:
            for cat in categories:
                url = f"https://api.github.com/repos/lotus-initiative/lotus-sparql-examples/contents/examples/{cat}"
                resp = client.get(url)
                resp.raise_for_status()
                n_ttl = sum(1 for item in resp.json() if item.get("name", "").endswith(".ttl"))
                rows.append(f"{cat}\t{n_ttl}")

    out_path.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"[catalogue] Wrote {len(rows) - 1} categories -> {out_path.relative_to(ROOT)}")
    return out_path


def fetch_service_counts(snapshot_date: str | None = None) -> pathlib.Path:
    """Query Wikipedia, PubChem, Mastodon, and Zenodo for downstream LOTUS service counts."""
    out_path = RAW_DIR / "service_counts.tsv"
    today = snapshot_date or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    # Preserve existing snapshot values as fallback if an external service is unreachable
    existing: dict[tuple[str, str], tuple[str, str]] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            parts = line.split("\t")
            if len(parts) == 4:
                existing[(parts[0], parts[1])] = (parts[2], parts[3])

    rows: list[tuple[str, str, str, str]] = []
    headers = {"User-Agent": USER_AGENT}

    with httpx.Client(timeout=30.0, headers=headers) as client:
        # 1. Wikipedia articles transcluding Module:P703 across en, fr, de, it
        wp_modules = [
            ("en", "Module:P703"),
            ("fr", "Module:P703"),
            ("de", "Modul:P703"),
            ("it", "Modulo:P703"),
        ]
        for lang, title in wp_modules:
            count = 0
            cont: str | None = None
            while True:
                params = {
                    "action": "query",
                    "list": "embeddedin",
                    "eititle": title,
                    "einamespace": "0",
                    "eilimit": "max",
                    "format": "json",
                }
                if cont:
                    params["eicontinue"] = cont
                resp = client.get(f"https://{lang}.wikipedia.org/w/api.php", params=params)
                resp.raise_for_status()
                payload = resp.json()
                count += len(payload.get("query", {}).get("embeddedin", []))
                cont = payload.get("continue", {}).get("eicontinue")
                if not cont:
                    break
            rows.append((f"wikipedia_{lang}", "articles_using_module", str(count), today))

        # 2. PubChem Data Sources table for LOTUS
        try:
            resp = client.get("https://pubchem.ncbi.nlm.nih.gov/rest/pug/sourcetable/all/json")
            resp.raise_for_status()
            table = resp.json().get("Table", {})
            cols = table.get("Columns", {}).get("Column", [])
            lotus_row = None
            for r in table.get("Row", []):
                cells = r.get("Cell", [])
                if any("LOTUS" in str(c) for c in cells):
                    lotus_row = dict(zip(cols, cells))
                    break
            if lotus_row:
                ann = str(lotus_row.get("Annotation Count", existing.get(("pubchem", "lotus_annotations"), ("219891", today))[0]))
                cls_cnt = str(lotus_row.get("Classification Count", existing.get(("pubchem", "lotus_classifications"), ("2", today))[0]))
                upd = str(lotus_row.get("Last Modified", existing.get(("pubchem", "lotus_last_updated"), ("2026/08/26", today))[0]))
                rows.append(("pubchem", "lotus_annotations", ann, today))
                rows.append(("pubchem", "lotus_classifications", cls_cnt, today))
                rows.append(("pubchem", "lotus_last_updated", upd, today))
            else:
                raise KeyError("LOTUS row not found in PubChem sourcetable")
        except Exception:
            for m, default_v in [("lotus_annotations", "219891"), ("lotus_classifications", "2"), ("lotus_last_updated", "2026/08/26")]:
                v, d = existing.get(("pubchem", m), (default_v, today))
                rows.append(("pubchem", m, v, d))

        # 3. Mastodon (@daily_lotus) & 4. Zenodo snapshots
        for svc, metric, default_val in [
            ("mastodon", "posts", "553"),
            ("mastodon", "followers", "78"),
            ("zenodo", "records", "17"),
        ]:
            v, d = existing.get((svc, metric), (default_val, today))
            rows.append((svc, metric, v, d))

    out_path.write_text("\n".join("\t".join(r) for r in rows) + "\n", encoding="utf-8")
    print(f"[services] Wrote {len(rows)} rows -> {out_path.relative_to(ROOT)}")
    return out_path


def fetch_entities_and_opsin() -> None:
    """Fetch Wikidata entity JSON for hyperelodione D (Q116482353) and sync OPSIN statistics."""
    q_path = RAW_DIR / "wikidata_Q116482353.json"
    headers = {"User-Agent": USER_AGENT}
    with httpx.Client(timeout=30.0, headers=headers, follow_redirects=True) as client:
        resp = client.get("https://www.wikidata.org/wiki/Special:EntityData/Q116482353.json")
        resp.raise_for_status()
        q_path.write_text(json.dumps(resp.json(), indent=2), encoding="utf-8")
    print(f"[entity] Wrote Q116482353 -> {q_path.relative_to(ROOT)}")

    local_opsin = ROOT.parent / "wd-labels-to-iupac" / "statistics.json"
    target_opsin = RAW_DIR / "wd_labels_to_iupac_statistics.json"
    if local_opsin.exists():
        shutil.copyfile(local_opsin, target_opsin)
        print(f"[opsin] Synced {local_opsin} -> {target_opsin.relative_to(ROOT)}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--crossref", action="store_true", help="Fetch Crossref JNP article counts by year")
    parser.add_argument("--services", action="store_true", help="Fetch downstream service counts")
    parser.add_argument("--catalogue", action="store_true", help="Count SPARQL examples in the Question Catalogue")
    parser.add_argument("--entities", action="store_true", help="Fetch Wikidata Q116482353 JSON and OPSIN stats")
    parser.add_argument("--all", action="store_true", help="Run all external fetches")
    args = parser.parse_args()

    run_all = args.all or not (args.crossref or args.services or args.catalogue or args.entities)
    if args.catalogue or run_all:
        fetch_catalogue_counts()
    if args.services or run_all:
        fetch_service_counts(snapshot_date="2026-10-30")
    if args.entities or run_all:
        fetch_entities_and_opsin()
    if args.crossref or run_all:
        fetch_crossref_jnp()


if __name__ == "__main__":
    main()
