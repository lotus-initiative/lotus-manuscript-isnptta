#!/usr/bin/env python3
"""Summarise the LOTUS export and gallery datasets with DuckDB, and build the 2027 SI example.

Executes scripts/summarise_export.sql and scripts/gallery.sql using the Python
duckdb package, and writes si/jnp_example_2027_submission.csv.

Run via uv:
    uv run python scripts/summarise_export.py
"""

from __future__ import annotations

import csv
import pathlib
import re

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


TREE_CLADE_DEFS: list[tuple[int, str, str, str, str, str, str, tuple[str, ...]]] = [
    # Algae & Protists (listed first so Chlorophyta/Rhodophyta separate cleanly from Embryophytes)
    (1, "Chlorophyta", "Chlorophyta", "Algae & Protists", "Viridiplantae", "Chlorophyta", "Chlorophyta", ("Plantae", "")),
    (2, "Rhodophyta", "Rhodophyta", "Algae & Protists", "Archaeplastida", "Rhodophyta", "Rhodophyta", ("Plantae", "")),
    (3, "Phaeophyceae", "Phaeophyceae", "Algae & Protists", "Stramenopiles", "Ochrophyta", "Phaeophyceae", ("Chromista", "Protista", "")),
    (
        4,
        "Bacillariophyta",
        "Bacillariophyta",
        "Algae & Protists",
        "Stramenopiles",
        "Ochrophyta",
        "Bacillariophyta",
        ("Chromista", "Protista", ""),
    ),
    (
        5,
        "Dinophyceae",
        "Dinophyceae",
        "Algae & Protists",
        "Alveolata",
        "Dinophyceae",
        "Dinophyceae",
        ("Protozoa", "Chromista", "Protista", ""),
    ),
    # Plantae: Bryophytes & Pteridophytes
    (6, "Marchantiophyta", "Marchantiophyta", "Plantae", "Bryophytes", "Marchantiophyta", "Marchantiophyta", ("Plantae",)),
    (7, "Bryophyta", "Bryophyta", "Plantae", "Bryophytes", "Bryophyta", "Bryophyta", ("Plantae",)),
    (8, "Lycopodiopsida", "Lycopodiopsida", "Plantae", "Pteridophytes", "Lycopodiopsida", "Lycopodiopsida", ("Plantae",)),
    (9, "Polypodiopsida", "Polypodiopsida", "Plantae", "Pteridophytes", "Polypodiopsida", "Polypodiopsida", ("Plantae",)),
    # Plantae: Gymnosperms
    (10, "Cycadophyta", "Cycadophyta", "Plantae", "Gymnosperms", "Cycadales", "Cycadophyta", ("Plantae",)),
    (11, "Ginkgophyta", "Ginkgophyta", "Plantae", "Gymnosperms", "Ginkgoales", "Ginkgophyta", ("Plantae",)),
    (12, "Gnetophyta", "Gnetophyta", "Plantae", "Gymnosperms", "Gnetales", "Gnetophyta", ("Plantae",)),
    (13, "Pinaceae", "Pinaceae", "Plantae", "Gymnosperms", "Conifers", "Pinaceae", ("Plantae",)),
    (14, "Podocarpaceae", "Podocarpaceae", "Plantae", "Gymnosperms", "Conifers", "Podocarpaceae", ("Plantae",)),
    (15, "Cupressaceae", "Cupressaceae", "Plantae", "Gymnosperms", "Conifers", "Cupressaceae", ("Plantae",)),
    (16, "Taxaceae", "Taxaceae", "Plantae", "Gymnosperms", "Conifers", "Taxaceae", ("Plantae",)),
    # Plantae: ANA & Magnoliids
    (17, "Schisandraceae", "Schisandraceae", "Plantae", "Basal Angiosperms", "Austrobaileyales", "Schisandraceae", ("Plantae",)),
    (18, "Piperaceae", "Piperaceae", "Plantae", "Magnoliids", "Piperales", "Piperaceae", ("Plantae",)),
    (19, "Aristolochiaceae", "Aristolochiaceae", "Plantae", "Magnoliids", "Piperales", "Aristolochiaceae", ("Plantae",)),
    (20, "Lauraceae", "Lauraceae", "Plantae", "Magnoliids", "Laurales", "Lauraceae", ("Plantae",)),
    (21, "Annonaceae", "Annonaceae", "Plantae", "Magnoliids", "Magnoliales", "Annonaceae", ("Plantae",)),
    # Plantae: Monocots
    (22, "Orchidaceae", "Orchidaceae", "Plantae", "Monocots", "Asparagales", "Orchidaceae", ("Plantae",)),
    (23, "Amaryllidaceae", "Amaryllidaceae", "Plantae", "Monocots", "Asparagales", "Amaryllidaceae", ("Plantae",)),
    (24, "Asparagaceae", "Asparagaceae", "Plantae", "Monocots", "Asparagales", "Asparagaceae", ("Plantae",)),
    (25, "Zingiberaceae", "Zingiberaceae", "Plantae", "Monocots", "Commelinids", "Zingiberaceae", ("Plantae",)),
    (26, "Poaceae", "Poaceae", "Plantae", "Monocots", "Commelinids", "Poaceae", ("Plantae",)),
    (27, "Cyperaceae", "Cyperaceae", "Plantae", "Monocots", "Commelinids", "Cyperaceae", ("Plantae",)),
    # Plantae: Early Eudicots & Superasterid base
    (28, "Papaveraceae", "Papaveraceae", "Plantae", "Early Eudicots", "Ranunculales", "Papaveraceae", ("Plantae",)),
    (29, "Menispermaceae", "Menispermaceae", "Plantae", "Early Eudicots", "Ranunculales", "Menispermaceae", ("Plantae",)),
    (30, "Berberidaceae", "Berberidaceae", "Plantae", "Early Eudicots", "Ranunculales", "Berberidaceae", ("Plantae",)),
    (31, "Ranunculaceae", "Ranunculaceae", "Plantae", "Early Eudicots", "Ranunculales", "Ranunculaceae", ("Plantae",)),
    (32, "Crassulaceae", "Crassulaceae", "Plantae", "Superrosids", "Saxifragales", "Crassulaceae", ("Plantae",)),
    (33, "Polygonaceae", "Polygonaceae", "Plantae", "Superasterids", "Caryophyllales", "Polygonaceae", ("Plantae",)),
    (34, "Amaranthaceae", "Amaranthaceae", "Plantae", "Superasterids", "Caryophyllales", "Amaranthaceae", ("Plantae",)),
    # Plantae: Rosids
    (35, "Fabaceae", "Fabaceae", "Plantae", "Rosids", "Fabales", "Fabaceae", ("Plantae",)),
    (36, "Rosaceae", "Rosaceae", "Plantae", "Rosids", "Rosales", "Rosaceae", ("Plantae",)),
    (37, "Moraceae", "Moraceae", "Plantae", "Rosids", "Rosales", "Moraceae", ("Plantae",)),
    (38, "Cucurbitaceae", "Cucurbitaceae", "Plantae", "Rosids", "Cucurbitales", "Cucurbitaceae", ("Plantae",)),
    (39, "Celastraceae", "Celastraceae", "Plantae", "Rosids", "Celastrales", "Celastraceae", ("Plantae",)),
    (40, "Euphorbiaceae", "Euphorbiaceae", "Plantae", "Rosids", "Malpighiales", "Euphorbiaceae", ("Plantae",)),
    (41, "Clusiaceae", "Clusiaceae", "Plantae", "Rosids", "Malpighiales", "Clusiaceae", ("Plantae",)),
    (42, "Hypericaceae", "Hypericaceae", "Plantae", "Rosids", "Malpighiales", "Hypericaceae", ("Plantae",)),
    (43, "Salicaceae", "Salicaceae", "Plantae", "Rosids", "Malpighiales", "Salicaceae", ("Plantae",)),
    (44, "Myrtaceae", "Myrtaceae", "Plantae", "Rosids", "Myrtales", "Myrtaceae", ("Plantae",)),
    (45, "Rutaceae", "Rutaceae", "Plantae", "Rosids", "Sapindales", "Rutaceae", ("Plantae",)),
    (46, "Meliaceae", "Meliaceae", "Plantae", "Rosids", "Sapindales", "Meliaceae", ("Plantae",)),
    (47, "Anacardiaceae", "Anacardiaceae", "Plantae", "Rosids", "Sapindales", "Anacardiaceae", ("Plantae",)),
    (48, "Malvaceae", "Malvaceae", "Plantae", "Rosids", "Malvales", "Malvaceae", ("Plantae",)),
    (49, "Brassicaceae", "Brassicaceae", "Plantae", "Rosids", "Brassicales", "Brassicaceae", ("Plantae",)),
    # Plantae: Asterids
    (50, "Ericaceae", "Ericaceae", "Plantae", "Asterids", "Ericales", "Ericaceae", ("Plantae",)),
    (51, "Rubiaceae", "Rubiaceae", "Plantae", "Asterids", "Gentianales", "Rubiaceae", ("Plantae",)),
    (52, "Gentianaceae", "Gentianaceae", "Plantae", "Asterids", "Gentianales", "Gentianaceae", ("Plantae",)),
    (53, "Apocynaceae", "Apocynaceae", "Plantae", "Asterids", "Gentianales", "Apocynaceae", ("Plantae",)),
    (54, "Boraginaceae", "Boraginaceae", "Plantae", "Asterids", "Lamiids", "Boraginaceae", ("Plantae",)),
    (55, "Solanaceae", "Solanaceae", "Plantae", "Asterids", "Solanales", "Solanaceae", ("Plantae",)),
    (56, "Oleaceae", "Oleaceae", "Plantae", "Asterids", "Lamiales", "Oleaceae", ("Plantae",)),
    (57, "Plantaginaceae", "Plantaginaceae", "Plantae", "Asterids", "Lamiales", "Plantaginaceae", ("Plantae",)),
    (58, "Lamiaceae", "Lamiaceae", "Plantae", "Asterids", "Lamiales", "Lamiaceae", ("Plantae",)),
    (59, "Apiaceae", "Apiaceae", "Plantae", "Asterids", "Apiales", "Apiaceae", ("Plantae",)),
    (60, "Araliaceae", "Araliaceae", "Plantae", "Asterids", "Apiales", "Araliaceae", ("Plantae",)),
    (61, "Asteraceae", "Asteraceae", "Plantae", "Asterids", "Asterales", "Asteraceae", ("Plantae",)),
    # Fungi
    (62, "Mucoromycota", "Mucoromycota", "Fungi", "Early Fungi", "Mucoromycota", "Mucoromycota", ("Fungi",)),
    (63, "Saccharomycetales", "Saccharomycetales", "Fungi", "Ascomycota", "Saccharomycotina", "Saccharomycetales", ("Fungi",)),
    (64, "Pezizales", "Pezizales", "Fungi", "Ascomycota", "Pezizomycetes", "Pezizales", ("Fungi",)),
    (65, "Lecanorales", "Lecanorales", "Fungi", "Ascomycota", "Lecanoromycetes", "Lecanorales", ("Fungi",)),
    (66, "Helotiales", "Helotiales", "Fungi", "Ascomycota", "Leotiomycetes", "Helotiales", ("Fungi",)),
    (67, "Pleosporales", "Pleosporales", "Fungi", "Ascomycota", "Dothideomycetes", "Pleosporales", ("Fungi",)),
    (68, "Eurotiales", "Eurotiales", "Fungi", "Ascomycota", "Eurotiomycetes", "Eurotiales", ("Fungi",)),
    (69, "Hypocreales", "Hypocreales", "Fungi", "Ascomycota", "Sordariomycetes", "Hypocreales", ("Fungi",)),
    (70, "Xylariales", "Xylariales", "Fungi", "Ascomycota", "Sordariomycetes", "Xylariales", ("Fungi",)),
    (71, "Sordariales", "Sordariales", "Fungi", "Ascomycota", "Sordariomycetes", "Sordariales", ("Fungi",)),
    (72, "Agaricales", "Agaricales", "Fungi", "Basidiomycota", "Agaricomycetes", "Agaricales", ("Fungi",)),
    (73, "Polyporales", "Polyporales", "Fungi", "Basidiomycota", "Agaricomycetes", "Polyporales", ("Fungi",)),
    (74, "Russulales", "Russulales", "Fungi", "Basidiomycota", "Agaricomycetes", "Russulales", ("Fungi",)),
    (75, "Boletales", "Boletales", "Fungi", "Basidiomycota", "Agaricomycetes", "Boletales", ("Fungi",)),
    # Animalia
    (76, "Porifera", "Porifera", "Animalia", "Early Metazoa", "Porifera", "Porifera", ("Animalia",)),
    (77, "Cnidaria", "Cnidaria", "Animalia", "Early Metazoa", "Cnidaria", "Cnidaria", ("Animalia",)),
    (78, "Mollusca", "Mollusca", "Animalia", "Lophotrochozoa", "Mollusca", "Mollusca", ("Animalia",)),
    (79, "Nematoda", "Nematoda", "Animalia", "Ecdysozoa", "Nematoda", "Nematoda", ("Animalia",)),
    (80, "Insecta", "Insecta", "Animalia", "Ecdysozoa", "Arthropoda", "Insecta", ("Animalia",)),
    (81, "Crustacea", "Crustacea", "Animalia", "Ecdysozoa", "Arthropoda", "Crustacea", ("Animalia",)),
    (82, "Echinodermata", "Echinodermata", "Animalia", "Deuterostomia", "Echinodermata", "Echinodermata", ("Animalia",)),
    (83, "Tunicata", "Tunicata", "Animalia", "Deuterostomia", "Chordata", "Tunicata", ("Animalia",)),
    (84, "Actinopterygii", "Actinopterygii", "Animalia", "Deuterostomia", "Vertebrata", "Actinopterygii", ("Animalia",)),
    (85, "Amphibia", "Amphibia", "Animalia", "Deuterostomia", "Vertebrata", "Amphibia", ("Animalia",)),
    (86, "Mammalia", "Mammalia", "Animalia", "Deuterostomia", "Vertebrata", "Mammalia", ("Animalia",)),
    # Bacteria & Archaea
    (
        87,
        "Streptomycetaceae",
        "Streptomycetaceae",
        "Bacteria & Archaea",
        "Actinomycetota",
        "Actinomycetes",
        "Streptomycetaceae",
        ("Bacillati", ""),
    ),
    (
        88,
        "Micromonosporaceae",
        "Micromonosporaceae",
        "Bacteria & Archaea",
        "Actinomycetota",
        "Actinomycetes",
        "Micromonosporaceae",
        ("Bacillati", ""),
    ),
    (89, "Cyanophyceae", "Cyanophyceae", "Bacteria & Archaea", "Terrabacteria", "Cyanobacteria", "Cyanophyceae", ("Bacillati", "")),
    (90, "Bacillota", "Bacillota", "Bacteria & Archaea", "Terrabacteria", "Bacillota", "Bacillota", ("Bacillati", "")),
    (
        91,
        "Myxococcales",
        "Myxococcales",
        "Bacteria & Archaea",
        "Pseudomonadota",
        "Deltaproteobacteria",
        "Myxococcales",
        ("Pseudomonadati", ""),
    ),
    (
        92,
        "Gammaproteobacteria",
        "Gammaproteobacteria",
        "Bacteria & Archaea",
        "Pseudomonadota",
        "Gammaproteobacteria",
        "Gammaproteobacteria",
        ("Pseudomonadati", ""),
    ),
    (
        93,
        "Alphaproteobacteria",
        "Alphaproteobacteria",
        "Bacteria & Archaea",
        "Pseudomonadota",
        "Alphaproteobacteria",
        "Alphaproteobacteria",
        ("Pseudomonadati", ""),
    ),
    (
        94,
        "Betaproteobacteria",
        "Betaproteobacteria",
        "Bacteria & Archaea",
        "Pseudomonadota",
        "Betaproteobacteria",
        "Betaproteobacteria",
        ("Pseudomonadati", ""),
    ),
    (95, "Bacteroidota", "Bacteroidota", "Bacteria & Archaea", "FCB group", "Bacteroidota", "Bacteroidota", ("Pseudomonadati", "")),
    (
        96,
        "Archaea",
        "Archaea",
        "Bacteria & Archaea",
        "Archaea",
        "Archaea",
        "Archaea",
        ("Methanobacteriati", "Thermotogati", "Thermoproteati", ""),
    ),
]


def summarise_additional_exports() -> None:
    """Compute clade-level Tree of Life, stereoisomer multiplicity, and kingdom-year summaries."""
    con = duckdb.connect(":memory:")
    con.execute("CREATE VIEW f AS SELECT * FROM read_csv_auto('data/raw/lotus-export/frozen.csv', header=true, all_varchar=true)")
    con.execute(
        """
        CREATE VIEW tc AS
        SELECT replace(replace("?t", '<http://www.wikidata.org/entity/', ''), '>', '') AS qid,
               replace(coalesce("?kingdom_name", ''), '"', '') AS kg
        FROM read_csv('data/raw/gallery_taxon_classes.tsv', delim='\t', header=true)
        """
    )

    # 1. Stereoisomer multiplicity per 14-char planar InChIKey skeleton and singleton skew
    con.execute(
        f"""
        COPY (
          WITH skel AS (
            SELECT substr(compound_inchikey, 1, 14) AS ik14,
                   count(DISTINCT compound_qid) AS n_isomers
            FROM f
            WHERE compound_inchikey IS NOT NULL
            GROUP BY 1
          )
          SELECT n_isomers, count(*) AS skeletons, sum(n_isomers) AS compounds
          FROM skel
          GROUP BY 1
          ORDER BY 1
        ) TO '{PROC_DIR / "export_isomers_per_skeleton.tsv"}' (DELIMITER '\t', HEADER)
        """
    )

    stereo_metrics = con.execute(
        """
        WITH skel AS (
          SELECT substr(compound_inchikey, 1, 14) AS ik14,
                 count(DISTINCT compound_qid) AS n_isomers,
                 count(DISTINCT taxon_qid) AS n_taxa
          FROM f
          WHERE compound_inchikey IS NOT NULL
          GROUP BY 1
        ),
        uhf AS (
          SELECT count(DISTINCT compound_qid) AS n_uhf
          FROM f
          WHERE compound_inchikey LIKE '%-UHFFFAOYSA-%'
        )
        SELECT
          (SELECT count(*) FROM skel),
          (SELECT count(*) FROM skel WHERE n_isomers >= 2),
          (SELECT sum(n_isomers) FROM skel WHERE n_isomers >= 2),
          (SELECT max(n_isomers) FROM skel),
          (SELECT n_uhf FROM uhf),
          (SELECT count(*) FROM skel WHERE n_taxa = 1),
          (SELECT count(*) FROM skel WHERE n_taxa <= 3),
          (SELECT count(*) FROM skel WHERE n_taxa >= 10),
          (SELECT count(*) FROM skel WHERE n_taxa >= 100)
        """
    ).fetchone()
    assert stereo_metrics is not None
    stereo_keys = [
        "planar_skeletons",
        "multi_isomer_skeletons",
        "multi_isomer_compounds",
        "max_isomers_per_skeleton",
        "uhfffaoysa_compounds",
        "single_taxon_skeletons",
        "le3_taxa_skeletons",
        "ge10_taxa_skeletons",
        "ge100_taxa_skeletons",
    ]
    stereo_lines = ["key\tvalue"] + [f"{k}\t{v}" for k, v in zip(stereo_keys, stereo_metrics)]
    (PROC_DIR / "export_stereo_summary.tsv").write_text("\n".join(stereo_lines) + "\n", encoding="utf-8")

    # 2. First-report pairs by year and kingdom group (1950-2026)
    con.execute(
        f"""
        COPY (
          WITH taxon_kg AS (
            SELECT qid, min(kg) AS kg FROM tc GROUP BY 1
          ),
          first_pair AS (
            SELECT f.compound_qid,
                   f.taxon_qid,
                   min(try_cast(substr(f.reference_date, 1, 4) AS INTEGER)) AS year,
                   CASE
                     WHEN tk.kg = 'Plantae' THEN 'Plantae'
                     WHEN tk.kg = 'Fungi' THEN 'Fungi'
                     WHEN tk.kg IN ('Bacillati', 'Pseudomonadati', 'Methanobacteriati', 'Thermotogati', 'Thermoproteati')
                       THEN 'Bacteria & Archaea'
                     WHEN tk.kg = 'Animalia' THEN 'Animalia'
                     ELSE 'Algae, Protists & Other'
                   END AS kingdom_group
            FROM f
            LEFT JOIN taxon_kg tk ON f.taxon_qid = tk.qid
            GROUP BY 1, 2, 4
          )
          SELECT year, kingdom_group, count(*) AS new_pairs
          FROM first_pair
          WHERE year IS NOT NULL AND year BETWEEN 1950 AND 2026
          GROUP BY 1, 2
          ORDER BY 1, 2
        ) TO '{PROC_DIR / "export_pairs_by_year_kingdom.tsv"}' (DELIMITER '\t', HEADER)
        """
    )

    # 3. Tree of Life curated non-overlapping clade table
    if (RAW_DIR / "gallery_taxon_lineages.tsv").exists() and (RAW_DIR / "gallery_compound_classes.tsv").exists():
        con.execute(
            """
            CREATE VIEW lin AS
            SELECT replace(replace("?t", '<http://www.wikidata.org/entity/', ''), '>', '') AS qid,
                   replace("?anc_name", '"', '') AS anc
            FROM read_csv('data/raw/gallery_taxon_lineages.tsv', delim='\t', header=true)
            """
        )
        con.execute(
            """
            CREATE VIEW cc AS
            SELECT replace(replace("?c", '<http://www.wikidata.org/entity/', ''), '>', '') AS cqid,
                   replace("?chem", '"', '') AS chem
            FROM read_csv('data/raw/gallery_compound_classes.tsv', delim='\t', header=true)
            """
        )
        con.execute(
            "CREATE TEMP TABLE clade_defs (ord INT, cid VARCHAR, lbl VARCHAR, kg_grp VARCHAR, sg VARCHAR, sub VARCHAR, anc VARCHAR, allow_kg VARCHAR)"
        )
        for row in TREE_CLADE_DEFS:
            for akg in row[7]:
                con.execute(
                    "INSERT INTO clade_defs VALUES (?, ?, ?, ?, ?, ?, ?, ?)", [row[0], row[1], row[2], row[3], row[4], row[5], row[6], akg]
                )

        con.execute(
            f"""
            COPY (
              WITH meta AS (
                SELECT DISTINCT ord, cid, lbl, kg_grp, sg, sub FROM clade_defs
              ),
              taxon_kg AS (
                SELECT qid, coalesce(nullif(kg, ''), '') AS kg FROM tc
              ),
              matched AS (
                SELECT f.taxon_qid, d.ord,
                       row_number() OVER (PARTITION BY f.taxon_qid ORDER BY d.ord DESC) AS rn
                FROM (SELECT DISTINCT taxon_qid FROM f) f
                JOIN lin ON f.taxon_qid = lin.qid
                LEFT JOIN taxon_kg tk ON f.taxon_qid = tk.qid
                JOIN clade_defs d ON lin.anc = d.anc AND coalesce(tk.kg, '') = d.allow_kg
              ),
              assigned AS (
                SELECT taxon_qid, ord FROM matched WHERE rn = 1
              ),
              clade_counts AS (
                SELECT a.ord,
                       count(DISTINCT f.taxon_qid) AS n_taxa,
                       count(DISTINCT f.compound_qid) AS n_compounds,
                       count(DISTINCT f.compound_qid || '|' || f.taxon_qid) AS n_pairs
                FROM assigned a
                JOIN f ON a.taxon_qid = f.taxon_qid
                GROUP BY 1
              ),
              clade_cpds AS (
                SELECT DISTINCT a.ord, f.compound_qid
                FROM assigned a
                JOIN f ON a.taxon_qid = f.taxon_qid
              ),
              clade_chem AS (
                SELECT c.ord,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'alkaloid') AS alkaloid,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'fatty acid') AS fatty_acid,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'flavonoid') AS flavonoid,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'peptide') AS peptide,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'phenylpropanoid') AS phenylpropanoid,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'polyketide') AS polyketide,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'steroid') AS steroid,
                       count(DISTINCT c.compound_qid) FILTER (WHERE cc.chem = 'terpenoid') AS terpenoid
                FROM clade_cpds c
                LEFT JOIN cc ON c.compound_qid = cc.cqid
                GROUP BY 1
              )
              SELECT m.ord,
                     m.cid AS clade_id,
                     m.lbl AS clade_label,
                     m.kg_grp AS kingdom_group,
                     m.sg AS supergroup,
                     m.sub AS subclade,
                     cc_cnt.n_taxa,
                     cc_cnt.n_compounds,
                     cc_cnt.n_pairs,
                     round(cc_cnt.n_compounds * 1.0 / cc_cnt.n_taxa, 2) AS compounds_per_taxon,
                     coalesce(ch.alkaloid, 0) AS alkaloid,
                     coalesce(ch.fatty_acid, 0) AS fatty_acid,
                     coalesce(ch.flavonoid, 0) AS flavonoid,
                     coalesce(ch.peptide, 0) AS peptide,
                     coalesce(ch.phenylpropanoid, 0) AS phenylpropanoid,
                     coalesce(ch.polyketide, 0) AS polyketide,
                     coalesce(ch.steroid, 0) AS steroid,
                     coalesce(ch.terpenoid, 0) AS terpenoid
              FROM meta m
              JOIN clade_counts cc_cnt ON m.ord = cc_cnt.ord
              LEFT JOIN clade_chem ch ON m.ord = ch.ord
              ORDER BY m.ord
            ) TO '{PROC_DIR / "tree_of_life_clades.tsv"}' (DELIMITER '\t', HEADER)
            """
        )

        con.execute(
            f"""
            COPY (
              WITH taxon_kg AS (
                SELECT qid, coalesce(nullif(kg, ''), '') AS kg FROM tc
              ),
              matched AS (
                SELECT f.taxon_qid, d.ord, d.cid, d.kg_grp,
                       row_number() OVER (PARTITION BY f.taxon_qid ORDER BY d.ord DESC) AS rn
                FROM (SELECT DISTINCT taxon_qid FROM f) f
                JOIN lin ON f.taxon_qid = lin.qid
                LEFT JOIN taxon_kg tk ON f.taxon_qid = tk.qid
                JOIN clade_defs d ON lin.anc = d.anc AND coalesce(tk.kg, '') = d.allow_kg
              ),
              assigned AS (
                SELECT taxon_qid, ord, cid, kg_grp FROM matched WHERE rn = 1
              ),
              tk AS (
                SELECT qid, string_agg(DISTINCT kg, '|') AS kgs FROM tc GROUP BY 1
              ),
              taxon_grp AS (
                SELECT f.taxon_qid,
                       a.cid,
                       (a.cid IS NOT NULL) AS in_tree,
                       CASE
                         WHEN a.kg_grp IS NOT NULL THEN a.kg_grp
                         WHEN tk.kgs LIKE '%Plantae%'
                           AND NOT EXISTS (
                             SELECT 1 FROM lin
                             WHERE lin.qid = f.taxon_qid
                               AND lin.anc IN ('Chlorophyta', 'Rhodophyta', 'Phaeophyceae', 'Bacillariophyta', 'Dinophyceae')
                           ) THEN 'Plantae'
                         WHEN tk.kgs LIKE '%Fungi%' THEN 'Fungi'
                         WHEN tk.kgs LIKE '%Animalia%' THEN 'Animalia'
                         WHEN EXISTS (
                           SELECT 1 FROM unnest(string_split(coalesce(tk.kgs, ''), '|')) t(k)
                           WHERE t.k IN ('Bacillati', 'Pseudomonadati', 'Methanobacteriati', 'Thermotogati', 'Thermoproteati')
                         ) THEN 'Bacteria & Archaea'
                         WHEN tk.kgs LIKE '%Chromista%'
                           OR tk.kgs LIKE '%Protista%'
                           OR tk.kgs LIKE '%Protozoa%'
                           OR EXISTS (
                             SELECT 1 FROM lin
                             WHERE lin.qid = f.taxon_qid
                               AND lin.anc IN ('Chlorophyta', 'Rhodophyta', 'Phaeophyceae', 'Bacillariophyta', 'Dinophyceae')
                           ) THEN 'Algae & Protists'
                         ELSE 'Unclassified'
                       END AS kg_group
                FROM (SELECT DISTINCT taxon_qid FROM f) f
                LEFT JOIN assigned a ON f.taxon_qid = a.taxon_qid
                LEFT JOIN tk ON f.taxon_qid = tk.qid
              ),
              by_kg AS (
                SELECT CASE t.kg_group
                         WHEN 'Plantae' THEN 1
                         WHEN 'Fungi' THEN 2
                         WHEN 'Animalia' THEN 3
                         WHEN 'Bacteria & Archaea' THEN 4
                         WHEN 'Algae & Protists' THEN 5
                         ELSE 6
                       END AS ord,
                       t.kg_group AS kingdom_group,
                       count(DISTINCT t.cid) AS tree_clades,
                       count(DISTINCT f.taxon_qid) FILTER (WHERE t.in_tree) AS tree_taxa,
                       count(DISTINCT f.taxon_qid) AS total_taxa,
                       count(DISTINCT f.compound_qid) FILTER (WHERE t.in_tree) AS tree_compounds,
                       count(DISTINCT f.compound_qid) AS total_compounds,
                       count(DISTINCT substr(f.compound_inchikey, 1, 14)) FILTER (WHERE t.in_tree) AS tree_connectivities,
                       count(DISTINCT substr(f.compound_inchikey, 1, 14)) AS total_connectivities,
                       count(DISTINCT f.compound_qid || '|' || f.taxon_qid) FILTER (WHERE t.in_tree) AS tree_pairs,
                       count(DISTINCT f.compound_qid || '|' || f.taxon_qid) AS total_pairs
                FROM taxon_grp t
                JOIN f ON t.taxon_qid = f.taxon_qid
                GROUP BY 2
              ),
              tot AS (
                SELECT 99 AS ord,
                       'TOTAL' AS kingdom_group,
                       count(DISTINCT t.cid) AS tree_clades,
                       count(DISTINCT f.taxon_qid) FILTER (WHERE t.in_tree) AS tree_taxa,
                       count(DISTINCT f.taxon_qid) AS total_taxa,
                       count(DISTINCT f.compound_qid) FILTER (WHERE t.in_tree) AS tree_compounds,
                       count(DISTINCT f.compound_qid) AS total_compounds,
                       count(DISTINCT substr(f.compound_inchikey, 1, 14)) FILTER (WHERE t.in_tree) AS tree_connectivities,
                       count(DISTINCT substr(f.compound_inchikey, 1, 14)) AS total_connectivities,
                       count(DISTINCT f.compound_qid || '|' || f.taxon_qid) FILTER (WHERE t.in_tree) AS tree_pairs,
                       count(DISTINCT f.compound_qid || '|' || f.taxon_qid) AS total_pairs
                FROM taxon_grp t
                JOIN f ON t.taxon_qid = f.taxon_qid
              )
              SELECT kingdom_group, tree_clades, tree_taxa, total_taxa,
                     tree_compounds, total_compounds, tree_connectivities, total_connectivities,
                     tree_pairs, total_pairs
              FROM (
                SELECT * FROM by_kg
                UNION ALL
                SELECT * FROM tot
              ) combined
              ORDER BY ord
            ) TO '{PROC_DIR / "tree_kingdom_summary.tsv"}' (DELIMITER '\t', HEADER)
            """
        )

    con.close()
    print("[duckdb] Wrote stereoisomer, kingdom-year, and tree-of-life summaries")


def build_si_2027_example(out_path: pathlib.Path | None = None) -> pathlib.Path:
    """Build si/jnp_example_2027_submission.csv from export_jnp_recent_7.tsv and 14_jnp_recent_compounds.tsv."""
    rec_path = PROC_DIR / "export_jnp_recent_7.tsv"
    lbl_path = RAW_DIR / "14_jnp_recent_compounds.tsv"
    out_path = out_path or SI_DIR / "jnp_example_2027_submission.csv"

    labels: dict[str, str] = {}
    for line in lbl_path.read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        iri, raw_label = line.split("\t", 1)
        qid = iri.strip("<>").rsplit("/", 1)[-1]
        if raw_label.endswith("@en"):
            labels[qid] = raw_label[:-3].strip('"')

    # new/known status as stated in each primary article
    article_status: dict[tuple[str, str], str] = {
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671552"): "new",
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671553"): "new",
        ("10.1021/ACS.JNATPROD.6C00850", "Q141671554"): "new",
        ("10.1021/ACS.JNATPROD.6C00782", "Q141169213"): "new",
        ("10.1021/ACS.JNATPROD.4C00258", "Q125704760"): "new",
        ("10.1021/ACS.JNATPROD.3C00750", "Q124636245"): "new",
        ("10.1021/ACS.JNATPROD.3C00750", "Q124636246"): "new",
        ("10.1021/ACS.JNATPROD.2C01084", "Q106045488"): "known",
        ("10.1021/ACS.JNATPROD.2C01084", "Q118233688"): "new",
        ("10.1021/ACS.JNATPROD.2C01084", "Q118233689"): "new",
        ("10.1021/ACS.JNATPROD.3C00092", "Q27138410"): "known",
        ("10.1021/ACS.JNATPROD.3C00092", "Q27138411"): "known",
    }

    with rec_path.open("r", encoding="utf-8") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        by_key: dict[tuple[str, str], dict[str, str]] = {}
        for row in reader:
            k = (row["doi"].upper(), row["compound_qid"])
            if k in article_status and k not in by_key:
                by_key[k] = row

    ordered_keys = list(article_status.keys())
    header = [
        "compound_number",
        "name",
        "smiles",
        "organism",
        "status",
        "evidence",
        "host",
        "voucher_or_strain",
        "part",
        "doi",
    ]
    with out_path.open("w", encoding="utf-8", newline="") as out_fh:
        writer = csv.writer(out_fh, lineterminator="\n")
        writer.writerow(header)
        for idx, k in enumerate(ordered_keys, start=1):
            row = by_key[k]
            cqid = row["compound_qid"]
            writer.writerow(
                [
                    str(idx),
                    labels.get(cqid, cqid),
                    row["isomeric_smiles"],
                    row["taxon_name"],
                    article_status[k],
                    "",
                    "",
                    "",
                    "",
                    row["doi"].lower(),
                ]
            )

    print(f"[si] Wrote {len(ordered_keys)} worked 2027 SI rows -> {out_path}")
    return out_path


_PATHWAY_PALETTE_KEY: dict[str, str] = {
    "Terpenoids": "cvd_green",
    "Alkaloids": "cvd_blue",
    "Shikimates and Phenylpropanoids": "cvd_purple",
    "Polyketides": "cvd_orange",
    "Fatty acids": "orange",
    "Amino acids and Peptides": "cvd_turquoise",
    "Carbohydrates": "purple",
    "Unclassified": "cvd_gray",
}


def summarise_lod_and_npclassifier() -> None:
    """Build 2-level NPClassifier microshades summaries and LOD (OTT + P366) clade enrichments."""
    nl_path = RAW_DIR / "lotus-export" / "npclassifier_lotus.tsv"
    if not nl_path.exists():
        print(f"[duckdb] {nl_path.relative_to(ROOT)} not present locally; skipping NPClassifier summary rebuild")
        return

    con = duckdb.connect(":memory:")
    con.execute(
        "CREATE VIEW f AS SELECT DISTINCT compound_qid, compound_inchikey, taxon_qid FROM read_csv_auto('data/raw/lotus-export/frozen.csv', header=true, all_varchar=true) WHERE compound_inchikey IS NOT NULL"
    )
    con.execute(
        f"""
        CREATE TABLE nl AS
        SELECT compound_inchikey, COALESCE(np_pathway, '') AS np_pathway,
               COALESCE(np_superclass, '') AS np_superclass,
               COALESCE(np_class, '') AS np_class,
               COALESCE(np_pathway_raw, '') AS np_pathway_raw,
               COALESCE(np_superclass_raw, '') AS np_superclass_raw
        FROM read_csv_auto('{nl_path}', delim='\t', header=true, all_varchar=true)
        """
    )
    con.execute(
        """
        CREATE TABLE cpd_nl AS
        WITH cpd_ik AS (
          SELECT f.compound_qid, f.compound_inchikey,
                 COALESCE(n.np_pathway, '') AS np_pathway,
                 COALESCE(n.np_superclass, '') AS np_superclass,
                 COALESCE(n.np_class, '') AS np_class,
                 COALESCE(n.np_pathway_raw, '') AS np_pathway_raw,
                 COALESCE(n.np_superclass_raw, '') AS np_superclass_raw
          FROM (SELECT DISTINCT compound_qid, compound_inchikey FROM f) f
          LEFT JOIN nl n ON f.compound_inchikey = n.compound_inchikey
          QUALIFY ROW_NUMBER() OVER (
            PARTITION BY f.compound_qid
            ORDER BY (COALESCE(n.np_pathway, '') = ''), f.compound_inchikey
          ) = 1
        )
        SELECT compound_qid, compound_inchikey, np_pathway, np_superclass, np_class, np_pathway_raw, np_superclass_raw
        FROM cpd_ik
        """
    )
    con.execute(
        """
        CREATE TABLE lineage AS
        SELECT DISTINCT regexp_replace(trim(both '<>' from t), '.*/', '') AS taxon_qid,
               trim(both '"' from anc_name) AS anc_name
        FROM read_csv('data/raw/gallery_taxon_lineages.tsv', delim='\t', header=false, skip=1,
                      columns={'t':'VARCHAR', 'anc_name':'VARCHAR'})
        """
    )
    con.execute(
        """
        CREATE TABLE tax_kingdom AS
        SELECT DISTINCT regexp_replace(trim(both '<>' from t), '.*/', '') AS taxon_qid,
               COALESCE(trim(both '"' from kingdom_name), '') AS kingdom_name
        FROM read_csv('data/raw/gallery_taxon_classes.tsv', delim='\t', header=false, skip=1,
                      columns={'t':'VARCHAR', 'tclass':'VARCHAR', 'kingdom_name':'VARCHAR'})
        """
    )
    con.execute(
        """
        CREATE TABLE ethno AS
        SELECT DISTINCT regexp_replace(trim(both '<>' from t), '.*/', '') AS taxon_qid
        FROM read_csv('data/raw/17_taxon_ethnobotanical_uses.tsv', delim='\t', header=false, skip=1,
                      columns={'t':'VARCHAR', 'u':'VARCHAR', 'ul':'VARCHAR'})
        """
    )
    con.execute("CREATE TABLE clades(ord INT, clade_id VARCHAR, kingdom_group VARCHAR, lineage_match VARCHAR, allowed VARCHAR)")
    con.executemany(
        "INSERT INTO clades VALUES (?, ?, ?, ?, ?)",
        [(o, cid, mg, lm, "|".join(ak)) for o, cid, _lbl, mg, _sg, _ssg, lm, ak in TREE_CLADE_DEFS],
    )

    # 1. Global NPClassifier pathway summary (compound_qid denominator)
    total_cpds, classified_cpds = con.execute("SELECT COUNT(*), COUNT(*) FILTER (WHERE np_pathway != '') FROM cpd_nl").fetchone()
    pathway_rows = con.execute(
        """
        SELECT CASE WHEN np_pathway = '' THEN 'Unclassified' ELSE np_pathway END AS pathway,
               COUNT(DISTINCT NULLIF(np_superclass, '')) AS n_superclasses,
               COUNT(*) AS n_compounds
        FROM cpd_nl
        GROUP BY 1
        ORDER BY (pathway = 'Unclassified'), n_compounds DESC, pathway
        """
    ).fetchall()
    npc_sum_out = ["pathway\tsuperclass_count\tcompound_count\tpct_of_classified\tpct_of_total"]
    for pw, sc_n, cnt in pathway_rows:
        pct_cls = f"{100.0 * cnt / classified_cpds:.2f}" if pw != "Unclassified" and classified_cpds else "0.00"
        pct_tot = f"{100.0 * cnt / total_cpds:.2f}" if total_cpds else "0.00"
        npc_sum_out.append(f"{pw}\t{sc_n}\t{cnt}\t{pct_cls}\t{pct_tot}")
    (PROC_DIR / "npclassifier_summary.tsv").write_text("\n".join(npc_sum_out) + "\n", encoding="utf-8")

    # 2. 2-level Pathway x Top-4 pure Superclass hierarchy (matching ethnobotaphywr microshades)
    ordered_pathways = [pw for pw, _, _ in pathway_rows if pw != "Unclassified"]
    top_sc_by_pw: dict[str, list[str]] = {}
    top_sc_rows = con.execute(
        """
        SELECT np_pathway, np_superclass, COUNT(*) AS n
        FROM cpd_nl
        WHERE np_pathway != '' AND np_superclass != ''
          AND NOT contains(np_pathway_raw, '$') AND NOT contains(np_superclass_raw, '$')
        GROUP BY 1, 2
        QUALIFY ROW_NUMBER() OVER (PARTITION BY np_pathway ORDER BY COUNT(*) DESC, np_superclass) <= 4
        ORDER BY 1, 3 DESC, 2
        """
    ).fetchall()
    for pw, sc, _n in top_sc_rows:
        top_sc_by_pw.setdefault(pw, []).append(sc)

    legend_specs: list[tuple[int, str, str, str, str, int]] = []
    bin_lookup: dict[tuple[str, str], tuple[int, str, str, int]] = {}
    ord_counter = 1
    for pw in ordered_pathways:
        pal_key = _PATHWAY_PALETTE_KEY[pw]
        scs = top_sc_by_pw.get(pw, [])
        for idx, sc in enumerate(scs):
            legend_specs.append((ord_counter, pw, sc, sc, pal_key, idx))
            bin_lookup[(pw, sc)] = (ord_counter, sc, pal_key, idx)
            ord_counter += 1
        other_lbl = f"{pw} (other)"
        legend_specs.append((ord_counter, pw, other_lbl, other_lbl, pal_key, 4))
        bin_lookup[(pw, "__OTHER__")] = (ord_counter, other_lbl, pal_key, 4)
        ord_counter += 1
    legend_specs.append((ord_counter, "Unclassified", "Unclassified", "Unclassified", "cvd_gray", 2))
    bin_lookup[("Unclassified", "Unclassified")] = (ord_counter, "Unclassified", "cvd_gray", 2)

    # Count global compounds inside each 36-bin legend row
    global_bin_counts: dict[str, int] = {}
    for pw_raw, sc_raw, cnt in con.execute("SELECT np_pathway, np_superclass, COUNT(*) FROM cpd_nl GROUP BY 1, 2").fetchall():
        if not pw_raw:
            lbl = "Unclassified"
        elif (pw_raw, sc_raw) in bin_lookup:
            lbl = bin_lookup[(pw_raw, sc_raw)][1]
        else:
            lbl = bin_lookup[(pw_raw, "__OTHER__")][1]
        global_bin_counts[lbl] = global_bin_counts.get(lbl, 0) + int(cnt)

    leg_lines = ["ord\tpathway\tsuperclass\tbin_label\tpalette_key\tshade_idx\tcompound_count"]
    for b_ord, pw, sc, lbl, pal_key, sh_idx in legend_specs:
        leg_lines.append(f"{b_ord}\t{pw}\t{sc}\t{lbl}\t{pal_key}\t{sh_idx}\t{global_bin_counts.get(lbl, 0)}")
    (PROC_DIR / "tree_npclassifier_legend.tsv").write_text("\n".join(leg_lines) + "\n", encoding="utf-8")

    # 3. Map taxa & compounds to the 96 clades (most specific clade per ord DESC)
    con.execute(
        """
        CREATE TEMP TABLE clade_taxa AS
        WITH tk AS (SELECT taxon_qid, string_agg(DISTINCT kingdom_name, '|') AS ks FROM tax_kingdom GROUP BY 1)
        SELECT DISTINCT f.taxon_qid, c.ord, c.clade_id, c.kingdom_group
        FROM f
        JOIN lineage l ON f.taxon_qid = l.taxon_qid
        JOIN clades c ON l.anc_name = c.lineage_match
        LEFT JOIN tk ON f.taxon_qid = tk.taxon_qid
        WHERE c.allowed = '' OR EXISTS (
            SELECT 1 FROM unnest(string_split(c.allowed, '|')) a(k)
            WHERE a.k = '' OR contains(COALESCE(tk.ks, ''), a.k)
        )
        QUALIFY ROW_NUMBER() OVER (PARTITION BY f.taxon_qid ORDER BY c.ord DESC) = 1
        """
    )

    # Lineage-specific chemistry: structures recorded in this clade and in no other of the 96 clades
    uniq_rows = con.execute(
        """
        WITH cc AS (SELECT DISTINCT f.compound_qid, ct.ord, ct.clade_id FROM f JOIN clade_taxa ct USING (taxon_qid)),
             nclades AS (SELECT compound_qid, COUNT(*) AS k FROM cc GROUP BY 1)
        SELECT cc.ord, cc.clade_id, COUNT(*) AS n_compounds, COUNT(*) FILTER (WHERE nclades.k = 1) AS n_unique
        FROM cc JOIN nclades USING (compound_qid)
        GROUP BY 1, 2 ORDER BY 1
        """
    ).fetchall()
    uniq_lines = ["ord\tclade_id\tn_compounds\tn_unique"] + [f"{o}\t{c}\t{nc}\t{nu}" for o, c, nc, nu in uniq_rows]
    (PROC_DIR / "tree_clade_unique.tsv").write_text("\n".join(uniq_lines) + "\n", encoding="utf-8")

    clade_npc_raw = con.execute(
        """
        SELECT ct.ord, ct.clade_id, cn.np_pathway, cn.np_superclass, COUNT(DISTINCT f.compound_qid) AS n
        FROM f
        JOIN clade_taxa ct ON f.taxon_qid = ct.taxon_qid
        LEFT JOIN cpd_nl cn ON f.compound_qid = cn.compound_qid
        GROUP BY 1, 2, 3, 4
        ORDER BY 1, 2, 3, 4
        """
    ).fetchall()
    clade_bins: dict[tuple[int, str, str], int] = {}
    meta_by_lbl = {lbl: (b_ord, pw, pal, sh) for b_ord, pw, _sc, lbl, pal, sh in legend_specs}
    for c_ord, cid, pw_raw, sc_raw, cnt in clade_npc_raw:
        pw_val = pw_raw or ""
        sc_val = sc_raw or ""
        if not pw_val:
            lbl = "Unclassified"
        elif (pw_val, sc_val) in bin_lookup:
            lbl = bin_lookup[(pw_val, sc_val)][1]
        else:
            lbl = bin_lookup[(pw_val, "__OTHER__")][1]
        key = (int(c_ord), cid, lbl)
        clade_bins[key] = clade_bins.get(key, 0) + int(cnt)

    npc_clade_lines = ["ord\tclade_id\tpathway\tbin_label\tpalette_key\tshade_idx\tcompound_count"]
    for (c_ord, cid, lbl), cnt in sorted(clade_bins.items(), key=lambda item: (item[0][0], meta_by_lbl[item[0][2]][0])):
        _b_ord, pw, pal, sh = meta_by_lbl[lbl]
        npc_clade_lines.append(f"{c_ord}\t{cid}\t{pw}\t{lbl}\t{pal}\t{sh}\t{cnt}")
    (PROC_DIR / "tree_npclassifier_clades.tsv").write_text("\n".join(npc_clade_lines) + "\n", encoding="utf-8")

    # 4. Enrich tree_of_life_clades.tsv with OTT IDs (P9157) and ethnobotanical uses (P366)
    ott_by_name: dict[str, tuple[str, str]] = {}
    for line in (RAW_DIR / "18_clade_ott_ids.tsv").read_text(encoding="utf-8").splitlines()[1:]:
        if not line.strip():
            continue
        name_raw, uri_raw, ott_raw = line.split("\t")
        cname = name_raw.strip('"')
        qid = re.sub(r".*/", "", uri_raw.strip("<>"))
        ott = ott_raw.strip('"')
        prev = ott_by_name.get(cname)
        # Prefer entries that carry an explicit Open Tree of Life identifier, then lexicographically smallest QID
        if prev is None or (not prev[1] and ott) or ((bool(prev[1]) == bool(ott)) and qid < prev[0]):
            ott_by_name[cname] = (qid, ott)

    ethno_clade_rows = con.execute(
        """
        WITH cstats AS (
          SELECT ct.ord, ct.clade_id, ct.kingdom_group,
                 COUNT(DISTINCT ct.taxon_qid) AS n_taxa,
                 COUNT(DISTINCT e.taxon_qid) AS n_ethno_taxa
          FROM clade_taxa ct
          LEFT JOIN ethno e ON ct.taxon_qid = e.taxon_qid
          GROUP BY 1, 2, 3
        ),
        kstats AS (
          SELECT kingdom_group,
                 100.0 * SUM(n_ethno_taxa) / NULLIF(SUM(n_taxa), 0) AS k_pct
          FROM cstats
          GROUP BY 1
        )
        SELECT c.clade_id, c.n_ethno_taxa,
               100.0 * c.n_ethno_taxa / NULLIF(c.n_taxa, 0) AS ethno_pct,
               COALESCE(k.k_pct, 0.0) AS k_pct,
               CASE WHEN c.kingdom_group = 'Plantae' AND c.n_taxa >= 10
                         AND (100.0 * c.n_ethno_taxa / NULLIF(c.n_taxa, 0)) >= 2.0 * COALESCE(k.k_pct, 0.0)
                         AND (100.0 * c.n_ethno_taxa / NULLIF(c.n_taxa, 0)) >= 5.0
                    THEN 1 ELSE 0 END AS enriched
        FROM cstats c
        JOIN kstats k ON c.kingdom_group = k.kingdom_group
        """
    ).fetchall()
    ethno_map = {cid: (int(ne), round(float(ep), 2), round(float(kp), 2), int(enr)) for cid, ne, ep, kp, enr in ethno_clade_rows}

    tol_path = PROC_DIR / "tree_of_life_clades.tsv"
    with tol_path.open("r", encoding="utf-8", newline="") as fh:
        reader = csv.DictReader(fh, delimiter="\t")
        existing_rows = list(reader)
        base_cols = [
            c
            for c in (reader.fieldnames or [])
            if c not in ("clade_qid", "ott_id", "n_ethno_taxa", "ethno_pct", "kingdom_ethno_pct", "ethno_enriched")
        ]
    new_cols = [*base_cols, "clade_qid", "ott_id", "n_ethno_taxa", "ethno_pct", "kingdom_ethno_pct", "ethno_enriched"]
    with tol_path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=new_cols, delimiter="\t", lineterminator="\n")
        writer.writeheader()
        for row in existing_rows:
            cid = row["clade_id"]
            cqid, ott = ott_by_name.get(cid, ("", ""))
            ne, ep, kp, enr = ethno_map.get(cid, (0, 0.0, 0.0, 0))
            row["clade_qid"] = cqid
            row["ott_id"] = ott
            row["n_ethno_taxa"] = str(ne)
            row["ethno_pct"] = f"{ep:.2f}"
            row["kingdom_ethno_pct"] = f"{kp:.2f}"
            row["ethno_enriched"] = str(enr)
            writer.writerow(row)
    print(
        f"[duckdb] Wrote npclassifier_summary.tsv, tree_npclassifier_legend.tsv, "
        f"tree_npclassifier_clades.tsv, and enriched {tol_path.relative_to(ROOT)}"
    )


def main() -> None:
    PROC_DIR.mkdir(parents=True, exist_ok=True)
    frozen_csv = RAW_DIR / "lotus-export" / "frozen.csv"
    if frozen_csv.exists():
        run_sql_script(SCRIPTS_DIR / "summarise_export.sql")
        if (RAW_DIR / "gallery_compound_classes.tsv").exists():
            run_sql_script(SCRIPTS_DIR / "gallery.sql")
        summarise_additional_exports()
        summarise_lod_and_npclassifier()
    else:
        print(f"[duckdb] {frozen_csv.relative_to(ROOT)} not present locally; using existing data/processed/*.tsv")
    build_si_2027_example()


if __name__ == "__main__":
    main()
