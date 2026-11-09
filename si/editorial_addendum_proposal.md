# Text S1: Proposed Author Guidelines Addendum for the January 2027 *Journal of Natural Products* SMILES Policy

## Compound Structures, Source Organisms, and Linked Open Context in Supporting Information (Effective January 2027)

To ensure that every natural product reported in the *Journal of Natural Products* enters the open scientific commons with complete chemical, taxonomic, and experimental provenance on the day of publication, authors should provide a machine-readable table (TSV, CSV, or XLSX; template in `si/structure_organism_template.tsv`) in the Supporting Information for **all numbered compounds** (both newly characterized natural products and known compounds re-isolated or re-identified in the study).

The schema separates the **four core occurrence fields already validated today by `lotus curate`** (`name`, `smiles`, `organism`, and `doi`) from **structured linked open data context columns** (`status`, `voucher_or_strain`, `part_or_condition`, and `evidence`) standardized with Bioregistry prefixes (`prefix:identifier`) and OBO Foundry / Darwin Core ontologies for the next phase of the curation pipeline.

---

### 1. Core Occurrence Quartet (Implemented in `lotus curate` Today)

Today, the open-source **LOTUS Explorer** curation workspace (<https://lotus.nprod.net>) and the `lotus curate` command-line tool (`lotus-explore-rs`) parse, validate, and emit human-reviewed Wikidata QuickStatements for four core fields:

### 1. Why the 2027 SMILES Mandate Is a Turning Point
In our audit of the open natural products commons (`543,779` referenced structure–organism pairs in Wikidata/LOTUS), the *Journal of Natural Products* is the second-largest primary source in history (`88,059` pairs across `9,177` articles). However, when we matched every *JNP* article indexed in Crossref against the open commons by publication year, we found a two-decade retrospective curation lag followed by a near-complete halt after the 2022 bulk aggregation:
- **1998–2010:** `76–81%` of *JNP* articles are represented in the open commons.
- **2016–2020:** `25%` of *JNP* articles are represented.
- **2023–2026:** Only **`0.5%` (`7` of `1,280` articles)** have entered the open commons.

---

### 2. Extended Linked Open Data Context Columns (Standardized with Bioregistry & OBO Foundry Ontologies; Roadmap Extension)

We propose a lightweight addendum to the 2027 Supporting Information spreadsheet guidelines: **adding one required column (`organism`) alongside optional context columns (`taxon_id`, `status` [`new_structure; new_occurrence`, `known_structure; new_occurrence`, or `known_structure; known_occurrence`, or shorthand `new`/`known`], `voucher_or_strain` [Darwin Core `dwc:catalogNumber`], `part_or_condition` [Plant Ontology `PO` / Fungal Anatomy Ontology `FAO` / `UBERON` / `ENVO`], and `host_taxon` [`P2975` for endophytes and marine holobionts])**:

| `compound_number` | `name` | `smiles` | `status` | `organism` | `taxon_id` *(optional)* | `voucher_or_strain` *(optional)* | `part_or_condition` *(optional)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | Subtortin A | `CC(=O)O[C@@H]1...` | `new_structure; new_occurrence` | *Cortinarius subtortus* | `wikidata:Q10475342` | fungarium voucher | fruiting body (`FAO:0000001`) |
| `8` | Criophylline | `CC[C@@]12CC[C@@]34...` | `known_structure; new_occurrence` | *Callichilia inaequalis* | `wikidata:Q15397151` | herbarium voucher | root bark (`PO:0009005`) |

---

### 3. Worked Examples from Recent *Journal of Natural Products* Articles (`si/jnp_example_2027_submission.tsv`)

| `compound_number` | `name` | `smiles` | `organism` | `taxon_id` *(auto-resolved by `lotus curate`)* | `status` *(roadmap)* | `voucher_or_strain` *(roadmap: `dwc:`/`OBI:` + collection CURIE)* | `part_or_condition` *(roadmap: `PO:`/`FAO:`/`UBERON:`/`BTO:`/`RO:`)* | `evidence` *(roadmap: `CHMO:`/`ECO:` CURIEs)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | Subtortin A | `CC(=O)O[C@@H]1...` | *Cortinarius subtortus* | `wd:Q10475342` | `new` | `dwc:PreservedSpecimen (ih:MPU)` | `FAO:0000012 (basidiocarp)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000485 (HRESIMS); CHMO:0001926 (ECD)` |
| `4` | Viduamanide | `CC(C)C[C@@H]1...` | *Amanita vidua* | `wd:Q141169100` | `new` | `dwc:PreservedSpecimen (ih:LIP)` | `FAO:0000012 (basidiocarp)` | `ECO:0000177 (BGC genomic context); CHMO:0000701 (LC-MS/MS); CHMO:0000591 (NMR)` |
| `5` | Nitidane | `CC(C)=CCC\C...` | *Heteromurus nitidus* | `wd:Q10523441` | `new` | `dwc:LivingSpecimen` | `UBERON:0001001 (chitin-based cuticle)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000497 (GC-MS)` |
| `6` | Endolide E | `CC(C)C[C@@H]1...` | *Stachylidium bicolor* | `wd:Q10676916` | `new` | `dwc:LivingSpecimen (strain:293K04)` | `BTO:0000316 (culture medium); RO:0002454 wd:Q3461459 (Callyspongia)` | `CHMO:0000701 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)` |
| `8` | Criophylline | `CC[C@@]12CC...` | *Callichilia inaequalis* | `wd:Q15397151` | `known` | `dwc:MaterialSample (OBI:0000747; ih:LBV)` | `PO:0009005; PO:0004518 (root bark)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000159 (X-ray); CHMO:0000701 (LC-MS/MS)` |
| `11` | Corynoxine | `CC[C@@H]1CN2...` | *Mitragyna speciosa* | `wd:Q139698` | `known` | `dwc:LivingSpecimen` | `PO:0025034 (leaf)` | `CHMO:0000701 (UPLC-MS/MS); CHMO:0000591 (NMR)` |
