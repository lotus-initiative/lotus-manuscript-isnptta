# Pre-Submission Inquiry Email to the Inviting Editors (*Journal of Natural Products* Special Issue)

> Note: This draft is the **pre-submission inquiry email** (distinct from `cover_letter.md`, which accompanies the formal ACS Paragon Plus upload).

**Subject:** Pre-submission draft for the *JNP* Informatics Special Issue & follow-up on the 2027 Data Accessibility Editorial (`10.1021/acs.jnatprod.6c01153`)

---

Dear Roger *(and/or [Inviting Editor Name])*,

Thank you again for inviting us to contribute to the *Journal of Natural Products* Special Issue *Informatics Strategies in Natural Products: Tools, Technologies, and Applications*.

Before we upload the formal submission, we wanted to share the pre-submission draft of our manuscript (***"Names Change, Links Remain: Searching Natural Product Occurrences as Open Data in Wikidata"***) and its Supporting Information *(attached in both a semi-serious "Draft Version for Editors Only" watermarked edition for informal editorial discussion and clean submission-ready PDFs)*. Rather than a new bulk dataset release revisiting our 2022 *eLife* paper, this article delivers the practical informatics tooling and community workflow that fulfill that paper's promise for bench natural products chemists: lowering the technical barrier to **access** (SPARQL-free search with taxonomic synonym resolution, transparent queries, and checksummed exports), **curate** (default deprecation filtering plus direct statement inspection and flagging), and **publish** structure–organism occurrences as new articles appear.

While preparing the article, we read your October 2026 Editorial with Nick and Brad on ***"Increasing Data Accessibility in the Journal of Natural Products"*** (<https://doi.org/10.1021/acs.jnatprod.6c01153>). Our audit of the LOTUS open knowledge commons in Wikidata (`543,779` referenced structure–organism pairs linking `227,302` compounds and `37,509` organisms across `91,439` articles as of October 29, 2026) shows why the January 2027 SMILES policy matters so much in practice: while `78%` of *JNP* articles from 2006 and `25%` from 2016–2020 are represented in the commons, only **`0.5%` (`7` of `1,280` articles)** published in 2023–2026 have entered it, and across the `22` compounds from those `7` recent articles, five public name and image tools together recover only **`36.4%` (`8` of `22`)** of recorded structures (compared with `92.0%`, `184` of `200`, in a random control sample of established *JNP* pairs).

In response to your Editorial's call to converge on a shareable format, our manuscript and Supporting Information include a minimal 10-column spreadsheet template (`structure_organism_template.tsv`, Table S2) and a worked 12-row curation example across six recent *JNP* articles (`jnp_example_2027_submission.tsv`, Table S3). Alongside the three columns required from 2027 (`compound_number`, `name`, `smiles`), the template captures the source **`organism`**, novelty **`status`** (`new`, `known`, or `revised`), and **`evidence`** level (`isolated`, `detected`, `cell_culture`, or `semisynthesis`), plus optional `host`, `voucher_or_strain`, and `part`. It is backed by the free browser and CLI tool we built, the **LOTUS Explorer** (`https://lotus-initiative.github.io/lotus-explore-rs`, `lotus curate`), which resolves structures, organisms, and DOIs against Wikidata, tolerates those extra metadata columns, suppresses item creation on `status = revised`, and prepares reviewable QuickStatements without ever writing directly to Wikidata.

All co-authors (**Pierre-Marie Allard, Jonathan Bisson, and I**) are happy with whichever way suits the Journal best, and we would appreciate your guidance on how to handle three points:

1. **Template & workflow scope:** Would *JNP* be interested in adopting or recommending this extended spreadsheet schema and `lotus curate` workflow alongside the January 2027 rollout?
2. **Placement in our paper:** Should we keep the *Joining the Commons* section, template (`structure_organism_template.tsv`), and worked 12-row example (`jnp_example_2027_submission.tsv`) inside our Special Issue manuscript and Supporting Information as drafted?
3. **Editorial coordination:** How would you prefer to handle authorship and framing around the 2027 template (keeping it as part of our standalone Special Issue Article as written, refining it jointly, or spinning the template recommendations into a brief separate Addendum to your Editorial)?

Please let us know what works best for you and the Editorial Board; we can adjust the files immediately once you confirm.

With warm regards (on behalf of Pierre-Marie Allard and Jonathan Bisson),

**Adriano Rutz**  
Institute of Molecular Systems Biology, ETH Zürich  
`adrutz@ethz.ch` | `https://lotus-initiative.github.io/lotus-explore-rs`

---
**Attachments (pre-submission editor preview & clean submission pair):**
- `manuscript_editor_preview.pdf` *(Draft Version · For Editors Only · watermarked preview)*
- `si/supporting_information_editor_preview.pdf` *(Draft SI · For Editors Only · watermarked preview)*
- Clean upload-ready versions: `manuscript.pdf` and `si/supporting_information.pdf`, plus companion TSVs `si/structure_organism_template.tsv` and `si/jnp_example_2027_submission.tsv`
