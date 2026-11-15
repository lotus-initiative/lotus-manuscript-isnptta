#!/usr/bin/env python3
"""Draw the structure recovery sample: one compound per Journal of Natural Products article.

Reads data/raw/lotus-export/frozen.csv (offline), picks SAMPLE_SIZE articles at random
(fixed seed) and one compound from each, then reads each compound's English label
from Wikidata through QLever. Writes data/raw/recovery_sample.tsv. Needs the network.
"""

from __future__ import annotations

import csv
import pathlib
import random
from collections import defaultdict

import httpx

from http_identity import USER_AGENT

ROOT = pathlib.Path(__file__).resolve().parent.parent
FROZEN = ROOT / "data" / "raw" / "lotus-export" / "frozen.csv"
OUT = ROOT / "data" / "raw" / "recovery_sample.tsv"
SAMPLE_SIZE = 200
SEED = 2027
QLEVER = "https://qlever.dev/api/wikidata"


def labels(qids: list[str]) -> dict[str, str]:
    """English labels from Wikidata, read through the QLever endpoint used for all other queries."""
    values = " ".join(f"wd:{q}" for q in qids)
    query = (
        "PREFIX wd: <http://www.wikidata.org/entity/> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#> "
        f'SELECT ?c ?l WHERE {{ VALUES ?c {{ {values} }} ?c rdfs:label ?l . FILTER(LANG(?l) = "en") }}'
    )
    resp = httpx.post(
        QLEVER, data={"query": query}, headers={"User-Agent": USER_AGENT, "Accept": "application/sparql-results+json"}, timeout=120
    )
    resp.raise_for_status()
    data = resp.json()
    return {b["c"]["value"].rsplit("/", 1)[-1]: b["l"]["value"] for b in data["results"]["bindings"]}


def main() -> None:
    by_article: dict[str, dict[str, dict[str, str]]] = defaultdict(dict)
    with FROZEN.open(encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh):
            if row["reference_journal_label"] == "Journal of Natural Products" and row["compound_smiles_iso"]:
                by_article[row["reference_qid"]].setdefault(row["compound_qid"], row)
    rng = random.Random(SEED)
    articles = sorted(by_article)
    rng.shuffle(articles)
    picked = []
    for art in articles[: SAMPLE_SIZE * 2]:
        cq = rng.choice(sorted(by_article[art]))
        picked.append(by_article[art][cq])
    names = labels([r["compound_qid"] for r in picked])
    rows = [r for r in picked if r["compound_qid"] in names and not names[r["compound_qid"]].startswith("Q")][:SAMPLE_SIZE]
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["compound_qid", "name", "inchikey", "isomeric_smiles", "reference_qid", "doi", "year", "taxon_name"])
        for r in rows:
            w.writerow(
                [
                    r["compound_qid"],
                    names[r["compound_qid"]],
                    r["compound_inchikey"],
                    r["compound_smiles_iso"],
                    r["reference_qid"],
                    r["reference_doi"],
                    (r["reference_date"] or "")[:4],
                    r["taxon_name"],
                ]
            )
    print(f"[sample] {len(rows)} compounds from {len(rows)} articles -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
