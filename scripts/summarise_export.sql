-- Summaries of the LOTUS export used in the manuscript (run: duckdb < scripts/summarise_export.sql)
CREATE VIEW f AS SELECT * FROM read_csv_auto('data/raw/lotus-export/frozen.csv', header=true, all_varchar=true);
COPY (
  SELECT count(*) AS triplets,
         count(DISTINCT compound_qid) AS compounds,
         count(DISTINCT substr(compound_inchikey,1,14)) AS connectivities,
         count(DISTINCT taxon_qid) AS taxa,
         count(DISTINCT reference_qid) AS references_,
         count(DISTINCT compound_qid||taxon_qid) AS pairs,
         count(DISTINCT compound_qid||taxon_qid) FILTER (WHERE reference_journal_label='Journal of Natural Products') AS jnp_pairs,
         count(DISTINCT reference_qid) FILTER (WHERE reference_journal_label='Journal of Natural Products') AS jnp_references
  FROM f) TO 'data/processed/export_headline.tsv' (DELIMITER '\t', HEADER);
COPY (
  SELECT reference_journal_label AS journal, count(DISTINCT reference_qid) AS references_, count(DISTINCT compound_qid||taxon_qid) AS pairs
  FROM f WHERE reference_journal_label IS NOT NULL GROUP BY 1 ORDER BY pairs DESC LIMIT 15
) TO 'data/processed/export_journals.tsv' (DELIMITER '\t', HEADER);
-- First year in which each structure-organism pair was reported.
COPY (
  WITH p AS (SELECT compound_qid, taxon_qid, min(try_cast(substr(reference_date,1,4) AS INTEGER)) AS y FROM f GROUP BY 1,2)
  SELECT y AS year, count(*) AS new_pairs FROM p WHERE y IS NOT NULL GROUP BY 1 ORDER BY 1
) TO 'data/processed/export_pairs_by_year.tsv' (DELIMITER '\t', HEADER);
-- Compounds per taxon (how thin is knowledge per organism?).
COPY (
  SELECT n_compounds, count(*) AS taxa FROM (SELECT taxon_qid, count(DISTINCT compound_qid) AS n_compounds FROM f GROUP BY 1) GROUP BY 1 ORDER BY 1
) TO 'data/processed/export_compounds_per_taxon.tsv' (DELIMITER '\t', HEADER);
-- Taxa per compound (how often is a structure reported from more than one organism?).
COPY (
  SELECT n_taxa, count(*) AS compounds FROM (SELECT compound_qid, count(DISTINCT taxon_qid) AS n_taxa FROM f GROUP BY 1) GROUP BY 1 ORDER BY 1
) TO 'data/processed/export_taxa_per_compound.tsv' (DELIMITER '\t', HEADER);
-- JNP articles cited as occurrence references, by publication year.
COPY (
  SELECT try_cast(substr(reference_date,1,4) AS INTEGER) AS year, count(DISTINCT reference_qid) AS jnp_references
  FROM f WHERE reference_journal_label = 'Journal of Natural Products' GROUP BY 1 ORDER BY 1
) TO 'data/processed/export_jnp_refs_by_year.tsv' (DELIMITER '\t', HEADER);
-- The 2023-2026 JNP articles currently present in the open commons.
COPY (
  SELECT substr(reference_date,1,10) AS pub_date,
         reference_doi AS doi,
         reference_title AS title,
         taxon_qid,
         taxon_name,
         compound_qid,
         compound_inchikey AS inchikey,
         compound_smiles_iso AS isomeric_smiles
  FROM f
  WHERE reference_journal_label = 'Journal of Natural Products'
    AND try_cast(substr(reference_date,1,4) AS INTEGER) >= 2023
  ORDER BY pub_date DESC, taxon_name, compound_qid
) TO 'data/processed/export_jnp_recent_7.tsv' (DELIMITER '\t', HEADER);
-- Publication dates checked against the year embedded in older Elsevier DOIs, e.g. 10.1016/0021-9673(94)80582-2.
COPY (
  WITH r AS (
    SELECT DISTINCT reference_qid, try_cast(substr(reference_date,1,4) AS INTEGER) AS y,
           try_cast(regexp_extract(reference_doi, '\((\d\d)\)', 1) AS INTEGER) AS yy
    FROM f WHERE regexp_matches(reference_doi, '^10\.1016/.*\(\d\d\)')
  ), d AS (SELECT y, CASE WHEN yy >= 30 THEN 1900 + yy ELSE 2000 + yy END AS doi_year FROM r WHERE y IS NOT NULL)
  SELECT count(*) AS checked,
         count(*) FILTER (WHERE abs(y - doi_year) > 1) AS off_by_more_than_one,
         count(*) FILTER (WHERE y = 2002) AS dated_2002,
         count(*) FILTER (WHERE y = 2002 AND abs(y - doi_year) > 1) AS dated_2002_off
  FROM d) TO 'data/processed/export_year_check.tsv' (DELIMITER '\t', HEADER);
