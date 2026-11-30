# Cover letter

To: Prof. Bradley S. Moore, Editor-in-Chief, *Journal of Natural Products*, and the Guest Editors of the Special Issue *Informatics Strategies in Natural Products: Tools, Technologies, and Applications* (Prof. Hyunwoo Kim, Dr. Barbara Terlouw, Prof. Alison Walker, Prof. Mingxun Wang; Associate Editor Prof. Roger G. Linington)

[TODO: Date]

Dear Editors,

We submit the manuscript **"Names Change, Links Remain: Searching Natural Product Occurrences as Open Data in Wikidata"** for consideration as an **Article** in the Special Issue *Informatics Strategies in Natural Products: Tools, Technologies, and Applications*, under the topic *"Databases (creation, exploration, data accuracy and consistency, literature curation)"*.

Rather than a new bulk dataset release revisiting our 2022 *eLife* publication, this manuscript delivers the informatics tooling and community workflow needed to fulfill that article's promise for the broader natural products community: lowering the barrier to **access**, **curate**, and **publish** structure–organism occurrences across the full lifecycle without writing SPARQL. Auditing the 543,779 referenced structure–organism pairs (227,302 compounds, 37,509 organisms, 91,439 articles) in the LOTUS Wikidata commons as of October 29, 2026, we present the **LOTUS Explorer** (`https://lotus-initiative.github.io/lotus-explore-rs`), a free web and command-line interface that resolves taxonomic name changes automatically, filters deprecated claims by default, displays transparent queries alongside plain-language templates, exports citable tables with checksums, and links every hit directly to Wikidata for provenance inspection and flagging. Through concrete dereplication, stereochemical completeness (71.5% across 207,329 structures with stereogenic elements), and error-provenance audits, we show why open links and community review matter in daily practice, quantify the recent literature gap (7 of 1,280 articles published in this Journal in 2023–2026), and turn the January 2027 *Journal of Natural Products* SMILES spreadsheet requirement into a direct contribution on-ramp (`structure_organism_template.tsv` and `lotus curate`) so publishing authors can validate and prepare reviewable Wikidata statements as new articles appear.

All numbers, tables, and figures are computed reproducibly from archived data and SPARQL queries ([TODO: Zenodo DOI], with source repositories at `https://github.com/lotus-initiative/lotus-manuscript-isnptta` and `https://github.com/lotus-initiative/lotus-explore-rs`). The Supporting Information comprises a PDF document containing Figures S1–S3 and Tables S1–S4, together with two machine-readable companion files: a blank 10-column submission template (`structure_organism_template.tsv`, TSV) and a worked 12-row curation example (`jnp_example_2027_submission.tsv`, TSV).

This manuscript is original, has not been published previously, is not under consideration elsewhere, and has been approved by all authors.
[TODO: State any preprint posting and its DOI, or confirm none.]
[TODO: Confirm competing financial interest disclosure matching the manuscript Author Information Notes.]
As disclosed in the Experimental Section and Acknowledgments, large language model assistants were used during software engineering, script authoring, and manuscript editing and review; all data, code, analyses, and prose were verified by the authors.

Suggested reviewers (four independent experts outside ETH Zürich, University of Fribourg, SIB, and Collaborative Drug Discovery, with no recent co-authorship within the past 5 years):
1. [TODO: Name, Institution, Institutional Email, Expertise rationale]
2. [TODO: Name, Institution, Institutional Email, Expertise rationale]
3. [TODO: Name, Institution, Institutional Email, Expertise rationale]
4. [TODO: Name, Institution, Institutional Email, Expertise rationale]

Sincerely,

Adriano Rutz, on behalf of Pierre-Marie Allard and Jonathan Bisson
Institute of Molecular Systems Biology, ETH Zürich
adrutz@ethz.ch
