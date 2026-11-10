# Text S1: Proposed Author Guidelines Addendum for the January 2027 *Journal of Natural Products* SMILES Policy

## Compound Structures, Source Organisms, and Linked Open Context in Supporting Information (Effective January 2027)

To ensure that every natural product reported in the *Journal of Natural Products* enters the open scientific commons with complete chemical, taxonomic, and experimental provenance on the day of publication, authors should provide a machine-readable table (TSV, CSV, or XLSX; template in `si/structure_organism_template.tsv`) in the Supporting Information for **all numbered compounds** (both newly characterized natural products and known compounds re-isolated or re-identified in the study).

The schema separates the **four core occurrence fields already validated today by `lotus curate`** (`name`, `smiles`, `organism`, and `doi`) from **structured linked open data context columns** (`status`, `voucher_or_strain`, `part_or_condition`, and `evidence`) standardized with Bioregistry prefixes (`prefix:identifier`) and OBO Foundry / Darwin Core ontologies for the next phase of the curation pipeline.

---

### 1. Core Occurrence Quartet (Implemented in `lotus curate` Today)

Today, the open-source **LOTUS Explorer** curation workspace (<https://lotus.nprod.net>) and the `lotus curate` command-line tool (`lotus-explore-rs`) parse, validate, and emit human-reviewed Wikidata QuickStatements for four core fields:

1. `compound_number` *(required by JNP 2027 policy)* and `name` *(required by `lotus curate`; mapped to `rdfs:label` / `skos:altLabel`)*: The bold manuscript compound number (e.g., `1`, `4`, `8`) and trivial or semi-systematic compound name (e.g., `Subtortin A`).
2. `smiles` *(required by JNP 2027 policy; validated by `lotus curate`)*: Stereo-complete isomeric SMILES (`wd:P2017`; or CXSMILES enhanced stereochemistry when only relative configuration or atropisomerism is established). `lotus curate` canonicalizes each structure locally via RDKit to its standard InChI (`wd:P234`), canonical SMILES (`wd:P233`), and 27-character InChIKey (`wd:P235`).
3. `organism` *(proposed "one column more"; resolved by `lotus curate`)*: Plain-text scientific binomial or strain name of the producing organism (e.g., *Cortinarius subtortus*). Authors do not need to look up taxon identifiers manually: `lotus curate` resolves the name automatically via `wd:P225` and all four bidirectional nomenclatural switches (synonyms `wd:P1420`, basionyms `wd:P566`, protonyms `wd:P1403`, and replacement names `wd:P694`) to a persistent `taxon_id` (`wd:Q...`, cross-linked to `ncbitaxon:`, `gbif:`, `wfo:`, and `ott:`) to mint the *found in taxon* (`wd:P703`) statement, while rejecting bare genus names when species-level resolution is expected.
4. `doi` *(resolved by `lotus curate`)*: Digital Object Identifier of the article (`wd:P356`, e.g., `10.1021/acs.jnatprod.6c00850`), resolved to the scholarly article item (`wd:Q...`) to mint the primary reference qualifier *stated in* (`pr:P248`).

---

### 2. Extended Linked Open Data Context Columns (Standardized with Bioregistry & OBO Foundry Ontologies; Roadmap Extension)

Free-text notes such as `"herbarium voucher"`, `"fruiting body"`, or `"NMR"` cannot be queried across repositories without manual re-curation. To make biological material provenance, anatomical/symbiotic context, and analytical evidence machine-actionable (and ready for upcoming `lotus curate` qualifier support), the extended template columns use compact identifiers (**CURIEs**, `prefix:identifier`) registered in the **Bioregistry** (<https://bioregistry.io>):

5. `status` *(recommended; controlled values: `new` | `known`)*: Distinguishes newly characterized natural products (`new`) from previously known structures re-isolated or re-identified in the study (`known`), directly addressing the single-taxon orphan bottleneck across the commons.
6. `voucher_or_strain` *(recommended; Darwin Core / Biological Collections Ontology + Collection CURIE; maps to `wd:P195` collection & `wd:P217` inventory number)*:
   - **Record class**: `dwc:PreservedSpecimen` (`BCO:0000046`, herbarium, fungarium, or museum voucher), `dwc:LivingSpecimen` (`BCO:0000045`, microbial culture strain or living accession), or `dwc:MaterialSample` (`OBI:0000747`, archived extract or reference collection).
   - **Collection / strain identifier**: Index Herbariorum / GRSciColl institution code and voucher catalog number (`ih:<INSTITUTION>:<CATALOG_NO>` or `grscicoll:...`), GBIF occurrence ID (`gbif.occ:...`), IGSN (`igsn:...`), or microbial culture collection CURIE (`dsmz:DSM...`, `atcc:...`, `cbs:...`, `wdcm:...`, `straininfo:...`, `bacdive:...`).
7. `part_or_condition` *(optional; OBO Foundry Anatomy, Environment, and Host Relation CURIEs; maps to `wd:P518` applies to part, `wd:P2974` habitat, and `wd:P2975` host)*:
   - **Plant anatomy**: **Plant Ontology (`PO`)** (e.g., `PO:0025025` root bark, `PO:0025034` leaf, `PO:0009005` root, `PO:0009047` stem, `PO:0009010` seed).
   - **Fungal anatomy**: **Fungal Anatomy Ontology (`FAO`)** (e.g., `FAO:0000011` basidioma / fruiting body, `FAO:0000018` mycelium).
   - **Metazoan anatomy & tissue/culture sources**: **Uber-anatomy Ontology (`UBERON`)** (e.g., `UBERON:0001003` cuticle / integument) and **BRENDA Tissue Ontology (`BTO`)** (e.g., `BTO:0000316` culture medium).
   - **Environment & symbiotic host**: **Environment Ontology (`ENVO`)** (e.g., `ENVO:01000320` marine environment) and **Relation Ontology (`RO`)** `RO:0002454` (*has host*, `wd:P2975`) paired with the host taxon CURIE (e.g., `RO:0002454 wd:Q4122726` for an endophyte or sponge-associated fungus isolated from *Callyspongia*).
8. `evidence` *(optional; Chemical Methods Ontology `CHMO` & Evidence and Conclusion Ontology `ECO` CURIEs; maps to `wd:P459` determination method or standard)*:
   - `CHMO:0000591` / `ECO:0006008`: 1D/2D nuclear magnetic resonance spectroscopy (`1D/2D NMR`; `CHMO:0000604` `NOESY` / `CHMO:0000605` `ROESY` for relative configuration).
   - `CHMO:0000795` / `ECO:0000062`: Electronic circular dichroism spectroscopy (`ECD`, for absolute configuration).
   - `CHMO:0000146` / `ECO:0001823`: Single-crystal X-ray diffraction (`X-ray`, for absolute configuration).
   - `CHMO:0000470` / `ECO:0001096`: High-resolution mass spectrometry (`HRESIMS`).
   - `CHMO:0000705`: Liquid chromatography–tandem mass spectrometry (`LC-MS/MS` / `UPLC-MS/MS`).
   - `CHMO:0000497`: Gas chromatography–mass spectrometry (`GC-MS`).
   - `ECO:0000362`: Biosynthetic gene cluster (`BGC`) genome mining.

---

### 3. Worked Examples from Recent *Journal of Natural Products* Articles (`si/jnp_example_2027_submission.tsv`)

| `compound_number` | `name` | `smiles` | `organism` | `taxon_id` *(auto-resolved by `lotus curate`)* | `status` *(roadmap)* | `voucher_or_strain` *(roadmap: `dwc:`/`BCO:` + collection CURIE)* | `part_or_condition` *(roadmap: `PO:`/`FAO:`/`UBERON:`/`BTO:`/`RO:`)* | `evidence` *(roadmap: `CHMO:`/`ECO:` CURIEs)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | Subtortin A | `CC(=O)O[C@@H]1...` | *Cortinarius subtortus* | `wd:Q10475342` | `new` | `dwc:PreservedSpecimen (BCO:0000046; ih:MPU)` | `FAO:0000011 (basidioma)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000470 (HRESIMS); CHMO:0000795 (ECD)` |
| `4` | Viduamanide | `CC(C)C[C@@H]1...` | *Amanita vidua* | `wd:Q141169100` | `new` | `dwc:PreservedSpecimen (BCO:0000046; ih:LIP)` | `FAO:0000011 (basidioma)` | `ECO:0000362 (BGC mining); CHMO:0000705 (LC-MS/MS); CHMO:0000591 (NMR)` |
| `5` | Nitidane | `CC(C)=CCC\C...` | *Heteromurus nitidus* | `wd:Q10523441` | `new` | `dwc:LivingSpecimen (BCO:0000045)` | `UBERON:0001003 (cuticle)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000497 (GC-MS)` |
| `6` | Endolide E | `CC(C)C[C@@H]1...` | *Stachylidium bicolor* | `wd:Q10676916` | `new` | `dwc:LivingSpecimen (BCO:0000045; strain:293K04)` | `BTO:0000316 (culture medium); RO:0002454 wd:Q4122726 (Callyspongia)` | `CHMO:0000705 (LC-MS/MS); CHMO:0000591 (1D/2D NMR)` |
| `8` | Criophylline | `CC[C@@]12CC...` | *Callichilia inaequalis* | `wd:Q15397151` | `known` | `dwc:MaterialSample (OBI:0000747; ih:LBV)` | `PO:0025025 (root bark)` | `CHMO:0000591 (1D/2D NMR); CHMO:0000146 (X-ray); CHMO:0000705 (LC-MS/MS)` |
| `11` | Corynoxine | `CC[C@@H]1CN2...` | *Mitragyna speciosa* | `wd:Q139698` | `known` | `dwc:LivingSpecimen (BCO:0000045)` | `PO:0025034 (leaf)` | `CHMO:0000705 (UPLC-MS/MS); CHMO:0000591 (NMR)` |
