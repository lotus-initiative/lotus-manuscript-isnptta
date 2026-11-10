#!/usr/bin/env python3
"""Summarise the LOTUS export and gallery datasets with DuckDB, and build the 2027 SI example.

Executes scripts/summarise_export.sql and scripts/gallery.sql using the Python
duckdb package, and writes si/jnp_example_2027_submission.tsv.

Run via uv:
    uv run python scripts/summarise_export.py
"""

from __future__ import annotations

import csv
import pathlib
import duckdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROC_DIR = ROOT / "data" / "processed"
SI_DIR = ROOT / "si"
SCRIPTS_DIR = ROOT / "scripts"


def run_sql_script(sql_path: pathlib.Path) -> None:
    """Execute a multi-statement DuckDB SQL script in an in-memory DuckDB session."""
    sql_text = sql_path.read_text(encoding="utf-8")
    con = duckdb.connect(":memory:")
    con.execute(sql_text)
    con.close()
    print(f"[duckdb] Executed {sql_path.relative_to(ROOT)}")


def build_si_2027_example() -> pathlib.Path:
    """Build si/jnp_example_2027_submission.tsv from export_jnp_recent_7.tsv and 14_jnp_recent_compounds.tsv."""
    rec_path = PROC_DIR / "export_jnp_recent_7.tsv"
    lbl_path = RAW_DIR / "14_jnp_recent_compounds.tsv"
    out_path = SI_DIR / "jnp_example_2027_submission.tsv"

    labels: dict[str, str] = {}
    for line in lbl_path.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        iri, raw_label = line.split("\t", 1)
        qid = iri.strip("<>").rsplit("/", 1)[-1]
        if raw_label.endswith("@en"):
            labels[qid] = raw_label[:-3].strip('"')

    # Context annotations curated from the primary JNP articles using Bioregistry / OBO Foundry / Darwin Core CURIEs
    article_context: dict[tuple[str, str], tuple[str, str, str, str]] = {
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671552"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:MPU)",
            "FAO:0000011 (basidioma)",
            "CHMO:0000591 (1D/2D NMR); CHMO:0000470 (HRESIMS); CHMO:0000795 (ECD)",
        ),
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671553"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:MPU)",
            "FAO:0000011 (basidioma)",
            "CHMO:0000591 (1D/2D NMR); CHMO:0000470 (HRESIMS); CHMO:0000795 (ECD)",
        ),
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671554"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:MPU)",
            "FAO:0000011 (basidioma)",
            "CHMO:0000591 (1D/2D NMR); CHMO:0000470 (HRESIMS); CHMO:0000795 (ECD)",
        ),
        ("10.1021/ACS.JNATPROD.6C00782", "Q141169213"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:LIP)",
            "FAO:0000011 (basidioma)",
            "ECO:0000362 (BGC mining); CHMO:0000705 (LC-MS/MS); CHMO:0000591 (NMR)",
        ),
        ("10.1021/ACS.JNATPROD.4C00258", "Q125704760"): (
            "new",
            "dwc:LivingSpecimen (BCO:0000045)",
            "UBERON:0001003 (cuticle)",
            "CHMO:0000591 (1D/2D NMR); CHMO:0000497 (GC-MS)",
        ),
        ("10.1021/ACS.JNATPROD.3C00750", "Q124636245"): (
            "new",
            "dwc:LivingSpecimen (BCO:0000045; strain:293K04)",
            "BTO:0000316 (culture medium); RO:0002454 wd:Q4122726 (Callyspongia)",
            "CHMO:0000705 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)",
        ),
        ("10.1021/ACS.JNATPROD.3C00750", "Q124636246"): (
            "new",
            "dwc:LivingSpecimen (BCO:0000045; strain:293K04)",
            "BTO:0000316 (culture medium); RO:0002454 wd:Q4122726 (Callyspongia)",
            "CHMO:0000705 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)",
        ),
        ("10.1021/ACS.JNATPROD.2C01084", "Q106045488"): (
            "known",
            "dwc:MaterialSample (OBI:0000747; ih:LBV)",
            "PO:0025025 (root bark)",
            "CHMO:0000591 (1D/2D NMR); CHMO:0000146 (X-ray); CHMO:0000705 (LC-MS/MS)",
        ),
        ("10.1021/ACS.JNATPROD.2C01084", "Q118233688"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:LBV)",
            "PO:0025025 (root bark)",
            "CHMO:0000705 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)",
        ),
        ("10.1021/ACS.JNATPROD.2C01084", "Q118233689"): (
            "new",
            "dwc:PreservedSpecimen (BCO:0000046; ih:LBV)",
            "PO:0025025 (root bark)",
            "CHMO:0000705 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)",
        ),
        ("10.1021/ACS.JNATPROD.3C00092", "Q27138410"): (
            "known",
            "dwc:LivingSpecimen (BCO:0000045)",
            "PO:0025034 (leaf)",
            "CHMO:0000705 (UPLC-MS/MS); CHMO:0000591 (NMR)",
        ),
        ("10.1021/ACS.JNATPROD.3C00092", "Q27138411"): (
            "known",
            "dwc:LivingSpecimen (BCO:0000045)",
            "PO:0025034 (leaf)",
            "CHMO:0000705 (UPLC-MS/MS); CHMO:0000591 (NMR)",
        ),
    }

    with rec_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        by_key: dict[tuple[str, str], dict[str, str]] = {}
        for row in reader:
            k = (row["doi"].upper(), row["compound_qid"])
            if k in article_context and k not in by_key:
                by_key[k] = row

    ordered_keys = list(article_context.keys())
    header = [
        "compound_number",
        "name",
        "smiles",
        "inchikey",
        "status",
        "organism",
        "taxon_id",
        "voucher_or_strain",
        "part_or_condition",
        "observation",
        "evidence",
        "doi",
    ]
    out_rows = ["\t".join(header)]
    for idx, k in enumerate(ordered_keys, start=1):
        row = by_key[k]
        status, voucher, part, evidence = article_context[k]
        cqid = row["compound_qid"]
        out_rows.append(
            "\t".join(
                [
                    str(idx),
                    labels.get(cqid, cqid),
                    row["isomeric_smiles"],
                    row["inchikey"],
                    status,
                    row["taxon_name"],
                    f"wd:{row['taxon_qid']}",
                    voucher,
                    part,
                    "isolated",
                    evidence,
                    row["doi"].lower(),
                ]
            )
        )

    out_path.write_text("\n".join(out_rows) + "\n", encoding="utf-8")
    print(f"[si] Wrote {len(out_rows) - 1} worked 2027 SI rows -> {out_path.relative_to(ROOT)}")
    return out_path


def main() -> None:
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    frozen_csv = RAW_DIR / "lotus-export" / "frozen.csv"
    if frozen_csv.exists():
        run_sql_script(SCRIPTS_DIR / "summarise_export.sql")
        if (RAW_DIR / "gallery_compound_classes.tsv").exists():
            run_sql_script(SCRIPTS_DIR / "gallery.sql")
    else:
        print(f"[duckdb] {frozen_csv.relative_to(ROOT)} not present locally; using existing data/processed/*.tsv")
    build_si_2027_example()


if __name__ == "__main__":
    main()
