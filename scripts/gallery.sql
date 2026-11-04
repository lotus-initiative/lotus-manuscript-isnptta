-- Panel A: share of compounds per broad structural class, per taxonomic class of producers.
CREATE VIEW f AS SELECT * FROM read_csv_auto('data/raw/lotus-export/frozen.csv', header=true, all_varchar=true);
CREATE VIEW cc AS SELECT replace(replace("?c",'<http://www.wikidata.org/entity/',''),'>','') AS compound_qid, replace("?chem",'"','') AS chem FROM read_csv('data/raw/gallery_compound_classes.tsv', delim='\t', header=true, all_varchar=true, quote='');
CREATE VIEW anc AS SELECT replace(replace("?t",'<http://www.wikidata.org/entity/',''),'>','') AS taxon_qid, replace("?anc_name",'"','') AS anc FROM read_csv('data/raw/gallery_taxon_lineages.tsv', delim='\t', header=true, all_varchar=true, quote='');
CREATE TABLE lin AS SELECT * FROM (VALUES
  ('Angiosperms','Flowering plants',1),('Gymnospermae','Gymnosperms',2),('Polypodiopsida','Ferns',3),('Bryophyta','Mosses',4),('Marchantiophyta','Liverworts',5),
  ('Rhodophyta','Red algae',6),('Phaeophyceae','Brown algae',7),('Chlorophyta','Green algae',8),
  ('Ascomycota','Ascomycetes',9),('Basidiomycota','Basidiomycetes',10),
  ('Actinomycetota','Actinomycetes',11),('Cyanobacteria','Cyanobacteria',12),('Pseudomonadota','Proteobacteria',13),('Bacillota','Firmicutes',14),
  ('Porifera','Sponges',15),('Cnidaria','Cnidarians',16),('Mollusca','Molluscs',17),('Echinodermata','Echinoderms',18),('Tunicata','Tunicates',19),('Arthropoda','Arthropods',20),('Bryozoa','Bryozoans',21)
) t(anc, lineage, ord);
CREATE TABLE tl AS SELECT DISTINCT a.taxon_qid, l.lineage, l.ord FROM anc a JOIN lin l USING (anc);
CREATE TABLE p AS SELECT DISTINCT f.compound_qid, tl.lineage, tl.ord FROM f JOIN tl USING (taxon_qid);
CREATE TABLE tot AS SELECT lineage, ord, count(DISTINCT compound_qid) AS n FROM p GROUP BY lineage, ord;
COPY (
  SELECT tot.lineage, tot.ord, tot.n, cc.chem, count(DISTINCT p.compound_qid) AS k, round(100.0 * count(DISTINCT p.compound_qid) / tot.n, 1) AS pct
  FROM tot JOIN p USING (lineage) JOIN cc USING (compound_qid) GROUP BY tot.lineage, tot.ord, tot.n, cc.chem ORDER BY tot.ord, cc.chem
) TO 'data/processed/gallery_A_classes.tsv' (DELIMITER '\t', HEADER);
-- Panel E: rosemary under both names (union).
COPY (
  SELECT count(DISTINCT compound_qid) FILTER (WHERE taxon_name = 'Rosmarinus officinalis') AS old_name,
         count(DISTINCT compound_qid) FILTER (WHERE taxon_name = 'Salvia rosmarinus') AS new_name,
         count(DISTINCT compound_qid) FILTER (WHERE taxon_name IN ('Rosmarinus officinalis','Salvia rosmarinus')) AS unified,
         count(DISTINCT compound_qid) FILTER (WHERE taxon_name = 'Rosmarinus officinalis' AND compound_qid IN (SELECT compound_qid FROM f WHERE taxon_name='Salvia rosmarinus')) AS shared
  FROM f
) TO 'data/processed/gallery_E_rosemary.tsv' (DELIMITER '\t', HEADER);
-- Panel C: summary of the actinomycetes question.
