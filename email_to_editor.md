# Draft Email to the Inviting Editor (*Journal of Natural Products* Special Issue)

**Subject:** Current draft for the *JNP* Informatics Special Issue & an open offer following your 2027 Data Accessibility Editorial (`10.1021/acs.jnatprod.6c01153`)

---

Dear Roger *(or [Inviting Editor Name])*,

Thank you again for inviting us to contribute to the *Journal of Natural Products* Special Issue on **Informatics Strategies in Natural Products: Tools, Technologies, and Applications**.

Before we submit formally through the portal, we wanted to share the current status of our manuscript—***"Nature's Living Pharmacopeia: Linked Open Natural Products Data, from the Tree of Life to a Single Stereocenter"***—along with its Supporting Information *(attached with a semi-serious "Draft Version for Editors Only / Crude Extract" watermark so there is no mistaking them for the final files!)*.

### Why we are reaching out before final submission

While preparing the manuscript and auditing the open natural products commons (`543,779` referenced structure–organism pairs in Wikidata/LOTUS), we read the 2025 Perspective making the case for machine-readable structures (*"Machine-Readable Structural Information Is Essential for Natural Products Research"*, <https://doi.org/10.1021/acs.jnatprod.5c00836>) together with your timely October 2026 Editorial with Nick and Brad, ***"Increasing Data Accessibility in the Journal of Natural Products"*** (<https://doi.org/10.1021/acs.jnatprod.6c01153>).

Our empirical audit in the manuscript landed on the exact same bottleneck from the data side:
- Historically, *JNP* is the second-largest pillar of the open natural products commons (`88,059` structure–organism pairs across `9,177` articles), with **`76%`** of *JNP* articles from **1998–2004** represented.
- Since the 2022 LOTUS bulk import, however, retrospective curation has essentially stopped: only **`0.5%` (`7` of `1,280` *JNP* articles published in 2023–2026)** have entered the open commons.
- Even when we combine five state-of-the-art post-hoc name and optical structure recognition tools (`OPSIN`, `STOUT v2`, `NCI CIR`, `PubChem`, `ChEMBL`, and `DECIMER v2.7`), they recover at most **`50%`** of stereo-complete structures from published articles.

Your January 2027 mandate requiring machine-readable SMILES strings for all numbered compounds in a free-to-read Supporting Information spreadsheet solves the hardest half of this problem overnight.

### Our offer: a free service + "one column more" for the 2027 SI spreadsheet

In your Editorial, you invited public database teams to help establish a shareable format. Because a SMILES string alone records a *molecule* rather than a *natural product occurrence*, downstream resources (the Natural Products Atlas, PubChem, COCONUT, ENPKG, METRIN-KG, and Wikidata/LOTUS) still cannot automatically link a 2027 SMILES table to the producing organism without reading the Experimental Section by hand—especially when a paper studies multiple species, strains, or host–endophyte systems, or re-isolates known compounds in a new organism.

As described in the attached draft (Section *"The Flow Has Stopped: Human-in-the-Loop Curation and One Column More in 2027"*, **Table 2**, and the **Supporting Information**), we built and would like to offer *JNP* a turnkey, zero-cost service in the **LOTUS Explorer** (<https://lotus.nprod.net> and the `lotus curate` CLI):
1. **A minimal "one column more" SI spreadsheet template** (`si/structure_organism_template.tsv`, plus a worked 2023–2026 *JNP* example in `si/jnp_example_2027_submission.tsv`) that pairs `compound_number` and `smiles` with the plain-text scientific binomial (`organism`), plus optional `status` (`new`/`known`), `voucher_or_strain`, and `part_or_condition`.
2. **Zero-burden browser validation for authors and reviewers (`lotus curate`):** Authors never have to look up taxon IDs by hand. They simply drop their SI spreadsheet into the browser at <https://lotus.nprod.net>, which validates stereo-complete SMILES in `< 0.05 s` locally, resolves the plain-text binomial automatically to Wikidata/NCBI/GBIF/WFO across all four nomenclatural switches (synonyms, basionyms, protonyms, and replacement names), checks what is genuinely new versus already reported, and prepares ready-to-deposit records so every *JNP* article can feed the Natural Products Atlas, PubChem, COCONUT, and Wikidata/LOTUS on the day it is published.

### How would you and the Editorial Board like us to proceed?

All co-authors (**Pierre-Marie Allard, Jonathan Bisson, and I**) are open to whichever format works best for the journal, and we would welcome your guidance on how to proceed:

1. **Are you interested in this service/template for the 2027 rollout?**
2. **Keep it as is in our manuscript?** Should we leave this proposal and the worked 2027 template in our Special Issue manuscript and Supporting Information as currently drafted?
3. **Join the manuscript as co-author(s)?** Would you (and/or Nick and Brad, or other members of the editorial team) like to join this manuscript directly so the 2027 organism-inclusive template is co-authored with the Editorial Board?
4. **Separate addendum / companion note in the Special Issue?** Or would you prefer that we keep the manuscript focused on the platform/audit and co-write a short companion Addendum to your Editorial (or a short joint Note in the Special Issue) dedicated to the template and curation workflow?

Please let us know what suits you and the Editorial Board best—we are glad to adjust accordingly.

With warm regards (on behalf of Pierre-Marie Allard and Jonathan Bisson),

**Adriano Rutz**  
Institute of Molecular Systems Biology, ETH Zürich  
`adrutz@ethz.ch` | <https://lotus.nprod.net>

---
**Attachments:**
- `manuscript.pdf` *(Draft Version for Editors Only — watermarked preview)*
- `supporting_information.pdf` *(Draft Supporting Information for Editors Only — watermarked preview)*
