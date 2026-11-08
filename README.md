# Nature's Living Pharmacopeia: Linked Open Natural Products Data, from the Tree of Life to a Single Stereocenter

Manuscript for the *Journal of Natural Products* virtual special issue
*Informatics Strategies in Natural Products: Tools, Technologies, and Applications*
(deadline **2026-11-30**). Article type: **Article** (data-driven; no presubmission inquiry needed).

**Thesis.** Natural products research is the oldest data-intensive science: the herbal was a shared, translated, annotated knowledge base.
Modern statistical learning and predictive modeling in the natural sciences were made possible by the commons—decades of open, structured, provenance-tracked data curated by domain communities (PDB → structure prediction)—not by algorithms in a vacuum.
Natural products research needs its own publication-time deposition habit for *contextual* occurrence data, carried across taxonomic revisions and vernacular languages, and maintained as linked open data.
This article showcases the new **LOTUS Explorer** (`lotus-explore-rs`) across six scales of biological and chemical resolution, measures the open commons (LOTUS on Wikidata) and its federation with specialized knowledge graphs (ENPKG, METRIN-KG, PubChem), audits the post-2022 literature drought against Crossref *Journal of Natural Products* publication counts, and pairs `lotus curate` with a concrete 2027 Supporting Information addendum and measurable milestones for 2030.

## Collaborator Quickstart & Workflow Guide

### 1. One-Time Environment Setup

1. **Python (`uv`)**: Install [`uv`](https://docs.astral.sh/uv/) and create the locked Python 3.13 virtual environment:
   ```bash
   uv sync
   ```
   On Intel macOS, the lockfile selects the latest RDKit release with an x86_64 wheel; do not bypass the lockfile to install the newer ARM-only macOS wheel.
2. **Quarto & LaTeX**: Ensure [Quarto](https://quarto.org/) (`>= 1.4`) and `lualatex` (via TeX Live or MacTeX, including `achemso`, `booktabs`, `longtable`, `xcolor`, `luatex85`) are on your `PATH`.
3. **Open-Source Language & Grammar Checkers (`vale`, `languagetool`, `typos`)**:
   ```bash
   brew install vale languagetool typos-cli
   ```
4. **Rust CLI (optional — only needed to re-export `frozen.csv` from Wikidata)**:
   ```bash
   cargo install --git https://github.com/lotus-initiative/lotus-explore-rs lotus-cli
   ```

---

### 2. Which Files to Edit (and Which Never to Edit by Hand)

Because every statistic, bibliography entry, chemical structure depiction, and figure is generated reproducibly, **always edit the upstream source file and run `./mk`**, never the generated downstream artifact:

| Task | Edit This File (Source of Truth) | DO NOT Edit by Hand (Generated) | Command to Run |
|---|---|---|---|
| **Edit manuscript text, tables, or author metadata** | `manuscript.qmd`<br>*(1 sentence per line; inline stats via `` `{python} fmt(n['...'])` ``)* | `manuscript.tex`, `manuscript.pdf`, `data/processed/cito_annotations.tsv` | `./mk check && ./mk pdf` |
| **Edit Supporting Information text or tables** | `si/supporting_information.qmd`, `si/editorial_addendum_proposal.md`, `si/structure_organism_template.tsv` | `si/supporting_information.tex`, `si/supporting_information.pdf`, `si/jnp_example_2027_submission.tsv` | `./mk check && ./mk pdf` |
| **Customize ACS scholarly style or domain vocabulary** | `.vale.ini`, `styles/ACS/*.yml`, `styles/config/vocabularies/LOTUS/`, `_typos.toml`, `scripts/check_language.py` | — | `./mk check` |
| **Add a reference with a DOI** | `bib/dois.txt`<br>*(append the DOI; Crossref metadata & citekey are fetched automatically)* | `bib/references.bib`, `bib/keys.tsv` | `./mk bib` then `./mk pdf` |
| **Add a reference without a DOI** *(software, web resources, herbals)* | `bib/manual.bib`<br>*(add full BibTeX entry here)* | `bib/references.bib`, `bib/keys.tsv` | `./mk bib` then `./mk pdf` |
| **Edit 2D chemical structure depictions** | `scripts/depict_structures.py` | `figures/structures/*.svg`, `figures/structures/*.png` | `./mk structures` (or `./mk figs`) |
| **Edit Figure 1 (6-scale showcase)** | `scripts/showcase.py` | `figures/figure1_gallery.pdf`, `figures/figure1_gallery.png` | `./mk figs && ./mk pdf` |
| **Edit Figures 2–6 (main text figures)** | `scripts/figures.py` | `figures/figure2_doors.pdf` … `figures/figure6_circle.pdf` | `./mk figs && ./mk pdf` |
| **Edit Table of Contents (TOC) graphic** | `scripts/toc.py` | `toc/toc.pdf`, `toc/toc.png` | `./mk figs` |
| **Edit SI Figure S1 (commons timeline)** | `scripts/si_figure_timeline.py` | `figures/figureS1_timeline.pdf`, `figures/figureS1_timeline.png` | `./mk figs && ./mk pdf` |
| **Adjust shared colors / colormaps** | `scripts/palette.py` | — | `./mk figs && ./mk pdf` |
| **Add or change an inline metric (`n[...]`, `g[...]`, `s[...]`)** | `scripts/compute_numbers.py` | `data/processed/numbers.json`, `data/processed/numbers_summary.tsv` | `./mk numbers && ./mk all` |
| **Modify DuckDB aggregations on the LOTUS export** | `scripts/summarise_export.sql`, `scripts/gallery.sql`, `scripts/summarise_export.py` | `data/processed/*.tsv`, `si/jnp_example_2027_submission.tsv` | `./mk summarise && ./mk all` |
| **Modify live SPARQL queries** | `queries/*.rq`, `queries/gallery/*.rq`, `scripts/fetch_sparql.py` | `data/raw/*.tsv`, `data/raw/gallery/*.tsv` | `./mk data && ./mk all` |
| **Modify external API queries or structure recovery benchmark** | `scripts/fetch_external.py`, `scripts/benchmark_structure_recovery.py` | `data/raw/external/*.json`, `data/raw/external/*.tsv` | `./mk external && ./mk all` |

---

### 3. Authoring Conventions in `manuscript.qmd`

- **One sentence per line**: Keep each sentence on its own line in `manuscript.qmd` to make `git diff` and collaborative reviews clean.
- **No hardcoded numbers**: Any empirical count, percentage, timing, or ratio must come from `scripts/metrics.py` (`n` for manuscript metrics, `g` for gallery metrics, `s` for service counts):
  - Integer with thousands separator: `` `{python} fmt(n['total_pairs'])` `` → `925,759`
  - Percentage: `` `{python} pct(n['curation_drought_pct'])` `` → `99.9%`
- **CiTO citation annotations**: Every citation in `manuscript.qmd` must include a [Citation Typing Ontology (CiTO)](http://purl.org/spar/cito/) prefix (resolved by `_extensions/cito/cito.lua`), e.g.:
  - `[@citesAsDataSource:Rutz2022]`
  - `[@usesMethodIn:Bolyen2019; @usesMethodIn:Pluskal2010]`
  - `[@citesAsAuthority:Wermuth2008]`
  - Check `bib/keys.tsv` to find the auto-generated `AuthorYear` key for any DOI in `bib/dois.txt`.

**Wikidata links in the manuscript.** We used [moteado](https://github.com/oolonek/moteado) to enrich `manuscript.qmd` in place with Wikidata links for bare Q/P identifiers and exact-match chemical and taxon names:

```bash
cargo install --git https://github.com/oolonek/moteado --rev 54743fcb07082f9c6acba457e6b602b02a2ac5e4 --locked
moteado --auto-taxa --auto-chemicals --in-place manuscript.qmd --log moteado-review.log
git diff -- manuscript.qmd
./mk pdf
```

The pass processed 169 name candidates and inserted 122 links; the review log records two choices of individual compounds (quillaic acid and carnosic acid) over stereoisomer-group items. Inspect `moteado-review.log` (ignored by Git) and the manuscript diff before publishing: name lookup needs Wikidata access, automatic name discovery can miss or misidentify entities, and bare Q/P IDs are linked by syntax without checking their existence. Existing links, code chunks, and citations remain unchanged; rerunning does not duplicate links.

---

### 4. `./mk` Command Reference

All build steps are orchestrated by `./mk` from the repository root:

```bash
# Run automated scholarly language, grammar, and ACS style checks (Vale + LanguageTool + Typos + sentence-length audit)
./mk check

# Fast path: recompile manuscript.pdf and si/supporting_information.pdf (uses cached data & figures)
./mk pdf

# Standard path: run language/grammar checks, recompute metrics, regenerate all RDKit depictions & vector figures, and compile both PDFs
./mk all

# Regenerate only RDKit depictions and all figures (Figures 1–6, Figure S1, TOC)
./mk figs

# Rebuild bibliography (bib/dois.txt + bib/manual.bib -> bib/references.bib + bib/keys.tsv)
./mk bib

# Recompute data/processed/numbers.json from existing raw/processed TSVs
./mk numbers

# Re-run DuckDB SQL summaries on data/raw/lotus-export/frozen.csv
./mk summarise

# Refresh live external APIs (Crossref, PubChem, Zenodo) & 5-tool structure recovery benchmark
./mk external

# Refresh live SPARQL queries (QLever + IDSM Sachem) and full Wikidata export (requires network + lotus CLI)
./mk data
```

## Computational Ecosystem & Execution Environments

Every computed number, table, chemical depiction, and vector figure in the manuscript has its associated reproducible script. Execution uses **only Rust and Python (`uv`)**—with zero R dependencies—orchestrated by `./mk`:

| Environment | Tooling & Lockfiles | What Runs Here | Commands |
|---|---|---|---|
| **1. Rust (`cargo`)** | `lotus-explore-rs` (`Cargo.toml`, `Cargo.lock`) | Full Wikidata triplet export (`frozen.csv`), zero-code browser/CLI search (`lotus search`), Bioschemas/RDF export, and read-only pre-submission curation auditing (`lotus curate`) | `lotus export --output data/raw/lotus-export`<br>`lotus curate si/jnp_example_2027_submission.tsv` |
| **2. Python (`uv`)** | Python 3.13 (`pyproject.toml`, `uv.lock`, `.python-version`) | All SPARQL queries (QLever + IDSM Sachem), external REST APIs (Crossref, PubChem, Zenodo, Mastodon), 5-tool post-hoc structure recovery benchmark (`OPSIN`, `STOUT v2`, `NCI CIR`, `PubChem`, `ChEMBL`, `DECIMER v2.7`), DuckDB SQL summaries, RDKit ACS 1996 2D chemical depictions, BibTeX resolution, compilation of all manuscript statistics (`data/processed/numbers.json`), and all multi-panel vector figures (`matplotlib` + `cmcrameri` + `Pillow`) | `uv sync`<br>`./mk data`<br>`./mk external`<br>`./mk summarise`<br>`./mk figs` |
| **3. Quarto (`jupyter: python3`) + LaTeX** | `quarto` (`QUARTO_PYTHON=.venv/bin/python`), `lualatex` (`achemso`) | Evaluates inline `{python}` metrics (`scripts/metrics.py`), extracts CiTO citation annotations (`_extensions/cito/cito.lua`), and compiles `manuscript.pdf` and `si/supporting_information.pdf` | `./mk pdf`<br>`./mk all` |

## Color System

All figures use a unified colorblind-safe palette (`scripts/palette.py`):
- **Official Wikidata brand palette** whenever red, green, blue, or grey are used:
  - Wikidata Red: `#990000` (`RGB 153, 0, 0`)
  - Wikidata Green: `#339966` (`RGB 51, 153, 102`)
  - Wikidata Blue: `#006699` (`RGB 0, 102, 153`)
  - Wikidata Grey: `#484848` (`RGB 72, 72, 72`)
- **Paul Tol (`#DDAA33`)** and **Fabio Crameri (`cmcrameri`)** colorblind-safe palettes for additional categorical accents and perceptually uniform continuous scales.

## Repository Layout

| Path | Content |
|---|---|
| `manuscript.qmd` | Quarto source (`achemso`, `journal=jnprdf`, `jupyter: python3`, formatted one sentence per row). Every inline number and table is computed from `data/processed/numbers.json`. All citations carry CiTO annotations. |
| `pyproject.toml`, `uv.lock` | Reproducible Python 3.13 environment managed by `uv` (`duckdb`, `httpx`, `pillow`, `rdkit`, `matplotlib`, `cmcrameri`, `jupyter`, `ipykernel`). |
| `queries/*.rq`, `queries/gallery/*.rq` | Executable SPARQL queries against QLever Wikidata and IDSM Sachem, logging SHA-256 query hashes (`data/raw/_provenance.tsv`) and wall-clock timings (`data/raw/_gallery_timing.tsv`). |
| `scripts/fetch_sparql.py` | Runs all manuscript and gallery SPARQL queries, including two-step federated similarity searches (IDSM Sachem + QLever). |
| `scripts/fetch_external.py` | Queries Crossref (JNP articles per year), PubChem, Zenodo, Mastodon, Question Catalogue `.ttl` counts, and Wikidata entity JSON (`Q116482353`). |
| `scripts/benchmark_structure_recovery.py` | Benchmarks 5 post-hoc chemical structure recovery tools (`OPSIN`, `STOUT v2`, `NCI CIR`, `PubChem PUG REST`, `ChEMBL v34`, `DECIMER v2.7` OCSR) against 2027 Supporting Information SMILES + `lotus curate` across all 22 natural products from 2023–2026 *JNP* articles in the commons. |
| `scripts/summarise_export.py` | Executes `scripts/summarise_export.sql` and `scripts/gallery.sql` via Python `duckdb` on `data/raw/lotus-export/frozen.csv` and builds `si/jnp_example_2027_submission.tsv`. |
| `scripts/depict_structures.py` | Renders ACS Document 1996 2D chemical structures (`figures/structures/*.png` and `.svg`) from verified Wikidata SMILES using RDKit (`SetACS1996Mode`, `CondenseMolAbbreviations`), highlighting the deprecated (Wikidata Red `#990000`) vs. revised (Wikidata Green `#339966`) dihydropyran cyclization and C-2 stereocenter of hyperelodione D. |
| `scripts/compute_numbers.py` | Computes all 168 manuscript (`135 n`), gallery (`26 g`), and service (`7 s`) statistics into `data/processed/numbers.json` and `data/processed/numbers_summary.tsv`. |
| `scripts/metrics.py` | Loads `data/processed/numbers.json` into Python figure scripts and Quarto's `python3` kernel. |
| `scripts/palette.py` | Defines the official Wikidata brand colors (`#990000`, `#339966`, `#006699`, `#484848`), Paul Tol accents, and Fabio Crameri colormaps. |
| `scripts/showcase.py`, `scripts/figures.py`, `scripts/toc.py`, `scripts/si_figure_timeline.py` | Pure-Python vector figure scripts generating `figures/figure1_gallery.pdf`, `figures/figure2_doors.pdf`, `figures/figure3_generations.pdf`, `figures/figure4_known.pdf`, `figures/figure5_flow.pdf`, `figures/figure6_circle.pdf`, `figures/figureS1_timeline.pdf`, and `toc/toc.pdf`. |
| `bib/dois.txt`, `bib/manual.bib` → `scripts/dois2bib.py` | Bibliography resolved from DOIs via Crossref (`uv run python scripts/dois2bib.py`) into `bib/references.bib` and `bib/keys.tsv`. |
| `_extensions/cito/` | Quarto Lua filter parsing `@cito_property:Key` syntax, resolving `{python}` inline metadata expressions, and exporting `data/processed/cito_annotations.tsv`. |
| `_extensions/acs/` | `quarto-journals/acs` with vendored `achemso.cls` v3.14 + `achemso-jnprdf.cfg`. |
| `si/` | Supporting Information templates (`structure_organism_template.tsv`, `jnp_example_2027_submission.tsv`, `editorial_addendum_proposal.md`). |
| `mk` | Unified runner: `./mk data \| external \| summarise \| structures \| numbers \| figs \| bib \| pdf \| all` |

## Pre-Submission `TODO` Checklist

All open items requiring author confirmation before submission to the *Journal of Natural Products* are marked with `\textbf{[TODO: ...]}` in `manuscript.qmd`:

1. **Title choice** (`manuscript.qmd` line 2): Confirm whether to keep *"Nature's Living Pharmacopeia: Linked Open Natural Products Data, from the Tree of Life to a Single Stereocenter"* or one of the alternative tree-of-life titles.
2. **Zenodo repository DOI** (`manuscript.qmd` § *Data and Code Availability*): Mint a permanent Zenodo DOI once `https://github.com/lotus-initiative/lotus-manuscript-isnptta` is pushed and replace `[TODO: Mint and insert permanent Zenodo archive DOI upon submission]`.
3. **Author Contributions / CRediT** (`manuscript.qmd` § *Notes*): Confirm final CRediT roles with P.-M.A. and J.B.
4. **Competing Financial Interests** (`manuscript.qmd` § *Notes*): Confirm the exact competing financial interest statement for all authors (e.g., whether J.B.'s employment at Collaborative Drug Discovery, Inc. is declared or *"The authors declare no competing financial interest."*).
5. **Funding & Individual Acknowledgments** (`manuscript.qmd` § *Acknowledgement*): Insert verified grant numbers for P.-M.A., J.B., and A.R. and any specific individuals to acknowledge by initials and surname per ACS style.
6. **ACS Policy Disclosure on Coding / Language Model Tools** (`manuscript.qmd` § *Experimental Section* and § *Acknowledgement*): Confirm the exact list of coding and writing assistant tools/versions used by all co-authors.

## Language Rule

In the scientific narrative, name computational methods by the specific operations they perform (`statistical learning`, `protein structure prediction`, `natural-language-to-SPARQL query generation`, `optical chemical structure recognition`), keep agency with people, and avoid buzzwords (`BenderHanna2025`), while providing the explicit tool/version disclosure required by ACS policy in the Experimental and Acknowledgement sections.
