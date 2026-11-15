#!/usr/bin/env python3
"""Fetch the Open Tree of Life synthetic subtree for the Magnoliaceae species of Figure 3A.

Reads the species from data/raw/23_magnoliaceae_name_links.tsv and their Open Tree
identifiers from the LOTUS export, asks the Open Tree API for the induced subtree,
and writes data/raw/ott_magnoliaceae.nwk (with a header giving the date and dropped IDs)
and data/raw/ott_magnoliaceae_ids.tsv.
Needs the network.
"""

from __future__ import annotations

import csv
import datetime as dt
import pathlib

import httpx

ROOT = pathlib.Path(__file__).resolve().parent.parent
LINKS = ROOT / "data" / "raw" / "23_magnoliaceae_name_links.tsv"
FROZEN = ROOT / "data" / "raw" / "lotus-export" / "frozen.csv"
OUT = ROOT / "data" / "raw" / "ott_magnoliaceae.nwk"
API = "https://api.opentreeoflife.org/v3/tree_of_life/induced_subtree"


def main() -> None:
    names = {r["?taxon_name"].strip('"') for r in csv.DictReader(LINKS.open(encoding="utf-8"), delimiter="\t")}
    ott: dict[str, int] = {}
    with FROZEN.open(encoding="utf-8", newline="") as fh:
        for r in csv.DictReader(fh):
            if r["taxon_name"] in names and r["taxon_ott"]:
                ott[r["taxon_name"]] = int(r["taxon_ott"])
    ids, dropped = sorted(set(ott.values())), []
    for _ in range(10):
        resp = httpx.post(API, json={"ott_ids": ids, "label_format": "name_and_id"}, timeout=60)
        if resp.status_code == 200:
            break
        bad = [int(k[3:]) for k in resp.json().get("unknown", {})]
        if not bad:
            resp.raise_for_status()
        dropped += bad
        ids = [i for i in ids if i not in bad]
    newick = resp.json()["newick"]
    date = dt.datetime.now(dt.UTC).strftime("%Y-%m-%d")
    OUT.write_text(
        f"[Open Tree of Life induced subtree, {date}; {len(ids)} tips; dropped (not in synthesis): {dropped}]\n{newick}\n", encoding="utf-8"
    )
    with (ROOT / "data" / "raw" / "ott_magnoliaceae_ids.tsv").open("w", encoding="utf-8") as fh:
        fh.write("taxon_name\tott_id\n" + "".join(f"{k}\t{v}\n" for k, v in sorted(ott.items())))
    print(f"[ott] {len(ids)} tips, dropped {dropped} -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
