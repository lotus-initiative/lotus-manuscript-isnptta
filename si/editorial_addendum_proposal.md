# Text S1: Proposed Author Guidelines Addendum for the January 2027 *Journal of Natural Products* SMILES Policy

## Compound Structures and Source Organisms in Supporting Information (Effective January 2027)

For all numbered compounds (both newly characterized natural products and known compounds isolated or re-identified in the study), authors must provide a machine-readable table (TSV, CSV, or XLSX) in the Supporting Information (`si/structure_organism_template.tsv`) containing the following columns:

1. `compound_number` *(required)*: The bold compound number used in the manuscript text, tables, and structural schemes (e.g., `1`, `2a`, `8`).
2. `name` *(recommended)*: The trivial or systematic name of the compound, when assigned.
3. `smiles` *(required)*: The stereo-complete isomeric SMILES string representing the assigned absolute or relative configuration (with CXSMILES enhanced stereochemistry or an explicit note in `evidence` when only relative configuration or atropisomerism is assigned).
4. `status` *(required)*: Whether the compound is `new` (newly characterized natural product) or `known` (previously reported structure re-isolated or re-identified in the study).
5. `organism` *(required)*: The plain-text full scientific binomial of the biological source from which the compound was isolated or detected (e.g., *Cortinarius subtortus*, *Callichilia inaequalis*, or *Stachylidium* sp. 293 K04).
6. `taxon_id` *(optional — populated automatically by `lotus curate`)*: Persistent taxonomic identifier in Wikidata (`Q...`), NCBI Taxonomy (`ncbi:...`), GBIF (`gbif:...`), or World Flora Online (`wfo-...`), resolved automatically across accepted names, synonyms, basionyms, protonyms, and replacement names.
7. `voucher_or_strain` *(recommended)*: Herbarium voucher specimen code, museum accession number, or microbial culture collection strain identifier anchoring the taxonomic identity of the biological material.
8. `part_or_condition` *(optional)*: Anatomical part or organ (e.g., `root bark`, `fruiting body`, `leaf`), fermentation medium, or macro-host organism for endophytes and marine holobionts.
9. `inchi` and `inchikey` *(optional — populated automatically by `lotus curate`)*: Standard InChI and 27-character hashed InChIKey derived automatically from the validated SMILES string.
10. `evidence` *(optional)*: Analytical basis for the structural and stereochemical assignment (e.g., `1D/2D NMR, HRESIMS, ECD, X-ray`).

### Example Supporting Information Table (`si/jnp_example_2027_submission.tsv`)

| `compound_number` | `name` | `smiles` | `status` | `organism` | `taxon_id` *(optional)* | `voucher_or_strain` *(optional)* | `part_or_condition` *(optional)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | Subtortin A | `CC(=O)O[C@@H]1...` | `new` | *Cortinarius subtortus* | `wikidata:Q10475342` | fruiting body voucher | fruiting body |
| `8` | Criophylline | `CC[C@@]12CC[C@@]34...` | `known` | *Callichilia inaequalis* | `wikidata:Q15397151` | authentic alkaloid collection | root bark |

### Pre-Submission Validation and Open Commons Indexing

Authors and reviewers can validate their Supporting Information table prior to submission using the free, open-source **LOTUS Explorer** curation workspace (<https://lotus.nprod.net>) or the `lotus curate` command-line tool (`lotus-explore-rs`). The validator runs locally in the browser to verify SMILES syntax and stereocenter completeness, automatically resolves plain-text organism names to persistent taxonomic identifiers across nomenclatural switches, and checks whether each structure–organism pair is newly reported or already indexed in the open natural products commons (Natural Products Atlas, PubChem, COCONUT, and LOTUS on Wikidata).
