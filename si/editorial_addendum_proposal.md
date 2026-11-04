# Proposal to the Editors of the *Journal of Natural Products*: The "One Column More" Addendum to the 2027 SMILES Policy

**To:**
- Prof. Bradley S. Moore (Editor-in-Chief, *Journal of Natural Products*)
- Prof. Roger G. Linington (Associate Editor, *Journal of Natural Products*)
- Prof. Nicholas H. Oberlies (Associate Editor, *Journal of Natural Products*)

**From:**
- Pierre-Marie Allard (University of Fribourg & SIB Swiss Institute of Bioinformatics)
- Jonathan Bisson (Collaborative Drug Discovery)
- Adriano Rutz (ETH Zürich)

**Subject:** Submission to the Special Issue *Informatics Strategies in Natural Products* & Proposal for a "Source Organism" Addendum to the January 2027 Supporting Information SMILES Guidelines

---

Dear Professors Moore, Linington, and Oberlies,

Alongside our manuscript *"A Living Book of Nature's Chemistry: Linked Open Natural Products Data, from the Tree of Life to a Single Stereocenter"* submitted to the Special Issue *Informatics Strategies in Natural Products: Tools, Technologies, and Applications*, we write to applaud your October 2026 Editorial (*"Increasing Data Accessibility in the Journal of Natural Products"*, `10.1021/acs.jnatprod.6c01153`) and to offer our concrete collaboration on a small, high-leverage extension.

### 1. Why the 2027 SMILES Mandate Is a Turning Point
In our audit of the open natural products commons (`543,779` referenced structure–organism pairs in Wikidata/LOTUS), the *Journal of Natural Products* is the second-largest primary source in history (`88,059` pairs across `9,177` articles). However, when we matched every *JNP* article indexed in Crossref against the open commons by publication year, we found a stark post-2022 drop:
- **1998–2004:** `76%` of *JNP* articles are represented in the open commons.
- **2016–2020:** `25%` of *JNP* articles are represented.
- **2023–2026:** Only **`0.5%` (`7` of `1,280` articles)** have entered the open commons.

Your decision to require machine-readable SMILES strings for all numbered compounds in a free-to-read Supporting Information spreadsheet starting in January 2027 removes the single hardest bottleneck in retrospective curation: re-drawing or OCR-extracting chemical structures from static page images.

### 2. Why "One Column More" Turns a Chemical List into a Natural Products Stream
A SMILES string on its own records a chemical structure, not a natural product occurrence. Without the producing organism in the same spreadsheet row, downstream repositories—including the Natural Products Atlas, PubChem, COCONUT, ENPKG, METRIN-KG, and the LOTUS commons on Wikidata—still must manually read the Experimental Section text of each article to determine which organism produced which numbered compound, especially when a paper investigates multiple species, strains, or host–endophyte systems.

We propose a lightweight addendum to the 2027 Supporting Information spreadsheet guidelines: **adding one required column (`organism`) alongside optional context columns (`taxon_id`, `status` [`new`/`known`], `voucher_or_strain`, and `part_or_condition`)**:

| `compound_number` | `name` | `smiles` | `status` | `organism` | `taxon_id` *(optional)* | `voucher_or_strain` *(optional)* | `part_or_condition` *(optional)* |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `1` | Subtortin A | `CC(=O)O[C@@H]1...` | `new` | *Cortinarius subtortus* | `wikidata:Q10475342` | fruiting body voucher | fruiting body |
| `8` | Criophylline | `CC[C@@]12CC[C@@]34...` | `known` | *Callichilia inaequalis* | `wikidata:Q15397151` | authentic alkaloid collection | root bark |

### 3. What We Offer to Build and Maintain for *JNP* Authors and Reviewers
To ensure this adds virtually zero burden to authors or editorial staff, we provide in our Supporting Information and in the open-source **LOTUS Explorer** (<https://lotus.nprod.net>):
1. **A ready-to-use spreadsheet template** (`si/structure_organism_template.tsv` and `.xlsx`) with a real worked example from recent *JNP* articles (`si/jnp_example_2027_submission.tsv`).
2. **Browser-based pre-submission validation in the LOTUS Explorer**: authors can paste or upload their Supporting Information table to verify SMILES validity and stereocenter completeness, automatically resolve their organism names to NCBI/GBIF/Wikidata identifiers (including across botanical basionyms and synonyms), and check whether any compound has already been reported in that species, genus, or family.
3. **Automated day-one harvesting**: once published in *JNP* Supporting Information, these tables can be ingested automatically with full DOI provenance into the Natural Products Atlas, PubChem, COCONUT, and LOTUS on Wikidata.

We would be delighted to discuss this proposal with you and, if useful, help draft a short joint Editorial Addendum or Author Guidelines note for the 2027 rollout.

With best regards,

**Pierre-Marie Allard, Jonathan Bisson, and Adriano Rutz**
